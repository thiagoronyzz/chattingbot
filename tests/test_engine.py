"""Verificação numérica do motor: gradientes, tokenizador, amostragem, métricas.

Rode com:  python tests/test_engine.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nexus.config import ModelConfig
from nexus.layers import (entropy, gelu_backward, gelu_forward, layer_norm_backward,
                          layer_norm_forward, perplexity_from_nll, softmax,
                          softmax_backward)
from nexus.model import TransformerLM
from nexus.optim import AdamW, clip_gradients, lr_at
from nexus.sampling import (Sampler, apply_temperature, sample_next, top_k_filter,
                            top_p_filter)
from nexus.tokenizer import BOT, EOS, UNK, USER, Tokenizer


class TestLayers(unittest.TestCase):
    def test_softmax_sums_to_one(self):
        x = np.random.default_rng(0).normal(size=(4, 7))
        p = softmax(x)
        np.testing.assert_allclose(p.sum(-1), np.ones(4), atol=1e-12)
        self.assertTrue(np.all(p > 0))

    def test_softmax_gradient(self):
        rng = np.random.default_rng(1)
        x = rng.normal(size=(3, 5))
        dy = rng.normal(size=(3, 5))
        y = softmax(x)
        dx = softmax_backward(dy, y)
        eps = 1e-6
        num = np.zeros_like(x)
        for i in range(x.size):
            xp, xm = x.copy(), x.copy()
            xp.flat[i] += eps
            xm.flat[i] -= eps
            f = lambda z: float(np.sum(softmax(z) * dy))
            num.flat[i] = (f(xp) - f(xm)) / (2 * eps)
        np.testing.assert_allclose(dx, num, atol=1e-7)

    def test_layer_norm_gradient(self):
        rng = np.random.default_rng(2)
        d = 6
        x = rng.normal(size=(2, 3, d))
        g = rng.normal(size=d)
        b = rng.normal(size=d)
        dy = rng.normal(size=(2, 3, d))
        y, cache = layer_norm_forward(x, g, b)
        dx, dg, db = layer_norm_backward(dy, cache)
        eps = 1e-6
        def f(xx, gg, bb):
            yy, _ = layer_norm_forward(xx, gg, bb)
            return float(np.sum(yy * dy))
        num_x = np.zeros_like(x)
        for i in range(x.size):
            xp, xm = x.copy(), x.copy()
            xp.flat[i] += eps; xm.flat[i] -= eps
            num_x.flat[i] = (f(xp, g, b) - f(xm, g, b)) / (2 * eps)
        np.testing.assert_allclose(dx, num_x, atol=1e-6)
        num_g = np.array([(f(x, g + eps * np.eye(d)[i], b) -
                           f(x, g - eps * np.eye(d)[i], b)) / (2 * eps) for i in range(d)])
        np.testing.assert_allclose(dg, num_g, atol=1e-6)

    def test_gelu_gradient(self):
        rng = np.random.default_rng(3)
        x = rng.normal(size=(5, 4))
        dy = rng.normal(size=(5, 4))
        _, t = gelu_forward(x)
        dx = gelu_backward(dy, x, t)
        eps = 1e-6
        num = np.zeros_like(x)
        for i in range(x.size):
            xp, xm = x.copy(), x.copy()
            xp.flat[i] += eps; xm.flat[i] -= eps
            f = lambda z: float(np.sum(gelu_forward(z)[0] * dy))
            num.flat[i] = (f(xp) - f(xm)) / (2 * eps)
        np.testing.assert_allclose(dx, num, atol=1e-7)

    def test_entropy_bounds(self):
        self.assertAlmostEqual(float(entropy(np.array([1.0, 0.0]))), 0.0, places=6)
        self.assertAlmostEqual(float(entropy(np.array([0.5, 0.5]))), np.log(2), places=6)
        self.assertAlmostEqual(perplexity_from_nll(np.log(10)), 10.0, places=6)


class TestTransformer(unittest.TestCase):
    def _tiny(self, seed=0):
        cfg = ModelConfig(vocab_size=23, d_model=16, n_layers=2, n_heads=4,
                          d_ff_mult=2, max_seq_len=12, seed=seed)
        return TransformerLM(cfg)

    def test_gradient_check_full_model(self):
        """Diferenças finitas em todos os parâmetros (amostra) do transformer."""
        model = self._tiny()
        rng = np.random.default_rng(7)
        tokens = rng.integers(0, 23, size=(2, 6))
        targets = rng.integers(0, 23, size=(2, 6))
        loss0, grads = model.loss_and_grads(tokens, targets)
        eps = 1e-6
        for name in ["emb", "Wout", "l0.Wq", "l0.W1", "l0.W2", "l0.ln1_g",
                     "l0.ln2_b", "l1.Wv", "pos"]:
            p = model.params[name]
            idxs = [tuple(rng.integers(0, s) for s in p.shape) for _ in range(4)]
            for idx in idxs:
                orig = p[idx]
                p[idx] = orig + eps
                _, lp = model.forward(tokens, targets)
                p[idx] = orig - eps
                _, lm = model.forward(tokens, targets)
                p[idx] = orig
                num = (lp - lm) / (2 * eps)
                self.assertAlmostEqual(grads[name][idx], num, places=5,
                                       msg=f"gradiente errado em {name}{idx}")

    def test_causality(self):
        """Mudar tokens futuros não pode alterar logits passados."""
        model = self._tiny()
        a = np.array([[1, 2, 3, 4, 5, 6]])
        b = a.copy()
        b[0, 4:] = [9, 9]
        la, _ = model.forward(a)
        lb, _ = model.forward(b)
        np.testing.assert_allclose(la[0, :3], lb[0, :3], atol=1e-10)

    def test_loss_decreases_one_step(self):
        model = self._tiny()
        rng = np.random.default_rng(11)
        tokens = rng.integers(0, 23, size=(4, 8))
        targets = rng.integers(0, 23, size=(4, 8))
        loss0, grads = model.loss_and_grads(tokens, targets)
        for k in model.params:
            model.params[k] -= 0.05 * grads[k]
        _, loss1 = model.forward(tokens, targets)
        self.assertLess(loss1, loss0)

    def test_save_load_roundtrip_float32(self, path="/tmp/nexus_test_model32.npz"):
        """Padrão de produção: float32 (metade do tamanho, erro ~1e-7)."""
        model = self._tiny()
        model.save(path)
        m2 = self._tiny(seed=99)
        m2.load(path)
        tokens = np.array([[1, 2, 3, 4]])
        np.testing.assert_allclose(model.forward(tokens)[0], m2.forward(tokens)[0],
                                   atol=1e-4, rtol=1e-5)

    def test_save_load_roundtrip_float64(self, path="/tmp/nexus_test_model64.npz"):
        model = self._tiny()
        model.save(path, dtype="float64")
        m2 = self._tiny(seed=99)
        m2.load(path)
        tokens = np.array([[1, 2, 3, 4]])
        np.testing.assert_allclose(model.forward(tokens)[0], m2.forward(tokens)[0],
                                   rtol=1e-12, atol=1e-12)


class TestOptim(unittest.TestCase):
    def test_lr_schedule(self):
        from nexus.config import TrainConfig
        cfg = TrainConfig(steps=100, warmup_steps=10, lr=1e-3, min_lr_ratio=0.1)
        self.assertLess(lr_at(0, cfg), lr_at(5, cfg))
        self.assertAlmostEqual(lr_at(9, cfg), 1e-3, places=9)
        self.assertAlmostEqual(lr_at(100, cfg), 1e-4, places=9)

    def test_adam_and_clip(self):
        params = {"w": np.array([1.0, -1.0])}
        grads = {"w": np.array([10.0, 10.0])}
        from nexus.config import TrainConfig
        cfg = TrainConfig(weight_decay=0.0)
        norm = clip_gradients(grads, 1.0)
        self.assertAlmostEqual(norm, np.sqrt(200))
        self.assertAlmostEqual(float(np.linalg.norm(grads["w"])), 1.0, places=6)
        opt = AdamW(params, cfg)
        before = params["w"].copy()
        opt.step(params, grads, 0.1)
        self.assertTrue(np.all(params["w"] < before))


class TestSampling(unittest.TestCase):
    def test_temperature_effect(self):
        logits = np.array([5.0, 1.0, 0.0])
        cold = softmax(apply_temperature(logits, 0.2))
        hot = softmax(apply_temperature(logits, 5.0))
        self.assertGreater(cold[0], hot[0])
        self.assertLess(float(entropy(cold)), float(entropy(hot)))

    def test_top_k_and_top_p(self):
        p = softmax(np.array([4.0, 3.0, 2.0, 1.0, 0.5]))
        self.assertEqual(int(np.count_nonzero(top_k_filter(p, 2))), 2)
        nucleus = top_p_filter(p, 0.8)
        self.assertLessEqual(int(np.count_nonzero(nucleus)), 5)
        self.assertAlmostEqual(float(nucleus.sum()), 1.0, places=9)

    def test_categorical_sampling_matches_distribution(self):
        p = np.array([0.7, 0.2, 0.1])
        rng = np.random.default_rng(0)
        counts = np.zeros(3)
        n = 20000
        for _ in range(n):
            counts[sample_next(p, rng)] += 1
        np.testing.assert_allclose(counts / n, p, atol=0.02)

    def test_generator_runs(self):
        from nexus.config import ModelConfig as MC
        model = TransformerLM(MC(vocab_size=23, d_model=16, n_layers=1, n_heads=2,
                                 d_ff_mult=2, max_seq_len=16))
        tok = Tokenizer(["<pad>", "<unk>", "<bos>", "<eos>", "<user>", "<bot>"]
                        + [f"w{i}" for i in range(17)])
        gen = Sampler(model, tok, seed=3).generate([1, 2, 3], max_new_tokens=6)
        self.assertLessEqual(len(gen.tokens), 6)
        self.assertTrue(np.isfinite(gen.perplexity))
        beam = Sampler(model, tok, seed=3).beam_search([1, 2, 3], max_new_tokens=4,
                                                       beam_width=2)
        self.assertGreaterEqual(len(beam.tokens), 1)


class TestTokenizer(unittest.TestCase):
    def test_roundtrip(self):
        texts = ["Olá, mundo! O rato roeu a roupa do rei de Roma.",
                 "A soma de 2 + 2 é 4.", "Preço: 1.234,56 por cento."]
        tok = Tokenizer.build(texts)
        for t in texts:
            self.assertEqual(tok.decode(tok.encode(t)).lstrip(), t.lower())

    def test_specials_and_unk(self):
        tok = Tokenizer.build(["bom dia", "bom dia", "boa tarde"])
        ids = tok.encode("bom dia xilofone", with_role="user", add_eos=True)
        self.assertEqual(ids[0], USER)
        self.assertEqual(ids[-1], EOS)
        self.assertIn(UNK, ids)
        self.assertNotIn(USER, tok.encode("bom dia", with_role="bot")[:1])
        self.assertEqual(tok.encode("oi", with_role="bot")[0], BOT)

    def test_save_load(self, path="/tmp/nexus_vocab_test.json"):
        tok = Tokenizer.build(["um dois três", "um dois"])
        tok.save(path)
        tok2 = Tokenizer.load(path)
        self.assertEqual(tok.itos, tok2.itos)


if __name__ == "__main__":
    unittest.main(verbosity=2)
