"""Orquestração do NEXUS: roteamento probabilístico -> raciocínio -> memória -> linguagem.

Fluxo de uma pergunta:

    q ──► classificador softmax ──► P(intenção | q)
     │
     ├─► motor simbólico (16 solvers)  ──► solução exata + verificação independente
     ├─► recuperação BM25/TF-IDF        ──► posterior P(documento | q)
     └─► transformer (amostragem top-p) ──► texto livre quando nada se aplica

A resposta sempre traz o "traço cognitivo" (intenções, recuperação, tokens,
entropia, perplexidade) para auditoria — é isso que um sistema de IA sério
expõe ao usuário.
"""
from __future__ import annotations

import json
import math
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from . import persona
from .config import ARTIFACT_DIR, CHECKPOINT_PATH, METRICS_PATH, VOCAB_PATH, ModelConfig
from .corpus import load_heldout, load_knowledge
from .facts import FactStore, facts_to_documents
from .intent import SoftmaxIntentClassifier
from .kb import Document, KnowledgeBase
from .model import TransformerLM
from .reasoning import Solution, solve
from .sampling import Sampler
from .tokenizer import BOT, EOS, USER, Tokenizer

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Em ambientes serverless (Vercel, Lambda) o cold start não pode treinar:
# o treino leva ~85 s e estouraria o timeout da função. Nesses ambientes os
# artefatos precisam estar versionados no repositório.
SERVERLESS = bool(os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME")
                  or os.environ.get("NEXUS_NO_TRAIN"))


def _missing_artifacts_error(paths) -> RuntimeError:
    return RuntimeError(
        "Artefatos do modelo ausentes (" + ", ".join(str(p) for p in paths) + "). "
        "Neste ambiente não é possível treinar sob demanda: rode "
        "`python -m nexus.train` e versione a pasta artifacts/ antes do deploy "
        "(nexus_model.npz, vocab.json, intent_model.json, train_metrics.json).")

PERSONA_INTENTS = {"saudacao", "despedida", "agradecimento", "identidade",
                   "capacidade", "ajuda", "elogio"}

# intenção prevista -> confiança extra nos solvers correspondentes
INTENT_TO_SOLVER = {
    "aritmetica": "aritmetica", "porcentagem": "porcentagem", "unidades": "unidades",
    "datas": "datas", "estatistica": "estatistica", "teoria_numeros": "teoria_numeros",
    "sequencia": "sequencia", "juros": "juros", "combinatoria": "combinatoria",
    "base": "base", "relogio": "relogio", "geometria": "geometria",
    "regra_de_tres": "regra_de_tres", "problema": "problema", "texto": "texto",
    "ordenacao": "ordenacao",
}


@dataclass
class Answer:
    text: str
    route: str
    confidence: float
    diagnostics: Dict[str, Any] = field(default_factory=dict)
    answer_value: Any = None

    def to_dict(self) -> dict:
        return {"text": self.text, "route": self.route,
                "confidence": self.confidence, "diagnostics": self.diagnostics,
                "answer_value": self.answer_value}


class Nexus:
    """Instância completa do assistente."""

    def __init__(self, checkpoint: Optional[Path] = None,
                 vocab: Optional[Path] = None, seed: int = 0,
                 lazy_language_model: bool = False):
        self.checkpoint = Path(checkpoint or CHECKPOINT_PATH)
        self.vocab_path = Path(vocab or VOCAB_PATH)
        self.seed = seed
        self._sampler: Optional[Sampler] = None
        self._model: Optional[TransformerLM] = None
        self._tokenizer: Optional[Tokenizer] = None

        # Uma única memória: base curada + fatos de retenção (nunca treinados).
        # O índice é compartilhado para que BM25/IDF sejam comparáveis entre si.
        self.kb = KnowledgeBase.from_json(DATA_DIR / "knowledge.json")
        self.heldout = KnowledgeBase.from_json(DATA_DIR / "heldout_knowledge.json")
        for d in self.heldout.docs:
            d.source = "heldout"
        self.memory = KnowledgeBase.from_json(DATA_DIR / "knowledge.json")
        for d in self.heldout.docs:
            self.memory.add([d])

        # Base de fatos estruturada (entidade -> atributos) e documentos
        # derivados dela, para a recuperação estatística ver a mesma informação.
        self.facts = FactStore()
        self._fact_docs = facts_to_documents(self.facts)
        self.memory.add(self._fact_docs)
        self.intent = self._load_intent()
        self.metrics = self._load_metrics()
        self._dialog = {k.lower().strip(" ?.!,"): v for k, v in persona.DIALOGUES}
        self.domain_threshold = 25.0     # perplexidade máxima da pergunta para gerar
        if not lazy_language_model:
            self._ensure_model()

    # ------------------------------------------------------------- recursos
    @staticmethod
    def _load_intent() -> SoftmaxIntentClassifier:
        path = ARTIFACT_DIR / "intent_model.json"
        if path.exists():
            return SoftmaxIntentClassifier.load(path)
        if SERVERLESS:
            raise _missing_artifacts_error([path])
        return SoftmaxIntentClassifier.from_intents_file(DATA_DIR / "intents.json",
                                                         l2=3e-4, lr=0.1, epochs=400)

    @staticmethod
    def _load_metrics() -> dict:
        if METRICS_PATH.exists():
            try:
                return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
        return {}

    def _ensure_model(self) -> None:
        if self._model is not None:
            return
        if not (self.checkpoint.exists() and self.vocab_path.exists()):
            if SERVERLESS:
                raise _missing_artifacts_error([self.checkpoint, self.vocab_path])
            from .train import train
            train(seed=self.seed, quiet=True)
        self._tokenizer = Tokenizer.load(self.vocab_path)
        cfg = ModelConfig.from_dict(self.metrics.get("model_config", {}))
        cfg.vocab_size = self._tokenizer.vocab_size
        model = TransformerLM(cfg)
        model.load(self.checkpoint)
        self._model = model
        self._sampler = Sampler(model, self._tokenizer, seed=self.seed)

    @property
    def tokenizer(self) -> Tokenizer:
        self._ensure_model()
        return self._tokenizer

    @property
    def model(self) -> TransformerLM:
        self._ensure_model()
        return self._model

    # --------------------------------------------------------------- núcleo
    def ask(self, question: str, temperature: float = 0.7, top_p: float = 0.92,
            max_tokens: int = 48, use_language_model: bool = True) -> Answer:
        t0 = time.perf_counter()
        question = (question or "").strip()
        if not question:
            return Answer("Digite uma pergunta para eu responder.",
                          "sistema", 1.0, {})

        intent = self.intent.predict(question)
        ql = question.lower().strip(" ?.!,")

        # 1) diálogo social conhecido
        if self._dialog.get(ql) and intent.prob >= 0.30:
            return self._finish(self._dialog[ql], "diálogo", 0.99, question, intent, t0)

        # 2) raciocínio simbólico (sempre disponível, independente do roteador)
        sol = solve(question)
        if sol is not None:
            conf = sol.confidence * (1.0 if sol.verified else 0.75)
            return self._finish(persona.format_solution(sol), "raciocínio simbólico",
                                conf, question, intent, t0, solution=sol,
                                answer_value=sol.value)

        # 3) consulta estruturada na base de fatos (entidade + relação)
        hit = self.facts.lookup(question)
        if hit is not None and hit.score >= 0.70:
            text = self.facts.compose(hit)
            tamanho = (f"{self.facts.size():,}".replace(",", ".")
                       + " entidades / "
                       + f"{self.facts.n_facts():,}".replace(",", ".")
                       + " fatos")
            provenance = (f"\n\n_Base de fatos internos: {hit.entity.categoria} · "
                          f"{tamanho}_")
            conf = float(np.clip(0.72 + 0.27 * hit.score, 0.0, 0.99))
            return self._finish(text + provenance, "base de fatos", conf, question,
                                intent, t0, answer_value=hit.value,
                                extra={"fact": {
                                    "entity": hit.entity.name,
                                    "type": hit.entity.tipo,
                                    "relation": hit.relation,
                                    "value": hit.value,
                                    "reverse": hit.reverse,
                                    "score": round(hit.score, 3),
                                    "steps": hit.steps,
                                }},
                                reasoning_steps=hit.steps,
                                reasoning_method="consulta estruturada (entidade + relação)")

        # 4) recuperação de memória
        docs, probs, rinfo = self._retrieve(question)
        best_prob = float(probs[0]) if len(probs) else 0.0
        best_raw = float(rinfo.get("best_raw", 0.0))
        cov = float(rinfo.get("best_coverage", 0.0))
        n_terms = int(rinfo.get("n_terms", 0))
        # exige evidência lexical mínima: 2 termos informativos e cobertura decente
        enough_terms = n_terms >= 2 or best_raw >= 6.0
        if docs and enough_terms and cov >= 0.5 and (
                best_raw >= 2.5 or (intent.label == "conhecimento" and best_raw >= 1.2)):
            doc = docs[0]
            conf = float(np.clip(0.55 + 0.4 * best_prob, 0.0, 0.98))
            return self._finish(persona.format_knowledge(doc, float(probs[0])),
                                "recuperação de memória", conf, question, intent, t0,
                                retrieval=(docs, probs, rinfo),
                                answer_value=doc.answer)

        # 5) respostas sociais previstas pelo classificador
        if intent.label in PERSONA_INTENTS and intent.prob >= 0.45:
            text = self._persona_reply(intent.label, question)
            return self._finish(text, "diálogo", float(min(0.95, intent.prob + 0.3)),
                                question, intent, t0, retrieval=(docs, probs, rinfo))

        # 6) geração do transformer — liberada apenas se a pergunta está "no domínio"
        if use_language_model:
            ppl_q = self._prompt_perplexity(question)
            if ppl_q <= self.domain_threshold:
                gen, text = self._generate(question, temperature, top_p, max_tokens)
                conf = float(np.clip(0.35 + 0.35 * math.exp(-ppl_q / 40.0), 0.2, 0.8))
                diag_extra = {"prompt_perplexity": round(ppl_q, 3)}
                return self._finish(text, "geração do transformer", conf, question,
                                    intent, t0, retrieval=(docs, probs, rinfo),
                                    generation=gen, extra=diag_extra)
            honest = (f"{persona.UNKNOWN_REPLY}\n\n"
                      f"_Transparência: a perplexidade da sua pergunta sob o meu "
                      f"transformer é {ppl_q:,.0f} (alta), o que indica que ela está fora "
                      f"do meu domínio treinado. Prefiro recusar a inventar._")
            return self._finish(honest, "recusa calibrada", 0.15, question, intent, t0,
                                retrieval=(docs, probs, rinfo),
                                extra={"prompt_perplexity": round(ppl_q, 3)})

        return self._finish(persona.UNKNOWN_REPLY, "fallback", 0.2, question, intent,
                            t0, retrieval=(docs, probs, rinfo))

    # -------------------------------------------------------------- partes
    def _retrieve(self, question: str):
        """Busca na memória unificada (base curada + fatos de retenção)."""
        docs, probs, info = self.memory.search(question, top_k=3)
        if not len(docs):
            return [], np.array([]), {"best_raw": 0.0, "top_prob": 0.0,
                                      "posterior_entropy": 0.0}
        return docs, probs, info

    def _persona_reply(self, label: str, question: str) -> str:
        if label == "saudacao":
            return ("Olá! Sou o NEXUS, seu assistente de IA. Posso calcular, converter "
                    "unidades, analisar datas, resolver estatística e consultar fatos. "
                    "O que você precisa?")
        if label == "despedida":
            return "Até a próxima! Foi um prazer ajudar."
        if label == "agradecimento":
            return "De nada! Se quiser, posso resolver mais alguma coisa."
        if label == "identidade":
            return persona.SYSTEM_IDENTITY
        if label == "capacidade":
            return "Eu consigo: " + "; ".join(persona.CAPABILITIES) + "."
        if label == "elogio":
            return "Obrigado! Cada resposta numérica minha passa por verificação dupla."
        return ("Me diga o que você precisa: uma conta, uma conversão de unidades, uma "
                "data, uma estatística ou um fato que eu deva consultar na memória.")

    def _prompt_perplexity(self, question: str) -> float:
        """Perplexidade teacher-forced da própria pergunta (medida de domínio)."""
        ids = [USER] + self.tokenizer.encode(question) + [BOT]
        if len(ids) < 3:
            return 1e9
        x = np.array([ids[:-1]])
        y = np.array([ids[1:]])
        _, loss = self.model.forward(x, y)
        return float(np.exp(loss)) if loss is not None else 1e9

    def _generate(self, question: str, temperature: float, top_p: float,
                  max_tokens: int):
        """Geração por amostragem top-p; corta no fim da primeira frase."""
        prompt = [USER] + self.tokenizer.encode(question) + [BOT]
        gen = self._sampler.generate(prompt, max_new_tokens=max_tokens,
                                     temperature=max(0.35, temperature), top_p=top_p,
                                     top_k=40, stop_ids=(EOS,))
        text = self._trim_sentence(gen.text.strip())
        if len(text.split()) < 3:
            text = persona.UNKNOWN_REPLY
        else:
            text = (f"{text}\n\n_Resposta gerada pelo transformer local "
                    f"(perplexidade {gen.perplexity:.2f}, "
                    f"entropia média {gen.mean_entropy:.2f} nats)._")
        return gen, text

    @staticmethod
    def _trim_sentence(text: str) -> str:
        """Corta a geração no primeiro ponto final depois de 6 palavras."""
        words = text.split()
        if len(words) <= 6:
            return text
        out = []
        for w in words:
            out.append(w)
            if len(out) >= 6 and w.endswith((".", "!", "?")):
                break
        return " ".join(out)

    def _finish(self, text: str, route: str, confidence: float, question: str,
                intent, t0: float, solution: Optional[Solution] = None,
                retrieval=None, generation=None, answer_value=None,
                extra: Optional[Dict[str, Any]] = None,
                reasoning_steps: Optional[List[str]] = None,
                reasoning_method: Optional[str] = None) -> Answer:
        diag: Dict[str, Any] = {
            "intent": {
                "label": intent.label,
                "prob": round(intent.prob, 4),
                "entropy": round(intent.entropy, 4),
                "top": [{"label": k, "p": round(v, 4)}
                        for k, v in list(intent.distribution.items())[:5]],
            },
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
            "question": question,
        }
        if reasoning_steps is not None:
            diag["reasoning"] = {
                "intent": "fato",
                "method": reasoning_method or "consulta estruturada",
                "verified": True,
                "steps": reasoning_steps,
                "value": answer_value,
            }
        if solution is not None:
            diag["reasoning"] = {
                "intent": solution.intent,
                "method": solution.method,
                "verified": solution.verified,
                "steps": solution.steps,
                "value": solution.display,
            }
        if retrieval is not None:
            docs, probs, info = retrieval
            diag["retrieval"] = {
                "posterior_entropy": round(float(info.get("posterior_entropy", 0.0)), 4),
                "best_raw": round(float(info.get("best_raw", 0.0)), 4),
                "documents": [{"id": d.id, "topic": d.topic, "question": d.question,
                               "p": round(float(p), 4)}
                              for d, p in zip(docs, probs)],
            }
        if generation is not None:
            diag["generation"] = {
                "mean_logprob": round(generation.mean_logprob, 4),
                "perplexity": round(generation.perplexity, 3),
                "mean_entropy": round(generation.mean_entropy, 4),
                "tokens": generation.token_trace[:8],
                "n_tokens": len(generation.tokens),
                "stop_reason": generation.stop_reason,
            }
        if extra:
            diag.update(extra)
        # incerteza combinada (heurística calibrada)
        diag["confidence"] = round(confidence, 4)
        return Answer(text=text, route=route, confidence=confidence,
                      diagnostics=diag, answer_value=answer_value)

    # ----------------------------------------------------------- utilidades
    def stats(self) -> dict:
        m = dict(self.metrics)
        m.pop("loss_history", None)
        return {
            "name": persona.NAME,
            "version": "1.0.0",
            "params": self.model.num_params if self._model else None,
            "vocab": len(self.tokenizer) if self._tokenizer else None,
            "knowledge_docs": self.kb.size(),
            "fact_entities": self.facts.size(),
            "fact_total": self.facts.n_facts(),
            "fact_docs": len(self._fact_docs),
            "heldout_docs": self.heldout.size(),
            "memory_total": self.memory.size(),
            "intents": len(self.intent.classes),
            "training": m,
        }
