# GOAL.md — Immutable Contract (FROZEN)

> Status: **FROZEN** by operator approval (2026-08-05). Changes require an
> explicit operator instruction. NODE 2+ proceeds against this contract.

## 1. Context

Target codebase: **TauricResearch/TradingAgents**
(https://github.com/TauricResearch/TradingAgents.git), vendored into this
repository at `vendor/TradingAgents/`.

TradingAgents is a **multi-agent LLM financial-trading research framework**
(LangGraph orchestration; multiple LLM providers — OpenAI, Anthropic, Google,
DeepSeek, Bedrock, Ollama, OpenAI-compatible; multiple live data providers —
yfinance, Alpha Vantage, FRED, Reddit, StockTwits, Polymarket). It produces
BUY/HOLD/SELL **research decisions**; it does not itself place broker orders.

The task is **not** to modify the framework's logic. It is to **map its
dependencies and provide a safe, isolated local execution environment** around
the vendored code.

## 2. Threat / Risk Model (what "safe & isolated" means for THIS repo)

Because TradingAgents places no real orders, the risks are not "live trading"
but:
- **R1 — Cost/secret leakage:** it will call **paid cloud LLM APIs** and data
  APIs if real keys are present in the environment.
- **R2 — Uncontrolled network egress:** LLM + market-data calls reach many
  third-party hosts at runtime.
- **R3 — Non-reproducibility / unattended spend:** an accidental `main.py` run
  fans out many LLM calls.

"Safe isolated local execution" therefore means: **offline-by-default**, with a
code-enforced preflight guard that refuses to run unless the environment is in
a declared safe mode (no real cloud keys active, or an explicit local endpoint
such as Ollama/LM-Studio), plus a complete dependency map.

## 3. Scope

### In scope (all delivered in THIS repo, wrapping the vendored code)
- Vendored source at `vendor/TradingAgents/` (upstream, unmodified).
- A standalone **`harness/`** Python package (stdlib-only, no heavy deps) that:
  - **`depmap`** — parses `vendor/TradingAgents/pyproject.toml` and emits a
    dependency map (runtime, dev, optional/bedrock) with purpose + network
    class per dependency.
  - **`SafetyGuard`** — inspects the effective environment/config and raises
    `SafetyError` for unsafe modes (real cloud LLM key active without an
    explicit local/offline acknowledgement).
  - **`preflight`** CLI — `python -m harness preflight` returns non-zero and
    explains any unsafe condition; `--json` for machine output.
- `.env.local.example` — offline-first defaults (local Ollama endpoint, empty
  cloud keys, `TRADINGAGENTS_*` reproducibility knobs).
- `Makefile` — `setup`, `depmap`, `preflight`, `test`, `lint`, `typecheck`.
- `docs/LOCAL_SETUP.md` — isolated-venv quickstart for the vendored framework.
- Harness tests, ruff-clean, mypy-clean.

### Out of scope (non-goals)
- Editing TradingAgents' agent/graph/dataflow logic.
- Real broker connectivity or live order placement (framework has none).
- Installing the framework's full heavy dependency tree as a *test*
  requirement (the harness must be testable stdlib-only).
- Guaranteeing LLM-output determinism (upstream documents this is impossible).

## 4. Acceptance Criteria (testable)

- **AC1 — Vendored:** `vendor/TradingAgents/` exists with upstream sources and
  no nested `.git`. A test asserts key upstream files are present.
- **AC2 — Dependency map:** `python -m harness depmap` parses the vendored
  `pyproject.toml` and lists every runtime + dev + optional dependency, each
  classified by network behavior. A test asserts the set of declared runtime
  deps matches the vendored `pyproject.toml`.
- **AC3 — Safety guard blocks unsafe:** With a real cloud key set (e.g.
  `OPENAI_API_KEY=sk-...`) and no local-mode acknowledgement, `SafetyGuard`
  raises `SafetyError`. A test asserts this.
- **AC4 — Safety guard allows offline:** With no cloud keys and a local
  provider (Ollama / `openai_compatible` + localhost URL), or with
  `HARNESS_ALLOW=offline`, the guard passes. A test asserts this.
- **AC5 — Preflight CLI:** `python -m harness preflight` exits non-zero in an
  unsafe env and zero in a safe env; `--json` emits parseable JSON. Tests
  assert both exit codes.
- **AC6 — Local-only, no network:** No harness code path performs an outbound
  network request. A test asserts the harness imports only stdlib + first-party
  modules (no `requests`, `yfinance`, `langchain`, etc.).
- **AC7 — Quality gates green:** `make test` (pytest), `make lint` (ruff), and
  `make typecheck` (mypy) all pass for the harness.

## 5. Constraints & Assumptions

- Python **3.11+** (harness uses stdlib `tomllib`).
- Harness is **stdlib-only** (import-isolated from the framework's deps).
- Upstream code is treated as read-only vendored input.
- Determinism applies to the **harness**, not to LLM outputs.

## 6. Resolved Decisions (NODE 1)

- **D1 — Interpretation:** Vendor the real OSS repo (TradingAgents) and build a
  local isolation/dependency-mapping harness around it. *(operator-specified)*
- **D2 — Safety:** Hard refuse-by-default; unsafe (real-cloud-key) runs raise
  `SafetyError`; offline/local modes pass.
- **D3 — Tooling:** pytest + ruff + mypy via a Makefile.
