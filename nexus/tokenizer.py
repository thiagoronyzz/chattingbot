"""Tokenizador de nível de palavra com normalização de português.

Decisões de projeto:
  * vocabulário fechado com <unk> para generalização (palavras raras viram <unk>);
  * tokens especiais explícitos para que o modelo aprenda a estrutura de turno;
  * decodificação com regras de espaçamento para produzir texto legível.

A perplexidade do modelo é medida nessa mesma tokenização, portanto o
vocabulário é parte do contrato do checkpoint.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Iterable, List

SPECIAL_TOKENS = ["<pad>", "<unk>", "<bos>", "<eos>", "<user>", "<bot>"]
PAD, UNK, BOS, EOS, USER, BOT = range(6)

_TOKEN_RE = re.compile(r"[0-9]+(?:[.,][0-9]+)?|[a-záàâãéèêíïóôõöúçñ]+|[^\s\w]", re.UNICODE)

_NO_SPACE_BEFORE = set(",.;:!?)]}%")
_NO_SPACE_AFTER = set("([{")


def normalize(text: str) -> str:
    """Minúsculas + NFC, preservando acentos (importantes em português)."""
    return unicodedata.normalize("NFC", text).lower().strip()


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def split_tokens(text: str) -> List[str]:
    return _TOKEN_RE.findall(normalize(text))


class Tokenizer:
    """Mapeia texto <-> ids inteiros, com fallback para caracteres de <unk>."""

    def __init__(self, vocab: List[str] | None = None, min_freq: int = 1,
                 max_size: int = 4000):
        if vocab is None:
            vocab = list(SPECIAL_TOKENS)
        self.itos: List[str] = list(dict.fromkeys(vocab))
        self.stoi = {t: i for i, t in enumerate(self.itos)}
        self.min_freq = min_freq
        self.max_size = max_size

    # ------------------------------------------------------------------ build
    @classmethod
    def build(cls, texts: Iterable[str], min_freq: int = 1, max_size: int = 4000
              ) -> "Tokenizer":
        counter: Counter = Counter()
        for t in texts:
            counter.update(split_tokens(t))
        ordered = [tok for tok, freq in counter.most_common(max_size)
                   if freq >= min_freq]
        return cls(list(SPECIAL_TOKENS) + ordered, min_freq=min_freq,
                   max_size=max_size)

    # ----------------------------------------------------------------- codecs
    @property
    def vocab_size(self) -> int:
        return len(self.itos)

    def encode(self, text: str, add_bos: bool = False, add_eos: bool = False,
               with_role: str | None = None) -> List[int]:
        ids: List[int] = []
        if add_bos:
            ids.append(BOS)
        if with_role == "user":
            ids.append(USER)
        elif with_role == "bot":
            ids.append(BOT)
        ids.extend(self.stoi.get(tok, UNK) for tok in split_tokens(text))
        if add_eos:
            ids.append(EOS)
        return ids

    def decode(self, ids: Iterable[int], skip_special: bool = True) -> str:
        words: List[str] = []
        for i in ids:
            if i < 0 or i >= len(self.itos):
                continue
            tok = self.itos[i]
            if skip_special and tok in SPECIAL_TOKENS:
                continue
            words.append(tok)
        out = ""
        for w in words:
            if not out:
                out = w
            elif w in _NO_SPACE_BEFORE or (out and out[-1] in _NO_SPACE_AFTER):
                out += w
            elif out and out[-1] in ",." and w[:1].isdigit():
                out += w          # 1.234,56 volta a ser um número único
            else:
                out += " " + w
        return out

    # ------------------------------------------------------------- persistence
    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps({"itos": self.itos}, ensure_ascii=False),
                              encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Tokenizer":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(data["itos"])

    def __len__(self) -> int:
        return len(self.itos)
