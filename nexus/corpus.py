"""Construção do corpus de treino do transformer.

O corpus é montado a partir de:
  * diálogos de personalidade (persona.DIALOGUES);
  * pares pergunta/resposta da base de conhecimento (data/knowledge.json);
  * exemplos de intenção (data/intents.json) com respostas curtas do domínio;
  * demonstrações de cálculo no formato exato que o NEXUS usa para responder;
  * pares derivados da base de fatos (data/facts/*.json) — milhares de
    perguntas factuais com a mesma redação que o motor usa nas respostas.

IMPORTANTE: os fatos de `data/heldout_knowledge.json` são deliberadamente
excluídos — servem para provar que a camada de recuperação responde sobre
conteúdo que o modelo de linguagem nunca viu.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np

from . import persona
from .tokenizer import BOS, BOT, EOS, PAD, USER, Tokenizer

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_knowledge(path: Path | None = None) -> List[dict]:
    path = path or DATA_DIR / "knowledge.json"
    return json.loads(path.read_text(encoding="utf-8"))["entries"]


def load_heldout(path: Path | None = None) -> List[dict]:
    path = path or DATA_DIR / "heldout_knowledge.json"
    return json.loads(path.read_text(encoding="utf-8"))["entries"]


def load_intents(path: Path | None = None) -> Dict[str, List[str]]:
    path = path or DATA_DIR / "intents.json"
    return json.loads(path.read_text(encoding="utf-8"))


_INTENT_REPLIES = {
    "aritmetica": "Resolvo com aritmética exata: primeiro a potência e a multiplicação, "
                  "depois soma e subtração.",
    "porcentagem": "Porcentagem é uma razão de base 100: multiplico o valor por p/100.",
    "unidades": "Faço a conversão pelo fator da unidade-base, com precisão de vírgula flutuante.",
    "datas": "Uso aritmética de calendário no calendário gregoriano.",
    "estatistica": "Calculo média, mediana, moda, variância, desvio padrão e amplitude.",
    "teoria_numeros": "Aplico divisão por tentativa, Euclides e fatoração prima.",
    "sequencia": "Detecto a diferença ou a razão constante e extrapolo o termo seguinte.",
    "juros": "Aplico M = C(1+i)^n para juros compostos e J = C·i·n para juros simples.",
    "combinatoria": "Conto casos favoráveis e possíveis usando binomiais e espaço amostral.",
    "base": "Converto por divisões sucessivas e confiro voltando para a base 10.",
    "relogio": "Trabalho em minutos e aplico módulo 1440.",
    "geometria": "Uso as fórmulas de área, volume e o teorema de Pitágoras.",
    "regra_de_tres": "Monto a proporção a/b = c/x e isolo x.",
    "problema": "Somo os itens e comparo com o valor pago para achar o troco.",
    "texto": "Manipulo os caracteres diretamente, comparando com o reverso quando necessário.",
    "ordenacao": "Ordeno por comparação e devolvo a sequência final.",
    "conhecimento": "Consulto minha memória interna e respondo com a fonte.",
    "saudacao": "Cumprimento e me coloco à disposição.",
    "despedida": "Despeço e encerro a conversa.",
    "agradecimento": "Agradeço e ofereço continuidade.",
    "identidade": "Explico quem eu sou e como fui construído.",
    "capacidade": "Listo as capacidades do sistema.",
    "ajuda": "Oriento sobre como formular uma boa pergunta.",
    "elogio": "Agradeço o elogio e sigo ajudando.",
}


def build_fact_pairs(limite: int | None = None) -> List[Tuple[str, str]]:
    """Pares pergunta→resposta derivados da base de fatos.

    É o que dá ao transformer vocabulário e sintaxe do domínio factual
    (geografia, história, ciência, cultura), mantendo a memória estatística
    e a consulta estruturada treinadas na mesma distribuição.
    """
    try:
        from .facts import FactStore, facts_to_documents
    except Exception:                              # pragma: no cover
        return []
    if not (DATA_DIR / "facts").exists():
        return []
    store = FactStore()
    pairs: List[Tuple[str, str]] = []
    for doc in facts_to_documents(store):
        pares = [(doc.question, doc.answer)]
        # variação de superfície: a mesma consulta em outra forma
        if doc.question.startswith("Qual é "):
            pares.append((doc.question.replace("Qual é ", "Me diga "), doc.answer))
        elif doc.question.startswith("Quem "):
            pares.append((doc.question.replace("Quem ", "Quem foi que "), doc.answer))
        pairs.extend(pares)
    for entity in store.entities:
        desc = entity.get("descricao", "descrição")
        if desc:
            pairs.append((f"quem foi {entity.name}", f"{entity.name}: {desc}"))
            pairs.append((f"o que é {entity.name}", f"{entity.name}: {desc}"))
    if limite:
        pairs = pairs[:limite]
    return pairs


def build_pairs(knowledge: Sequence[dict] | None = None,
                intents: Dict[str, List[str]] | None = None,
                seed: int = 0) -> List[Tuple[str, str]]:
    knowledge = knowledge if knowledge is not None else load_knowledge()
    intents = intents if intents is not None else load_intents()
    rng = np.random.default_rng(seed)
    pairs: List[Tuple[str, str]] = list(persona.DIALOGUES)

    for entry in knowledge:
        pairs.append((entry["question"], entry["answer"]))
        for kw in entry.get("keywords", [])[:3]:
            pairs.append((f"me fale sobre {kw}", entry["answer"]))

    for label, examples in intents.items():
        reply = _INTENT_REPLIES.get(label, "Posso ajudar com isso.")
        for ex in examples:
            pairs.append((ex, reply))

    # demonstrações de cálculo no formato de saída
    demos = [
        ("quanto é 12 + 30", "Somando as parcelas: 12 + 30 = 42. Resposta: 42"),
        ("quanto é 15% de 200", "15/100 × 200 = 30. Resposta: 30"),
        ("quantos dias entre 01/01/2024 e 31/01/2024", "Diferença de datas: 30 dias. Resposta: 30 dias"),
        ("qual a média de 2, 4, 6", "Soma 12 dividida por 3 = 4. Resposta: 4"),
        ("qual o mdc de 12 e 18", "Divisores comuns e algoritmo de Euclides: 6. Resposta: 6"),
        ("converta 2 km em metros", "2 × 1000 = 2000. Resposta: 2000 metros"),
    ]
    pairs.extend(demos)
    pairs.extend(build_fact_pairs())

    order = rng.permutation(len(pairs))
    return [pairs[i] for i in order]


def build_stream(tokenizer: Tokenizer, pairs: Iterable[Tuple[str, str]]) -> np.ndarray:
    ids: List[int] = [BOS]
    for user, bot in pairs:
        ids.append(USER)
        ids.extend(tokenizer.encode(user))
        ids.append(BOT)
        ids.extend(tokenizer.encode(bot))
        ids.append(EOS)
    return np.array(ids, dtype=np.int64)


def build_dataset(seed: int = 0, vocab_max: int = 8000,
                  min_freq: int = 1) -> Tuple[Tokenizer, np.ndarray, List[Tuple[str, str]]]:
    pairs = build_pairs(seed=seed)
    texts = [p[0] for p in pairs] + [p[1] for p in pairs]
    tok = Tokenizer.build(texts, min_freq=min_freq, max_size=vocab_max)
    stream = build_stream(tok, pairs)
    return tok, stream, pairs


def sample_batch(stream: np.ndarray, batch_size: int, seq_len: int,
                 rng: np.random.Generator) -> Tuple[np.ndarray, np.ndarray]:
    """Amostra janelas aleatórias e monta (entrada, alvo deslocado em 1)."""
    max_start = len(stream) - seq_len - 1
    starts = rng.integers(0, max_start, size=batch_size)
    x = np.stack([stream[s:s + seq_len] for s in starts])
    y = np.stack([stream[s + 1:s + seq_len + 1] for s in starts])
    return x, y


def train_val_split(stream: np.ndarray, val_frac: float = 0.08) -> Tuple[np.ndarray, np.ndarray]:
    cut = int(len(stream) * (1 - val_frac))
    return stream[:cut], stream[cut:]


if __name__ == "__main__":
    tok, stream, pairs = build_dataset()
    print(f"pares={len(pairs)} tokens={len(stream)} vocab={tok.vocab_size}")
