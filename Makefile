
.PHONY: help venv install dev run test lint format clean

PYTHON := python
VENV := .venv
BIN := $(VENV)/bin
PIP := $(BIN)/python -m pip

help:
	@echo "Available commands:"
	@echo "  make venv      - Create virtual environment"
	@echo "  make install   - Install dependencies"
	@echo "  make dev       - Install development dependencies"
	@echo "  make run       - Run application"
	@echo "  make test      - Run tests"
	@echo "  make lint      - Run lint"
	@echo "  make format    - Format code"
	@echo "  make clean     - Remove virtual environment and cache"

venv:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip

install: venv
	$(PIP) install -e .

dev: venv
	$(PIP) install -e ".[dev]"

run:
	$(BIN)/uvicorn app.main:app --reload

test:
	$(BIN)/pytest -v

lint:
	$(BIN)/ruff check .

format:
	$(BIN)/ruff format .

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
