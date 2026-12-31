VENV := .venv
PY   := $(VENV)/bin/python

.PHONY: setup train serve test gauntlet clean

setup:
	python3 -m venv $(VENV) && $(VENV)/bin/pip install -r requirements.txt

train:            ## treina o transformer e o classificador (~90 s)
	$(PY) -m nexus.train

serve:            ## sobe a interface em http://localhost:8000
	$(PY) -m app.server

test:             ## 51 testes (gradientes, raciocínio, memória, agente)
	$(PY) tests/test_engine.py
	$(PY) tests/test_system.py

gauntlet:         ## prova final: 10 perguntas inéditas, reconstrói se errar
	$(PY) -m eval.gauntlet

clean:
	rm -rf artifacts && find . -name __pycache__ -type d -exec rm -rf {} +
