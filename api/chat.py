"""Função serverless do Vercel — POST /api/chat — pergunta ao motor e devolve resposta + traço cognitivo.

O runtime Python do Vercel aceita uma classe `handler` que herde de
BaseHTTPRequestHandler. Reaproveitamos o mesmo `Handler` do servidor local:
a lógica de rotas vive em app/server.py::respond(), sem duplicação.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.server import Handler as handler  # noqa: E402,F401
