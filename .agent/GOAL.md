# GOAL.md — Immutable Contract (DRAFT — awaiting approval)

> Status: **DRAFT**. Frozen only after operator approval. Do not proceed to NODE 2 until approved.

## 1. Context

The repository `aadityacodes/coding-agent` is currently an empty Python
skeleton (only `README.md` and a Python `.gitignore`). There is **no existing
trading agent code**. The PROJECT TARGET — *"Configure local execution and
dependency mapping for the open-source trading agent repository, ensuring all
components run safely in an isolated local environment"* — is therefore
interpreted as: **scaffold a minimal, self-contained trading agent that runs
entirely locally in simulation/paper mode, with an explicit dependency map and
hard safety guarantees against any live/real-money or outbound network
activity.**

## 2. Problem Statement

Provide a reproducible local execution harness for a trading agent such that:
- All components run in an isolated local environment (no live broker, no real
  funds, no required outbound network calls at runtime).
- Dependencies are explicitly declared and mapped.
- Safety is enforced in code, not just by convention (a "kill switch" that
  makes live trading structurally impossible in this configuration).

## 3. Scope

### In scope
- Python project scaffolding: `pyproject.toml`, pinned deps, `Makefile`/CLI.
- A `backtrader`-based backtest/paper-trading engine over **local CSV data**
  (bundled sample data — no network fetch required).
- A configurable strategy interface + one reference strategy (e.g. SMA cross).
- A `SafetyGuard` layer that refuses to run against any non-simulation broker
  and blocks outbound network at the config level.
- A dependency map document (`.agent/DECISIONS.md`) enumerating every runtime
  and dev dependency, its purpose, and its isolation properties.
- Tests, linter (ruff), and typechecker (mypy) wired up and passing.
- A `README`/quickstart for local run.

### Out of scope (non-goals)
- Live/real-money trading or any real broker connectivity.
- Fetching market data from the internet at runtime.
- Strategy profitability, alpha, or financial advice.
- Deployment, containers beyond a local venv, or cloud infra.

## 4. Acceptance Criteria (testable)

- **AC1 — Isolated install:** `make setup` (or documented steps) creates a
  local venv and installs pinned deps with no error; nothing requires network
  at *runtime* (install may fetch wheels).
- **AC2 — Local data only:** The engine loads bundled sample OHLCV CSV data;
  no code path performs an outbound network request during a run. A test
  asserts the data loader reads from the local file and that the network guard
  is active.
- **AC3 — Backtest runs:** `python -m trading_agent run --strategy sma_cross`
  completes a backtest over the sample data and prints a deterministic summary
  (final portfolio value, number of trades) with a fixed seed/config.
- **AC4 — Safety guard enforced:** Attempting to run with `mode=live` (or any
  non-`sim` broker) raises `SafetyError` before any order logic executes. A
  test asserts this.
- **AC5 — Dependency map exists:** `.agent/DECISIONS.md` lists every dependency
  with purpose + isolation note; a test asserts every top-level runtime import
  is declared in `pyproject.toml`.
- **AC6 — Quality gates green:** `make test`, `make lint` (ruff), and
  `make typecheck` (mypy) all pass.

## 5. Constraints & Assumptions

- Language: **Python 3.11+**.
- Backtesting framework: **backtrader** (a `backtrader` skill is available).
- Deterministic: fixed sample data + fixed config ⇒ reproducible output.
- Safety-first: refuse-by-default for anything resembling live trading.

## 6. Resolved Decisions (NODE 1)

The following were offered as operator questions; the operator did not
override, so **recommended defaults** are adopted:

- **D1 — Interpretation:** Scaffold a minimal, self-contained local agent
  (backtrader + bundled CSV, sim/paper only). *(not vendoring an external OSS
  project, not docs-only.)*
- **D2 — Safety:** Hard refuse-by-default. Only `sim` mode is buildable; any
  live/real-broker path raises `SafetyError`; no runtime outbound network.
- **D3 — Tooling:** pytest + ruff + mypy via a Makefile.

> These may be revised only by explicit operator instruction before freeze.
