"""Otimização: AdamW, clipping global, agendamento cosseno com warmup."""
from __future__ import annotations

import math
from typing import Dict

import numpy as np

from .config import TrainConfig


def grad_global_norm(grads: Dict[str, np.ndarray]) -> float:
    return float(np.sqrt(sum(float(np.sum(g * g)) for g in grads.values())))


def clip_gradients(grads: Dict[str, np.ndarray], max_norm: float) -> float:
    """Escala todos os gradientes se a norma global exceder max_norm."""
    total = grad_global_norm(grads)
    if total > max_norm and total > 0:
        factor = max_norm / (total + 1e-12)
        for k in grads:
            grads[k] *= factor
    return total


def lr_at(step: int, cfg: TrainConfig) -> float:
    """Warmup linear seguido de decaimento cosseno até min_lr_ratio * lr."""
    if step < cfg.warmup_steps:
        return cfg.lr * (step + 1) / max(1, cfg.warmup_steps)
    progress = (step - cfg.warmup_steps) / max(1, cfg.steps - cfg.warmup_steps)
    progress = min(1.0, max(0.0, progress))
    cosine = 0.5 * (1.0 + math.cos(math.pi * progress))
    min_lr = cfg.lr * cfg.min_lr_ratio
    return min_lr + (cfg.lr - min_lr) * cosine


class AdamW:
    """Adam com correção de viés + weight decay desacoplado (Loshchilov & Hutter)."""

    def __init__(self, params: Dict[str, np.ndarray], cfg: TrainConfig):
        self.cfg = cfg
        self.m = {k: np.zeros_like(v) for k, v in params.items()}
        self.v = {k: np.zeros_like(v) for k, v in params.items()}
        self.t = 0

    def step(self, params: Dict[str, np.ndarray], grads: Dict[str, np.ndarray],
             lr: float) -> None:
        cfg = self.cfg
        self.t += 1
        b1, b2, eps = cfg.beta1, cfg.beta2, cfg.eps
        bc1 = 1.0 - b1 ** self.t
        bc2 = 1.0 - b2 ** self.t
        for k, p in params.items():
            g = grads.get(k)
            if g is None:
                continue
            self.m[k] = b1 * self.m[k] + (1 - b1) * g
            self.v[k] = b2 * self.v[k] + (1 - b2) * (g * g)
            mhat = self.m[k] / bc1
            vhat = self.v[k] / bc2
            if cfg.weight_decay and p.ndim > 1:      # só matrizes recebem WD
                p -= lr * cfg.weight_decay * p
            p -= lr * mhat / (np.sqrt(vhat) + eps)

    def state_dict(self) -> dict:
        return {"m": self.m, "v": self.v, "t": self.t}

    def load_state_dict(self, state: dict) -> None:
        self.m = {k: np.array(v) for k, v in state["m"].items()}
        self.v = {k: np.array(v) for k, v in state["v"].items()}
        self.t = int(state.get("t", 0))
