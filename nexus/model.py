"""Transformer decoder causal, escrito à mão em NumPy.

Arquitetura (idêntica em espírito a um GPT pequeno):

    x0 = Emb[token] + Pos[1..T]
    para cada bloco l:
        h = x + MHA(LN1(x))
        out = h + FFN(LN2(h))            FFN = GELU(x W1 + b1) W2 + b2
    logits = LN_f(out) W_out
    L = -1/N * sum log softmax(logits)[alvo]

Todo o backward é analítico (ver layers.py). O treino usa Adam com correção
de viés, decaimento de peso desacoplado, clipping global de norma e
agendamento cosseno com warmup.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import numpy as np

from .config import ModelConfig
from .layers import (causal_mask, gelu_backward, gelu_forward, init_param,
                     layer_norm_backward, layer_norm_forward, log_softmax,
                     softmax, softmax_backward)

IGNORE_INDEX = -100


def _split_heads(x: np.ndarray, n_heads: int, B: int, T: int, d: int) -> np.ndarray:
    dh = d // n_heads
    return x.reshape(B, T, n_heads, dh).transpose(0, 2, 1, 3)


def _merge_heads(x: np.ndarray, B: int, T: int, d: int) -> np.ndarray:
    n_heads, dh = x.shape[1], x.shape[3]
    return x.transpose(0, 2, 1, 3).reshape(B, T, n_heads * dh)


class TransformerLM:
    def __init__(self, cfg: ModelConfig):
        if cfg.d_model % cfg.n_heads != 0:
            raise ValueError("d_model precisa ser divisível por n_heads")
        self.cfg = cfg
        self.params: Dict[str, np.ndarray] = {}
        self.grads: Dict[str, np.ndarray] = {}
        self._cache: dict = {}
        rng = np.random.default_rng(cfg.seed)
        self._init_params(rng)

    # ------------------------------------------------------------- parameters
    def _init_params(self, rng: np.random.Generator) -> None:
        cfg = self.cfg
        d, V, T = cfg.d_model, cfg.vocab_size, cfg.max_seq_len
        p = self.params
        p["emb"] = init_param(rng, (V, d), 0.02)
        p["pos"] = init_param(rng, (T, d), 0.01)
        for l in range(cfg.n_layers):
            p[f"l{l}.ln1_g"] = np.ones(d)
            p[f"l{l}.ln1_b"] = np.zeros(d)
            p[f"l{l}.Wq"] = init_param(rng, (d, d), 1.0 / np.sqrt(d))
            p[f"l{l}.Wk"] = init_param(rng, (d, d), 1.0 / np.sqrt(d))
            p[f"l{l}.Wv"] = init_param(rng, (d, d), 1.0 / np.sqrt(d))
            p[f"l{l}.Wo"] = init_param(rng, (d, d), 1.0 / np.sqrt(d) * 0.6)
            p[f"l{l}.ln2_g"] = np.ones(d)
            p[f"l{l}.ln2_b"] = np.zeros(d)
            p[f"l{l}.W1"] = init_param(rng, (d, cfg.d_ff_mult * d), 1.0 / np.sqrt(d))
            p[f"l{l}.b1"] = np.zeros(cfg.d_ff_mult * d)
            p[f"l{l}.W2"] = init_param(rng, (cfg.d_ff_mult * d, d),
                                       1.0 / np.sqrt(cfg.d_ff_mult * d) * 0.6)
            p[f"l{l}.b2"] = np.zeros(d)
        p["lnf_g"] = np.ones(d)
        p["lnf_b"] = np.zeros(d)
        p["Wout"] = init_param(rng, (d, V), 1.0 / np.sqrt(d))
        self.grads = {k: np.zeros_like(v) for k, v in p.items()}

    @property
    def num_params(self) -> int:
        return int(sum(v.size for v in self.params.values()))

    # ----------------------------------------------------------------- forward
    def forward(self, tokens: np.ndarray,
                targets: Optional[np.ndarray] = None) -> Tuple[np.ndarray, Optional[float]]:
        cfg, p = self.cfg, self.params
        B, T = tokens.shape
        if T > cfg.max_seq_len:
            raise ValueError(f"sequência {T} > max_seq_len {cfg.max_seq_len}")
        H, d = cfg.n_heads, cfg.d_model
        scale = 1.0 / np.sqrt(cfg.d_head)
        mask = causal_mask(T)

        x = p["emb"][tokens] + p["pos"][:T][None, :, :]
        caches = []
        for l in range(cfg.n_layers):
            xin = x
            ln1, c1 = layer_norm_forward(xin, p[f"l{l}.ln1_g"], p[f"l{l}.ln1_b"])
            q = ln1 @ p[f"l{l}.Wq"]
            k = ln1 @ p[f"l{l}.Wk"]
            v = ln1 @ p[f"l{l}.Wv"]
            qh = _split_heads(q, H, B, T, d)
            kh = _split_heads(k, H, B, T, d)
            vh = _split_heads(v, H, B, T, d)
            scores = (qh @ kh.transpose(0, 1, 3, 2)) * scale + mask
            A = softmax(scores, axis=-1)
            ctx_h = A @ vh
            ctx = _merge_heads(ctx_h, B, T, d)
            attn = ctx @ p[f"l{l}.Wo"]
            h = xin + attn

            ln2, c2 = layer_norm_forward(h, p[f"l{l}.ln2_g"], p[f"l{l}.ln2_b"])
            m = ln2 @ p[f"l{l}.W1"] + p[f"l{l}.b1"]
            a, t = gelu_forward(m)
            mlp = a @ p[f"l{l}.W2"] + p[f"l{l}.b2"]
            out = h + mlp
            caches.append(dict(x=xin, ln1=ln1, c1=c1, qh=qh, kh=kh, vh=vh, A=A,
                               ctx=ctx, h=h, ln2=ln2, c2=c2, m=m, t=t, a=a,
                               out=out))
            x = out

        lnf, cf = layer_norm_forward(x, p["lnf_g"], p["lnf_b"])
        logits = lnf @ p["Wout"]

        loss = None
        if targets is not None:
            valid = targets != IGNORE_INDEX
            if valid.any():
                ls = log_softmax(logits, axis=-1)
                flat_ls = ls.reshape(-1, logits.shape[-1])
                flat_t = targets.reshape(-1)
                idx = np.arange(flat_t.size)
                nll = -flat_ls[idx, np.clip(flat_t, 0, logits.shape[-1] - 1)]
                loss = float(nll[valid.reshape(-1)].mean())
        self._cache = dict(caches=caches, lnf=lnf, cf=cf, tokens=tokens,
                           shape=(B, T), logits=logits)
        return logits, loss

    # ---------------------------------------------------------------- backward
    def backward(self, dlogits: np.ndarray) -> Dict[str, np.ndarray]:
        cfg, p, g = self.cfg, self.params, self.grads
        cache = self._cache
        B, T = cache["shape"]
        H, d = cfg.n_heads, cfg.d_model
        scale = 1.0 / np.sqrt(cfg.d_head)

        for k in g:
            g[k].fill(0.0)

        lnf_flat = cache["lnf"].reshape(-1, d)
        g["Wout"] = lnf_flat.T @ dlogits.reshape(-1, cfg.vocab_size)
        d_lnf = dlogits @ p["Wout"].T
        dx, g["lnf_g"], g["lnf_b"] = layer_norm_backward(d_lnf, cache["cf"])

        for l in reversed(range(cfg.n_layers)):
            c = cache["caches"][l]
            # ---- MLP
            g[f"l{l}.W2"] = c["a"].reshape(-1, c["a"].shape[-1]).T @ dx.reshape(-1, d)
            g[f"l{l}.b2"] = dx.sum(axis=(0, 1))
            da = dx @ p[f"l{l}.W2"].T
            dm = gelu_backward(da, c["m"], c["t"])
            g[f"l{l}.W1"] = c["ln2"].reshape(-1, d).T @ dm.reshape(-1, dm.shape[-1])
            g[f"l{l}.b1"] = dm.sum(axis=(0, 1))
            d_ln2 = dm @ p[f"l{l}.W1"].T
            dx_ln2, g[f"l{l}.ln2_g"], g[f"l{l}.ln2_b"] = layer_norm_backward(d_ln2, c["c2"])
            dh = dx + dx_ln2

            # ---- atenção
            g[f"l{l}.Wo"] = c["ctx"].reshape(-1, d).T @ dh.reshape(-1, d)
            d_ctx = dh @ p[f"l{l}.Wo"].T
            d_ctx_h = _split_heads(d_ctx, H, B, T, d)
            dA = d_ctx_h @ c["vh"].transpose(0, 1, 3, 2)
            dvh = c["A"].transpose(0, 1, 3, 2) @ d_ctx_h
            dS = softmax_backward(dA, c["A"]) * scale
            dqh = dS @ c["kh"]
            dkh = dS.transpose(0, 1, 3, 2) @ c["qh"]
            dq = _merge_heads(dqh, B, T, d)
            dk = _merge_heads(dkh, B, T, d)
            dv = _merge_heads(dvh, B, T, d)
            ln1_flat = c["ln1"].reshape(-1, d)
            g[f"l{l}.Wq"] = ln1_flat.T @ dq.reshape(-1, d)
            g[f"l{l}.Wk"] = ln1_flat.T @ dk.reshape(-1, d)
            g[f"l{l}.Wv"] = ln1_flat.T @ dv.reshape(-1, d)
            d_ln1 = (dq @ p[f"l{l}.Wq"].T + dk @ p[f"l{l}.Wk"].T
                     + dv @ p[f"l{l}.Wv"].T)
            dx_ln1, g[f"l{l}.ln1_g"], g[f"l{l}.ln1_b"] = layer_norm_backward(d_ln1, c["c1"])
            dx = dh + dx_ln1

        # ---- embeddings
        demb = np.zeros_like(p["emb"])
        np.add.at(demb, cache["tokens"], dx)
        g["emb"] = demb
        dpos = np.zeros_like(p["pos"])
        dpos[:T] = dx.sum(axis=0)
        g["pos"] = dpos
        return g

    # ------------------------------------------------------- helpers / I/O
    def loss_and_grads(self, tokens: np.ndarray, targets: np.ndarray):
        logits, loss = self.forward(tokens, targets)
        B, T, V = logits.shape
        probs = softmax(logits, axis=-1)
        dlogits = probs.copy()
        valid = targets != IGNORE_INDEX
        n = max(int(valid.sum()), 1)
        # dL/dlogits = (softmax - onehot) / n
        tb = np.clip(targets, 0, V - 1)
        np.put_along_axis(
            dlogits,
            tb[..., None],
            np.take_along_axis(dlogits, tb[..., None], axis=-1) - 1.0,
            axis=-1,
        )
        dlogits[~valid] = 0.0
        dlogits /= n
        grads = self.backward(dlogits)
        return loss, grads

    def param_norm(self) -> float:
        return float(np.sqrt(sum(float(np.sum(v.astype(np.float64) ** 2))
                                 for v in self.params.values())))

    def save(self, path, dtype: str = "float32") -> None:
        """Salva os pesos comprimidos (float32 por padrão: metade do tamanho).

        A inferência roda em float64 — `load` converte de volta. A perda de
        precisão (~1e-7 relativo) é irrelevante para amostragem e perplexidade,
        e reduz o peso do repositório e do cold start serverless.
        """
        np.savez_compressed(path, **{k: v.astype(dtype) for k, v in self.params.items()})

    def load(self, path) -> None:
        data = np.load(path)
        for k in self.params:
            if k in data:
                if data[k].shape != self.params[k].shape:
                    raise ValueError(f"shape incompatível em {k}: "
                                     f"{data[k].shape} vs {self.params[k].shape}")
                self.params[k] = data[k].astype(np.float64)
