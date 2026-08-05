# Local, Isolated Setup — TradingAgents

This repo vendors [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)
at `vendor/TradingAgents/` and wraps it with a stdlib-only **isolation harness**
(`harness/`) that maps dependencies and enforces a refuse-by-default safety
policy for local execution.

> TradingAgents is an LLM **research** framework: it emits BUY/HOLD/SELL
> decisions and places **no** broker orders. The safety concern is therefore
> not "live trading" but **paid cloud API spend and network egress**. The
> harness defaults to offline/local.

## 1. Why a harness?

The framework calls hosted LLM APIs (OpenAI, Anthropic, Google, …) and live
market-data providers (yfinance, Alpha Vantage, FRED, Reddit, StockTwits). If
real API keys are exported, an accidental run fans out paid calls. The harness:

- **maps** every dependency and its network class (`harness depmap`), and
- **guards** each run: `harness preflight` fails unless the environment is
  Gemini-only — Google Gemini (`GOOGLE_API_KEY`, provider `google`) is the sole
  sanctioned LLM provider, and any other cloud key is refused.

The harness imports **only the standard library** — it never touches the
framework's heavy deps and never makes a network call (enforced by
`tests/test_import_isolation.py`).

## 2. Quickstart

```bash
make setup                 # isolated .venv + harness dev tooling
cp .env.local.example .env.local
make check                 # lint + typecheck + tests (all green)

make depmap                # inspect the dependency map
make preflight             # verify your env is safe (exit 0) or not (exit 1)
```

Machine-readable variants:

```bash
python -m harness preflight --json
python -m harness depmap --json
```

## 3. Running the framework safely

The framework itself is heavy; install it only when you actually want to run it:

```bash
make setup-framework       # installs vendor/TradingAgents into .venv
```

Then keep runs Gemini-only — set `GOOGLE_API_KEY` and nothing else:

```bash
# in .env.local (already the default):
#   TRADINGAGENTS_LLM_PROVIDER=google
#   GOOGLE_API_KEY=<your Gemini key>   # https://aistudio.google.com/apikey
#   (every other cloud LLM key stays empty)

make preflight && \
  ( set -a; . ./.env.local; set +a; python vendor/TradingAgents/main.py )
```

If any non-Gemini cloud key is exported, `preflight` refuses — you must unset it
first. This makes "reach a non-Gemini provider" impossible by accident.

## 4. Safe-mode policy (what `preflight` checks)

An environment is **SAFE** iff BOTH:

1. no non-Gemini cloud LLM key is set (placeholders like `""`, `changeme`,
   `sk-...` don't count); AND
2. `TRADINGAGENTS_LLM_PROVIDER` is unset or `google`.

`GOOGLE_API_KEY` is the one sanctioned key (and is required to actually run).
Otherwise the environment is **UNSAFE** and `preflight` exits non-zero.

## 5. Dependency map

`make depmap` classifies each vendored dependency by network behavior:
`llm` (hosted LLM API), `market-data` (financial data/news), `cache` (external
cache/checkpoint), or `local` (in-process). The authoritative source is the
vendored `pyproject.toml`; see `.agent/DECISIONS.md` for the annotated table.
