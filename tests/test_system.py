"""Testes do sistema completo: raciocínio, memória, roteador, agente e corretor.

Rode com:  python tests/test_system.py
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import eval.reference as ref
from eval.grader import extract_answer, grade
from eval.questions import generate_questions
from nexus.kb import KnowledgeBase
from nexus.tokenizer import strip_accents
from nexus.reasoning import fmt, parse_number, solve


class TestReference(unittest.TestCase):
    """O oráculo independente precisa estar certo antes de julgar qualquer coisa."""

    def test_parser_precedence(self):
        self.assertEqual(ref.frac_eval("2 + 3 * 4"), 14)
        self.assertEqual(ref.frac_eval("(2 + 3) * 4"), 20)
        self.assertEqual(ref.frac_eval("2 ^ 3 ^ 2"), 512)     # associativo à direita
        self.assertEqual(ref.frac_eval("10 / 4"), ref.Fraction(5, 2))
        self.assertEqual(ref.frac_eval("-3 + 5"), 2)

    def test_civil_dates(self):
        self.assertEqual(ref.to_days(1970, 1, 1), 0)
        self.assertEqual(ref.from_days(0), (1970, 1, 1))
        self.assertEqual(ref.days_between((2024, 1, 1), (2024, 3, 1)), 60)  # bissexto
        self.assertEqual(ref.weekday_name(2024, 3, 15), "sexta-feira")
        self.assertEqual(ref.weekday_name(2000, 1, 1), "sábado")
        self.assertEqual(ref.add_days(2024, 12, 25, 10), (2025, 1, 4))

    def test_number_theory(self):
        self.assertTrue(ref.is_prime(347))
        self.assertFalse(ref.is_prime(561))     # Carmichael
        self.assertEqual(ref.gcd(84, 126), 42)
        self.assertEqual(ref.lcm(12, 18), 36)
        self.assertEqual(ref.factorial(7), 5040)
        self.assertEqual(ref.to_base(45, 2), "101101")
        self.assertEqual(ref.to_base(255, 16), "ff")

    def test_finance_and_probs(self):
        self.assertEqual(float(ref.compound_amount(1000, 2, 6)), 1126.16)
        self.assertEqual(float(ref.simple_amount(5000, 1.5, 8)), 5600.00)
        self.assertEqual(ref.comb(10, 3), 120)
        self.assertEqual(ref.dice_sum_probability(7), ref.Fraction(1, 6))


class TestReasoning(unittest.TestCase):
    def check(self, question, expected_value, tol=1e-6, kind=float):
        sol = solve(question)
        self.assertIsNotNone(sol, f"não resolveu: {question}")
        self.assertTrue(sol.ok)
        if kind is str:
            self.assertIn(expected_value.lower(), sol.display.lower(), question)
        else:
            self.assertAlmostEqual(float(sol.value), float(expected_value), delta=tol,
                                   msg=question)
        return sol

    def test_arithmetic(self):
        self.check("Quanto é 347 + 289?", 636)
        self.check("Calcule (45 - 12) * 3 + 18 / 6", 102)
        self.check("Quanto é 2 elevado a 10?", 1024)
        self.check("Qual a raiz quadrada de 144?", 12)
        self.check("Quanto é 7 + 5 x 3?", 22)
        self.check("Quanto é 100 dividido por 8?", 12.5)

    def test_percentage(self):
        self.check("Quanto é 15% de 240?", 36)
        self.check("Qual o desconto de 20% em 350?", 280)
        self.check("Quanto fica 480 com desconto de 12%?", 422.4)
        self.check("Qual o aumento de 15% sobre 1200?", 1380)
        self.check("Uma loja oferece 18,5% de desconto em um produto de R$ 3.240. "
                   "Qual é o preço final?", 2640.6)

    def test_units(self):
        self.check("Converter 12 km em milhas", 7.4564543, tol=1e-5)
        self.check("Quantos gramas tem 2,5 kg?", 2500)
        self.check("Converter 25 °C em °F", 77)
        self.check("Converta 18 graus Celsius em Fahrenheit.", 64.4)
        self.check("Quantos minutos existem em 41 horas?", 2460)

    def test_dates(self):
        self.check("Que dia da semana foi 15/03/2024?", "sexta", kind=str)
        self.check("Quantos dias entre 01/01/2024 e 01/03/2024?", 60)
        sol = solve("Que data será 45 dias após 01/02/2025?")
        self.assertEqual(sol.display, "18/03/2025")

    def test_statistics(self):
        self.check("Qual a média de 4, 8, 15, 16, 23, 42?", 18)
        self.check("Qual a mediana de 3, 7, 9, 12, 15?", 9)
        self.check("Qual a mediana do conjunto 10, 2, 8, 4?", 6)
        self.check("Qual o desvio padrão de 2, 4, 4, 4, 5, 5, 7, 9?", 2)
        self.check("Qual a amplitude de 3, 19, 7?", 16)

    def test_number_theory(self):
        self.check("347 é primo?", "sim", kind=str)
        self.check("O número 561 é primo?", "não", kind=str)
        self.check("Qual o mdc de 84 e 126?", 42)
        self.check("Qual é o MMC entre 84 e 264?", 1848)
        self.check("Qual o fatorial de 7?", 5040)
        self.check("Qual o 12º termo da sequência de Fibonacci?", 144)
        self.check("Qual a soma dos dígitos de 98765?", 35)
        self.check("Quantos divisores tem 36?", 9)

    def test_sequences(self):
        self.check("Qual o próximo termo da sequência 2, 5, 8, 11?", 14)
        self.check("Qual é o próximo termo da sequência 3, 9, 27, 81?", 243)
        self.check("Qual o próximo elemento de 1, 1, 2, 3, 5, 8?", 13)

    def test_finance(self):
        self.check("Juros compostos de R$ 1000 a 2% ao mês por 6 meses", 1126.1624, tol=0.01)
        self.check("Juros simples de R$ 5000 a 1,5% ao mês por 8 meses", 5600, tol=0.01)

    def test_combinatorics(self):
        self.check("Quantas combinações de 3 entre 10?", 120)
        self.check("Quantas combinações de 4 elementos podem ser formadas com 9?", 126)
        self.check("Qual a probabilidade de tirar soma 7 com dois dados?", 1 / 6, tol=1e-4)

    def test_base_and_clock(self):
        sol = solve("Como se escreve o número 178 em hexadecimal?")
        self.assertEqual(sol.display, "b2")
        sol = solve("Converter 45 para binário")
        self.assertEqual(sol.display, "101101")
        sol = solve("Que horas serão 3h45 depois das 22h20?")
        self.assertEqual(sol.display, "02:05")

    def test_geometry(self):
        self.check("Qual a área de um círculo de raio 5?", 78.5398, tol=0.01)
        self.check("Qual a hipotenusa de catetos 3 e 4?", 5)
        self.check("Qual o volume de um cubo cuja aresta mede 6?", 216)
        self.check("Qual o volume de uma esfera de raio 3?", 113.0973, tol=0.01)
        self.check("Qual a área de um retângulo de 7 por 9?", 63)

    def test_word_problem_and_rule_of_three(self):
        self.check("Comprei 3 cadernos a R$ 12,50 cada e 2 canetas a R$ 4,25 cada. "
                   "Paguei com R$ 100,00. Quanto de troco?", 54, tol=1e-9)
        self.check("Se 4 impressoras imprimem 28 páginas, quantas páginas 10 "
                   "impressoras imprimem?", 70)
        self.check("Se 7 máquinas produzem 21 peças em uma hora, quantas peças 5 "
                   "máquinas produzem no mesmo tempo?", 15)

    def test_text(self):
        self.check("Inverta a palavra computador", "rodatupmoc", kind=str)
        self.check("Inverta a ordem das letras da palavra criptografia.", "aifargotpirc",
                   kind=str)
        self.check("Quantas vogais existem na palavra paralelepípedo?", 7)
        self.check("Quantas letras tem a palavra paralelepípedo?", 14)
        # regressão: palavras acentuadas não podem perder a primeira letra
        self.check("Quantas vogais existem na palavra estatística?", 5)
        self.check("Quantas vogais tem a palavra programação?", 5)
        self.check("Inverta a ordem das letras da palavra estatística.",
                   "acitsítatse", kind=str)

    def test_numbers_and_format(self):
        self.assertEqual(parse_number("1.234,56"), 1234.56)
        self.assertEqual(parse_number("3.240"), 3240.0)
        self.assertEqual(parse_number("R$ 45,90"), 45.9)
        self.assertEqual(fmt(2500), "2.500")
        self.assertEqual(fmt(12.5), "12,5")

    def test_unknown_returns_none(self):
        self.assertIsNone(solve("Me conte uma piada sobre programadores"))
        self.assertIsNone(solve(""))


class TestMemory(unittest.TestCase):
    def setUp(self):
        self.kb = KnowledgeBase.from_json(ROOT / "data" / "knowledge.json")
        self.held = KnowledgeBase.from_json(ROOT / "data" / "heldout_knowledge.json")

    def test_posterior_is_distribution(self):
        docs, probs, info = self.kb.search("qual é a capital do brasil")
        # a posterior devolvida é o top-k da distribuição completa
        self.assertLessEqual(float(np.sum(probs)), 1.0 + 1e-9)
        self.assertGreater(float(np.sum(probs)), 0.5)
        self.assertTrue(np.all(np.diff(probs) <= 1e-12))
        self.assertGreater(len(docs), 0)

    def test_best_doc_correct(self):
        docs, probs, _ = self.kb.search("quem pintou a mona lisa")
        self.assertIn("Mona Lisa", docs[0].question)

    def test_heldout_all_found(self):
        entries = json.loads((ROOT / "data" / "heldout_knowledge.json")
                             .read_text(encoding="utf-8"))["entries"]
        for e in entries:
            docs, probs, _ = self.held.search(e["question"])
            self.assertEqual(docs[0].answer, e["answer"], e["question"])

    def test_irrelevant_query_low_score(self):
        docs, probs, info = self.kb.search("buracos negros e relatividade geral")
        self.assertLess(info["best_raw"], 2.0)


class TestAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from nexus.agent import Nexus
        cls.agent = Nexus()

    def test_routes(self):
        cases = [
            ("Quanto é 15% de 2480?", "raciocínio simbólico"),
            ("Qual é a capital da Islândia?", "base de fatos"),
            ("Bom dia!", "diálogo"),
        ]
        for q, route in cases:
            ans = self.agent.ask(q)
            self.assertEqual(ans.route, route, q)
            self.assertGreater(ans.confidence, 0.5, q)

    def test_capital_answer_is_correct(self):
        ans = self.agent.ask("Qual é a capital da Islândia?")
        self.assertIn("reykjavik", ans.text.lower().replace("í", "i").replace("é", "e"))
        self.assertEqual(ans.diagnostics["reasoning"]["intent"], "fato")

    def test_refuses_unknown(self):
        ans = self.agent.ask("Qual é a minha receita favorita de bolo de cenoura?")
        self.assertIn(ans.route, {"recusa calibrada", "fallback"})
        self.assertLess(ans.confidence, 0.5)

    def test_diagnostics_complete(self):
        ans = self.agent.ask("Quanto é 1234 + 567?")
        d = ans.diagnostics
        self.assertIn("intent", d)
        self.assertAlmostEqual(sum(t["p"] for t in d["intent"]["top"]), d["intent"]["top"][0]["p"]
                               + sum(t["p"] for t in d["intent"]["top"][1:]), places=6)
        self.assertTrue(d["reasoning"]["verified"])
        self.assertIn("resposta", ans.text.lower())

    def test_empty_question(self):
        ans = self.agent.ask("   ")
        self.assertEqual(ans.route, "sistema")


class TestGrader(unittest.TestCase):
    def test_extracts_answer(self):
        self.assertEqual(extract_answer("bla\n**Resposta:** 42\nresto"), "42")
        self.assertIsNone(extract_answer("sem marcador"))

    def test_number_tolerance(self):
        q = {"id": "T1", "kind": "money", "expected": 1126.16, "tolerance": 0.02}
        self.assertTrue(grade(q, "**Resposta:** 1.126,1624")["ok"])
        self.assertFalse(grade(q, "**Resposta:** 1.126,40")["ok"])

    def test_text_and_bool(self):
        self.assertTrue(grade({"kind": "text", "expected": "Reykjavík"},
                              "**Resposta:** A capital é Reykjavík.")["ok"])
        self.assertTrue(grade({"kind": "bool", "expected": "não"},
                              "**Resposta:** não, é composto (fatores: [3])")["ok"])
        self.assertFalse(grade({"kind": "bool", "expected": "sim"},
                               "**Resposta:** não, é composto")["ok"])
        self.assertFalse(grade({"kind": "text", "expected": "ff"}, "sem marcador")["ok"])


class TestQuestionGenerator(unittest.TestCase):
    def test_distinct_characteristics(self):
        for seed in (1, 2, 3, 99, 12345):
            qs = generate_questions(seed, n=10)
            self.assertEqual(len(qs), 10)
            self.assertEqual(len({q["characteristic"] for q in qs}), 10)
            for q in qs:
                self.assertTrue(q["question"])
                self.assertIn("expected", q)

    def test_questions_are_random(self):
        a = {q["question"] for q in generate_questions(7)}
        b = {q["question"] for q in generate_questions(8)}
        self.assertGreater(len(a | b), 10)

    def test_every_generator_answerable(self):
        """Toda pergunta gerada (100 sementes) deve ser resolvida pelo motor."""
        misses = []
        for seed in range(100):
            for q in generate_questions(seed, n=16):
                if q["kind"] in ("text", "weekday", "bool"):
                    continue                       # cobertos pelo agente/memória
                sol = solve(q["question"])
                if sol is None:
                    misses.append(q["question"])
        self.assertEqual(misses, [], f"perguntas sem solver: {misses[:5]}")


class TestFactStore(unittest.TestCase):
    """A base de fatos precisa resolver entidade+relação, inversa, superlativo,
    "primeiros" e busca textual — sempre por cálculo interno, nunca por tabela
    de perguntas prontas."""

    @classmethod
    def setUpClass(cls):
        from nexus.facts import FactStore
        cls.facts = FactStore()

    def answer(self, pergunta):
        hit = self.facts.lookup(pergunta)
        self.assertIsNotNone(hit, pergunta)
        return f"{hit.entity.name} {hit.value}".lower(), hit

    def test_entity_relation(self):
        valor, _ = self.answer("Qual é a capital da França?")
        self.assertIn("paris", valor)

    def test_reverse_lookup(self):
        valor, hit = self.answer("Qual rio atravessa a cidade de Paris?")
        self.assertIn("sena", valor)
        self.assertTrue(hit.reverse)

    def test_alias_com_palavras_intercaladas(self):
        valor, _ = self.answer("Em que país foi realizada a Copa do Mundo de futebol de 1950?")
        self.assertIn("brasil", valor)

    def test_busca_textual_por_tipo(self):
        valor, _ = self.answer(
            "Qual prato típico da Bahia é feito com azeite de dendê e feijão-fradinho?")
        self.assertIn("acaraje", strip_accents(valor))

    def test_superlativo(self):
        hit = self.facts.lookup("Qual é o maior mamífero do mundo?")
        self.assertIsNotNone(hit)
        self.assertIn("baleia", f"{hit.entity.name} {hit.value}".lower())

    def test_primeira_mulher_nobel(self):
        hit = self.facts.lookup("Quem foi a primeira mulher a receber um Prêmio Nobel?")
        self.assertIsNotNone(hit)
        self.assertIn("curie", f"{hit.entity.name} {hit.value}".lower())

    def test_base_tem_milhares_de_fatos(self):
        self.assertGreater(self.facts.size(), 1200)
        self.assertGreater(self.facts.n_facts(), 4000)


class TestQuizSets(unittest.TestCase):
    """As três rodadas de 30 perguntas colhidas na internet devem fechar 30/30."""

    def test_rodadas_completas(self):
        from eval.quiz import run
        for nome in ("rodada01.json", "rodada02.json", "rodada03.json"):
            caminho = ROOT / "eval" / "quiz_sets" / nome
            dados = json.loads(caminho.read_text(encoding="utf-8"))
            self.assertEqual(len(dados["perguntas"]), 30, nome)
            resultado = run(caminho, verbose=False)
            self.assertEqual(resultado["acertos"], 30,
                             f"{nome}: {[r for r in resultado['resultados'] if not r['ok']]}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
