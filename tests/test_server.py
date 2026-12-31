"""Testes do servidor: função pura, socket HTTP, WSGI e modo serverless (Vercel).

Rode com:  python tests/test_server.py
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import threading
import unittest
from urllib.parse import quote
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app.server as srv
from app.server import Handler, respond, wsgi_app


def _serve(handler_cls, port: int) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer(("127.0.0.1", port), handler_cls)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def _http(url: str, data: dict | None = None) -> tuple[int, str]:
    req = urllib.request.Request(url, method="POST" if data else "GET")
    body = None
    if data:
        body = json.dumps(data).encode()
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, body, timeout=60) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:                # 4xx/5xx
        return e.code, e.read().decode("utf-8", "replace")


class TestRespond(unittest.TestCase):
    """Função pura — é ela que as funções do Vercel chamam."""

    def test_health(self):
        status, ctype, body = respond("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertIn("application/json", ctype)
        self.assertEqual(json.loads(body)["status"], "ok")

    def test_options(self):
        status, _, _ = respond("OPTIONS", "/api/chat")
        self.assertEqual(status, 204)

    def test_404_and_405(self):
        self.assertEqual(respond("GET", "/api/inexistente")[0], 404)
        self.assertEqual(respond("DELETE", "/api/chat")[0], 405)

    def test_chat_bad_payloads(self):
        self.assertEqual(respond("POST", "/api/chat", b"{quebrado")[0], 400)
        self.assertEqual(respond("POST", "/api/chat",
                                 json.dumps({"message": "  "}).encode())[0], 400)

    def test_chat_answer(self):
        payload = json.dumps({"message": "Quanto é 18% de 3450?"}).encode()
        status, ctype, body = respond("POST", "/api/chat", payload)
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["route"], "raciocínio simbólico")
        self.assertIn("621", data["text"])

    def test_chat_via_get_query(self):
        """Atalho GET: mesma resposta do POST, sem corpo JSON."""
        status, _, body = respond(
            "GET", "/api/chat?message=" + quote("Quanto é 18% de 3450?"))
        self.assertEqual(status, 200)
        self.assertIn("621", json.loads(body)["text"])
        self.assertEqual(respond("GET", "/api/chat")[0], 400)
        self.assertEqual(respond("GET", "/api/chat?message=")[0], 400)

    def test_static_and_index(self):
        status, ctype, body = respond("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn(b"NEXUS", body)

        status, ctype, body = respond("GET", "/static/app.js")
        self.assertEqual(status, 200)
        # o mapeamento varia entre plataformas (text/javascript é o padrão atual)
        self.assertTrue(ctype.startswith(("application/javascript", "text/javascript")),
                        ctype)

    def test_path_traversal_blocked(self):
        status, _, _ = respond("GET", "/static/../../etc/passwd")
        self.assertIn(status, (403, 404))

    def test_stats(self):
        status, _, body = respond("GET", "/api/stats")
        self.assertEqual(status, 200)
        self.assertGreater(json.loads(body)["params"], 100_000)


class TestSocketServer(unittest.TestCase):
    """Servidor local de verdade, via socket."""

    @classmethod
    def setUpClass(cls):
        cls.httpd = _serve(Handler, 8741)

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_index_and_chat(self):
        self.assertEqual(_http("http://127.0.0.1:8741/")[0], 200)
        status, body = _http("http://127.0.0.1:8741/api/chat",
                             {"message": "Qual a média de 4, 8, 15, 16, 23, 42?"})
        self.assertEqual(status, 200)
        self.assertIn("18", body)


class TestVercelEntries(unittest.TestCase):
    """Cada arquivo em api/ precisa expor `handler` (contrato do runtime)."""

    def test_entries_expose_handler(self):
        sys.path.insert(0, str(ROOT / "api"))
        for name in ("chat", "stats", "health"):
            mod = __import__(name)
            self.assertTrue(hasattr(mod, "handler"), name)
            self.assertTrue(issubclass(mod.handler, BaseHTTPRequestHandler), name)
            self.assertIn("do_POST" if name == "chat" else "do_GET",
                          dir(mod.handler))

    def test_vercel_handler_serves_chat(self):
        sys.path.insert(0, str(ROOT / "api"))
        import chat as chat_entry
        httpd = _serve(chat_entry.handler, 8742)
        try:
            status, body = _http("http://127.0.0.1:8742/api/chat",
                                 {"message": "Que horas serão 3h45 depois das 22h20?"})
            self.assertEqual(status, 200)
            self.assertIn("02:05", body)
        finally:
            httpd.shutdown()
            httpd.server_close()


class TestWSGI(unittest.TestCase):
    def test_wsgi_health_and_chat(self):
        def call(path, method="GET", body=b""):
            environ = {
                "REQUEST_METHOD": method,
                "PATH_INFO": path,
                "QUERY_STRING": "",
                "CONTENT_LENGTH": str(len(body)),
                "wsgi.input": io.BytesIO(body),
            }
            captured = {}

            def start_response(status, headers):
                captured["status"] = status
                captured["headers"] = dict(headers)

            payload = b"".join(wsgi_app(environ, start_response))
            return captured["status"], payload

        status, body = call("/api/health")
        self.assertTrue(status.startswith("200"))
        self.assertEqual(json.loads(body)["status"], "ok")

        status, body = call("/api/chat", "POST",
                            json.dumps({"message": "Quanto é 7 + 5 x 3?"}).encode())
        self.assertTrue(status.startswith("200"))
        self.assertIn("22", json.loads(body)["text"])


class TestServerlessGuard(unittest.TestCase):
    """Sem artefatos e com VERCEL=1 o sistema deve falhar rápido e explicar."""

    def test_clear_error_instead_of_training(self):
        code = (
            "import sys; sys.path.insert(0, r'%s')\n"
            "from nexus.agent import Nexus\n"
            "try:\n"
            "    Nexus()\n"
            "except RuntimeError as e:\n"
            "    print('GUARD_OK:', 'artifacts' in str(e) or 'Artefatos' in str(e))\n"
        ) % ROOT
        env = dict(os.environ,
                   VERCEL="1",
                   NEXUS_ARTIFACTS="/tmp/nexus_artefatos_inexistentes")
        out = subprocess.run([sys.executable, "-c", code], capture_output=True,
                             text=True, env=env, timeout=120)
        self.assertIn("GUARD_OK: True", out.stdout + out.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
