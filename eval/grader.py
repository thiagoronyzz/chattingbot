"""Corretor automático: lê a RESPOSTA FINAL escrita pelo chatbot e compara
com o gabarito do oráculo independente. Não usa nenhuma estrutura interna do
motor (nada de `answer_value`): avalia o texto que o usuário leria.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Optional, Tuple

from eval.reference import from_days, to_days
from nexus.tokenizer import strip_accents

ANSWER_MARKER = re.compile(r"resposta\s*:\s*\**", re.IGNORECASE)


def normalize(text: str) -> str:
    t = strip_accents(text.lower())
    t = t.replace("**", "").replace("_", "").replace("*", "")
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def parse_br_number(tok: str) -> Optional[float]:
    s = tok.strip().replace("r$", "").replace("$", "").replace(" ", "")
    neg = s.startswith("-")
    s = s.lstrip("+-")
    if not s:
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") >= 2:
        s = s.replace(".", "")
    elif re.fullmatch(r"\d{1,3}\.\d{3}", s):
        s = s.replace(".", "")
    try:
        v = float(s)
    except ValueError:
        return None
    return -v if neg else v


def extract_answer(text: str) -> Optional[str]:
    """Pega o trecho após o último marcador 'Resposta:'."""
    matches = list(ANSWER_MARKER.finditer(text))
    if not matches:
        return None
    tail = text[matches[-1].end():]
    line = tail.split("\n")[0].strip()
    if not line:
        rest = tail.strip().split("\n")
        line = rest[0].strip() if rest else ""
    return line.strip("*_ ") or None


def extract_numbers(segment: str) -> Tuple[list, list]:
    raw = re.findall(r"-?\d+(?:\.\d{3})*(?:,\d+)?|-?\d+(?:\.\d+)?", segment)
    vals = []
    for tok in raw:
        v = parse_br_number(tok)
        if v is not None:
            vals.append(v)
    return raw, vals


def grade(q: Dict[str, Any], answer_text: str) -> Dict[str, Any]:
    kind = q["kind"]
    expected = q["expected"]
    tolerance = float(q.get("tolerance", 1e-6))
    segment = extract_answer(answer_text)
    result = {"id": q.get("id"), "kind": kind, "expected": expected,
              "segment": segment, "ok": False, "reason": ""}
    if segment is None:
        result["reason"] = "resposta sem o marcador 'Resposta:'"
        return result

    seg_norm = normalize(segment)

    if kind in ("number", "money"):
        raw, vals = extract_numbers(segment)
        if not vals:
            result["reason"] = "nenhum número encontrado na resposta"
            return result
        got = vals[0]
        result["got"] = got
        diff = abs(got - float(expected))
        rel = diff / max(abs(float(expected)), 1e-12)
        ok = diff <= tolerance or rel <= 1e-6
        result["ok"] = bool(ok)
        result["reason"] = (f"|{got} − {expected}| = {diff:.6g} "
                            f"(tolerância {tolerance:g})")
        return result

    if kind == "bool":
        want_sim = str(expected).lower().startswith("sim")
        has_sim = bool(re.search(r"\bsim\b", seg_norm))
        has_nao = bool(re.search(r"\bnao\b|\bcomposto\b", seg_norm))
        got = "sim" if has_sim else ("não" if has_nao else "?")
        result["got"] = got
        result["ok"] = (got == ("sim" if want_sim else "não"))
        result["reason"] = f"resposta começou com '{got}'"
        return result

    if kind == "weekday":
        expected_n = normalize(str(expected))
        result["got"] = seg_norm
        result["ok"] = expected_n in seg_norm
        result["reason"] = f"esperava o dia '{expected_n}'"
        return result

    if kind == "text":
        expected_n = normalize(str(expected))
        result["got"] = seg_norm
        result["ok"] = expected_n in seg_norm
        result["reason"] = f"esperava conter '{expected_n}'"
        return result

    if kind == "date":
        m = re.search(r"(\d{1,2})[/.](\d{1,2})[/.](\d{4})", segment)
        m2 = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", segment)
        got = None
        if m:
            got = (int(m.group(3)), int(m.group(2)), int(m.group(1)))
        elif m2:
            got = (int(m2.group(1)), int(m2.group(2)), int(m2.group(3)))
        exp = expected if isinstance(expected, tuple) else None
        result["got"] = got
        result["ok"] = bool(got and exp and got == exp)
        result["reason"] = f"esperava {exp}"
        return result

    if kind == "time":
        m = re.search(r"(\d{1,2})\s*[:h]\s*(\d{2})", segment)
        got = f"{int(m.group(1)):02d}:{m.group(2)}" if m else None
        result["got"] = got
        result["ok"] = got == expected
        result["reason"] = f"esperava {expected}"
        return result

    result["reason"] = f"tipo de correção desconhecido: {kind}"
    return result
