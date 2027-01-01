"""Prova de 30 perguntas factuais (não matemáticas) colhidas na internet.

Cada rodada é um arquivo JSON em eval/quiz_sets/ com 30 perguntas, a fonte e a
resposta esperada. A correção é por resposta esperada normalizada (aceita
alternativas separadas por '|') e, quando numérico, por tolerância relativa.

Uso:
    python -m eval.quiz eval/quiz_sets/rodada01.json
    python -m eval.quiz eval/quiz_sets/rodada01.json --json artifacts/quiz.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nexus.agent import Nexus          # noqa: E402
from nexus.tokenizer import strip_accents   # noqa: E402


def norm(text: str) -> str:
    text = strip_accents((text or "").lower())
    text = re.sub(r"[^a-z0-9,\.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _numeros(text: str) -> List[float]:
    saida = []
    for bruto in re.findall(r"-?\d+(?:[\.,]\d+)*", text or ""):
        limpo = bruto.replace(".", "").replace(",", ".") if bruto.count(",") == 1 else bruto
        try:
            saida.append(float(limpo))
        except ValueError:
            continue
    return saida


def grade(resposta: str, esperado: str) -> bool:
    """Aceita alternativas separadas por '|', número com tolerância e plural."""
    r = norm(resposta)
    for alt in [a for a in esperado.split("|") if a.strip()]:
        e = norm(alt)
        if not e:
            continue
        if e in r:
            return True
        # comparação numérica com tolerância de 1% (arredondamentos de fonte)
        en, rn = _numeros(e), _numeros(r)
        if en and rn:
            for a in en:
                for b in rn:
                    if a == 0:
                        if abs(b) < 0.01:
                            return True
                    elif abs(a - b) / max(abs(a), 1e-9) <= 0.01:
                        return True
        # todas as palavras do esperado aparecem na resposta
        palavras = [w for w in e.split() if len(w) > 2]
        if palavras and all(p in r for p in palavras):
            return True
    return False


def run(path: Path, verbose: bool = True) -> Dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    perguntas = data["perguntas"]
    nexus = Nexus(lazy_language_model=True)
    acertos = 0
    resultados = []
    t0 = time.perf_counter()
    for i, item in enumerate(perguntas, 1):
        resposta = nexus.ask(item["pergunta"], use_language_model=False)
        ok = grade(resposta.text, item["esperado"])
        acertos += int(ok)
        resultados.append({
            "id": i, "pergunta": item["pergunta"], "esperado": item["esperado"],
            "obtido": resposta.text, "rota": resposta.route,
            "confianca": round(resposta.confidence, 3), "ok": ok,
            "tipo": item.get("tipo", ""),
        })
        if verbose:
            marca = "✔" if ok else "✘"
            print(f" {marca} Q{i:02d} [{item.get('tipo','')}] {item['pergunta']}")
            print(f"     esperado: {item['esperado']}")
            if not ok:
                print(f"     obtido  : {resposta.text.splitlines()[0][:150]}")
                print(f"     rota    : {resposta.route} (conf {resposta.confidence:.2f})")
    elapsed = time.perf_counter() - t0
    resumo = {"arquivo": str(path), "fonte": data.get("fonte", ""),
              "rodada": data.get("rodada", path.stem),
              "acertos": acertos, "total": len(perguntas),
              "tempo_s": round(elapsed, 1), "resultados": resultados}
    if verbose:
        print(f"\nresultado: {acertos}/{len(perguntas)} em {elapsed:.1f}s")
        if acertos == len(perguntas):
            print("✅ APROVADO: todas as perguntas da rodada respondidas corretamente.")
        else:
            print(f"❌ {len(perguntas) - acertos} erro(s) — melhorar e repetir a rodada.")
    return resumo


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Prova de 30 perguntas factuais")
    ap.add_argument("arquivo", type=Path)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args(argv)
    resumo = run(args.arquivo)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(resumo, ensure_ascii=False, indent=1),
                             encoding="utf-8")
    return 0 if resumo["acertos"] == resumo["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
