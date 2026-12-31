"""Oráculos de referência — implementação INDEPENDENTE do motor do chatbot.

Nada aqui importa `nexus.*`: os cálculos são refeitos com algoritmos próprios
(parser recursivo, aritmética civil de dias, Euclides, Decimal), para que o
gabarito não compartilhe código com o sistema avaliado. Se o NEXUS errar, o
teste falha de verdade.
"""
from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from typing import List, Sequence, Tuple

# --------------------------------------------------------------------------- #
# 1. Aritmética: parser recursivo independente (sem ast, sem eval)
# --------------------------------------------------------------------------- #

Tokens = List[str]


def _tokenize(expr: str) -> Tokens:
    toks, i = [], 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or c == ".":
            j = i
            while j < len(expr) and (expr[j].isdigit() or expr[j] == "."):
                j += 1
            toks.append(expr[i:j])
            i = j
        elif c in "+-*/()^":
            toks.append(c)
            i += 1
        else:
            raise ValueError(f"caractere inesperado: {c!r}")
    return toks


class _Parser:
    """expr := term (('+'|'-') term)* ; term := unary (('*'|'/') unary)* ;
    unary := '-' unary | power ; power := atom ('^' unary)? ; atom := NUM | '(' expr ')'"""

    def __init__(self, toks: Tokens):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, tok=None):
        cur = self.peek()
        if tok is not None and cur != tok:
            raise ValueError(f"esperava {tok!r}, achei {cur!r}")
        self.i += 1
        return cur

    def parse(self) -> Fraction:
        v = self.expr()
        if self.i != len(self.t):
            raise ValueError("tokens sobrando")
        return v

    def expr(self) -> Fraction:
        v = self.term()
        while self.peek() in ("+", "-"):
            op = self.eat()
            r = self.term()
            v = v + r if op == "+" else v - r
        return v

    def term(self) -> Fraction:
        v = self.unary()
        while self.peek() in ("*", "/"):
            op = self.eat()
            r = self.unary()
            v = v * r if op == "*" else v / r
        return v

    def unary(self) -> Fraction:
        if self.peek() == "-":
            self.eat("-")
            return -self.unary()
        return self.power()

    def power(self) -> Fraction:
        base = self.atom()
        if self.peek() == "^":
            self.eat("^")
            exponent = self.unary()
            if exponent.denominator != 1:
                raise ValueError("expoente fracionário não suportado")
            return base ** int(exponent)
        return base

    def atom(self) -> Fraction:
        tok = self.eat()
        if tok == "(":
            v = self.expr()
            self.eat(")")
            return v
        return Fraction(tok)


def frac_eval(expr: str) -> Fraction:
    return _Parser(_tokenize(expr)).parse()


def exact_div(a: int, b: int) -> Fraction:
    return Fraction(a, b)


# --------------------------------------------------------------------------- #
# 2. Calendário: dias desde 1970 calculados à mão (algoritmo civil)
# --------------------------------------------------------------------------- #

def to_days(y: int, m: int, d: int) -> int:
    """Dias desde 1970-01-01 pela fórmula civil de Howard Hinnant."""
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def from_days(z: int) -> Tuple[int, int, int]:
    z += 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    return (y + (m <= 2), m, d)


def days_between(a: Tuple[int, int, int], b: Tuple[int, int, int]) -> int:
    return abs(to_days(*b) - to_days(*a))


def weekday_index(y: int, m: int, d: int) -> int:
    """0 = segunda ... 6 = domingo (congruência de Zeller adaptada)."""
    z = to_days(y, m, d)
    return (z + 3) % 7      # 1970-01-01 foi quinta-feira (índice 3)


WEEKDAYS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
            "sexta-feira", "sábado", "domingo"]


def weekday_name(y: int, m: int, d: int) -> str:
    return WEEKDAYS[weekday_index(y, m, d)]


def add_days(y: int, m: int, d: int, n: int) -> Tuple[int, int, int]:
    return from_days(to_days(y, m, d) + n)


# --------------------------------------------------------------------------- #
# 3. Teoria dos números
# --------------------------------------------------------------------------- #

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.isqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True


def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else 0


def factorial(n: int) -> int:
    total = 1
    for k in range(2, n + 1):
        total *= k
    return total


def to_base(n: int, base: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if n == 0:
        return "0"
    out = []
    while n:
        out.append(digits[n % base])
        n //= base
    return "".join(reversed(out))


# --------------------------------------------------------------------------- #
# 4. Estatística com frações exatas
# --------------------------------------------------------------------------- #

def mean(vals: Sequence[int]) -> Fraction:
    return Fraction(sum(vals), len(vals))


def median(vals: Sequence[int]) -> Fraction:
    s = sorted(vals)
    n = len(s)
    return Fraction(s[n // 2]) if n % 2 else Fraction(s[n // 2 - 1] + s[n // 2], 2)


def stdev_population(vals: Sequence[float]) -> float:
    mu = sum(vals) / len(vals)
    return math.sqrt(sum((v - mu) ** 2 for v in vals) / len(vals))


# --------------------------------------------------------------------------- #
# 5. Financeiro com Decimal (arredondamento bancário para centavos)
# --------------------------------------------------------------------------- #

def compound_amount(principal: float, rate_percent: float, periods: int) -> Decimal:
    i = Decimal(str(rate_percent)) / Decimal(100)
    m = Decimal(str(principal)) * (Decimal(1) + i) ** periods
    return m.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def simple_amount(principal: float, rate_percent: float, periods: int) -> Decimal:
    j = Decimal(str(principal)) * (Decimal(str(rate_percent)) / Decimal(100)) * periods
    return (Decimal(str(principal)) + j).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# --------------------------------------------------------------------------- #
# 6. Combinatória / probabilidade
# --------------------------------------------------------------------------- #

def comb(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    num = 1
    for i in range(k):
        num = num * (n - i) // (i + 1)
    return num


def dice_sum_probability(target: int) -> Fraction:
    ways = 0
    for a in range(1, 7):
        for b in range(1, 7):
            if a + b == target:
                ways += 1
    return Fraction(ways, 36)


# --------------------------------------------------------------------------- #
# 7. Geometria
# --------------------------------------------------------------------------- #

def circle_area(r: float) -> float:
    return math.pi * r * r


def hypotenuse(a: float, b: float) -> float:
    return math.sqrt(a * a + b * b)


def cube_volume(a: float) -> float:
    return a ** 3


# --------------------------------------------------------------------------- #
# 8. Relógio
# --------------------------------------------------------------------------- #

def add_time(h1: int, m1: int, h2: int, m2: int) -> Tuple[int, int]:
    total = (h1 * 60 + m1 + h2 * 60 + m2) % (24 * 60)
    return divmod(total, 60)


# --------------------------------------------------------------------------- #
# 9. Regra de três
# --------------------------------------------------------------------------- #

def rule_of_three(a: float, b: float, c: float) -> Fraction:
    return Fraction(b * c, a)


# --------------------------------------------------------------------------- #
# 10. Texto
# --------------------------------------------------------------------------- #

def reverse_text(s: str) -> str:
    return "".join(reversed(s))


def count_vowels(s: str) -> int:
    return sum(1 for ch in s.lower() if ch in "aeiouáàâãéèêíïóôõöúü")


def count_letters(s: str) -> int:
    return sum(1 for ch in s if ch.isalpha())


# --------------------------------------------------------------------------- #
# 11. Conversões de unidade (fatores definidos aqui, de forma independente)
# --------------------------------------------------------------------------- #

UNITS = {
    "km_milhas": lambda v: v * 1000 / 1609.344,
    "milhas_km": lambda v: v * 1609.344 / 1000,
    "kg_libras": lambda v: v * 1000 / 453.59237,
    "libras_kg": lambda v: v * 453.59237 / 1000,
    "litros_ml": lambda v: v * 1000,
    "ml_litros": lambda v: v / 1000,
    "horas_min": lambda v: v * 60,
    "min_horas": lambda v: v / 60,
    "celsius_fahrenheit": lambda v: v * 9 / 5 + 32,
    "fahrenheit_celsius": lambda v: (v - 32) * 5 / 9,
    "metros_cm": lambda v: v * 100,
    "cm_metros": lambda v: v / 100,
    "gramas_mg": lambda v: v * 1000,
    "dias_horas": lambda v: v * 24,
    "kb_mb": lambda v: v / 1024,
}
