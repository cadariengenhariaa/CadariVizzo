# Comandos do projeto Cadari Vizzo.
#
# No Windows, cada alvo chama o .bat equivalente de scripts\, que é a
# referência. Em Linux ou WSL, os comandos rodam direto com o .venv.
#
#   make executar      abre o programa a partir do código
#   make testar        roda os testes automáticos
#   make cobertura     testes + relatório em docs/gerado/cobertura
#   make executavel    gera o executável, o .zip da versão e o instalador em dist/
#   make limpar        apaga build/, dist/, docs/gerado/ e caches

.PHONY: all executar testar cobertura executavel limpar

all: testar

ifeq ($(OS),Windows_NT)

SHELL := cmd.exe
.SHELLFLAGS := /c

executar:
	scripts\executar.bat
testar:
	scripts\testar.bat
cobertura:
	scripts\cobertura.bat
executavel:
	scripts\gerar_executavel.bat
limpar:
	scripts\limpar.bat

else

PY := .venv/bin/python
export PYTHONPATH := src

$(PY): requirements.txt requirements-dev.txt
	python3 -m venv .venv
	$(PY) -m pip install --disable-pip-version-check -q -r requirements-dev.txt
	@touch $(PY)

executar: $(PY)
	$(PY) -m cadari_vizzo

testar: $(PY)
	$(PY) -m pytest -q

cobertura: $(PY)
	$(PY) -m coverage run --source=src -m pytest -q
	$(PY) -m coverage report
	$(PY) -m coverage html -d docs/gerado/cobertura
	@echo "Relatório em docs/gerado/cobertura/index.html"

executavel: $(PY)
	$(PY) -m PyInstaller --noconfirm --clean --distpath dist --workpath build scripts/CadariVizzo.spec

limpar:
	rm -rf build dist docs/gerado .coverage
	find src tests -name __pycache__ -type d -prune -exec rm -rf {} +

endif
