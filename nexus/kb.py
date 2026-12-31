"""Base de conhecimento com recuperação estatística.

Combina três sinais clássicos de recuperação de informação:

  BM25(q, d) = sum_t IDF(t) * (f_td (k1+1)) / (f_td + k1 (1 - b + b |d|/avgdl))
  TF-IDF cosseno: cos(q,d) = (q·d) / (||q|| ||d||)
  cobertura de termos: |q ∩ d| / |q|

A posterior sobre documentos é uma softmax com temperatura:

  P(d | q) = softmax_d( a*BM25 + b*cos + c*cobertura + d*cobertura_da_pergunta )

A cobertura da pergunta do documento evita que um texto longo "roube" a
consulta só por repetir a palavra-chave muitas vezes.

Isso é exatamente o que um retriever neural denso faz na última camada: uma
distribuição normalizada sobre candidatos. A interface mostra essa
distribuição para o usuário ver a "atenção" do sistema sobre a memória.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from .layers import entropy
from .tokenizer import Tokenizer, split_tokens, strip_accents

STOPWORDS = set("""
a o e de da do das dos que qual quais quem como quando onde em no na nos nas um uma uns umas
para por com sobre ao aos as os se é são foi ser está estou tem têm há mais menos muito pouco
eu você voce ele ela nós nos eles elas isso isto aquilo meu minha seu sua the of is are what
how why when where who and or to in on for with do does did can you i me my this that
""".split())


def _terms(text: str) -> List[str]:
    out = []
    for t in split_tokens(text):
        t = strip_accents(t)
        if t in STOPWORDS or not any(c.isalnum() for c in t):
            continue
        out.append(t)
    return out


@dataclass
class Document:
    id: str
    topic: str
    question: str
    answer: str
    keywords: List[str] = field(default_factory=list)
    source: str = "kb"

    def full_text(self) -> str:
        return f"{self.question} {self.answer} {' '.join(self.keywords)} {self.topic}"


class KnowledgeBase:
    """Índice invertido com BM25 e TF-IDF sobre documentos de memória."""

    def __init__(self, k1: float = 1.5, b: float = 0.75, temperature: float = 0.9,
                 weights: Tuple[float, float, float, float] = (1.0, 2.0, 1.4, 2.5)):
        self.k1, self.b, self.temp = k1, b, temperature
        self.w = weights
        self.docs: List[Document] = []
        self._qtf: List[set] = []          # termos da pergunta/título do documento
        self._tf: List[Dict[str, int]] = []
        self._len: List[int] = []
        self._df: Dict[str, int] = {}
        self._idf: Dict[str, float] = {}
        self._avgdl: float = 1.0

    # ------------------------------------------------------------------ build
    def add(self, docs: Sequence[Document]) -> "KnowledgeBase":
        for d in docs:
            self.docs.append(d)
            terms = _terms(d.full_text())
            tf: Dict[str, int] = {}
            for t in terms:
                tf[t] = tf.get(t, 0) + 1
            self._tf.append(tf)
            self._qtf.append(set(_terms(d.question + " " + " ".join(d.keywords))))
            self._len.append(len(terms))
            for t in tf:
                self._df[t] = self._df.get(t, 0) + 1
        n = max(1, len(self.docs))
        self._idf = {t: math.log(1 + (n - df + 0.5) / (df + 0.5))
                      for t, df in self._df.items()}
        self._avgdl = float(np.mean(self._len)) if self._len else 1.0
        return self

    @classmethod
    def from_json(cls, path: str | Path, **kwargs) -> "KnowledgeBase":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        kb = cls(**kwargs)
        docs = [Document(id=str(i), topic=d.get("topic", "geral"),
                         question=d["question"], answer=d["answer"],
                         keywords=d.get("keywords", []),
                         source=d.get("source", "kb"))
                for i, d in enumerate(data["entries"])]
        return kb.add(docs)

    # ------------------------------------------------------------------ score
    def bm25(self, q_terms: Sequence[str], i: int) -> float:
        score = 0.0
        tf, dl = self._tf[i], self._len[i]
        for t in set(q_terms):
            f = tf.get(t, 0)
            if not f:
                continue
            idf = self._idf.get(t, 0.0)
            denom = f + self.k1 * (1 - self.b + self.b * dl / max(self._avgdl, 1e-9))
            score += idf * (f * (self.k1 + 1)) / max(denom, 1e-9)
        return score

    def cosine(self, q_terms: Sequence[str], i: int) -> float:
        tf = self._tf[i]
        q_tf: Dict[str, int] = {}
        for t in q_terms:
            q_tf[t] = q_tf.get(t, 0) + 1
        dot = 0.0
        for t, qf in q_tf.items():
            if t in tf:
                dot += (qf * self._idf.get(t, 0.0)) * (tf[t] * self._idf.get(t, 0.0))
        qn = math.sqrt(sum((qf * self._idf.get(t, 0.0)) ** 2 for t, qf in q_tf.items()))
        dn = math.sqrt(sum((f * self._idf.get(t, 0.0)) ** 2 for t, f in tf.items()))
        if qn == 0 or dn == 0:
            return 0.0
        return dot / (qn * dn)

    def coverage(self, q_terms: Sequence[str], i: int) -> float:
        uniq = set(q_terms)
        if not uniq:
            return 0.0
        hit = sum(1 for t in uniq if self._tf[i].get(t, 0) > 0)
        return hit / len(uniq)

    def question_coverage(self, q_terms: Sequence[str], i: int) -> float:
        """Fração dos termos da consulta presentes na PERGUNTA do documento."""
        uniq = set(q_terms)
        if not uniq:
            return 0.0
        return sum(1 for t in uniq if t in self._qtf[i]) / len(uniq)

    def search(self, query: str, top_k: int = 4
               ) -> Tuple[List[Document], np.ndarray, Dict]:
        """Retorna documentos, posterior P(d|q) e as pontuações brutas."""
        q_terms = _terms(query)
        if not self.docs or not q_terms:
            return [], np.array([]), {"terms": q_terms}
        raw = np.array([
            self.w[0] * self.bm25(q_terms, i)
            + self.w[1] * self.cosine(q_terms, i)
            + self.w[2] * self.coverage(q_terms, i)
            + self.w[3] * self.question_coverage(q_terms, i)
            for i in range(len(self.docs))
        ])
        z = raw / max(self.temp, 1e-6)
        z = z - z.max()
        e = np.exp(z)
        post = e / e.sum()
        order = np.argsort(-post)[:top_k]
        docs = [self.docs[i] for i in order]
        probs = post[order]
        info = {
            "terms": q_terms,
            "posterior_entropy": float(entropy(post)),
            "top_raw": {self.docs[i].id: round(float(raw[i]), 4) for i in order},
            "best_raw": float(raw[order[0]]) if len(order) else 0.0,
            "best_coverage": float(self.coverage(q_terms, int(order[0]))) if len(order) else 0.0,
            "n_terms": len(set(q_terms)),
            "top_prob": float(probs[0]) if len(probs) else 0.0,
        }
        return docs, probs, info

    def size(self) -> int:
        return len(self.docs)
