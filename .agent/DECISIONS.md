# DECISIONS.md — Architecture & Dependency Map

Derived from the FROZEN `GOAL.md`. Records module boundaries, interfaces, data
models, and the full dependency map of the vendored framework.

## 1. Module Boundaries

```
coding-agent/
├── vendor/TradingAgents/      # upstream, read-only (unmodified)
├── harness/                   # first-party isolation layer (stdlib-only)
│   ├── __init__.py            # public exports: SafetyGuard, SafetyError, ...
│   ├── __main__.py            # `python -m harness <cmd>` dispatch
│   ├── depmap.py              # parse vendored pyproject → DependencyMap
│   ├── safety.py              # SafetyGuard + SafetyError + env model
│   ├── cli.py                 # preflight / depmap subcommands (+ --json)
│   └── constants.py           # provider→network classification tables
├── tests/                     # pytest, stdlib-only
├── docs/LOCAL_SETUP.md
├── .env.local.example
└── Makefile
```

**Boundary rule:** `harness/` MUST NOT import from `vendor/` or from any of the
framework's third-party deps. It reads the vendored `pyproject.toml` as *data*
(via `tomllib`) and inspects `os.environ` as *data*. This keeps the harness
installable and testable in an environment where the heavy framework deps are
absent (AC6), and guarantees the harness itself makes no network calls.

## 2. Interfaces & Data Models

### `harness.safety`
```python
class SafetyError(RuntimeError): ...

@dataclass(frozen=True)
class EnvSnapshot:
    disallowed_keys_present: tuple[str, ...]  # non-Gemini cloud LLM keys set
    gemini_key_present: bool                  # GOOGLE_API_KEY set (sanctioned)
    llm_provider: str | None                  # TRADINGAGENTS_LLM_PROVIDER

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> "EnvSnapshot": ...

class SafetyGuard:
    def __init__(self, env: EnvSnapshot): ...
    def evaluate(self) -> list[str]:       # returns list of violation strings
    def assert_safe(self) -> None:         # raises SafetyError if violations
```

**Safe-mode rule (Gemini-only, revised 2026-08-05):** an env is SAFE iff BOTH:
- no non-Gemini cloud LLM key is present (`disallowed_keys_present == ()`); AND
- `llm_provider` is unset or `google`.
Otherwise UNSAFE → `SafetyError`. `GOOGLE_API_KEY` is the one sanctioned key
(permitted, and required to actually run); its absence does not make an env
*unsafe*.

A "real key" = env var whose value is non-empty and not an obvious placeholder
(`""`, `changeme`, `sk-...`, `your-key`). `DISALLOWED_LLM_KEYS` = `CLOUD_LLM_KEYS`
minus `GOOGLE_API_KEY`.

### `harness.depmap`
```python
@dataclass(frozen=True)
class Dependency:
    name: str
    spec: str            # version spec, e.g. ">=2.3.0"
    group: str           # "runtime" | "dev" | "bedrock"
    network: str         # "llm" | "market-data" | "cache" | "local"
    purpose: str

def load_dependency_map(pyproject_path: Path) -> list[Dependency]: ...
```

## 3. Dependency Map (vendored `vendor/TradingAgents/pyproject.toml`)

### Runtime — LLM / orchestration (network: LLM APIs)
| Package | Purpose | Network |
|---|---|---|
| langchain-core | LLM abstraction base | llm |
| langchain-openai | OpenAI provider | llm |
| langchain-anthropic | Anthropic provider | llm |
| langchain-google-genai | Google Gemini provider | llm |
| langchain-experimental | experimental chains | llm |
| langgraph | multi-agent graph runtime | local |
| langgraph-checkpoint-sqlite | graph checkpoint store | cache |

### Runtime — market data (network: third-party data APIs)
| Package | Purpose | Network |
|---|---|---|
| yfinance | Yahoo Finance OHLCV/news | market-data |
| stockstats | technical indicators over OHLCV | local |
| parsel | HTML/XML scraping (news) | market-data |
| requests | HTTP client (data + APIs) | market-data |

### Runtime — infra / UX / utils (network: local unless noted)
| Package | Purpose | Network |
|---|---|---|
| pandas | dataframes | local |
| pytz | timezones | local |
| redis | optional cache backend | cache |
| python-dotenv | .env loading | local |
| questionary | interactive CLI prompts | local |
| rich | terminal rendering | local |
| typer | CLI framework | local |
| tqdm | progress bars | local |
| typing-extensions | typing backports | local |
| setuptools | packaging | local |
| backtrader | backtesting engine | local |

### Dev
| Package | Purpose |
|---|---|
| ruff | lint |
| pytest | tests |
| pytest-subtests | subtest support |

### Optional — `bedrock`
| Package | Purpose | Network |
|---|---|---|
| langchain-aws | AWS Bedrock provider | llm |

> The `depmap` command regenerates the runtime/dev/bedrock lists from the
> vendored `pyproject.toml` at run time, so this table stays authoritative via
> AC2's equality test rather than manual sync.

## 4. Cloud LLM key inventory (from `.env.example`)

**Sanctioned (Gemini-only):** `GOOGLE_API_KEY` with provider `google`. This is
the only permitted LLM credential.

**Disallowed** (a real value triggers UNSAFE) — every other cloud LLM key:
`OPENAI_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY, DEEPSEEK_API_KEY,
DASHSCOPE_API_KEY, DASHSCOPE_CN_API_KEY, ZHIPU_API_KEY, ZHIPU_CN_API_KEY,
MINIMAX_API_KEY, MINIMAX_CN_API_KEY, OPENROUTER_API_KEY, MISTRAL_API_KEY,
MOONSHOT_API_KEY, GROQ_API_KEY, NVIDIA_API_KEY, AWS_BEARER_TOKEN_BEDROCK`.

Not cloud LLM keys, so ignored by the guard: `FRED_API_KEY` (free data),
`OPENAI_COMPATIBLE_API_KEY`, `OLLAMA_BASE_URL`.

## 5. Testing Strategy

Harness tests are stdlib-only pytest, using tmp `pyproject.toml` fixtures and
synthetic `environ` dicts — no framework import, no network. This satisfies AC6
(import isolation) and keeps the loop fast and deterministic.
