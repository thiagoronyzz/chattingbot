"""Classificador de intenção: regressão logística multinomial (softmax).

Modelo:
    z = W^T x + b                      (x = vetor TF-IDF da pergunta)
    P(y=k|x) = exp(z_k) / sum_j exp(z_j)
    L = -1/N sum_i log P(y_i | x_i) + (lambda/2) ||W||^2

Treinado com Adam por algumas centenas de épocas. É um classificador real:
as probabilidades vêm de uma softmax ajustada por máxima verossimilhança, não
de regras fixas. As regras de linguagem (regex) do motor simbólico servem como
segunda opinião — o roteador só escolhe a ordem de tentativa.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from .layers import softmax
from .tokenizer import split_tokens, strip_accents


def featurize(text: str) -> List[str]:
    toks = [strip_accents(t) for t in split_tokens(text)]
    feats = [f"w:{t}" for t in toks]
    feats += [f"b:{toks[i]}_{toks[i + 1]}" for i in range(len(toks) - 1)]
    feats += [f"n:{len(toks) // 4}"]        # comprimento (faixas de 4 tokens)
    joined = " " + " ".join(toks) + " "
    feats += [f"c:{joined[i:i + 4]}" for i in range(len(joined) - 3)]   # 4-gramas de caractere
    if any(c.isdigit() for c in text):
        feats.append("has:digit")
    if "%" in text:
        feats.append("has:percent")
    return feats


@dataclass
class IntentPrediction:
    label: str
    prob: float
    distribution: Dict[str, float] = field(default_factory=dict)

    @property
    def entropy(self) -> float:
        p = np.array(list(self.distribution.values()))
        return float(-np.sum(p * np.log(np.clip(p, 1e-12, 1))))


class SoftmaxIntentClassifier:
    def __init__(self, l2: float = 1e-4, lr: float = 0.35, epochs: int = 420,
                 seed: int = 0):
        self.l2, self.lr, self.epochs, self.seed = l2, lr, epochs, seed
        self.vocab: List[str] = []
        self.index: Dict[str, int] = {}
        self.classes: List[str] = []
        self.W: Optional[np.ndarray] = None
        self.b: Optional[np.ndarray] = None
        self.train_accuracy: float = 0.0
        self.val_accuracy: float = 0.0
        self.cv_folds: int = 0

    # ------------------------------------------------------------------ data
    def _matrix(self, texts: Sequence[str]) -> np.ndarray:
        X = np.zeros((len(texts), len(self.vocab)))
        for i, t in enumerate(texts):
            for f in featurize(t):
                j = self.index.get(f)
                if j is not None:
                    X[i, j] += 1.0
        # normalização L2 por linha (TF-IDF simplificado)
        norms = np.linalg.norm(X, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return X / norms

    # ---------------------------------------------------------------- fitting
    def fit(self, texts: Sequence[str], labels: Sequence[str]) -> "SoftmaxIntentClassifier":
        counts: Dict[str, int] = {}
        for t in texts:
            for f in featurize(t):
                counts[f] = counts.get(f, 0) + 1
        self.vocab = [f for f, c in counts.items() if c >= 1]
        self.index = {f: i for i, f in enumerate(self.vocab)}
        self.classes = sorted(set(labels))
        y = np.array([self.classes.index(l) for l in labels])
        X = self._matrix(texts)
        n, d = X.shape
        k = len(self.classes)
        rng = np.random.default_rng(self.seed)
        self.W = rng.normal(0, 0.01, (d, k))
        self.b = np.zeros(k)
        mW = np.zeros_like(self.W); vW = np.zeros_like(self.W)
        mb = np.zeros_like(self.b); vb = np.zeros_like(self.b)
        b1, b2, eps = 0.9, 0.999, 1e-8
        onehot = np.eye(k)[y]
        for step in range(1, self.epochs + 1):
            z = X @ self.W + self.b
            p = softmax(z, axis=1)
            dZ = (p - onehot) / n
            dW = X.T @ dZ + self.l2 * self.W
            db = dZ.sum(axis=0)
            mW = b1 * mW + (1 - b1) * dW; vW = b2 * vW + (1 - b2) * dW ** 2
            mb = b1 * mb + (1 - b1) * db; vb = b2 * vb + (1 - b2) * db ** 2
            mWh = mW / (1 - b1 ** step); vWh = vW / (1 - b2 ** step)
            mbh = mb / (1 - b1 ** step); vbh = vb / (1 - b2 ** step)
            self.W -= self.lr * mWh / (np.sqrt(vWh) + eps)
            self.b -= self.lr * mbh / (np.sqrt(vbh) + eps)
        self.train_accuracy = float((p.argmax(axis=1) == y).mean())
        return self

    # -------------------------------------------------------------- inference
    def predict_proba(self, text: str) -> np.ndarray:
        if self.W is None:
            raise RuntimeError("classificador não treinado")
        X = self._matrix([text])
        return softmax(X @ self.W + self.b, axis=1)[0]

    def predict(self, text: str) -> IntentPrediction:
        p = self.predict_proba(text)
        order = np.argsort(-p)
        dist = {self.classes[i]: float(p[i]) for i in order}
        best = self.classes[int(order[0])]
        return IntentPrediction(label=best, prob=float(p[order[0]]), distribution=dist)

    def evaluate(self, texts: Sequence[str], labels: Sequence[str]) -> float:
        y = np.array([self.classes.index(l) for l in labels])
        preds = np.array([int(np.argmax(self.predict_proba(t))) for t in texts])
        return float((preds == y).mean())

    # ------------------------------------------------------------ persistence
    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps({
            "vocab": self.vocab, "classes": self.classes,
            "W": self.W.tolist(), "b": self.b.tolist(),
            "train_accuracy": self.train_accuracy,
        }), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "SoftmaxIntentClassifier":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        clf = cls()
        clf.vocab = data["vocab"]
        clf.index = {f: i for i, f in enumerate(clf.vocab)}
        clf.classes = data["classes"]
        clf.W = np.array(data["W"], dtype=np.float64)
        clf.b = np.array(data["b"], dtype=np.float64)
        clf.train_accuracy = data.get("train_accuracy", 0.0)
        return clf

    @classmethod
    def from_intents_file(cls, path: str | Path, cv_folds: int = 5, **kwargs
                          ) -> "SoftmaxIntentClassifier":
        """Valida com k-fold cruzado e treina o modelo final em todos os dados."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        texts, labels = [], []
        for label, examples in data.items():
            for ex in examples:
                texts.append(ex)
                labels.append(label)
        rng = np.random.default_rng(kwargs.get("seed", 0))
        idx = np.arange(len(texts))
        rng.shuffle(idx)
        fold = np.zeros(len(texts), dtype=int)
        for k, i in enumerate(idx):
            fold[i] = k % cv_folds
        accs = []
        for k in range(cv_folds):
            tr = [i for i in range(len(texts)) if fold[i] != k]
            va = [i for i in range(len(texts)) if fold[i] == k]
            if not va:
                continue
            m = cls(**kwargs).fit([texts[i] for i in tr], [labels[i] for i in tr])
            accs.append(m.evaluate([texts[i] for i in va], [labels[i] for i in va]))
        clf = cls(**kwargs).fit(texts, labels)
        clf.val_accuracy = float(np.mean(accs)) if accs else float("nan")
        clf.cv_folds = len(accs)
        return clf
