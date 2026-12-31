"""Treino do transformer NEXUS.

Uso:
    python -m nexus.train --steps 420 --seed 7

Salva em artifacts/:
    nexus_model.npz  pesos
    vocab.json       vocabulário + config do modelo
    intent_model.json classificador de intenção
    train_metrics.json histórico de perda/perplexidade
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from .config import CHECKPOINT_PATH, METRICS_PATH, VOCAB_PATH, ARTIFACT_DIR, ModelConfig, TrainConfig
from .corpus import build_dataset, sample_batch, train_val_split
from .intent import SoftmaxIntentClassifier
from .model import TransformerLM
from .optim import AdamW, clip_gradients, grad_global_norm, lr_at
from .sampling import Sampler
from .tokenizer import EOS


def train(seed: int = 0, steps: int | None = None, quiet: bool = False,
          save: bool = True) -> dict:
    t0 = time.time()
    tok, stream, pairs = build_dataset(seed=seed)
    tr_stream, va_stream = train_val_split(stream)

    mcfg = ModelConfig(vocab_size=tok.vocab_size, seed=seed)
    tcfg = TrainConfig(seed=seed, steps=steps or TrainConfig().steps)
    model = TransformerLM(mcfg)
    rng = np.random.default_rng(seed + 1)
    opt = AdamW(model.params, tcfg)

    history = {"loss": [], "val_loss": [], "lr": [], "grad_norm": []}
    t_start = time.time()
    for step in range(tcfg.steps):
        x, y = sample_batch(tr_stream, tcfg.batch_size, mcfg.max_seq_len, rng)
        loss, grads = model.loss_and_grads(x, y)
        gn = clip_gradients(grads, tcfg.grad_clip)
        lr = lr_at(step, tcfg)
        opt.step(model.params, grads, lr)
        history["loss"].append(loss)
        history["lr"].append(lr)
        history["grad_norm"].append(gn)
        if not quiet and (step % 60 == 0 or step == tcfg.steps - 1):
            recent = float(np.mean(history["loss"][-20:]))
            print(f"passo {step:4d}/{tcfg.steps} | loss {loss:.4f} | média20 {recent:.4f} "
                  f"| lr {lr:.2e} | |g| {gn:.2f} | {time.time() - t_start:.1f}s")

    # avaliação: perda e perplexidade em janelas de validação
    val_losses = []
    for _ in range(24):
        x, y = sample_batch(va_stream, 8, mcfg.max_seq_len, rng)
        _, l = model.forward(x, y)
        if l is not None:
            val_losses.append(float(l))
    train_tail = float(np.mean(history["loss"][-40:]))
    val_loss = float(np.mean(val_losses)) if val_losses else float("nan")

    metrics = {
        "seed": seed,
        "vocab_size": tok.vocab_size,
        "tokens_corpus": int(len(stream)),
        "pairs": len(pairs),
        "params": model.num_params,
        "steps": tcfg.steps,
        "train_loss_final": train_tail,
        "train_perplexity_final": float(np.exp(train_tail)),
        "val_loss": val_loss,
        "val_perplexity": float(np.exp(val_loss)) if val_losses else None,
        "elapsed_s": round(time.time() - t0, 2),
        "model_config": mcfg.to_dict(),
        "train_config": tcfg.to_dict(),
        "loss_history": history["loss"][::10],
    }

    # classificador de intenção (independente do modelo de linguagem)
    clf = SoftmaxIntentClassifier.from_intents_file(
        Path(__file__).resolve().parent.parent / "data" / "intents.json",
        l2=3e-4, lr=0.1, epochs=500, seed=0)
    metrics["intent_cv_accuracy"] = clf.val_accuracy
    metrics["intent_train_accuracy"] = clf.train_accuracy
    metrics["intent_classes"] = len(clf.classes)

    # amostra qualitativa
    sampler = Sampler(model, tok, seed=seed + 7)
    prompt = tok.encode("quem é você?", with_role="user")
    gen = sampler.generate(prompt, max_new_tokens=40, temperature=0.5, top_p=0.9,
                           stop_ids=(EOS,))
    metrics["sample_generation"] = gen.text
    metrics["sample_perplexity"] = gen.perplexity

    if save:
        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        tok.save(VOCAB_PATH)
        model.save(CHECKPOINT_PATH)
        clf.save(ARTIFACT_DIR / "intent_model.json")
        metrics["vocab_path"] = str(VOCAB_PATH)
        metrics["model_path"] = str(CHECKPOINT_PATH)
        Path(METRICS_PATH).write_text(json.dumps(metrics, indent=2, ensure_ascii=False),
                                      encoding="utf-8")
    metrics["_tokenizer"] = tok
    metrics["_model"] = model
    metrics["_intent"] = clf
    if not quiet:
        print(f"\nval_loss={val_loss:.4f} ppl={np.exp(val_loss):.2f} "
              f"intent_cv={clf.val_accuracy:.3f} tempo={metrics['elapsed_s']}s")
        print("amostra:", gen.text[:220])
    return metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=None)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    train(seed=args.seed, steps=args.steps, quiet=args.quiet)


if __name__ == "__main__":
    main()
