"""Blocos matemáticos com derivadas analíticas (forward + backward manuais).

Cada função devolve o cache necessário para retropropagar o gradiente. Nada
de autodiff: as derivadas são escritas à mão e verificadas numericamente em
tests/test_engine.py (diferenças finitas centrais).
"""
from __future__ import annotations

import numpy as np

EPS = 1e-5


# --------------------------------------------------------------------- softmax
def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """softmax(x)_i = exp(x_i - max) / sum_j exp(x_j - max)  (estável)."""
    z = x - np.max(x, axis=axis, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=axis, keepdims=True)


def softmax_backward(dy: np.ndarray, y: np.ndarray) -> np.ndarray:
    """d/dx softmax: J^T dy = y * (dy - sum(dy * y))."""
    return y * (dy - np.sum(dy * y, axis=-1, keepdims=True))


def log_softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    z = x - np.max(x, axis=axis, keepdims=True)
    return z - np.log(np.sum(np.exp(z), axis=axis, keepdims=True))


# -------------------------------------------------------------------- layer norm
def layer_norm_forward(x: np.ndarray, g: np.ndarray, b: np.ndarray,
                       eps: float = EPS):
    mu = x.mean(axis=-1, keepdims=True)
    var = x.var(axis=-1, keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xhat = (x - mu) * inv
    y = xhat * g + b
    return y, (xhat, inv, g)


def layer_norm_backward(dy: np.ndarray, cache):
    xhat, inv, g = cache
    n = xhat.shape[-1]
    flat = xhat.reshape(-1, n)
    dyf = dy.reshape(-1, n)
    dg = np.sum(dyf * flat, axis=0)
    db = np.sum(dyf, axis=0)
    dxhat = dy * g
    dxhatf = dxhat.reshape(-1, n)
    invf = inv.reshape(-1, 1)
    sum1 = dxhatf.sum(axis=1, keepdims=True)
    sum2 = (dxhatf * flat).sum(axis=1, keepdims=True)
    dx = (invf / n) * (n * dxhatf - sum1 - flat * sum2)
    return dx.reshape(dy.shape), dg, db


# ------------------------------------------------------------------------- gelu
_C = np.sqrt(2.0 / np.pi)


def gelu_forward(x: np.ndarray):
    """Aproximação tanh do GELU: 0.5x(1+tanh(sqrt(2/pi)(x+0.044715x^3)))."""
    t = np.tanh(_C * (x + 0.044715 * x ** 3))
    y = 0.5 * x * (1.0 + t)
    return y, t


def gelu_backward(dy: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
    inner = _C * (1.0 + 3 * 0.044715 * x ** 2)
    grad = 0.5 * (1.0 + t) + 0.5 * x * (1.0 - t ** 2) * inner
    return dy * grad


# ----------------------------------------------------------------------- misc
def causal_mask(T: int) -> np.ndarray:
    """Máscara aditiva (T,T): 0 no passado, -inf no futuro."""
    m = np.triu(np.ones((T, T), dtype=bool), k=1)
    return np.where(m, -np.inf, 0.0)


def entropy(p: np.ndarray, axis: int = -1) -> np.ndarray:
    """Entropia de Shannon em nats: H(p) = -sum p log p."""
    p = np.clip(p, 1e-12, 1.0)
    return -np.sum(p * np.log(p), axis=axis)


def relative_entropy(p: np.ndarray, q: np.ndarray, axis: int = -1) -> np.ndarray:
    """Divergência KL(p || q)."""
    p = np.clip(p, 1e-12, 1.0)
    q = np.clip(q, 1e-12, 1.0)
    return np.sum(p * (np.log(p) - np.log(q)), axis=axis)


def perplexity_from_nll(mean_nll: float) -> float:
    """Perplexidade = exp(cross-entropy média em nats)."""
    return float(np.exp(mean_nll))


def init_param(rng: np.random.Generator, shape, scale: float) -> np.ndarray:
    return rng.normal(0.0, scale, size=shape).astype(np.float64)
