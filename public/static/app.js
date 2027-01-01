/* NEXUS — cliente de chat com visualização do traço cognitivo */
const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("input");
const formEl = document.getElementById("composer");
const sendEl = document.getElementById("send");
const clearEl = document.getElementById("clear");
const statusEl = document.getElementById("status");
const inspectorBody = document.getElementById("inspector-body");
const inspectorHint = document.getElementById("inspector-hint");

const tempEl = document.getElementById("temperature");
const topPEl = document.getElementById("top-p");
const tempVal = document.getElementById("t-val");
const topPVal = document.getElementById("p-val");

tempEl.addEventListener("input", () => (tempVal.textContent = Number(tempEl.value).toFixed(2)));
topPEl.addEventListener("input", () => (topPVal.textContent = Number(topPEl.value).toFixed(2)));

/* ------------------------------------------------------------- markdown-lite */
function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function renderMarkdown(text) {
  const lines = escapeHtml(text).split("\n");
  let html = "";
  let list = null;
  const closeList = () => { if (list) { html += `</${list}>`; list = null; } };

  for (const raw of lines) {
    const line = raw.trimEnd();
    if (!line.trim()) { closeList(); continue; }
    const ol = line.match(/^\s*(\d+)\.\s+(.*)$/);
    const ul = line.match(/^\s*[-*]\s+(.*)$/);
    const inline = (s) => s
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/(^|\s)_([^_]+)_/g, "$1<em>$2</em>");
    if (ol) {
      if (list !== "ol") { closeList(); html += "<ol>"; list = "ol"; }
      html += `<li>${inline(ol[2])}</li>`;
    } else if (ul) {
      if (list !== "ul") { closeList(); html += "<ul>"; list = "ul"; }
      html += `<li>${inline(ul[1])}</li>`;
    } else {
      closeList();
      html += `<p>${inline(line)}</p>`;
    }
  }
  closeList();
  return html;
}

/* ------------------------------------------------------------------- helpers */
function fmt(n) {
  if (n === null || n === undefined) return "—";
  return Number(n).toLocaleString("pt-BR");
}

function addMessage(role, text, meta) {
  const wrap = document.createElement("div");
  wrap.className = `msg ${role}`;
  const avatar = document.createElement("div");
  avatar.className = `avatar ${role}`;
  avatar.textContent = role === "user" ? "EU" : "N";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = role === "user" ? `<p>${escapeHtml(text)}</p>` : renderMarkdown(text);
  if (meta) bubble.appendChild(meta);
  wrap.append(avatar, bubble);
  messagesEl.appendChild(wrap);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return wrap;
}

function tag(text, cls = "") {
  const s = document.createElement("span");
  s.className = `tag ${cls}`;
  s.textContent = text;
  return s;
}

function bar(label, value, cls = "") {
  const pct = Math.max(0, Math.min(1, value)) * 100;
  return `<div class="bar-row">
      <div class="bar-label"><span>${label}</span><span>${(value * 100).toFixed(1)}%</span></div>
      <div class="bar ${cls}"><i style="width:${pct}%"></i></div>
    </div>`;
}

/* --------------------------------------------------------------- inspetor */
function renderInspector(d) {
  if (!d) return;
  inspectorHint.style.display = "none";
  const parts = [];
  const intent = d.intent || {};
  parts.push(`<div class="section-title">Roteador (softmax)</div>`);
  (intent.top || []).forEach((t, i) =>
    parts.push(bar(t.label, t.p, i === 0 ? "" : "muted"))
  );
  parts.push(`<div class="mono">entropia H = ${(intent.entropy ?? 0).toFixed(3)} nats · rota: <b>${d.route || "—"}</b></div>`);

  if (d.reasoning) {
    parts.push(`<div class="section-title">Derivação simbólica</div>`);
    parts.push(`<ol class="steps">${d.reasoning.steps.map((s) => `<li>${escapeHtml(s)}</li>`).join("")}</ol>`);
    parts.push(`<div class="mono">${escapeHtml(d.reasoning.method)} · verificação independente: <b>${d.reasoning.verified ? "ok" : "não"}</b></div>`);
  }

  if (d.retrieval && d.retrieval.documents && d.retrieval.documents.length) {
    parts.push(`<div class="section-title">Memória (posterior P(d|q))</div>`);
    d.retrieval.documents.slice(0, 4).forEach((doc, i) =>
      parts.push(bar(`${doc.topic}: ${doc.question.slice(0, 34)}${doc.question.length > 34 ? "…" : ""}`, doc.p, i === 0 ? "" : "muted"))
    );
    parts.push(`<div class="mono">entropia da posterior H = ${(d.retrieval.posterior_entropy ?? 0).toFixed(3)} nats · score bruto = ${(d.retrieval.best_raw ?? 0).toFixed(2)}</div>`);
  }

  if (d.generation) {
    const g = d.generation;
    parts.push(`<div class="section-title">Decodificação do transformer</div>`);
    parts.push(`<div class="mono">perplexidade ${g.perplexity.toFixed(2)} · log-prob médio ${g.mean_logprob.toFixed(3)} · entropia ${g.mean_entropy.toFixed(3)} · ${g.n_tokens} tokens (${g.stop_reason})</div>`);
    const toks = (g.tokens || []).slice(0, 4).flatMap((step) => step.top.slice(0, 3).map((t) => `<span class="token">${escapeHtml(t.token)} <b>${(t.p * 100).toFixed(0)}%</b></span>`));
    if (toks.length) parts.push(`<div class="token-cloud" style="margin-top:8px">${toks.join("")}</div>`);
  }

  parts.push(`<div class="section-title">Confiança final</div>`);
  parts.push(bar("confiança", d.confidence ?? 0));
  parts.push(`<div class="mono">latência ${(d.latency_ms ?? 0).toFixed(1)} ms</div>`);

  inspectorBody.innerHTML = parts.join("");
}

/* -------------------------------------------------------------------- chat */
async function ask(text) {
  addMessage("user", text);
  const loading = addMessage("bot", "");
  loading.querySelector(".bubble").innerHTML =
    `<div class="typing"><i></i><i></i><i></i></div>`;
  sendEl.disabled = true;
  const t0 = performance.now();
  try {
    const params = {
      message: text,
      temperature: Number(tempEl.value),
      top_p: Number(topPEl.value),
      max_tokens: 48,
    };
    let res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(params),
    });
    if (!res.ok) {
      // 2ª via: se a função recusar o corpo JSON (proxy/host que não repassa
      // POST), a mesma pergunta vai por GET na query string.
      const qs = new URLSearchParams(params);
      res = await fetch(`/api/chat?${qs}`);
    }
    const data = await res.json();
    const elapsed = ((performance.now() - t0) / 1000).toFixed(2);
    loading.remove();
    if (data.error) {
      addMessage("bot", `**Erro:** ${data.error}`);
      return;
    }
    const meta = document.createElement("div");
    meta.className = "meta";
    meta.appendChild(tag(data.route));
    meta.appendChild(tag(`confiança ${(data.confidence * 100).toFixed(0)}%`,
      data.confidence > 0.8 ? "ok" : "warn"));
    meta.appendChild(tag(`${data.diagnostics?.latency_ms ?? elapsed * 1000} ms`));
    if (data.diagnostics?.reasoning) {
      meta.appendChild(tag(data.diagnostics.reasoning.verified ? "verificado" : "não verificado",
        data.diagnostics.reasoning.verified ? "ok" : "warn"));
    }
    addMessage("bot", data.text, meta);
    renderInspector(data.diagnostics);
  } catch (err) {
    loading.remove();
    addMessage("bot", `**Falha de conexão:** ${err.message}`);
  } finally {
    sendEl.disabled = false;
    inputEl.focus();
  }
}

formEl.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text) return;
  inputEl.value = "";
  inputEl.style.height = "auto";
  ask(text);
});

inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    formEl.requestSubmit();
  }
});
inputEl.addEventListener("input", () => {
  inputEl.style.height = "auto";
  inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + "px";
});

clearEl.addEventListener("click", () => {
  messagesEl.innerHTML = "";
  inspectorBody.innerHTML = "";
  inspectorHint.style.display = "block";
  inputEl.focus();
});

document.querySelectorAll(".suggestions button").forEach((b) =>
  b.addEventListener("click", () => ask(b.dataset.q))
);

/* ------------------------------------------------------------------ status */
async function loadStats() {
  try {
    const res = await fetch("/api/stats");
    const s = await res.json();
    const tr = s.training || {};
    document.getElementById("s-model").textContent = `transformer ${tr.model_config?.n_layers ?? "?"}L/${tr.model_config?.d_model ?? "?"}d/${tr.model_config?.n_heads ?? "?"}h`;
    document.getElementById("s-params").textContent = fmt(s.params);
    document.getElementById("s-vocab").textContent = fmt(s.vocab);
    document.getElementById("s-ppl").textContent = tr.val_perplexity ? tr.val_perplexity.toFixed(2) : "—";
    document.getElementById("s-docs").textContent = `${s.knowledge_docs} + ${s.heldout_docs}`;
    if (s.fact_entities) {
      document.getElementById("s-facts").textContent =
        `${fmt(s.fact_entities)} ent. / ${fmt(s.fact_total)} fatos`;
    }
    document.getElementById("s-intent").textContent = tr.intent_cv_accuracy
      ? `${(tr.intent_cv_accuracy * 100).toFixed(1)}%` : "—";
    statusEl.textContent = `online · ${s.intents} intenções · ${fmt(s.params)} parâmetros`;
  } catch (e) {
    statusEl.textContent = "motor indisponível";
  }
}

loadStats();
inputEl.focus();
