PYTHON ?= python
PIP ?= pip

.PHONY: install dev lint test run migrate

install:
	$(PIP) install -e .

dev:
	$(PIP) install -e ".[dev]"

lint:
	ruff check app tests
	mypy app

test:
	pytest -q

run:
	uvicorn app.main:app --reload

migrate:
	alembic upgrade head
