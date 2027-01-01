VENV := .venv
PY   := $(VENV)/bin/python

.PHONY: setup data train serve test quiz report gauntlet deploy-preview deploy-prod clean

setup:
	python3 -m venv $(VENV) && $(VENV)/bin/pip install -r requirements.txt

data:             ## regenera a base de fatos e aplica os patches de correção
	@for f in tools/facts_*.py; do $(PY) $$f; done
	$(PY) tools/patch_fatos.py

train:            ## treina o transformer e o classificador (~9 min)
	$(PY) -m nexus.train

serve:            ## sobe a interface em http://localhost:8000
	$(PY) -m app.server

test:             ## 75 testes (gradientes, raciocínio, fatos, provas, servidor)
	$(PY) tests/test_engine.py
	$(PY) tests/test_system.py
	$(PY) tests/test_server.py

quiz:             ## prova de 30 perguntas factuais (rodada 03)
	$(PY) -m eval.quiz eval/quiz_sets/rodada03.json

report:           ## regenera docs/REPORT.md com as três rodadas de 30 perguntas
	$(PY) -m eval.report

gauntlet:         ## prova antiga: 10 perguntas de matemática, reconstrói se errar
	$(PY) -m eval.gauntlet

deploy-preview:   ## publica um preview no Vercel (requer vercel CLI)
	vercel

deploy-prod:      ## publica em produção no Vercel
	vercel --prod

clean:
	rm -rf artifacts && find . -name __pycache__ -type d -exec rm -rf {} +
