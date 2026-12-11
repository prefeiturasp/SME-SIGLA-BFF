# Makefile para o projeto SME-SIGLA-BFF

.PHONY: help install runserver test coverage lint format clean docs

help:
	@echo "Comandos disponíveis:"
	@echo "  make install    - Instala dependências"
	@echo "  make runserver  - Inicia o servidor de desenvolvimento"
	@echo "  make test       - Executa todos os testes"
	@echo "  make coverage   - Executa testes com relatório de cobertura"
	@echo "  make lint       - Verifica conformidade PEP 8"
	@echo "  make format     - Formata o código"
	@echo "  make docs       - Gera documentação HTML (Sphinx)"
	@echo "  make clean      - Remove arquivos temporários"

install:
	pip install -r requirements/local.txt

runserver:
	python manage.py runserver

test:
	pytest

coverage:
	pytest --cov=apps --cov-report=term-missing --cov-report=html

lint:
	ruff check .
	ruff format --check --diff .

format:
	ruff check --fix .
	ruff format .

docs:
	@echo "Gerando documentação Sphinx..."
	sphinx-build -b html docs/ docs/_build/html

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache/ .coverage htmlcov/ db.sqlite3 docs/_build/
