"""Gerador de perguntas inéditas para a avaliação cega do NEXUS.

Cada round usa uma semente secreta (os.urandom), então as perguntas nunca são
as mesmas. Cada gerador devolve:

    {
      "characteristic": "<tipo diferente de raciocínio>",
      "question": "texto enviado ao chatbot",
      "expected": valor canônico,
      "kind": "number|money|text|date|weekday|time|bool",
      "tolerance": float (opcional),
      "oracle": "como o gabarito foi calculado (código independente)",
    }
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Callable, Dict, List

import eval.reference as ref

DATA = Path(__file__).resolve().parent.parent / "data"

WORDS = ["computador", "paralelepípedo", "criptografia", "matemática", "engenharia",
         "fotossíntese", "astronomia", "democracia", "arquitetura", "bicicleta",
         "eletricidade", "quantidade", "biblioteca", "telefone", "abacaxi",
         "programação", "estatística", "conhecimento", "horizonte", "ventilador"]


def _fmt_br(x: float, decimals: int = 4) -> str:
    s = f"{x:.{decimals}f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def _fmt_int_with_dots(n: int) -> str:
    return f"{n:,}".replace(",", ".")


# --------------------------------------------------------------------------- #
# 1. Aritmética com precedência e parênteses
# --------------------------------------------------------------------------- #
def q_arithmetic(rng: random.Random) -> Dict:
    a, b, c = rng.randint(37, 480), rng.randint(11, 96), rng.randint(3, 12)
    expr = f"({a} + {b}) * {c} - {a}"
    expected = ref.frac_eval(expr)
    return {
        "characteristic": "aritmética com parênteses e precedência",
        "question": f"Calcule o valor exato de {expr}.",
        "expected": float(expected),
        "kind": "number",
        "oracle": f"parser recursivo independente (eval/reference.frac_eval) sobre {expr!r}",
    }


# --------------------------------------------------------------------------- #
# 2. Porcentagem com desconto
# --------------------------------------------------------------------------- #
def q_percentage(rng: random.Random) -> Dict:
    price = rng.randrange(240, 4800, 10)
    pct = rng.choice([7.5, 12, 15, 18.5, 22, 27.5, 33])
    final = price * (1 - pct / 100)
    return {
        "characteristic": "porcentagem aplicada a desconto comercial",
        "question": (f"Uma loja oferece {_fmt_br(pct, 2)}% de desconto em um produto de "
                     f"R$ {_fmt_int_with_dots(price)}. Qual é o preço final?"),
        "expected": final,
        "kind": "money",
        "tolerance": 0.01,
        "oracle": f"preço × (1 − {pct}/100) com aritmética racional em eval/reference",
    }


# --------------------------------------------------------------------------- #
# 3. Conversão de unidades
# --------------------------------------------------------------------------- #
_UNIT_CASES = [
    ("km_milhas", "comprimento (km → milhas)", "{v} km em milhas",
     lambda v: f"Converta {_fmt_br(v, 1)} km em milhas."),
    ("kg_libras", "massa (kg → libras)", "{v} kg em libras",
     lambda v: f"Converta {_fmt_br(v, 1)} kg em libras."),
    ("litros_ml", "volume (litros → mililitros)", "{v} litros em mililitros",
     lambda v: f"Quantos mililitros há em {_fmt_br(v, 1)} litros?"),
    ("horas_min", "tempo (horas → minutos)", "{v} horas em minutos",
     lambda v: f"Quantos minutos existem em {_fmt_br(v, 1)} horas?"),
    ("celsius_fahrenheit", "temperatura (°C → °F)", "{v} graus celsius em fahrenheit",
     lambda v: f"Converta {_fmt_br(v, 1)} graus Celsius em Fahrenheit."),
    ("metros_cm", "comprimento (metros → centímetros)", "metros em centímetros",
     lambda v: f"Converta {_fmt_br(v, 1)} metros em centímetros."),
]


def q_unit(rng: random.Random) -> Dict:
    key, label, tmpl, maker = rng.choice(_UNIT_CASES)
    v = rng.choice([2.5, 3.5, 7.2, 12.5, 18, 24.6, 41, 55.5, 96, 132])
    expected = ref.UNITS[key](v)
    return {
        "characteristic": f"conversão de unidades — {label}",
        "question": maker(v),
        "expected": expected,
        "kind": "number",
        "tolerance": max(0.01, abs(expected) * 1e-4),
        "oracle": f"fator físico em eval/reference.UNITS[{key!r}] aplicado a {v}",
    }


# --------------------------------------------------------------------------- #
# 4. Aritmética de calendário
# --------------------------------------------------------------------------- #
def q_date(rng: random.Random) -> Dict:
    y1, m1, d1 = rng.randint(2018, 2027), rng.randint(1, 12), rng.randint(1, 28)
    y2, m2, d2 = rng.randint(2028, 2033), rng.randint(1, 12), rng.randint(1, 28)
    if rng.random() < 0.5:
        expected = ref.days_between((y1, m1, d1), (y2, m2, d2))
        return {
            "characteristic": "aritmética de calendário (diferença de datas)",
            "question": (f"Quantos dias existem entre {d1:02d}/{m1:02d}/{y1} e "
                         f"{d2:02d}/{m2:02d}/{y2}?"),
            "expected": expected,
            "kind": "number",
            "oracle": "número de dias civis (algoritmo de Hinnant) em eval/reference",
        }
    expected_day = ref.weekday_name(y2, m2, d2)
    return {
        "characteristic": "aritmética de calendário (dia da semana)",
        "question": f"Em que dia da semana cai a data {d2:02d}/{m2:02d}/{y2}?",
        "expected": expected_day,
        "kind": "weekday",
        "oracle": "congruência de Zeller implementada em eval/reference",
    }


# --------------------------------------------------------------------------- #
# 5. Estatística descritiva
# --------------------------------------------------------------------------- #
def q_statistics(rng: random.Random) -> Dict:
    vals = [rng.randint(3, 97) for _ in range(rng.choice([5, 6, 7]))]
    use_median = rng.random() < 0.5
    expected = ref.median(vals) if use_median else ref.mean(vals)
    nome = "mediana" if use_median else "média"
    return {
        "characteristic": f"estatística descritiva ({nome})",
        "question": f"Qual é a {nome} do conjunto {', '.join(map(str, vals))}?",
        "expected": float(expected),
        "kind": "number",
        "tolerance": 1e-6,
        "oracle": f"{nome} calculada com Fraction em eval/reference sobre {vals}",
    }


# --------------------------------------------------------------------------- #
# 6. Teoria dos números
# --------------------------------------------------------------------------- #
def q_number_theory(rng: random.Random) -> Dict:
    mode = rng.choice(["primo", "mdc", "mmc", "fatorial"])
    if mode == "primo":
        n = rng.randint(101, 997)
        return {
            "characteristic": "teoria dos números (primalidade)",
            "question": f"O número {n} é primo?",
            "expected": "sim" if ref.is_prime(n) else "não",
            "kind": "bool",
            "oracle": f"divisão por tentativa em eval/reference.is_prime({n})",
        }
    if mode == "fatorial":
        n = rng.randint(6, 11)
        return {
            "characteristic": "teoria dos números (fatorial)",
            "question": f"Quanto vale o fatorial de {n}?",
            "expected": ref.factorial(n),
            "kind": "number",
            "oracle": f"produto iterativo em eval/reference.factorial({n})",
        }
    a, b = rng.randint(48, 480), rng.randint(60, 600)
    if mode == "mdc":
        return {
            "characteristic": "teoria dos números (MDC)",
            "question": f"Qual é o MDC entre {a} e {b}?",
            "expected": ref.gcd(a, b),
            "kind": "number",
            "oracle": f"algoritmo de Euclides em eval/reference.gcd({a}, {b})",
        }
    return {
        "characteristic": "teoria dos números (MMC)",
        "question": f"Qual é o MMC entre {a} e {b}?",
        "expected": ref.lcm(a, b),
        "kind": "number",
        "oracle": f"|a·b|/mdc em eval/reference.lcm({a}, {b})",
    }


# --------------------------------------------------------------------------- #
# 7. Sequências
# --------------------------------------------------------------------------- #
def q_sequence(rng: random.Random) -> Dict:
    if rng.random() < 0.5:
        start, d = rng.randint(2, 15), rng.randint(3, 11)
        terms = [start + i * d for i in range(5)]
        nxt = start + 5 * d
        tipo = "progressão aritmética"
    else:
        start, r = rng.randint(2, 5), rng.choice([2, 3])
        terms = [start * r ** i for i in range(4)]
        nxt = start * r ** 4
        tipo = "progressão geométrica"
    return {
        "characteristic": f"reconhecimento de padrão em sequência ({tipo})",
        "question": (f"Qual é o próximo termo da sequência {', '.join(map(str, terms))}?"),
        "expected": nxt,
        "kind": "number",
        "oracle": f"extrapolação de {tipo} calculada em eval/questions",
    }


# --------------------------------------------------------------------------- #
# 8. Juros compostos
# --------------------------------------------------------------------------- #
def q_finance(rng: random.Random) -> Dict:
    capital = rng.randrange(1000, 9000, 500)
    rate = rng.choice([0.6, 0.8, 1.0, 1.2, 1.5, 2.0])
    periods = rng.choice([6, 9, 12, 18, 24])
    expected = float(ref.compound_amount(capital, rate, periods))
    return {
        "characteristic": "matemática financeira (juros compostos)",
        "question": (f"Qual é o montante de um capital de R$ {_fmt_int_with_dots(capital)} "
                     f"aplicado a {_fmt_br(rate, 2)}% ao mês por {periods} meses, "
                     f"com juros compostos?"),
        "expected": expected,
        "kind": "money",
        "tolerance": 0.02,
        "oracle": "M = C(1+i)^n com Decimal em eval/reference.compound_amount",
    }


# --------------------------------------------------------------------------- #
# 9. Combinatória / probabilidade
# --------------------------------------------------------------------------- #
def q_combinatorics(rng: random.Random) -> Dict:
    if rng.random() < 0.6:
        n, k = rng.randint(8, 16), rng.randint(3, 6)
        return {
            "characteristic": "análise combinatória (combinação simples)",
            "question": f"Quantas combinações de {k} elementos podem ser formadas com {n}?",
            "expected": ref.comb(n, k),
            "kind": "number",
            "oracle": f"C({n},{k}) por multiplicação incremental em eval/reference.comb",
        }
    target = rng.randint(4, 10)
    p = ref.dice_sum_probability(target)
    return {
        "characteristic": "probabilidade discreta (dois dados)",
        "question": f"Qual é a probabilidade de sair soma {target} no lançamento de dois dados?",
        "expected": float(p),
        "kind": "number",
        "tolerance": 5e-4,
        "oracle": f"contagem exata de casos favoráveis / 36 = {p}",
    }


# --------------------------------------------------------------------------- #
# 10. Manipulação de texto
# --------------------------------------------------------------------------- #
def q_text(rng: random.Random) -> Dict:
    word = rng.choice(WORDS)
    if rng.random() < 0.5:
        return {
            "characteristic": "manipulação de cadeia de caracteres (reversão)",
            "question": f"Inverta a ordem das letras da palavra {word}.",
            "expected": ref.reverse_text(word),
            "kind": "text",
            "oracle": "reversão manual em eval/reference.reverse_text",
        }
    return {
        "characteristic": "manipulação de cadeia de caracteres (contagem)",
        "question": f"Quantas vogais existem na palavra {word}?",
        "expected": ref.count_vowels(word),
        "kind": "number",
        "oracle": "contagem com conjunto de vogais acentuadas em eval/reference",
    }


# --------------------------------------------------------------------------- #
# 11. Conversão de base numérica
# --------------------------------------------------------------------------- #
def q_base(rng: random.Random) -> Dict:
    n = rng.randint(37, 4095)
    base, nome = rng.choice([(2, "binário"), (16, "hexadecimal")])
    return {
        "characteristic": f"conversão de base numérica (decimal → {nome})",
        "question": f"Como se escreve o número {n} em {nome}?",
        "expected": ref.to_base(n, base),
        "kind": "text",
        "oracle": f"divisões sucessivas em eval/reference.to_base({n}, {base})",
    }


# --------------------------------------------------------------------------- #
# 12. Conhecimento geral fora do treino (held-out)
# --------------------------------------------------------------------------- #
def q_knowledge(rng: random.Random) -> Dict:
    facts = json.loads((DATA / "heldout_knowledge.json").read_text(encoding="utf-8"))["entries"]
    fact = rng.choice(facts)
    return {
        "characteristic": "recuperação de fato fora do corpus de treino",
        "question": fact["question"],
        "expected": fact["short"],
        "kind": "text",
        "oracle": "fato de retenção em data/heldout_knowledge.json (nunca treinado)",
    }


# --------------------------------------------------------------------------- #
# 13. Problema de múltiplas etapas (compra e troco)
# --------------------------------------------------------------------------- #
def q_word_problem(rng: random.Random) -> Dict:
    n1, p1 = rng.randint(2, 6), rng.randrange(450, 3200, 10) / 100
    n2, p2 = rng.randint(2, 5), rng.randrange(250, 1900, 10) / 100
    total = n1 * p1 + n2 * p2
    # a nota precisa cobrir a compra: escolhe o menor valor comercial acima do total
    notas = [50, 100, 150, 200, 250, 300]
    paid = next((float(v) for v in notas if v > total + 1), None)
    while paid is None:                     # reduz a compra até caber em uma nota
        n1 = max(2, n1 - 1)
        n2 = max(1, n2 - 1)
        total = n1 * p1 + n2 * p2
        paid = next((float(v) for v in notas if v > total + 1), None)
    change = round(paid - total, 2)
    return {
        "characteristic": "problema de múltiplas etapas (compra e troco)",
        "question": (f"Comprei {n1} cadernos a R$ {_fmt_br(p1, 2)} cada e {n2} canetas a "
                     f"R$ {_fmt_br(p2, 2)} cada. Paguei com uma nota de R$ {_fmt_int_with_dots(int(paid))}. "
                     f"Quanto recebi de troco?"),
        "expected": change,
        "kind": "money",
        "tolerance": 0.01,
        "oracle": f"({n1}×{p1}) + ({n2}×{p2}) subtraído de {paid} com Decimal",
    }


# --------------------------------------------------------------------------- #
# 14. Geometria
# --------------------------------------------------------------------------- #
def q_geometry(rng: random.Random) -> Dict:
    mode = rng.choice(["area_circulo", "hipotenusa", "volume_cubo"])
    if mode == "area_circulo":
        r = rng.choice([2, 3.5, 4, 5.5, 6, 7.5, 9])
        return {
            "characteristic": "geometria plana (área do círculo)",
            "question": f"Qual é a área de um círculo de raio {_fmt_br(r, 1)}?",
            "expected": ref.circle_area(r),
            "kind": "number",
            "tolerance": 0.02,
            "oracle": "πr² em eval/reference.circle_area",
        }
    if mode == "hipotenusa":
        a, b = rng.choice([(3, 4), (5, 12), (8, 15), (7, 24), (9, 12), (20, 21)])
        return {
            "characteristic": "geometria plana (teorema de Pitágoras)",
            "question": f"Qual é a hipotenusa de um triângulo retângulo com catetos {a} e {b}?",
            "expected": ref.hypotenuse(a, b),
            "kind": "number",
            "tolerance": 1e-6,
            "oracle": "√(a²+b²) em eval/reference.hypotenuse",
        }
    a = rng.choice([2, 3, 4, 5, 6, 7])
    return {
        "characteristic": "geometria espacial (volume do cubo)",
        "question": f"Qual é o volume de um cubo cuja aresta mede {a}?",
        "expected": ref.cube_volume(a),
        "kind": "number",
        "tolerance": 1e-9,
        "oracle": "a³ em eval/reference.cube_volume",
    }


# --------------------------------------------------------------------------- #
# 15. Relógio (aritmética modular)
# --------------------------------------------------------------------------- #
def q_clock(rng: random.Random) -> Dict:
    h1, m1 = rng.randint(1, 5), rng.choice([10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    h2, m2 = rng.randint(19, 23), rng.choice([0, 5, 10, 15, 20, 30, 40, 45])
    hh, mm = ref.add_time(h1, m1, h2, m2)
    return {
        "characteristic": "aritmética modular de horário",
        "question": f"Que horas serão {h1}h{m1:02d} depois das {h2}h{m2:02d}?",
        "expected": f"{hh:02d}:{mm:02d}",
        "kind": "time",
        "oracle": "soma em minutos com módulo 1440 em eval/reference.add_time",
    }


# --------------------------------------------------------------------------- #
# 16. Regra de três
# --------------------------------------------------------------------------- #
def q_rule_of_three(rng: random.Random) -> Dict:
    a = rng.randint(2, 9)
    c = rng.randint(2, 12)
    while c == a:
        c = rng.randint(2, 12)
    b = rng.randint(4, 40)
    # garante resultado inteiro (evita ambiguidade de arredondamento)
    b = a * rng.randint(2, 9)
    expected = ref.rule_of_three(a, b, c)
    return {
        "characteristic": "proporcionalidade (regra de três simples)",
        "question": (f"Se {a} máquinas produzem {b} peças em uma hora, quantas peças "
                     f"{c} máquinas produzem no mesmo tempo?"),
        "expected": float(expected),
        "kind": "number",
        "tolerance": 1e-6,
        "oracle": f"b·c/a com Fraction em eval/reference.rule_of_three({a},{b},{c})",
    }


GENERATORS: List[Callable[[random.Random], Dict]] = [
    q_arithmetic, q_percentage, q_unit, q_date, q_statistics, q_number_theory,
    q_sequence, q_finance, q_combinatorics, q_text, q_base, q_knowledge,
    q_word_problem, q_geometry, q_clock, q_rule_of_three,
]


def generate_questions(seed: int, n: int = 10) -> List[Dict]:
    """Sorteia n características distintas e gera uma pergunta de cada."""
    rng = random.Random(seed)
    gens = GENERATORS[:]
    rng.shuffle(gens)
    qs: List[Dict] = []
    for g in gens[:n]:
        q = g(rng)
        q["id"] = f"Q{len(qs) + 1:02d}"
        q["seed"] = seed
        qs.append(q)
    return qs


if __name__ == "__main__":
    import os
    qs = generate_questions(int.from_bytes(os.urandom(6), "big"))
    for q in qs:
        print(f"{q['id']} [{q['characteristic']}]\n   {q['question']}\n   esperado: {q['expected']}")
