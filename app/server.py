"""Servidor HTTP do NEXUS (biblioteca padrão, sem dependências externas).

Rotas:
    GET  /              interface de chat
    GET  /static/*      assets
    GET  /api/health    status rápido
    GET  /api/stats     ficha técnica do modelo
    POST /api/chat      {"message": "...", "temperature": 0.7, ...}

Escuta em 0.0.0.0:$PORT (padrão 8000) e não faz checagem de Origin/Host, para
funcionar atrás de proxies e previews (https://<porta>-<sandbox>.e2b.app).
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
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nexus.agent import Nexus  # noqa: E402

STATIC = Path(__file__).resolve().parent / "static"
_AGENT: Nexus | None = None
_LOCK = threading.Lock()


def get_agent() -> Nexus:
    global _AGENT
    if _AGENT is None:
        t0 = time.time()
        _AGENT = Nexus()
        print(f"[nexus] motor carregado em {time.time() - t0:.1f}s "
              f"({_AGENT.model.num_params:,} parâmetros)", flush=True)
    return _AGENT


class Handler(BaseHTTPRequestHandler):
    server_version = "NexusHTTP/1.0"
    protocol_version = "HTTP/1.1"

    # ------------------------------------------------------------- utilidades
    def _send(self, code: int, body: bytes, ctype: str = "application/json",
              extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def log_message(self, fmt: str, *args) -> None:      # log enxuto
        sys.stderr.write("[http] " + (fmt % args) + "\n")

    # ------------------------------------------------------------------ rotas
    def do_OPTIONS(self) -> None:
        self._send(204, b"")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            return self._file(STATIC / "index.html")
        if path.startswith("/static/"):
            rel = path[len("/static/"):]
            target = (STATIC / rel).resolve()
            if STATIC.resolve() not in target.parents and target != STATIC.resolve():
                return self._json({"error": "fora do diretório"}, 403)
            return self._file(target)
        if path == "/api/health":
            return self._json({"status": "ok", "time": time.time()})
        if path == "/api/stats":
            try:
                return self._json(get_agent().stats())
            except Exception as exc:            # pragma: no cover
                return self._json({"error": str(exc)}, 500)
        if path == "/favicon.ico":
            return self._send(204, b"")
        return self._json({"error": "não encontrado"}, 404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/api/chat":
            return self._json({"error": "não encontrado"}, 404)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._json({"error": "JSON inválido"}, 400)

        message = str(payload.get("message", ""))[:2000]
        temperature = float(payload.get("temperature", 0.7) or 0.7)
        top_p = float(payload.get("top_p", 0.92) or 0.92)
        max_tokens = int(payload.get("max_tokens", 48) or 48)
        if not message.strip():
            return self._json({"error": "mensagem vazia"}, 400)

        try:
            with _LOCK:
                answer = get_agent().ask(message, temperature=temperature,
                                         top_p=top_p, max_tokens=max_tokens)
            return self._json(answer.to_dict())
        except Exception as exc:                # pragma: no cover
            import traceback
            traceback.print_exc()
            return self._json({"error": f"falha interna: {exc}"}, 500)

    # ---------------------------------------------------------------- arquivos
    def _file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            return self._json({"error": "arquivo não encontrado"}, 404)
        ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript",):
            ctype += "; charset=utf-8"
        self._send(200, path.read_bytes(), ctype)


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    host = os.environ.get("HOST", "0.0.0.0")
    print(f"[nexus] carregando motor...", flush=True)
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
