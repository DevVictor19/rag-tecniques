.PHONY: help venv install dev run test lint format clean \
        start-qdrant stop-qdrant start-langfuse stop-langfuse \
        infra-up infra-down

PYTHON := python
VENV := .venv
BIN := $(VENV)/bin
PIP := $(BIN)/python -m pip

.DEFAULT_GOAL := help

help:
	@echo "Available commands:"
	@echo ""
	@echo "Python:"
	@echo "  make venv           - Create virtual environment"
	@echo "  make install        - Install dependencies"
	@echo "  make dev            - Install development dependencies"
	@echo "  make run            - Run application"
	@echo "  make test           - Run tests"
	@echo "  make lint           - Run lint"
	@echo "  make format         - Format code"
	@echo "  make clean          - Remove virtual environment and cache"
	@echo ""
	@echo "Infrastructure:"
	@echo "  make start-qdrant   - Start Qdrant"
	@echo "  make stop-qdrant    - Stop Qdrant"
	@echo "  make start-langfuse - Start Langfuse"
	@echo "  make stop-langfuse  - Stop Langfuse"
	@echo "  make infra-up       - Start all infrastructure"
	@echo "  make infra-down     - Stop all infrastructure"

# Python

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
	$(BIN)/ruff check . --fix

format:
	$(BIN)/ruff format .

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Infrastructure

start-qdrant:
	docker compose up -d qdrant

stop-qdrant:
	docker compose stop qdrant

start-langfuse:
	bash scripts/start-langfuse.sh

stop-langfuse:
	cd langfuse && docker compose down

infra-up: start-qdrant start-langfuse

infra-down: stop-langfuse stop-qdrant
