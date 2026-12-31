"""Decodificação probabilística: temperatura, top-k, top-p, beam search.

Também reúne as métricas de incerteza expostas na interface:
  * entropia de Shannon por passo;
  * log-verossimilhança média e perplexidade do texto gerado;
  * entropia da distribuição de intenções do roteador.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from .layers import entropy, log_softmax, softmax


# ---------------------------------------------------------------- filtros
def apply_temperature(logits: np.ndarray, temperature: float) -> np.ndarray:
    """p_i ∝ exp(z_i / T). T→0 = argmax; T→∞ = uniforme."""
    t = max(float(temperature), 1e-4)
    return logits / t


def top_k_filter(probs: np.ndarray, k: int) -> np.ndarray:
    if k is None or k <= 0 or k >= probs.size:
        return probs
    out = np.zeros_like(probs)
    idx = np.argpartition(-probs, k - 1)[:k]
    out[idx] = probs[idx]
    return out / out.sum()


def top_p_filter(probs: np.ndarray, p: float) -> np.ndarray:
    """Núcleo (nucleus): menor conjunto cuja massa acumulada >= p."""
    if p is None or p >= 1.0:
        return probs
    order = np.argsort(-probs)
    sorted_p = probs[order]
    cumulative = np.cumsum(sorted_p)
    keep = cumulative <= p
    keep[0] = True                       # sempre mantém o token mais provável
    kept = order[keep]
    out = np.zeros_like(probs)
    out[kept] = probs[kept]
    total = out.sum()
    return out / total if total > 0 else probs


def repetition_penalty(logits: np.ndarray, history: Sequence[int],
                       penalty: float) -> np.ndarray:
    """Penaliza logits de tokens já presentes (CTRL/GPT-2 style)."""
    if not penalty or penalty == 1.0:
        return logits
    out = logits.copy()
    for tid in set(history):
        if 0 <= tid < out.size:
            out[tid] = out[tid] / penalty if out[tid] > 0 else out[tid] * penalty
    return out


# ---------------------------------------------------------------- resultados
@dataclass
class GenerationResult:
    tokens: List[int]
    text: str
    mean_logprob: float
    perplexity: float
    mean_entropy: float
    token_trace: List[Dict] = field(default_factory=list)   # top-5 por passo
    stop_reason: str = "eos"


def _trace_for(probs: np.ndarray, tokenizer, k: int = 5) -> List[Dict]:
    idx = np.argsort(-probs)[:k]
    return [{"token": tokenizer.itos[i], "id": int(i), "p": round(float(probs[i]), 6)}
            for i in idx]


def sample_next(probs: np.ndarray, rng: np.random.Generator) -> int:
    """Amostragem categórica por transformada inversa sobre a CDF."""
    cdf = np.cumsum(probs)
    cdf /= cdf[-1]
    r = rng.random()
    return int(min(np.searchsorted(cdf, r, side="right"), probs.size - 1))


# ---------------------------------------------------------------- geradores
class Sampler:
    """Decodificador autoregressivo para o TransformerLM."""

    def __init__(self, model, tokenizer, seed: Optional[int] = None):
        self.model = model
        self.tok = tokenizer
        self.rng = np.random.default_rng(seed)

    def _distribution(self, logits: np.ndarray, temperature: float, top_k: int,
                      top_p: float, history: Sequence[int],
                      rep_penalty: float) -> np.ndarray:
        z = apply_temperature(logits.astype(np.float64), temperature)
        z = repetition_penalty(z, history, rep_penalty)
        p = softmax(z)
        p = top_k_filter(p, top_k)
        p = top_p_filter(p, top_p)
        return p

    def generate(self, prompt_ids: Sequence[int], max_new_tokens: int = 40,
                 temperature: float = 0.85, top_k: int = 40, top_p: float = 0.92,
                 rep_penalty: float = 1.12, stop_ids: Sequence[int] = (),
                 record_trace: bool = True) -> GenerationResult:
        cfg = self.model.cfg
        ids = list(prompt_ids)[-cfg.max_seq_len:]
        generated: List[int] = []
        logprobs: List[float] = []
        entropies: List[float] = []
        trace: List[Dict] = []
        stop_reason = "max_tokens"

        for _ in range(max_new_tokens):
            ctx = ids[-cfg.max_seq_len:]
            logits, _ = self.model.forward(np.array([ctx]))
            step_logits = logits[0, -1].copy()
            for sid in (0, 1, 2, 3):                 # <pad>,<unk>,<bos>,<eos> no meio
                if sid in stop_ids:
                    step_logits[sid] = -1e9
            probs = self._distribution(step_logits, temperature, top_k, top_p,
                                       ids, rep_penalty)
            if record_trace and len(trace) < 12:
                trace.append({"step": len(generated),
                              "entropy": round(float(entropy(probs)), 4),
                              "top": _trace_for(probs, self.tok)})
            tid = sample_next(probs, self.rng)
            logprobs.append(float(np.log(max(probs[tid], 1e-12))))
            entropies.append(float(entropy(probs)))
            ids.append(tid)
            generated.append(tid)
            if tid in stop_ids:
                stop_reason = "stop_token"
                break

        mean_lp = float(np.mean(logprobs)) if logprobs else 0.0
        return GenerationResult(
            tokens=generated,
            text=self.tok.decode(generated),
            mean_logprob=mean_lp,
            perplexity=float(np.exp(-mean_lp)) if logprobs else float("inf"),
            mean_entropy=float(np.mean(entropies)) if entropies else 0.0,
            token_trace=trace,
            stop_reason=stop_reason,
        )

    # ------------------------------------------------------------ beam search
    def beam_search(self, prompt_ids: Sequence[int], max_new_tokens: int = 30,
                    beam_width: int = 4, length_penalty: float = 1.0,
                    stop_ids: Sequence[int] = ()) -> GenerationResult:
        """Busca em feixe: mantém as k hipóteses de maior log-prob normalizada."""
        cfg = self.model.cfg
        beams: List[Tuple[List[int], float]] = [(list(prompt_ids)[-cfg.max_seq_len:], 0.0)]
        finished: List[Tuple[List[int], float]] = []
        for _ in range(max_new_tokens):
            candidates: List[Tuple[List[int], float]] = []
            for ids, score in beams:
                ctx = ids[-cfg.max_seq_len:]
                logits, _ = self.model.forward(np.array([ctx]))
                lp = log_softmax(logits[0, -1].astype(np.float64))
                best = np.argsort(-lp)[:beam_width]
                for tid in best:
                    candidates.append((ids + [int(tid)], score + float(lp[tid])))
            candidates.sort(key=lambda x: x[1], reverse=True)
            beams = []
            for ids, score in candidates[:beam_width]:
                if ids[-1] in stop_ids:
                    finished.append((ids, score))
                else:
                    beams.append((ids, score))
            if not beams:
                break
        pool = finished or beams
        best_ids, best_score = max(
            pool, key=lambda x: x[1] / (len(x[0]) ** length_penalty))
        new = best_ids[len(prompt_ids) - min(len(prompt_ids), cfg.max_seq_len):]
        n_new = max(1, len(new))
        return GenerationResult(
            tokens=new, text=self.tok.decode(new),
            mean_logprob=best_score / n_new,
            perplexity=float(np.exp(-best_score / n_new)),
            mean_entropy=0.0, stop_reason="beam")
