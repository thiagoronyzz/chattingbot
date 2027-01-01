"""Gera docs/REPORT.md — evidência das rodadas de 30 perguntas factuais.

Cada rodada é um arquivo de `eval/quiz_sets/` com 30 perguntas colhidas na
internet (sem matemática). O relatório mostra pergunta, resposta esperada,
resposta do NEXUS, rota interna e tempo, além da ficha técnica do modelo.

Uso:
    python3 -m eval.report                     # todas as rodadas, em ordem
    python3 -m eval.report --out docs/REPORT.md
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parent.parent

from eval.quiz import run                     # noqa: E402
from nexus.config import METRICS_PATH         # noqa: E402
from nexus.facts import FactStore, facts_to_documents   # noqa: E402

QUIZ_DIR = ROOT / "eval" / "quiz_sets"


def _celula(texto: str) -> str:
    """Markdown: '|' dentro de célula quebra a tabela."""
    return " ".join(str(texto).replace("|", " / ").split())


def _milhar(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def build(out: Path) -> str:
    fatos = FactStore()
    metrics = {}
    if METRICS_PATH.exists():
        metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))

    rodadas = []
    for caminho in sorted(QUIZ_DIR.glob("rodada*.json")):
        rodadas.append((caminho, run(caminho, verbose=False)))

    linhas: List[str] = []
    aprovadas = [r for _, r in rodadas if r["acertos"] == r["total"]]
    linhas.append("# Relatório da prova final — NEXUS\n")
    linhas.append(f"Gerado por `python3 -m eval.report` em "
                  f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}.\n")
    linhas.append("## Regra aplicada\n")
    linhas.append("1. O sistema é treinado do zero (transformer + classificador "
                  "de intenção + base de fatos + memória).")
    linhas.append("2. A prova tem **30 perguntas factuais por rodada**, colhidas "
                  "de páginas da internet, sem matemática e sem repetir perguntas "
                  "de rodadas anteriores.")
    linhas.append("3. A correção é automática (`eval/quiz.py`): a resposta "
                  "esperada da fonte precisa aparecer na resposta do NEXUS.")
    linhas.append("4. Erro em qualquer pergunta ⇒ melhorar a base/raciocínio e "
                  "repetir a rodada inteira.\n")
    linhas.append("## Histórico de rodadas\n")
    linhas.append("| Rodada | Fonte | Acertos | Tempo | Resultado |")
    linhas.append("|-------:|-------|--------:|------:|-----------|")
    for caminho, r in rodadas:
        fonte = (r["fonte"].split("—")[0].split("(")[0]).strip() or caminho.stem
        if len(fonte) > 70:
            fonte = fonte[:67] + "..."
        linhas.append(f"| {r['rodada']} | {_celula(fonte)} | {r['acertos']}/{r['total']} "
                      f"| {r['tempo_s']} s "
                      f"| {'APROVADO' if r['acertos'] == r['total'] else 'REPROVADO'} |")
    linhas.append("")
    linhas.append(f"**{len(aprovadas)}/{len(rodadas)} rodadas com 30/30.** "
                  "O critério anterior (10 perguntas de naturezas distintas, "
                  "aritmética e matemática) foi cumprido em 31/12/2026 com 10/10 "
                  "em 98,1 s e permanece no histórico do projeto.\n")

    for caminho, r in rodadas:
        linhas.append(f"## Rodada {r['rodada']} — {r['acertos']}/{r['total']} "
                      f"em {r['tempo_s']} s\n")
        linhas.append(f"- Fonte: {_celula(r['fonte'])}")
        linhas.append(f"- Arquivo: `{Path(r['arquivo']).relative_to(ROOT)}`\n")
        linhas.append("| # | Tipo | Pergunta | Esperado | Resposta do NEXUS | Rota | ✔ |")
        linhas.append("|---|------|----------|----------|-------------------|------|---|")
        for item in r["resultados"]:
            obtido = " ".join(item["obtido"].split())
            obtido = obtido.split("_Base de fatos")[0].strip()
            if len(obtido) > 160:
                obtido = obtido[:157] + "..."
            linhas.append(f"| Q{item['id']:02d} | {_celula(item['tipo'])} "
                          f"| {_celula(item['pergunta'])} "
                          f"| {_celula('/'.join(item['esperado'].split('|')))} "
                          f"| {_celula(obtido)} | {_celula(item['rota'])} "
                          f"| {'✅' if item['ok'] else '❌'} |")
        linhas.append("")

    linhas.append("## Ficha técnica do modelo treinado\n")
    if metrics:
        linhas.append(f"- Parâmetros: **{_milhar(metrics['params'])}**")
        linhas.append(f"- Vocabulário: **{_milhar(metrics['vocab_size'])}** tokens")
        linhas.append(f"- Corpus: **{_milhar(metrics['tokens_corpus'])}** tokens em "
                      f"{_milhar(metrics['pairs'])} pares pergunta/resposta")
        linhas.append(f"- Passos de treino: **{_milhar(metrics['steps'])}** "
                      f"(lote {metrics['train_config']['batch_size']})")
        linhas.append(f"- Perda de treino: **{metrics['train_loss_final']:.4f}** "
                      f"(perplexidade {metrics['train_perplexity_final']:.2f})")
        linhas.append(f"- Perda de validação: **{metrics['val_loss']:.4f}** "
                      f"(perplexidade {metrics['val_perplexity']:.2f})")
        linhas.append(f"- Tempo de treino: **{metrics['elapsed_s']:.1f} s**")
    linhas.append(f"- Base de fatos interna: **{_milhar(fatos.size())}** entidades, "
                  f"**{_milhar(fatos.n_facts())}** fatos, "
                  f"**{_milhar(len(facts_to_documents(fatos)))}** documentos de memória")
    linhas.append("- Cálculo: 100% interno (NumPy puro), sem chamada a serviço externo\n")
    linhas.append("---\n")
    linhas.append("_Este relatório é gerado por `python3 -m eval.report`; as respostas "
                  "não foram editadas à mão._")

    texto = "\n".join(linhas) + "\n"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(texto, encoding="utf-8")
    return texto


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Relatório das rodadas de 30 perguntas")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "REPORT.md")
    args = ap.parse_args(argv)
    build(args.out)
    print(f"relatório escrito em {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
