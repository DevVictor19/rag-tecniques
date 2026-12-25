.PHONY: help venv install dev run test lint format clean \
        experiment experiments \
        start-qdrant stop-qdrant start-langfuse stop-langfuse \
        infra-up infra-down

PYTHON := python
VENV := .venv
BIN := $(VENV)/bin
PIP := $(BIN)/python -m pip

EXPERIMENTS_DIR := experiments

.DEFAULT_GOAL := help

# Help

help:
	@echo "Available commands:"
	@echo ""
	@echo "Python:"
	@echo "  make venv                    - Create virtual environment"
	@echo "  make install                 - Install dependencies"
	@echo "  make dev                     - Install development dependencies"
	@echo "  make run                     - Run application"
	@echo "  make test                    - Run tests"
	@echo "  make lint                    - Run lint"
	@echo "  make format                  - Format code"
	@echo "  make clean                   - Remove virtual environment and cache"
	@echo "  make experiment NAME=<name>  - Run a specific experiment"
	@echo "  make experiments             - Run all experiments"
	@echo ""
	@echo "Infrastructure:"
	@echo "  make start-qdrant            - Start Qdrant"
	@echo "  make stop-qdrant             - Stop Qdrant"
	@echo "  make start-langfuse          - Start Langfuse"
	@echo "  make stop-langfuse           - Stop Langfuse"
	@echo "  make infra-up                - Start all infrastructure"
	@echo "  make infra-down              - Stop all infrastructure"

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

# Experiments

experiment:
	@if [ -z "$(NAME)" ]; then \
		echo "Usage: make experiment NAME=naive_rag_experiment"; \
		exit 1; \
	fi
	$(BIN)/python -m $(EXPERIMENTS_DIR).$(NAME)

experiments:
	@for file in $(EXPERIMENTS_DIR)/*_experiment.py; do \
		[ -f "$$file" ] || continue; \
		module=$$(basename "$$file" .py); \
		echo ""; \
		echo "Running experiment: $$module"; \
		$(BIN)/python -m $(EXPERIMENTS_DIR).$$module || exit 1; \
	done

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
