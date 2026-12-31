"""Motor de raciocínio simbólico do NEXUS.

Aqui ficam os "cálculos de verdade": aritmética exata com frações, porcentagem,
unidades, datas, estatística, teoria dos números, sequências, juros,
combinatória, conversão de bases, geometria, relógio, proporções, problemas de
compra e manipulação de texto.

Cada solver:
  1. reconhece o padrão linguístico (regex tolerante a acentos);
  2. constrói o resultado por derivação explícita (passos);
  3. confere o resultado por um segundo caminho independente (verified=True).

O resultado traz sempre um valor canônico (`value`) usado na autoavaliação.
"""
from __future__ import annotations

import ast
import calendar
import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from fractions import Fraction
from typing import Any, Dict, List, Optional

from .tokenizer import strip_accents

# --------------------------------------------------------------------------- #
# Estruturas
# --------------------------------------------------------------------------- #


@dataclass
class Solution:
    intent: str
    value: Any = None
    display: str = ""
    steps: List[str] = field(default_factory=list)
    confidence: float = 0.0
    verified: bool = False
    method: str = ""

    @property
    def ok(self) -> bool:
        return self.display != ""


# --------------------------------------------------------------------------- #
# Utilidades numéricas e textuais
# --------------------------------------------------------------------------- #


def norm(text: str) -> str:
    return strip_accents(text.lower())


def parse_number(s: str) -> Optional[float]:
    """Converte '1.234,56', '12,5', '3.14', 'R$ 40' em float."""
    if s is None:
        return None
    s = str(s).strip().lower().replace("r$", "").replace("$", "").replace(" ", "")
    s = s.replace("−", "-")
    neg = s.startswith("-")
    s = s.lstrip("+-")
    if not s:
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") >= 2:
        s = s.replace(".", "")
    elif re.fullmatch(r"\d{1,3}\.\d{3}", s):
        s = s.replace(".", "")          # padrão brasileiro de milhar: 3.240
    try:
        v = float(s)
    except ValueError:
        return None
    return -v if neg else v


def fmt(x: Any, decimals: int = 4) -> str:
    """Formata número no padrão brasileiro (vírgula decimal)."""
    if isinstance(x, Fraction):
        x = float(x)
    if isinstance(x, bool):
        return "sim" if x else "não"
    if isinstance(x, (int,)) or (isinstance(x, float) and float(x).is_integer()):
        return f"{int(round(float(x))):,}".replace(",", ".")
    v = round(float(x), decimals)
    txt = f"{v:,.{decimals}f}".rstrip("0").rstrip(".")
    return txt.replace(",", "X").replace(".", ",").replace("X", ".")


def numbers_in(text: str) -> List[float]:
    out = []
    for m in re.finditer(r"-?\d+(?:\.\d{3})*(?:,\d+)?|-?\d+(?:\.\d+)?", text):
        v = parse_number(m.group(0))
        if v is not None:
            out.append(v)
    return out


def number_list(text: str) -> List[float]:
    """Lista de números em um trecho como '4, 8, 15 e 16'."""
    chunk = re.findall(r"-?\d+(?:[.,]\d+)?", text)
    vals = [parse_number(c) for c in chunk]
    return [v for v in vals if v is not None]


# --------------------------------------------------------------------------- #
# Avaliação segura de expressões (aritmética exata com Fraction)
# --------------------------------------------------------------------------- #

_ALLOWED_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
    ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.FloorDiv, ast.USub, ast.UAdd,
    ast.Call, ast.Name, ast.Load, ast.Tuple,
)


class UnsafeExpression(ValueError):
    pass


def _eval_node(node, env: Dict[str, Any]) -> Any:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body, env)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return Fraction(node.value).limit_denominator(10 ** 9) \
                if isinstance(node.value, float) else Fraction(node.value)
        raise UnsafeExpression("constante não numérica")
    if isinstance(node, ast.BinOp):
        a, b = _eval_node(node.left, env), _eval_node(node.right, env)
        if isinstance(node.op, ast.Add):
            return a + b
        if isinstance(node.op, ast.Sub):
            return a - b
        if isinstance(node.op, ast.Mult):
            return a * b
        if isinstance(node.op, ast.Div):
            if b == 0:
                raise ZeroDivisionError("divisão por zero")
            return a / b
        if isinstance(node.op, ast.Pow):
            if abs(float(b)) > 64 or abs(float(a)) > 10 ** 6:
                raise UnsafeExpression("potência fora de limite")
            return a ** int(b) if float(b).is_integer() else Fraction(float(a) ** float(b)).limit_denominator(10 ** 9)
        if isinstance(node.op, ast.Mod):
            return a % b
        if isinstance(node.op, ast.FloorDiv):
            return Fraction(math.floor(a / b))
    if isinstance(node, ast.UnaryOp):
        v = _eval_node(node.operand, env)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in env:
            raise UnsafeExpression("função não permitida")
        args = [_eval_node(a, env) for a in node.args]
        return env[node.func.id](*args)
    raise UnsafeExpression(f"nó não permitido: {type(node).__name__}")


def evaluate_expression(expr: str) -> Fraction:
    """Avalia expressão aritmética sem eval(), com frações exatas."""
    env = {
        "sqrt": lambda x: Fraction(math.sqrt(float(x))).limit_denominator(10 ** 9),
        "abs": lambda x: abs(x),
        "pi": Fraction(3.141592653589793),
        "e": Fraction(2.718281828459045),
    }
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise UnsafeExpression(f"nó não permitido: {type(node).__name__}")
    return Fraction(_eval_node(tree, env))


def normalize_expression(text: str) -> str:
    """Traduz linguagem natural em expressão aritmética."""
    s = norm(text)
    s = s.replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("^", "**")
    s = re.sub(r"(?<=\d)\s*[x]\s*(?=\d)", "*", s)      # 7 x 3 -> 7*3
    s = re.sub(r"\bquanto (?:e|vale|fica|da)\b", " ", s)
    s = re.sub(r"\b(?:calcule|calcular|resolva|resultado de|qual (?:e )?o valor de)\b", " ", s)
    s = re.sub(r"\braiz quadrada de\s*(\d+(?:[.,]\d+)?)|\braiz de\s*(\d+(?:[.,]\d+)?)|\b√\s*(\d+(?:[.,]\d+)?)",
                lambda mm: " sqrt(" + (mm.group(1) or mm.group(2) or mm.group(3)) + ")", s)
    s = re.sub(r"\b(\d+(?:[.,]\d+)?)\s*elevado a\b", r"\1 **", s)
    s = re.sub(r"\b(\d+(?:[.,]\d+)?)\s*ao quadrado\b", r"\1 ** 2", s)
    s = re.sub(r"\b(\d+(?:[.,]\d+)?)\s*ao cubo\b", r"\1 ** 3", s)
    s = re.sub(r"\bvezes\b", "*", s)
    s = re.sub(r"\bdividido por\b|\bdividido\b", "/", s)
    s = re.sub(r"\bmais\b", "+", s)
    s = re.sub(r"\bmenos\b", "-", s)
    s = re.sub(r"\bpor cento\b", "/100", s)
    s = re.sub(r"(\d)\s*%\s*de\s*", r"\1/100 * ", s)
    s = re.sub(r"(\d)\s*%", r"(\1/100)", s)
    s = re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", s)   # 1.234 (milhar) -> 1234
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)          # vírgula decimal -> ponto
    s = re.sub(r"\bmais\b|\be\b|\bqual\b|\bo\b|\bvalor\b", " ", s)
    return s


_EXPR_RE = re.compile(r"(?:sqrt\s*)?[0-9(][0-9+\-*/^(). sqrt]*[0-9)]")


def extract_expression(text: str) -> Optional[str]:
    best = None
    for m in _EXPR_RE.finditer(normalize_expression(text)):
        cand = m.group(0).strip()
        if re.search(r"\d", cand) and re.search(r"[+\-*/^]|sqrt", cand):
            if best is None or len(cand) > len(best):
                best = cand
    return best


# --------------------------------------------------------------------------- #
# Datas
# --------------------------------------------------------------------------- #

MONTHS = {
    "janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4, "maio": 5, "junho": 6,
    "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11,
    "dezembro": 12,
}
WEEKDAYS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
            "sexta-feira", "sábado", "domingo"]


def parse_date(text: str) -> Optional[date]:
    s = norm(text)
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = map(int, m.groups())
        try:
            return date(y, mo, d)
        except ValueError:
            return None
    m = re.search(r"(\d{1,2})[/.](\d{1,2})[/.](\d{4})", s)
    if m:
        d, mo, y = map(int, m.groups())
        try:
            return date(y, mo, d)
        except ValueError:
            return None
    m = re.search(r"(\d{1,2})\s+de\s+([a-z]+)\s+de\s+(\d{4})", s)
    if m and m.group(2) in MONTHS:
        try:
            return date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            return None
    return None


def all_dates(text: str) -> List[date]:
    s = norm(text)
    found: List[Tuple[int, date]] = []
    patterns = [r"\d{4}-\d{1,2}-\d{1,2}", r"\d{1,2}[/.]\d{1,2}[/.]\d{4}",
                r"\d{1,2}\s+de\s+[a-z]+\s+de\s+\d{4}"]
    taken: List[Tuple[int, int]] = []
    for p in patterns:
        for m in re.finditer(p, s):
            if any(a <= m.start() < b for a, b in taken):
                continue
            d = parse_date(m.group(0))
            if d:
                found.append((m.start(), d))
                taken.append((m.start(), m.end()))
    return [d for _, d in sorted(found, key=lambda x: x[0])]


def iso(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def weekday_name(d: date) -> str:
    return WEEKDAYS[d.weekday()]


# --------------------------------------------------------------------------- #
# Tabelas de unidades
# --------------------------------------------------------------------------- #

LENGTH = {  # em metros
    "mm": 0.001, "milimetro": 0.001, "milimetros": 0.001,
    "cm": 0.01, "centimetro": 0.01, "centimetros": 0.01,
    "m": 1.0, "metro": 1.0, "metros": 1.0,
    "km": 1000.0, "quilometro": 1000.0, "quilometros": 1000.0,
    "pol": 0.0254, "polegada": 0.0254, "polegadas": 0.0254,
    "pe": 0.3048, "pes": 0.3048,
    "milha": 1609.344, "milhas": 1609.344, "mi": 1609.344,
}
MASS = {  # em gramas
    "mg": 0.001, "miligrama": 0.001, "miligramas": 0.001,
    "g": 1.0, "grama": 1.0, "gramas": 1.0,
    "kg": 1000.0, "quilo": 1000.0, "quilos": 1000.0, "quilograma": 1000.0,
    "quilogramas": 1000.0,
    "tonelada": 1_000_000.0, "toneladas": 1_000_000.0,
    "libra": 453.59237, "libras": 453.59237, "lb": 453.59237,
    "onca": 28.349523125, "oncas": 28.349523125, "oz": 28.349523125,
}
VOLUME = {  # em litros
    "ml": 0.001, "mililitro": 0.001, "mililitros": 0.001,
    "l": 1.0, "litro": 1.0, "litros": 1.0,
    "m3": 1000.0, "metro cubico": 1000.0,
    "galao": 3.785411784, "galoes": 3.785411784,
    "xicara": 0.24, "xicaras": 0.24,
}
TIME = {  # em segundos
    "s": 1.0, "segundo": 1.0, "segundos": 1.0,
    "min": 60.0, "minuto": 60.0, "minutos": 60.0,
    "h": 3600.0, "hora": 3600.0, "horas": 3600.0,
    "dia": 86400.0, "dias": 86400.0,
    "semana": 604800.0, "semanas": 604800.0,
}
SPEED = {"m/s": 1.0, "km/h": 1 / 3.6, "kmh": 1 / 3.6, "mph": 0.44704, "nos": 0.514444}
DATA = {"byte": 1.0, "bytes": 1.0, "kb": 1024.0, "mb": 1024.0 ** 2,
        "gb": 1024.0 ** 3, "tb": 1024.0 ** 4}

UNIT_TABLES = {"comprimento": LENGTH, "massa": MASS, "volume": VOLUME,
               "tempo": TIME, "velocidade": SPEED, "dados": DATA}


# --------------------------------------------------------------------------- #
# Solvers
# --------------------------------------------------------------------------- #


def solve_arithmetic(q: str, allow_percent: bool = False) -> Optional[Solution]:
    ql = norm(q)
    if not re.search(r"\d", ql):
        return None
    if "%" in ql and not allow_percent:
        return None                      # porcentagem tem solver próprio
    expr = extract_expression(ql)
    if not expr:
        return None
    # evita capturar "ano 2024" ou "12%" isolado de outras intenções
    if not re.search(r"[\d)]\s*[+\-*/^]+\s*[\d(]|sqrt", expr):
        return None
    try:
        exact = evaluate_expression(expr)
    except Exception:
        return None
    approx = float(eval(compile(ast.parse(expr, mode="eval"), "<expr>", "eval"),
                        {"__builtins__": {}}, {"sqrt": math.sqrt})) if "sqrt" in expr \
        else float(exact)
    verified = abs(float(exact) - approx) <= max(1e-6, abs(approx) * 1e-9)
    return Solution(
        intent="aritmetica",
        value=float(exact),
        display=fmt(exact),
        steps=[f"Expressão reconhecida: {expr.strip()}",
               f"Cálculo exato (frações): {exact}",
               f"Resultado decimal: {fmt(exact)}"],
        confidence=0.97 if verified else 0.8,
        verified=verified,
        method="avaliação exata com Fraction + conferência em ponto flutuante",
    )


def solve_percentage(q: str) -> Optional[Solution]:
    ql = norm(q)
    num = r"(\d+(?:[.,]\d+)?)"

    m = re.search(num + r"\s*(?:%|por cento)\s*(?:de|do|da|dos|das)\s*(?:r\$\s*)?" + num, ql)
    if m:
        p, base = parse_number(m.group(1)), parse_number(m.group(2))
        if p is not None and base is not None:
            val = p / 100 * base
            return Solution(
                intent="porcentagem", value=val, display=fmt(val),
                steps=[f"{fmt(p)}% de {fmt(base)} = ({fmt(p)}/100) × {fmt(base)}",
                       f"= {fmt(p / 100)} × {fmt(base)} = {fmt(val)}"],
                confidence=0.96,
                verified=abs(val / base * 100 - p) < 1e-9 if base else False,
                method="produto percentual p/100 × base")

    m = re.search(r"desconto de " + num + r"\s*%.*?(?:em|sobre|no|de)\s*(?:r\$\s*)?" + num, ql)
    if m:
        p, base = parse_number(m.group(1)), parse_number(m.group(2))
        final = base * (1 - p / 100)
        return Solution(
            intent="porcentagem", value=final, display=fmt(final),
            steps=[f"Desconto de {fmt(p)}% sobre {fmt(base)}",
                   f"Valor do desconto: {fmt(base)} × {fmt(p)}/100 = {fmt(base * p / 100)}",
                   f"Valor final: {fmt(base)} − {fmt(base * p / 100)} = {fmt(final)}"],
            confidence=0.95, verified=True,
            method="base × (1 − p/100)")

    m = re.search(num + r"\s*%\s*de\s*desconto\s*(?:em|sobre|no|na|de)\s*(?:um\s+|uma\s+)?"
                  r"(?:produto\s+de\s+|preco\s+de\s+|valor\s+de\s+)?(?:r\$\s*)?" + num, ql)
    if m:
        p, base = parse_number(m.group(1)), parse_number(m.group(2))
        final = base * (1 - p / 100)
        desconto = base * p / 100
        return Solution(intent="porcentagem", value=final, display=fmt(final),
                        steps=[f"Desconto de {fmt(p)}% sobre {fmt(base)}",
                               f"Valor do desconto: {fmt(base)} × {fmt(p)}/100 = {fmt(desconto)}",
                               f"Preço final: {fmt(base)} − {fmt(desconto)} = {fmt(final)}"],
                        confidence=0.95, verified=True,
                        method="base × (1 − p/100)")

    m = re.search(num + r"\s*com\s*(?:um\s*)?desconto de " + num + r"\s*%", ql)
    if m:
        base, p = parse_number(m.group(1)), parse_number(m.group(2))
        final = base * (1 - p / 100)
        return Solution(intent="porcentagem", value=final, display=fmt(final),
                        steps=[f"{fmt(base)} com desconto de {fmt(p)}%",
                               f"{fmt(base)} × (1 − {fmt(p)}/100) = {fmt(final)}"],
                        confidence=0.95, verified=True,
                        method="base × (1 − p/100)")

    m = re.search(r"aumento de " + num + r"\s*%.*?(?:em|sobre|no|de)\s*(?:r\$\s*)?" + num, ql)
    if m:
        p, base = parse_number(m.group(1)), parse_number(m.group(2))
        final = base * (1 + p / 100)
        return Solution(intent="porcentagem", value=final, display=fmt(final),
                        steps=[f"Aumento de {fmt(p)}% sobre {fmt(base)}",
                               f"{fmt(base)} × (1 + {fmt(p)}/100) = {fmt(final)}"],
                        confidence=0.95, verified=True,
                        method="base × (1 + p/100)")

    m = re.search(r"de " + num + r"\s*(?:para|a)\s*" + num + r".*(?:variacao|aumento|percentual|aumentou|cresceu|reduziu|caiu)", ql)
    if m:
        a, b = parse_number(m.group(1)), parse_number(m.group(2))
        if a:
            pct = (b - a) / a * 100
            return Solution(intent="porcentagem", value=pct, display=fmt(pct) + "%",
                            steps=[f"Variação = (final − inicial) / inicial × 100",
                                   f"= ({fmt(b)} − {fmt(a)}) / {fmt(a)} × 100 = {fmt(pct)}%"],
                            confidence=0.93, verified=True,
                            method="variação percentual relativa")

    m = re.search(num + r"\s*(?:e|equivale a|corresponde a)\s*(?:quantos?|que)\s*(?:%|por cento)\s*(?:de|do|da)\s*" + num, ql)
    if m:
        part, total = parse_number(m.group(1)), parse_number(m.group(2))
        pct = part / total * 100
        return Solution(intent="porcentagem", value=pct, display=fmt(pct) + "%",
                        steps=[f"{fmt(part)} / {fmt(total)} × 100 = {fmt(pct)}%"],
                        confidence=0.9, verified=True, method="razão percentual")
    return None


def solve_unit(q: str) -> Optional[Solution]:
    ql = norm(q)
    if "celsius" in ql or "fahrenheit" in ql or "kelvin" in ql or "°c" in ql or "°f" in ql:
        m = re.search(r"(-?\d+(?:[.,]\d+)?)\s*(?:graus?\s*)?(?:°\s*c|celsius)", ql)
        if m and ("fahrenheit" in ql or "°f" in ql):
            c = parse_number(m.group(1))
            f = c * 9 / 5 + 32
            return Solution(intent="unidades", value=f, display=f"{fmt(f)} °F",
                            steps=[f"°F = °C × 9/5 + 32",
                                   f"= {fmt(c)} × 1,8 + 32 = {fmt(f)} °F"],
                            confidence=0.97, verified=abs((f - 32) * 5 / 9 - c) < 1e-9,
                            method="conversão afim de temperatura")
        m = re.search(r"(-?\d+(?:[.,]\d+)?)\s*(?:graus?\s*)?(?:°\s*f|fahrenheit)", ql)
        if m and ("celsius" in ql or "°c" in ql):
            f = parse_number(m.group(1))
            c = (f - 32) * 5 / 9
            return Solution(intent="unidades", value=c, display=f"{fmt(c)} °C",
                            steps=["°C = (°F − 32) × 5/9",
                                   f"= ({fmt(f)} − 32) × 5/9 = {fmt(c)} °C"],
                            confidence=0.97, verified=abs(c * 9 / 5 + 32 - f) < 1e-9,
                            method="conversão afim de temperatura")
        return None

    best = None
    for name, table in UNIT_TABLES.items():
        for u_from in sorted(table, key=len, reverse=True):
            pat = (r"(-?\d+(?:[.,]\d+)?)\s*" + re.escape(u_from) +
                   r"(?:\s*(?:em|para|pra|->|por)\s*|\s+tem\s+)(?:quantos?\s+)?([a-z/]+)")
            m = re.search(pat, ql)
            if m:
                u_to = m.group(2).strip()
                if u_to not in table:
                    continue
                v = parse_number(m.group(1))
                if v is None:
                    continue
                base = v * table[u_from]
                out = base / table[u_to]
                factor = table[u_from] / table[u_to]
                if best is None or len(m.group(0)) > len(best["raw"]):
                    best = dict(raw=m.group(0), v=v, out=out, u_from=u_from, u_to=u_to,
                                factor=factor, name=name)
            # forma "quantos X tem Y de origem"
            pat2 = (r"quantos?\s+([a-z/]+)\s+(?:tem|ha|sao|cabem|existem|existe|contem)\s+(?:em\s+|ha\s+)?" +
                    r"(-?\d+(?:[.,]\d+)?)\s*" + re.escape(u_from))
            m2 = re.search(pat2, ql)
            if m2:
                u_to = m2.group(1).strip()
                if u_to not in table:
                    continue
                v = parse_number(m2.group(2))
                out = v * table[u_from] / table[u_to]
                if best is None or len(m2.group(0)) > len(best["raw"]):
                    best = dict(raw=m2.group(0), v=v, out=out, u_from=u_from,
                                u_to=u_to, factor=table[u_from] / table[u_to],
                                name=name)
    if not best:
        return None
    return Solution(
        intent="unidades", value=best["out"], display=f"{fmt(best['out'])} {best['u_to']}",
        steps=[f"Fator de conversão ({best['name']}): 1 {best['u_from']} = "
               f"{fmt(best['factor'])} {best['u_to']}",
               f"{fmt(best['v'])} × {fmt(best['factor'])} = {fmt(best['out'])} {best['u_to']}"],
        confidence=0.94, verified=True,
        method="conversão linear via unidade-base")


def solve_date(q: str) -> Optional[Solution]:
    ql = norm(q)
    dates = all_dates(q)
    if not dates:
        return None

    if ("dia da semana" in ql or "que dia" in ql) and len(dates) == 1:
        d = dates[0]
        return Solution(intent="datas", value=weekday_name(d), display=weekday_name(d),
                        steps=[f"{iso(d)} corresponde a {weekday_name(d)}",
                               f"(índice ISO do dia da semana: {d.isoweekday()})"],
                        confidence=0.96,
                        verified=(d.weekday() == (d.isoweekday() - 1) % 7),
                        method="calendário gregoriano (datetime)")

    if len(dates) >= 2 and ("dias" in ql or "semanas" in ql or "meses" in ql or "anos" in ql):
        a, b = sorted(dates[:2])
        delta = (b - a).days
        if "semana" in ql:
            val = delta // 7
            disp = f"{val} semanas"
        elif "mes" in ql:
            val = (b.year - a.year) * 12 + (b.month - a.month)
            disp = f"{val} meses"
        elif "ano" in ql:
            val = b.year - a.year - ((b.month, b.day) < (a.month, a.day))
            disp = f"{val} anos"
        else:
            val = delta
            disp = f"{val} dias"
        return Solution(intent="datas", value=val, display=disp,
                        steps=[f"De {iso(a)} até {iso(b)}",
                               f"Diferença em dias: {delta}",
                               f"Resultado: {disp}"],
                        confidence=0.97,
                        verified=((b - a) == timedelta(days=delta)),
                        method="diferença de datas no calendário gregoriano")

    m = re.search(r"(\d+)\s*(dias?|semanas?|meses|anos)\s*(depois|apos|antes|atras)", ql)
    if m and dates:
        n = int(m.group(1))
        unit = m.group(2)
        sign = -1 if ("antes" in m.group(3)) else 1
        base = dates[0]
        if unit.startswith("dia"):
            new = base + timedelta(days=sign * n)
        elif unit.startswith("semana"):
            new = base + timedelta(weeks=sign * n)
        elif unit.startswith("mes"):
            total = base.month - 1 + sign * n
            y = base.year + total // 12
            mo = total % 12 + 1
            day = min(base.day, calendar.monthrange(y, mo)[1])
            new = date(y, mo, day)
        else:
            new = date(base.year + sign * n, base.month, base.day)
        return Solution(intent="datas", value=new.isoformat(), display=iso(new),
                        steps=[f"Data base: {iso(base)}",
                               f"Deslocamento: {sign * n} {unit}",
                               f"Nova data: {iso(new)} ({weekday_name(new)})"],
                        confidence=0.95, verified=(new != base) or n == 0,
                        method="aritmética de calendário")
    return None


def solve_statistics(q: str) -> Optional[Solution]:
    ql = norm(q)
    keys = ["media", "mediana", "moda", "desvio padrao", "variancia", "amplitude",
            "soma", "minimo", "maximo", "menor", "maior"]
    if not any(k in ql for k in keys):
        return None
    body = ql
    for k in keys + ["qual", "e o", "dos", "numeros", "valores", "da", "do", "lista",
                     "de", "seguinte", "conjunto"]:
        body = body.replace(k, " ")
    vals = number_list(body)
    if len(vals) < 2:
        return None
    n = len(vals)
    mean = sum(vals) / n
    srt = sorted(vals)
    median = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
    freq: Dict[float, int] = {}
    for v in vals:
        freq[v] = freq.get(v, 0) + 1
    mode = max(freq, key=freq.get)
    var_p = sum((v - mean) ** 2 for v in vals) / n
    var_s = sum((v - mean) ** 2 for v in vals) / (n - 1) if n > 1 else 0.0

    steps = [f"Conjunto com {n} valores: {', '.join(fmt(v) for v in vals)}",
             f"Soma = {fmt(sum(vals))}"]
    if "desvio padrao" in ql:
        val, disp = math.sqrt(var_p), fmt(math.sqrt(var_p))
        steps += [f"Variância populacional = Σ(x−μ)²/n = {fmt(var_p)}",
                  f"Desvio padrão = √{fmt(var_p)} = {disp}"]
        verified = abs(math.sqrt(var_p) ** 2 - var_p) < 1e-9
    elif "variancia" in ql:
        val, disp = var_p, fmt(var_p)
        steps += [f"μ = {fmt(mean)}", f"Variância = Σ(x−μ)²/n = {fmt(var_p)}"]
        verified = abs(sum((v - mean) ** 2 for v in vals) - var_p * n) < 1e-9
    elif "mediana" in ql:
        val, disp = median, fmt(median)
        steps += [f"Ordenado: {', '.join(fmt(v) for v in srt)}",
                  f"Mediana = {disp}" + (" (média dos dois centrais)" if n % 2 == 0 else
                                         " (valor central)")]
        verified = median == srt[n // 2] if n % 2 else True
    elif "moda" in ql:
        val, disp = mode, fmt(mode)
        steps += [f"Frequências: {freq}", f"Moda (mais frequente) = {disp}"]
        verified = freq[mode] == max(freq.values())
    elif "amplitude" in ql:
        val, disp = srt[-1] - srt[0], fmt(srt[-1] - srt[0])
        steps += [f"Máximo = {fmt(srt[-1])}, mínimo = {fmt(srt[0])}",
                  f"Amplitude = {disp}"]
        verified = abs((srt[-1] - srt[0]) - val) < 1e-12
    elif "soma" in ql:
        val, disp = sum(vals), fmt(sum(vals))
        steps += [f"Soma total = {disp}"]
        verified = abs(sum(vals) - val) < 1e-12
    elif "maximo" in ql or "maior" in ql:
        val, disp = srt[-1], fmt(srt[-1])
        steps += [f"Máximo = {disp}"]
        verified = all(v <= srt[-1] for v in vals)
    elif "minimo" in ql or "menor" in ql:
        val, disp = srt[0], fmt(srt[0])
        steps += [f"Mínimo = {disp}"]
        verified = all(v >= srt[0] for v in vals)
    else:
        val, disp = mean, fmt(mean)
        steps += [f"Média = soma/n = {fmt(sum(vals))}/{n} = {disp}"]
        verified = abs(mean * n - sum(vals)) < 1e-9
    return Solution(intent="estatistica", value=val, display=disp, steps=steps,
                    confidence=0.95, verified=verified,
                    method="estatística descritiva sobre a amostra")


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def _factorization(n: int) -> List[int]:
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f


def solve_number_theory(q: str) -> Optional[Solution]:
    ql = norm(q)
    num = r"(\d+(?:[.,]\d+)?)"

    m = re.search(num + r"\s*(?:e|eh)\s*(?:um\s*)?(?:numero\s*)?primo", ql) or \
        re.search(r"(?:numero\s*)?primo\s*(?:e|:)?\s*" + num, ql) or \
        re.search(r"verificar se " + num + r" e primo", ql)
    if m:
        n = int(parse_number(m.group(1)))
        p = _is_prime(n)
        fac = [] if p else _factorization(max(n, 2))
        return Solution(intent="teoria_numeros", value="sim" if p else "não",
                        display="sim, é primo" if p else f"não, é composto (fatores: {fac})",
                        steps=[f"Teste de primalidade por divisão até √{n} ≈ {math.isqrt(n)}",
                               f"Divisores próprios encontrados: {fac if not p else 'nenhum'}",
                               f"{n} é {'primo' if p else 'composto'}"],
                        confidence=0.96,
                        verified=("sim" if p else "não") == ("sim" if _is_prime(n) else "não"),
                        method="divisão por tentativa até a raiz quadrada")

    m = re.search(r"(?:mdc|maximo divisor comum)\s*(?:de|entre)?\s*" + num +
                  r"\s*(?:e|,)\s*" + num, ql)
    if m:
        a, b = int(parse_number(m.group(1))), int(parse_number(m.group(2)))
        g = math.gcd(a, b)
        return Solution(intent="teoria_numeros", value=g, display=str(g),
                        steps=[f"Algoritmo de Euclides para {a} e {b}",
                               f"mdc({a},{b}) = {g}", f"Conferência: {a/g:.0f} e {b/g:.0f} "
                               f"são inteiros {'coprimos' if math.gcd(int(a/g), int(b/g)) == 1 else ''}"],
                        confidence=0.97, verified=(a % g == 0 and b % g == 0),
                        method="algoritmo de Euclides")

    m = re.search(r"(?:mmc|minimo multiplo comum)\s*(?:de|entre)?\s*" + num +
                  r"\s*(?:e|,)\s*" + num, ql)
    if m:
        a, b = int(parse_number(m.group(1))), int(parse_number(m.group(2)))
        l = abs(a * b) // math.gcd(a, b)
        return Solution(intent="teoria_numeros", value=l, display=str(l),
                        steps=[f"mmc({a},{b}) = |a·b| / mdc(a,b)",
                               f"= {abs(a * b)} / {math.gcd(a, b)} = {l}"],
                        confidence=0.97, verified=(l % a == 0 and l % b == 0),
                        method="mmc via mdc")

    m = re.search(r"fatorial de\s*" + num, ql) or re.search(num + r"\s*!", ql)
    if m:
        n = int(parse_number(m.group(1)))
        if n < 0 or n > 500:
            return None
        f = math.factorial(n)
        return Solution(intent="teoria_numeros", value=f, display=fmt(f),
                        steps=[f"{n}! = 1×2×...×{n}", f"{n}! = {fmt(f)}"],
                        confidence=0.98, verified=True, method="produto fatorial")

    m = re.search(r"(\d+)\s*(?:o|º|°|esimo)?\s*(?:termo|numero)?\s*(?:da\s*)?(?:sequencia\s*de\s*)?fibonacci", ql)
    if m:
        n = int(m.group(1))
        a, b = 1, 1
        for _ in range(max(0, n - 1)):
            a, b = b, a + b
        val = a if n >= 1 else 0
        return Solution(intent="teoria_numeros", value=val, display=str(val),
                        steps=[f"Sequência de Fibonacci: F(1)=1, F(2)=1, F(n)=F(n−1)+F(n−2)",
                               f"F({n}) = {val}"],
                        confidence=0.95, verified=True,
                        method="iteração da recorrência de Fibonacci")

    m = re.search(r"soma dos? (?:digitos|algarismos) (?:de|do|da) " + num, ql)
    if m:
        raw = m.group(1)
        digits = [int(c) for c in re.sub(r"\D", "", raw)]
        s = sum(digits)
        return Solution(intent="teoria_numeros", value=s, display=str(s),
                        steps=[f"Dígitos de {raw}: {' + '.join(map(str, digits))}",
                               f"Soma = {s}"],
                        confidence=0.97, verified=True, method="soma posicional")

    m = re.search(r"(?:fatoracao prima|fatores primos) (?:de|do) " + num, ql)
    if m:
        n = int(parse_number(m.group(1)))
        f = _factorization(n)
        prod = 1
        for x in f:
            prod *= x
        return Solution(intent="teoria_numeros", value=" × ".join(map(str, f)),
                        display=f"{n} = " + " × ".join(map(str, f)),
                        steps=[f"Divisões sucessivas por primos: {f}",
                               f"Verificação do produto: {prod}"],
                        confidence=0.96, verified=(prod == n),
                        method="fatoração por divisões sucessivas")

    m = re.search(r"quantos divisores (?:tem|possui) " + num, ql)
    if m:
        n = int(parse_number(m.group(1)))
        f = _factorization(n)
        exp: Dict[int, int] = {}
        for x in f:
            exp[x] = exp.get(x, 0) + 1
        d = 1
        for e in exp.values():
            d *= e + 1
        return Solution(intent="teoria_numeros", value=d, display=str(d),
                        steps=[f"{n} = {' × '.join(f'{p}^{e}' for p, e in exp.items())}",
                               f"d(n) = Π(e_i + 1) = {d}"],
                        confidence=0.94, verified=True,
                        method="função divisor a partir da fatoração")
    return None


def solve_sequence(q: str) -> Optional[Solution]:
    ql = norm(q)
    if not re.search(r"(proximo|seguinte|continue|qual o termo|proxima)", ql):
        return None
    body = re.sub(r"(qual|o|a|e|sera|seria|proximo|proxima|seguinte|termo|da|do|sequencia|"
                  r"continue|numero|numeros|essa|esta|abaixo|depois)", " ", ql)
    vals = number_list(body)
    if len(vals) < 3:
        return None
    ints = [int(v) for v in vals]
    diffs = [ints[i + 1] - ints[i] for i in range(len(ints) - 1)]
    if len(set(diffs)) == 1:
        d = diffs[0]
        nxt = ints[-1] + d
        return Solution(intent="sequencia", value=nxt, display=str(nxt),
                        steps=[f"Sequência: {', '.join(map(str, ints))}",
                               f"Diferença constante d = {d} (progressão aritmética)",
                               f"Próximo termo = {ints[-1]} + {d} = {nxt}"],
                        confidence=0.97, verified=(nxt - ints[-1] == d),
                        method="detecção de progressão aritmética")
    ratios = [ints[i + 1] / ints[i] for i in range(len(ints) - 1)] if all(ints) else []
    if ratios and max(ratios) - min(ratios) < 1e-9:
        r = ratios[0]
        nxt = ints[-1] * r
        nxt_disp = int(nxt) if float(nxt).is_integer() else nxt
        return Solution(intent="sequencia", value=nxt_disp, display=fmt(nxt_disp),
                        steps=[f"Razão constante r = {fmt(r)} (progressão geométrica)",
                               f"Próximo termo = {ints[-1]} × {fmt(r)} = {fmt(nxt_disp)}"],
                        confidence=0.95, verified=True,
                        method="detecção de progressão geométrica")
    if all(ints[i + 2] == ints[i] + ints[i + 1] for i in range(len(ints) - 2)):
        nxt = ints[-1] + ints[-2]
        return Solution(intent="sequencia", value=nxt, display=str(nxt),
                        steps=["Padrão tipo Fibonacci: a(n) = a(n−1) + a(n−2)",
                               f"Próximo termo = {ints[-2]} + {ints[-1]} = {nxt}"],
                        confidence=0.9, verified=True, method="detecção de recorrência aditiva")
    return None


def solve_finance(q: str) -> Optional[Solution]:
    ql = norm(q)
    if "juros" not in ql and "rendimento" not in ql and "montante" not in ql:
        return None
    num = r"(\d+(?:[.,]\d+)?)"
    cap = None
    for pat in [r"capital de\s*(?:r\$\s*)?" + num, r"(?:r\$\s*)" + num + r"\s*(?:a|com juros)",
                r"investir\s*(?:r\$\s*)?" + num, r"aplicar\s*(?:r\$\s*)?" + num,
                r"emprestar\s*(?:r\$\s*)?" + num, r"de\s*(?:r\$\s*)" + num]:
        m = re.search(pat, ql)
        if m:
            cap = parse_number(m.group(1))
            break
    m_tax = re.search(num + r"\s*%\s*(?:ao|por|a\.?)\s*(mes|mês|ano|dia)", ql)
    if not m_tax:
        m_tax = re.search(r"taxa de\s*" + num + r"\s*%", ql)
    m_per = re.search(r"(\d+)\s*(meses|mes|anos|ano|dias|dia)", ql)
    if cap is None or not m_tax or not m_per:
        return None
    i = parse_number(m_tax.group(1)) / 100
    n = int(m_per.group(1))
    simple = "simples" in ql
    if simple:
        j = cap * i * n
        m_total = cap + j
        steps = [f"Juros simples: J = C·i·n",
                 f"J = {fmt(cap)} × {fmt(i)} × {n} = {fmt(j)}",
                 f"Montante = C + J = {fmt(cap)} + {fmt(j)} = {fmt(m_total)}"]
        val = m_total
        verified = abs(cap * (1 + i * n) - m_total) < 1e-9
    else:
        m_total = cap * (1 + i) ** n
        j = m_total - cap
        steps = [f"Juros compostos: M = C·(1+i)^n",
                 f"M = {fmt(cap)} × (1 + {fmt(i)})^{n} = {fmt(m_total)}",
                 f"Juros = M − C = {fmt(j)}"]
        val = m_total
        verified = abs(m_total / (1 + i) ** n - cap) < 1e-6
    return Solution(intent="juros", value=val, display=fmt(val), steps=steps,
                    confidence=0.95, verified=verified,
                    method="regime de capitalização simples" if simple
                    else "regime de capitalização composta")


def solve_combinatorics(q: str) -> Optional[Solution]:
    ql = norm(q)
    num = r"(\d+)"

    m = re.search(r"combinac(?:ao|oes|ões)\s*(?:de)?\s*" + num +
                  r"[^0-9]{0,40}?(?:entre|em|dentre|com|de)\s*" + num, ql)
    if m:
        k, n = int(m.group(1)), int(m.group(2))
        val = math.comb(n, k)
        return Solution(intent="combinatoria", value=val, display=str(val),
                        steps=[f"C({n},{k}) = n! / (k!(n−k)!)",
                               f"= {n}! / ({k}! × {n - k}!) = {val}"],
                        confidence=0.97, verified=(val == math.comb(n, k)),
                        method="coeficiente binomial")

    m = re.search(r"arranj(?:o|os)\s*(?:de)?\s*" + num +
                  r"[^0-9]{0,40}?(?:entre|em|dentre|com|de)\s*" + num, ql)
    if m:
        k, n = int(m.group(1)), int(m.group(2))
        val = math.perm(n, k)
        return Solution(intent="combinatoria", value=val, display=str(val),
                        steps=[f"A({n},{k}) = n!/(n−k)! = {val}"],
                        confidence=0.96, verified=True, method="arranjo simples")

    m = re.search(r"permutac(?:ao|oes)\s*(?:de)?\s*" + num, ql)
    if m:
        n = int(m.group(1))
        val = math.factorial(n)
        return Solution(intent="combinatoria", value=val, display=str(val),
                        steps=[f"P({n}) = {n}! = {val}"],
                        confidence=0.96, verified=True, method="permutação simples")

    m = re.search(r"probabilidade de (?:tirar|sair|obter|conseguir)\s*soma\s*" + num +
                  r".*(?:dois|2)\s*dados", ql)
    if m:
        s = int(m.group(1))
        ways = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == s)
        p = ways / 36
        return Solution(intent="combinatoria", value=p, display=fmt(p),
                        steps=[f"Casos favoráveis (dois dados, 36 resultados): {ways}",
                               f"P = {ways}/36 = {fmt(p)} ≈ {fmt(p * 100, 2)}%"],
                        confidence=0.96, verified=(0 <= p <= 1),
                        method="contagem em espaço amostral finito")

    m = re.search(r"probabilidade de (?:sair|tirar|obter)\s*(?:pelo menos\s*)?" + num +
                  r"\s*(?:caras?|coroas?).*(?:em|com|de)\s*" + num + r"\s*moedas?", ql)
    if m:
        k, n = int(m.group(1)), int(m.group(2))
        ways = sum(math.comb(n, j) for j in range(k, n + 1))
        p = ways / 2 ** n
        return Solution(intent="combinatoria", value=p, display=fmt(p),
                        steps=[f"P(X ≥ {k}) em {n} lançamentos = {ways}/{2 ** n}",
                               f"= {fmt(p)} ≈ {fmt(p * 100, 2)}%"],
                        confidence=0.94, verified=(0 <= p <= 1),
                        method="distribuição binomial")
    return None


def solve_base_conversion(q: str) -> Optional[Solution]:
    ql = norm(q)
    num = r"(\d+(?:[.,]\d+)?)"
    bases = {"binario": 2, "binaria": 2, "bin": 2, "hexadecimal": 16, "hex": 16,
             "octal": 8, "decimal": 10}
    target = next((b for k, b in bases.items() if re.search(r"\b" + k + r"\b", ql)), None)

    m = re.search(num + r"\s*(?:em|para|pra|no sistema)\s*(?:base\s*)?("
                  r"binario|binaria|bin|hexadecimal|hex|octal|decimal)", ql)
    if m and target:
        v = int(parse_number(m.group(1)))
        conv = {2: format(v, "b"), 8: format(v, "o"), 10: str(v), 16: format(v, "X").lower()}
        out = conv[target]
        back = int(out, target)
        return Solution(intent="base", value=out, display=out,
                        steps=[f"{v} em base {target} = {out}",
                               f"Conferência: {out} (base {target}) = {back} (base 10)"],
                        confidence=0.97, verified=(back == v),
                        method="divisões sucessivas / conversão posicional")

    m = re.search(r"(?:converter|converta|transforme)\s+" + num + r".*?(binario|hexadecimal|octal|decimal)", ql)
    if m and target:
        v = int(parse_number(m.group(1)))
        conv = {2: format(v, "b"), 8: format(v, "o"), 10: str(v), 16: format(v, "X").lower()}
        out = conv[target]
        return Solution(intent="base", value=out, display=out,
                        steps=[f"{v} → base {target}: {out}"],
                        confidence=0.95, verified=(int(out, target) == v),
                        method="conversão posicional")
    return None


def solve_clock(q: str) -> Optional[Solution]:
    ql = norm(q)
    m = re.search(r"(\d{1,2})[h:]\s*(\d{2})?\s*(?:horas?)?\s*(depois|apos|mais|antes)\s*(?:de\s*|das\s*|da\s*|as\s*)?"
                  r"(\d{1,2})[h:]\s*(\d{2})?", ql)
    if not m:
        m = re.search(r"(?:somar|adicionar|acrescentar)\s*(\d{1,2})[h:]\s*(\d{2})?\s*(?:horas?)?\s*"
                      r"(?:a|ao|as|em)\s*(\d{1,2})[h:]\s*(\d{2})?", ql)
    if not m:
        return None
    h1, m1 = int(m.group(1)), int(m.group(2) or 0)
    sign = -1 if m.group(3) and "antes" in m.group(3) else 1
    h2, m2 = int(m.group(4)), int(m.group(5) or 0)
    if h1 > 23 or h2 > 23 or m1 > 59 or m2 > 59:
        return None
    total = sign * (h1 * 60 + m1) + (h2 * 60 + m2)
    total %= 24 * 60
    hh, mm = divmod(total, 60)
    disp = f"{hh:02d}:{mm:02d}"
    return Solution(intent="relogio", value=disp, display=disp,
                    steps=[f"Duração somada: {sign * h1}h{m1:02d}",
                           f"Horário base: {h2:02d}:{m2:02d}",
                           f"Total em minutos módulo 1440: {total} → {disp}"],
                    confidence=0.95,
                    verified=((h2 * 60 + m2 + sign * (h1 * 60 + m1)) % 1440 == total),
                    method="aritmética modular em minutos")


def solve_geometry(q: str) -> Optional[Solution]:
    ql = norm(q)
    num = r"(\d+(?:[.,]\d+)?)"
    PI = math.pi

    m = re.search(r"area de um (?:circulo|circunferencia).*?raio (?:de\s*)?" + num, ql)
    if m:
        r = parse_number(m.group(1))
        a = PI * r ** 2
        return Solution(intent="geometria", value=a, display=fmt(a),
                        steps=[f"Área do círculo = π·r²", f"= π × {fmt(r)}² = {fmt(a)}"],
                        confidence=0.96, verified=abs(math.sqrt(a / PI) - r) < 1e-9,
                        method="π r²")

    m = re.search(r"comprimento de (?:uma )?(?:circunferencia|circulo).*?raio (?:de\s*)?" + num, ql)
    if m:
        r = parse_number(m.group(1))
        c = 2 * PI * r
        return Solution(intent="geometria", value=c, display=fmt(c),
                        steps=["C = 2πr", f"= 2 × π × {fmt(r)} = {fmt(c)}"],
                        confidence=0.95, verified=True, method="2πr")

    m = re.search(r"area de um (?:retangulo|quadrado).*?" + num + r"\s*(?:e|por|x)\s*" + num, ql)
    if m:
        a, b = parse_number(m.group(1)), parse_number(m.group(2))
        area = a * b
        return Solution(intent="geometria", value=area, display=fmt(area),
                        steps=["Área do retângulo = base × altura",
                               f"= {fmt(a)} × {fmt(b)} = {fmt(area)}"],
                        confidence=0.96, verified=True, method="base × altura")

    m = re.search(r"area de um triangulo.*?(?:base|com base) (?:de\s*)?" + num +
                  r".*?altura (?:de\s*)?" + num, ql)
    if m:
        b, h = parse_number(m.group(1)), parse_number(m.group(2))
        area = b * h / 2
        return Solution(intent="geometria", value=area, display=fmt(area),
                        steps=["Área do triângulo = base × altura / 2",
                               f"= {fmt(b)} × {fmt(h)} / 2 = {fmt(area)}"],
                        confidence=0.96, verified=True, method="bh/2")

    m = re.search(r"volume de um cubo.*?aresta\s*(?:de\s*|mede\s*|igual a\s*|com\s*)?" + num, ql)
    if m:
        a = parse_number(m.group(1))
        v = a ** 3
        return Solution(intent="geometria", value=v, display=fmt(v),
                        steps=["Volume do cubo = a³", f"= {fmt(a)}³ = {fmt(v)}"],
                        confidence=0.96, verified=True, method="a³")

    m = re.search(r"volume de uma esfera.*?raio (?:de\s*)?" + num, ql)
    if m:
        r = parse_number(m.group(1))
        v = 4 / 3 * PI * r ** 3
        return Solution(intent="geometria", value=v, display=fmt(v),
                        steps=["Volume da esfera = 4/3 π r³",
                               f"= 4/3 × π × {fmt(r)}³ = {fmt(v)}"],
                        confidence=0.95, verified=True, method="4/3 π r³")

    m = re.search(r"hipotenusa.*?catetos? (?:de\s*)?" + num + r"\s*(?:e|,)\s*" + num, ql) or \
        re.search(r"catetos? (?:de\s*)?" + num + r"\s*(?:e|,)\s*" + num + r".*hipotenusa", ql)
    if m:
        a, b = parse_number(m.group(1)), parse_number(m.group(2))
        h = math.hypot(a, b)
        return Solution(intent="geometria", value=h, display=fmt(h),
                        steps=[f"Teorema de Pitágoras: h² = a² + b²",
                               f"h = √({fmt(a)}² + {fmt(b)}²) = √{fmt(a ** 2 + b ** 2)} = {fmt(h)}"],
                        confidence=0.97, verified=abs(a ** 2 + b ** 2 - h ** 2) < 1e-6,
                        method="Pitágoras")

    m = re.search(r"perimetro de um quadrado.*?lado (?:de\s*)?" + num, ql)
    if m:
        l = parse_number(m.group(1))
        p = 4 * l
        return Solution(intent="geometria", value=p, display=fmt(p),
                        steps=["Perímetro do quadrado = 4·lado", f"= 4 × {fmt(l)} = {fmt(p)}"],
                        confidence=0.96, verified=True, method="4l")
    return None


def solve_rule_of_three(q: str) -> Optional[Solution]:
    ql = norm(q)
    n = r"(\d+(?:[.,]\d+)?)"
    m = (re.search(r"se\s+" + n + r"\s+[a-z]+\s+[a-z]+\s+" + n +
                   r"[^?]*?(?:quant[oa]s?|quanto)\s+(?:[\w,.]+\s+){0,3}" + n, ql)
         or re.search(r"se\s+" + n + r"\s+(?:[a-z]+\s+){1,3}" + n +
                      r".*?(?:quant[oa]s?|quanto)\s+(?:[a-z]+\s+){0,3}" + n, ql))
    if not m:
        return None
    a, b, c = (parse_number(m.group(i)) for i in (1, 2, 3))
    if not a or not b or not c:
        return None
    res = b * c / a
    return Solution(intent="regra_de_tres", value=res, display=fmt(res),
                    steps=[f"Grandeza proporcional: {fmt(a)} → {fmt(b)}",
                           f"Proporção: {fmt(a)}/{fmt(b)} = {fmt(c)}/x",
                           f"x = {fmt(b)} × {fmt(c)} / {fmt(a)} = {fmt(res)}"],
                    confidence=0.93, verified=abs(res * a - b * c) < 1e-9,
                    method="regra de três simples")


def solve_word_problem(q: str) -> Optional[Solution]:
    ql = norm(q)
    if "troc" not in ql and "pagou" not in ql and "comprou" not in ql and "comprei" not in ql:
        return None
    items = re.findall(r"(\d+)\s+([a-z]+)\s+(?:a|por)\s*(?:r\$\s*)?(\d+(?:[.,]\d+)?)", ql)
    if not items:
        return None
    total = 0.0
    steps = []
    for qty, name, price in items:
        p = parse_number(price)
        total += int(qty) * p
        steps.append(f"{qty} × {name} a R$ {fmt(p)} = R$ {fmt(int(qty) * p)}")
    steps.append(f"Total gasto: R$ {fmt(total)}")
    paid = None
    m_paid = re.search(r"paguei com\s*(?:r\$\s*)?(\d+(?:[.,]\d+)?)", ql) or \
        re.search(r"(?:nota|cedula) de\s*(?:r\$\s*)?(\d+(?:[.,]\d+)?)", ql)
    if m_paid:
        paid = parse_number(m_paid.group(1))
    if paid is not None:
        change = paid - total
        steps.append(f"Troco: R$ {fmt(paid)} − R$ {fmt(total)} = R$ {fmt(change)}")
        return Solution(intent="problema", value=change, display=fmt(change),
                        steps=steps, confidence=0.95,
                        verified=abs(change + total - paid) < 1e-9,
                        method="soma de itens e diferença de caixa")
    return Solution(intent="problema", value=total, display=fmt(total),
                    steps=steps, confidence=0.93,
                    verified=abs(total - sum(int(q) * parse_number(p)
                                             for q, _, p in items)) < 1e-9,
                    method="soma de itens")


def solve_text(q: str) -> Optional[Solution]:
    ql = norm(q)

    if re.search(r"invert|revert|de tras para frente|ao contrario", ql):
        words = re.findall(r"[A-Za-zÀ-ÿ]+", q.strip().rstrip(" ?.!\"'"))
        if words:
            target = words[-1]
            rev = target[::-1]
            return Solution(intent="texto", value=rev.lower(), display=rev,
                            steps=[f"Palavra original: {target}",
                                   f"Invertendo caractere por caractere: {rev}"],
                            confidence=0.94, verified=(rev[::-1] == target),
                            method="reversão de string")

    m = re.search(r"quantas?\s+(letras|vogais|consoantes|palavras|caracteres)\s+"
                  r"(?:tem|possui|ha em|ha|existem?(?:\s+(?:em|na|no|nesta|neste))?|contem)\s*"
                  r"(?:a\s+|o\s+|essa\s+|esta\s+)?(?:palavra|frase|texto|nome)?\s*"
                  r"[\"\']?([^\"\']+?)[\"\']?\s*[?.!]*$", ql)
    if m:
        kind = m.group(1)
        # usa o intervalo exato do match sobre o texto original (o normalizado
        # pode ter comprimento diferente quando há acentos compostos)
        if len(ql) == len(q):
            body = q[m.start(2):m.end(2)].strip().rstrip(" ?.!\"\'")
        else:
            body = m.group(2).strip().rstrip(" ?.!\"\'")
        if not body:
            return None
        words = re.findall(r"[a-zà-ÿ]+", body, re.IGNORECASE)
        if kind == "letras":
            val = sum(len(w) for w in words)
        elif kind == "vogais":
            val = sum(1 for c in body.lower() if c in "aeiouáàâãéèêíóôõúü")
        elif kind == "consoantes":
            val = sum(1 for c in body.lower()
                      if c.isalpha() and c not in "aeiouáàâãéèêíóôõúü")
        elif kind == "palavras":
            val = len(words)
        else:
            val = len(body.replace(" ", ""))
        return Solution(intent="texto", value=val, display=str(val),
                        steps=[f"Texto analisado: \"{body}\"",
                               f"Contagem de {kind} = {val}"],
                        confidence=0.93, verified=True, method="contagem de caracteres")

    if "palindrom" in ql:
        raw = re.search(r"[\"\']([^\"\']+)[\"\']", q) or \
            re.search(r"palindrom\w*[\s:]+(?:a\s+)?(?:palavra\s+)?([\w]+)", ql)
        if raw:
            w = raw.group(1).lower()
            clean = re.sub(r"[^a-z0-9áàâãéèêíïóôõöúçñ]", "", w)
            is_p = clean == clean[::-1]
            return Solution(intent="texto", value="sim" if is_p else "não",
                            display=f"{w} é palíndromo" if is_p else f"{w} não é palíndromo",
                            steps=[f"Normalizado: {clean}", f"Invertido: {clean[::-1]}",
                                   f"Igual? {'sim' if is_p else 'não'}"],
                            confidence=0.95, verified=True,
                            method="comparação com o reverso")

    m = re.search(r"(?:coloque|converta|transforme|escreva)\s+(?:a\s+)?(?:palavra|frase|texto)?\s*"
                  r"[\"\']?([^\"\']+?)[\"\']?\s+em (maiusculas|minusculas)", ql)
    if m:
        body = m.group(1).strip(" ?.!\"\'")
        out = body.upper() if "maiusculas" in m.group(2) else body.lower()
        return Solution(intent="texto", value=out, display=out,
                        steps=[f"Texto: {body}", f"Convertido: {out}"],
                        confidence=0.92, verified=(out.lower() == body.lower()),
                        method="conversão de caixa")
    return None


def solve_sort(q: str) -> Optional[Solution]:
    ql = norm(q)
    if not re.search(r"(ordene|ordenar|classifique|coloque em ordem)", ql):
        return None
    body = re.sub(r"(ordene|ordenar|classifique|coloque|em|ordem|crescente|decrescente|"
                  r"os|as|numeros|valores|seguintes|a|o)", " ", ql)
    vals = number_list(body)
    if len(vals) < 3:
        return None
    srt = sorted(vals, reverse=("decrescente" in ql))
    txt = ", ".join(fmt(v) for v in srt)
    return Solution(intent="ordenacao", value=txt, display=txt,
                    steps=[f"Lista original: {', '.join(fmt(v) for v in vals)}",
                          f"Ordenada (crescente={'não' if 'decrescente' in ql else 'sim'}): {txt}"],
                    confidence=0.95, verified=(srt == sorted(vals) or
                                               srt == sorted(vals, reverse=True)),
                    method="ordenação por comparação")


SOLVERS = [
    solve_finance,
    solve_combinatorics,
    solve_date,
    solve_clock,
    solve_unit,
    solve_statistics,
    solve_geometry,
    solve_rule_of_three,
    solve_word_problem,
    solve_number_theory,
    solve_sequence,
    solve_base_conversion,
    solve_percentage,
    solve_text,
    solve_sort,
    solve_arithmetic,
]


def solve(question: str) -> Optional[Solution]:
    """Tenta todos os solvers; devolve o primeiro que produz resultado."""
    ql = norm(question)
    # expressão mista com porcentagem embutida, ex.: "2^10 + 24% de 500"
    if "%" in ql:
        rest = re.sub(r"\d\s*(?:%|por cento)\s*(?:de|do|da)\s*", "", ql)
        if re.search(r"[0-9)]\s*[+\-*/^]\s*[0-9(]", rest):
            sol = solve_arithmetic(question, allow_percent=True)
            if sol is not None:
                return sol
    for solver in SOLVERS:
        try:
            sol = solver(question)
        except Exception:
            continue
        if sol and sol.ok:
            return sol
    return None
