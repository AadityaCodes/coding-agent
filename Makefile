# Isolated local execution + dependency mapping for vendored TradingAgents.
# The harness itself is stdlib-only; these targets manage an isolated venv and
# run the quality gates.

VENV := .venv
PY   := $(VENV)/bin/python
PIP  := $(VENV)/bin/pip

.PHONY: help setup setup-framework depmap preflight test lint typecheck check clean

help:
	@echo "Targets:"
	@echo "  setup            Create isolated venv + install harness dev tooling"
	@echo "  setup-framework  Install the vendored TradingAgents into the venv (heavy)"
	@echo "  depmap           Print the vendored dependency map"
	@echo "  preflight        Verify the environment is safe/isolated (non-zero if not)"
	@echo "  test lint typecheck check   Quality gates"

$(PY):
	python3 -m venv $(VENV)

setup: $(PY)
	$(PIP) install -q -e ".[dev]"

# Optional: install the full framework (pulls heavy deps + LLM/data SDKs).
# Keep it separate so the harness stays testable without these.
setup-framework: $(PY)
	$(PIP) install -q -e vendor/TradingAgents

depmap:
	python3 -m harness depmap

# Loads .env.local if present, then refuses to continue on an unsafe env.
preflight:
	@set -a; [ -f .env.local ] && . ./.env.local; set +a; python3 -m harness preflight

test:
	python3 -m pytest -q

lint:
	ruff check harness tests

typecheck:
	mypy

check: lint typecheck test

clean:
	rm -rf $(VENV) .pytest_cache .mypy_cache .ruff_cache
	find . -path ./vendor -prune -o -name __pycache__ -exec rm -rf {} +
