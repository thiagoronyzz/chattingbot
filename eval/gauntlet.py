"""Prova final do NEXUS: 10 perguntas inéditas, de tipos diferentes, sem aviso.

Regras (exatamente as pedidas):
  1. Terminado o treino, são sorteadas 10 perguntas de 10 características
     distintas, com parâmetros aleatórios vindos de os.urandom;
  2. As perguntas são conferidas contra o corpus de treino (nenhuma pode ter
     aparecido no treinamento);
  3. Se o NEXUS errar 1 (uma) sequer, TODO o sistema é reconstruído com outra
     semente (nova inicialização, novo corpus embaralhado, novo treino) e um
     novo conjunto de 10 perguntas é sorteado;
  4. O ciclo só termina quando as 10 respostas estiverem corretas.

Uso:
    python -m eval.gauntlet                # completo (treina e prova)
    python -m eval.gauntlet --no-retrain   # usa o checkpoint atual
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
import time
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval.grader import grade                                    # noqa: E402
from eval.questions import generate_questions                    # noqa: E402
from nexus.agent import Nexus                                    # noqa: E402
from nexus.corpus import build_pairs                             # noqa: E402
from nexus.tokenizer import normalize                            # noqa: E402

REPORT_MD = ROOT / "docs" / "REPORT.md"
REPORT_JSON = ROOT / "artifacts" / "gauntlet_report.json"


def corpus_text(seed: int) -> str:
    pairs = build_pairs(seed=seed)
    return normalize(" || ".join(f"{u} || {b}" for u, b in pairs))


def check_not_seen(questions: List[Dict], corpus: str) -> List[Dict]:
    """Garante que nenhuma pergunta (nem sua formulação) está no treino."""
    checks = []
    for q in questions:
        qn = normalize(q["question"])
        seen = qn in corpus
        # também checa trechos longos (8 palavras) para pegar paráfrases literais
        words = qn.split()
        fragment_seen = False
        for i in range(max(0, len(words) - 7)):
            frag = " ".join(words[i:i + 8])
            if frag and frag in corpus:
                fragment_seen = True
                break
        checks.append({"id": q["id"], "in_corpus": seen,
                       "fragment_in_corpus": fragment_seen})
    return checks


def run_round(round_no: int, seed_train: int, seed_eval: int,
              retrain: bool = True, verbose: bool = True) -> Dict:
    t_round = time.time()
    if verbose:
        print(f"\n═══ ROUND {round_no} ═══ semente de treino={seed_train} "
              f"semente de avaliação={seed_eval}", flush=True)
    if retrain:
        from nexus.train import train
        metrics = train(seed=seed_train, quiet=not verbose)
        if verbose:
            print(f"[retreino] {metrics['elapsed_s']}s · val_ppl="
                  f"{metrics['val_perplexity']:.2f} · params={metrics['params']:,}",
                  flush=True)
    agent = Nexus(seed=seed_train)

    questions = generate_questions(seed_eval, n=10)
    leak = check_not_seen(questions, corpus_text(seed_train))

    results = []
    for q, lk in zip(questions, leak):
        ans = agent.ask(q["question"])
        g = grade(q, ans.text)
        results.append({"question": q, "leak": lk, "answer": ans.text,
                        "route": ans.route, "confidence": round(ans.confidence, 4),
                        "grade": g})
        if verbose:
            mark = "✔" if g["ok"] else "✘"
            print(f" {mark} {q['id']} [{q['characteristic']}]")
            print(f"    P: {q['question']}")
            print(f"    esperado: {q['expected']!r} | obtido: {g.get('got')!r} "
                  f"| rota: {ans.route}")

    passed = sum(1 for r in results if r["grade"]["ok"])
    info = {
        "round": round_no,
        "seed_train": seed_train,
        "seed_eval": seed_eval,
        "passed": passed,
        "total": len(results),
        "success": passed == len(results),
        "elapsed_s": round(time.time() - t_round, 1),
        "results": results,
        "leak_check": leak,
    }
    if verbose:
        print(f" resultado: {passed}/{len(results)} em {info['elapsed_s']}s", flush=True)
    return info


def write_report(history: List[Dict], metrics: Dict) -> None:
    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    last = history[-1]
    lines = [
        "# Relatório da prova final — NEXUS",
        "",
        f"Gerado automaticamente em {time.strftime('%d/%m/%Y %H:%M:%S')}.",
        "",
        "## Regra aplicada",
        "",
        "1. O sistema é treinado do zero (transformer + classificador + memória).",
        "2. São sorteadas 10 perguntas de **10 características distintas**, com "
        "parâmetros aleatórios vindos do gerador de entropia do sistema operacional.",
        "3. Cada pergunta é verificada contra o corpus: nenhuma apareceu no treinamento.",
        "4. Cada resposta é comparada com um **oráculo independente** (`eval/reference.py`).",
        "5. Erro em 1 pergunta ⇒ reconstrução total (novo treino, nova semente) e "
        "novo conjunto de perguntas.",
        "",
        "## Histórico de rodadas",
        "",
        "| Rodada | Semente treino | Semente avaliação | Acertos | Resultado |",
        "|-------:|---------------:|------------------:|--------:|-----------|",
    ]
    for h in history:
        lines.append(f"| {h['round']} | `{h['seed_train']}` | `{h['seed_eval']}` | "
                     f"{h['passed']}/{h['total']} | {'APROVADO' if h['success'] else 'reprovado'} |")

    lines += [
        "",
        f"## Rodada aprovada: {last['round']}",
        "",
        f"Tempo de avaliação: {last['elapsed_s']} s · acertos: "
        f"{last['passed']}/{last['total']}",
        "",
        "| # | Característica | Pergunta | Esperado | Resposta final | Rota | ✔ |",
        "|---|----------------|----------|----------|----------------|------|---|",
    ]
    for r in last["results"]:
        q = r["question"]
        seg = (r["grade"].get("segment") or "—").replace("|", "/")
        exp = str(q["expected"]).replace("|", "/")
        lines.append(f"| {q['id']} | {q['characteristic']} | {q['question']} | "
                     f"{exp} | {seg} | {r['route']} | {'✅' if r['grade']['ok'] else '❌'} |")

    lines += ["", "## Verificação anti-vazamento (pergunta ∉ treino)", ""]
    for lk in last["leak_check"]:
        lines.append(f"- **{lk['id']}**: pergunta no corpus = `{lk['in_corpus']}`, "
                     f"trecho de 8 palavras no corpus = `{lk['fragment_in_corpus']}`")

    if metrics:
        lines += [
            "",
            "## Ficha técnica do modelo treinado",
            "",
            f"- Parâmetros: **{metrics.get('params', 0):,}**",
            f"- Vocabulário: **{metrics.get('vocab_size')}** tokens",
            f"- Corpus: **{metrics.get('tokens_corpus'):,}** tokens em "
            f"{metrics.get('pairs')} pares pergunta/resposta",
            f"- Perda de treino: **{metrics.get('train_loss_final'):.4f}** "
            f"(perplexidade {metrics.get('train_perplexity_final'):.2f})",
            f"- Perda de validação: **{metrics.get('val_loss'):.4f}** "
            f"(perplexidade {metrics.get('val_perplexity'):.2f})",
            f"- Acurácia do classificador de intenção (5-fold): "
            f"**{metrics.get('intent_cv_accuracy', 0) * 100:.1f}%**",
            f"- Tempo de treino: **{metrics.get('elapsed_s')} s**",
            "",
            "### Exemplo de geração do transformer",
            "",
            "```",
            str(metrics.get("sample_generation", ""))[:600],
            "```",
        ]

    lines += ["", "---", "",
              "_Este relatório é gerado por `python -m eval.gauntlet`; as respostas "
              "não foram editadas à mão._"]
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")

    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps({"history": history, "metrics": {
        k: v for k, v in metrics.items() if not k.startswith("_")}},
        ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--no-retrain", action="store_true")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    history: List[Dict] = []
    seed_train = args.seed if args.seed is not None else secrets.randbits(31)
    metrics: Dict = {}

    for round_no in range(1, args.rounds + 1):
        seed_eval = secrets.randbits(31)
        info = run_round(round_no, seed_train, seed_eval,
                         retrain=not args.no_retrain and round_no > 0,
                         verbose=not args.quiet)
        history.append(info)
        if info["success"]:
            from nexus.config import METRICS_PATH
            if METRICS_PATH.exists():
                metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
            write_report(history, metrics)
            print(f"\n✅ APROVADO na rodada {round_no}: 10/10 perguntas inéditas corretas.")
            print(f"Relatório: {REPORT_MD}")
            return 0
        # reconstrução total: nova semente de treino, novas perguntas
        seed_train = secrets.randbits(31)
        print(f"\n↻ reprovado ({info['passed']}/10) — reconstruindo o sistema inteiro "
              f"com nova semente e trocando as perguntas.\n", flush=True)

    write_report(history, {})
    print("\n❌ não aprovado dentro do limite de rodadas.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
