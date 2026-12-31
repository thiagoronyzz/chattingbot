"""Núcleo HTTP do NEXUS, compartilhado por três alvos de execução.

A mesma lógica de rotas é exposta de três formas:

  * `Handler`    – classe BaseHTTPRequestHandler (servidor local e Vercel)
  * `wsgi_app`   – adaptador WSGI (Railway, Render, Gunicorn, Vercel-ASGI/WSGI)
  * `respond()`  – função pura `(método, caminho, corpo) -> (status, tipo, bytes)`

Isso permite rodar o mesmo código localmente (`python -m app.server`), numa
função serverless (`api/chat.py`, `api/stats.py`, `api/health.py`) ou num host
de containers, sem duplicar regra de negócio.

Rotas:
    GET  /              interface (public/index.html)
    GET  /static/*      assets (public/static/*)
    GET  /api/health    status rápido
    GET  /api/stats     ficha técnica do modelo
    POST /api/chat      {"message": "...", "temperature": 0.7, ...}
"""
from __future__ import annotations

import json
import mimetypes
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Tuple
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nexus.agent import Nexus  # noqa: E402

PUBLIC = ROOT / "public"
_AGENT: Nexus | None = None
_LOCK = threading.Lock()

JSON = "application/json; charset=utf-8"


# --------------------------------------------------------------------------- #
# Motor (carregado sob demanda — /api/health responde sem tocar no modelo)
# --------------------------------------------------------------------------- #
def get_agent() -> Nexus:
    global _AGENT
    if _AGENT is None:
        t0 = time.time()
        _AGENT = Nexus()
        print(f"[nexus] motor carregado em {time.time() - t0:.1f}s "
              f"({_AGENT.model.num_params:,} parâmetros)", flush=True)
    return _AGENT


# --------------------------------------------------------------------------- #
# Respostas
# --------------------------------------------------------------------------- #
def _json(payload, status: int = 200) -> Tuple[int, str, bytes]:
    return status, JSON, json.dumps(payload, ensure_ascii=False).encode("utf-8")


def _error(message: str, status: int) -> Tuple[int, str, bytes]:
    return _json({"error": message}, status)


def _file(path: Path) -> Tuple[int, str, bytes]:
    if not path.exists() or not path.is_file():
        return _error("arquivo não encontrado", 404)
    ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    if ctype.startswith("text/") or ctype in ("application/javascript",):
        ctype += "; charset=utf-8"
    return 200, ctype, path.read_bytes()


def _static(path: str, prefix: str = "/static/") -> Tuple[int, str, bytes]:
    """Serve arquivos de public/ barrando path traversal."""
    rel = path[len(prefix):]
    target = (PUBLIC / "static" / rel).resolve()
    base = (PUBLIC / "static").resolve()
    if base not in target.parents and target != base:
        return _error("fora do diretório", 403)
    return _file(target)


# --------------------------------------------------------------------------- #
# /api/chat
# --------------------------------------------------------------------------- #
def api_chat(body: bytes) -> Tuple[int, str, bytes]:
    try:
        payload = json.loads(body or b"{}")
        if not isinstance(payload, dict):
            raise ValueError
    except (ValueError, json.JSONDecodeError):
        return _error("JSON inválido", 400)

    message = str(payload.get("message", ""))[:2000]
    if not message.strip():
        return _error("mensagem vazia", 400)
    try:
        temperature = float(payload.get("temperature", 0.7) or 0.7)
        top_p = float(payload.get("top_p", 0.92) or 0.92)
        max_tokens = int(payload.get("max_tokens", 48) or 48)
    except (TypeError, ValueError):
        return _error("parâmetros de decodificação inválidos", 400)

    try:
        with _LOCK:
            answer = get_agent().ask(message, temperature=temperature,
                                     top_p=top_p, max_tokens=max_tokens)
        return _json(answer.to_dict())
    except Exception as exc:                    # pragma: no cover
        import traceback
        traceback.print_exc()
        return _error(f"falha interna: {exc}", 500)


def api_stats() -> Tuple[int, str, bytes]:
    try:
        return _json(get_agent().stats())
    except Exception as exc:                    # pragma: no cover
        return _error(str(exc), 500)


# --------------------------------------------------------------------------- #
# Roteador puro — usado pelo servidor local e pelas funções serverless
# --------------------------------------------------------------------------- #
def respond(method: str, target: str, body: bytes = b"") -> Tuple[int, str, bytes]:
    path = urlparse(target).path or "/"
    method = (method or "GET").upper()

    if method == "OPTIONS":
        return 204, "text/plain; charset=utf-8", b""
    if method in ("GET", "HEAD"):
        if path in ("/", "/index.html"):
            return _file(PUBLIC / "index.html")
        if path.startswith("/static/"):
            return _static(path)
        if path == "/api/health":
            return _json({"status": "ok", "time": time.time(),
                          "model_loaded": _AGENT is not None,
                          "platform": "vercel" if os.environ.get("VERCEL") else "local"})
        if path == "/api/stats":
            return api_stats()
        if path == "/api/chat":
            # Atalho somente-leitura para testes manuais no navegador/curl:
            # GET /api/chat?message=...&temperature=0.7&top_p=0.92&max_tokens=48
            query = {k: v[0] for k, v in parse_qs(urlparse(target).query).items() if v}
            if not str(query.get("message", "")).strip():
                return _error("informe ?message=... (ou use POST com JSON)", 400)
            return api_chat(json.dumps(query, ensure_ascii=False).encode("utf-8"))
        if path == "/favicon.ico":
            return 204, "text/plain; charset=utf-8", b""
        return _error("não encontrado", 404)
    if method == "POST":
        if path == "/api/chat":
            return api_chat(body)
        return _error("não encontrado", 404)
    return _error("método não permitido", 405)


# --------------------------------------------------------------------------- #
# 1) Servidor local (stdlib)
# --------------------------------------------------------------------------- #
class Handler(BaseHTTPRequestHandler):
    server_version = "NexusHTTP/1.1"
    protocol_version = "HTTP/1.1"

    def _emit(self, status: int, ctype: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD" and body:
            self.wfile.write(body)

    def _handle(self, method: str) -> None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length) if length else b""
        try:
            status, ctype, payload = respond(method, self.path, body)
        except Exception as exc:                # pragma: no cover
            import traceback
            traceback.print_exc()
            status, ctype, payload = _error(f"falha interna: {exc}", 500)
        self._emit(status, ctype, payload)

    def do_GET(self) -> None:
        self._handle("GET")

    def do_HEAD(self) -> None:
        self._handle("HEAD")

    def do_POST(self) -> None:
        self._handle("POST")

    def do_OPTIONS(self) -> None:
        self._emit(*respond("OPTIONS", self.path))

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[http] " + (fmt % args) + "\n")


# --------------------------------------------------------------------------- #
# 2) Adaptador WSGI (Railway/Render/Gunicorn/Vercel-WSGI)
# --------------------------------------------------------------------------- #
def wsgi_app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    target = environ.get("PATH_INFO", "/") or "/"
    if environ.get("QUERY_STRING"):
        target += "?" + environ["QUERY_STRING"]
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    body = environ["wsgi.input"].read(length) if length else b""

    status, ctype, payload = respond(method, target, body)
    start_response(f"{status} {_reason(status)}",
                   [("Content-Type", ctype),
                    ("Content-Length", str(len(payload))),
                    ("Access-Control-Allow-Origin", "*"),
                    ("Access-Control-Allow-Headers", "Content-Type"),
                    ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
                    ("Cache-Control", "no-store")])
    return [payload]


_REASONS = {200: "OK", 204: "No Content", 400: "Bad Request", 403: "Forbidden",
            404: "Not Found", 405: "Method Not Allowed", 500: "Internal Server Error"}


def _reason(status: int) -> str:
    return _REASONS.get(status, "OK")


# --------------------------------------------------------------------------- #
# 3) Execução local
# --------------------------------------------------------------------------- #
def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    host = os.environ.get("HOST", "0.0.0.0")
    print("[nexus] carregando motor...", flush=True)
    get_agent()
    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.daemon_threads = True
    print(f"[nexus] servindo em http://{host}:{port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[nexus] encerrando")


if __name__ == "__main__":
    main()
