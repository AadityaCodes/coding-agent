# PLAN.md — Vertical Slices (checklist)

Each slice is test-first (NODE 3): write failing tests → confirm fail →
implement → tests+lint+typecheck green. Max 3 repair attempts per slice.
Each slice ≤ ~400 lines of diff.

- [x] **Slice 0 — Vendor & externalized state**
  - Clone TradingAgents into `vendor/TradingAgents/`, strip nested `.git`.
  - Freeze `GOAL.md`; write `DECISIONS.md`, `PLAN.md`.
  - AC covered: AC1 (vendoring).

- [x] **Slice 1 — Dependency map (`harness.depmap`)**
  - Tests: parse a fixture pyproject → correct runtime/dev/bedrock split;
    classify network class; equality against vendored pyproject runtime deps.
  - Impl: `harness/constants.py`, `harness/depmap.py`.
  - AC covered: AC2.

- [x] **Slice 2 — Safety guard (`harness.safety`)**
  - Tests: real cloud key → SafetyError; no keys → safe; local provider+
    localhost → safe; `HARNESS_ALLOW=offline` → safe; placeholder keys ignored.
  - Impl: `harness/safety.py`.
  - AC covered: AC3, AC4.

- [x] **Slice 3 — Preflight/depmap CLI (`harness.cli`, `__main__`)**
  - Tests: `preflight` exit codes (unsafe non-zero / safe zero); `--json`
    parseable; `depmap` prints all deps.
  - Impl: `harness/cli.py`, `harness/__main__.py`, `harness/__init__.py`.
  - AC covered: AC5.

- [x] **Slice 4 — Import isolation guarantee**
  - Test: importing every `harness.*` module pulls in no banned third-party
    module (requests/yfinance/langchain/langgraph/pandas...).
  - AC covered: AC6.

- [x] **Slice 5 — Local env + tooling + docs**
  - `.env.local.example`, `Makefile` (setup/depmap/preflight/test/lint/
    typecheck), `docs/LOCAL_SETUP.md`, `pyproject.toml` for harness dev tools.
  - Run full gates: `make test && make lint && make typecheck`.
  - AC covered: AC7 (and wires AC1–AC6 into `make`).

- [x] **NODE 4 — Code Critic + conventional commit + push**
