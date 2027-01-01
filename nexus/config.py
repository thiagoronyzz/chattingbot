"""Hiperparâmetros do NEXUS.

Todos os números aqui são deliberados: o modelo é pequeno o suficiente para
treinar em CPU em menos de um minuto, mas grande o suficiente para exibir
atenção multi-cabeça, embeddings contextuais e amostragem probabilística real.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, asdict, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ARTIFACT_DIR = Path(os.environ.get("NEXUS_ARTIFACTS", ROOT / "artifacts"))
CHECKPOINT_PATH = ARTIFACT_DIR / "nexus_model.npz"
VOCAB_PATH = ARTIFACT_DIR / "vocab.json"
METRICS_PATH = ARTIFACT_DIR / "train_metrics.json"


@dataclass
class ModelConfig:
    """Configuração do transformer decoder."""

    vocab_size: int = 0          # preenchido após construir o vocabulário
    d_model: int = 128           # dimensão dos embeddings
    n_layers: int = 3            # blocos transformer
    n_heads: int = 4             # cabeças de atenção (d_head = 24)
    d_ff_mult: int = 4           # feed-forward = d_model * d_ff_mult
    max_seq_len: int = 64        # comprimento de contexto
    dropout: float = 0.0         # desligado: modelo pequeno, corpus pequeno
    tie_embeddings: bool = False
    seed: int = 0

    @property
    def d_head(self) -> int:
        return self.d_model // self.n_heads

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ModelConfig":
        allowed = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(**allowed)


@dataclass
class TrainConfig:
    batch_size: int = 24
    steps: int = 1200
    lr: float = 2.5e-3
    min_lr_ratio: float = 0.08
    warmup_steps: int = 100
    weight_decay: float = 0.01
    grad_clip: float = 1.0
    beta1: float = 0.9
    beta2: float = 0.999
    eps: float = 1e-8
    eval_every: int = 100
    seed: int = 0

    def to_dict(self) -> dict:
        return asdict(self)
