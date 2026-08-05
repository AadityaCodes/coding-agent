"""Static classification tables for the isolation harness.

Pure data — no imports beyond typing. Keeps the harness stdlib-only so it makes
no network calls and can be tested without the framework's heavy dependencies.
"""
from __future__ import annotations

# Cloud LLM API-key env vars. Presence of a real (non-placeholder) value here is
# a spend/egress risk unless an explicit local/offline mode is declared.
CLOUD_LLM_KEYS: tuple[str, ...] = (
    "OPENAI_API_KEY",
    "GOOGLE_API_KEY",
    "ANTHROPIC_API_KEY",
    "XAI_API_KEY",
    "DEEPSEEK_API_KEY",
    "DASHSCOPE_API_KEY",
    "DASHSCOPE_CN_API_KEY",
    "ZHIPU_API_KEY",
    "ZHIPU_CN_API_KEY",
    "MINIMAX_API_KEY",
    "MINIMAX_CN_API_KEY",
    "OPENROUTER_API_KEY",
    "MISTRAL_API_KEY",
    "MOONSHOT_API_KEY",
    "GROQ_API_KEY",
    "NVIDIA_API_KEY",
    "AWS_BEARER_TOKEN_BEDROCK",
)

# Values that look like a key slot but carry no real secret.
PLACEHOLDER_VALUES: frozenset[str] = frozenset(
    {"", "changeme", "your-key", "your_key", "sk-...", "xxx", "none", "todo"}
)

# The ONLY sanctioned LLM provider for isolated local runs: Google Gemini.
GEMINI_KEY: str = "GOOGLE_API_KEY"
GEMINI_PROVIDER: str = "google"

# Cloud LLM keys that are NOT the sanctioned Gemini key. A real value in any of
# these fails preflight (unintended egress/spend to a non-Gemini provider).
DISALLOWED_LLM_KEYS: tuple[str, ...] = tuple(
    k for k in CLOUD_LLM_KEYS if k != GEMINI_KEY
)

# Network classification for known packages. Anything unlisted defaults to
# "local". Used by depmap to annotate each dependency.
#   llm          -> talks to a hosted LLM API
#   market-data  -> fetches third-party financial data / news
#   cache        -> optional external cache/checkpoint store
#   local        -> pure in-process, no network
NETWORK_CLASS: dict[str, str] = {
    "langchain-core": "llm",
    "langchain-openai": "llm",
    "langchain-anthropic": "llm",
    "langchain-google-genai": "llm",
    "langchain-experimental": "llm",
    "langchain-aws": "llm",
    "yfinance": "market-data",
    "parsel": "market-data",
    "requests": "market-data",
    "langgraph-checkpoint-sqlite": "cache",
    "redis": "cache",
}

# Short human purpose per package (best-effort; unlisted -> "").
PURPOSE: dict[str, str] = {
    "langchain-core": "LLM abstraction base",
    "langchain-openai": "OpenAI provider",
    "langchain-anthropic": "Anthropic provider",
    "langchain-google-genai": "Google Gemini provider",
    "langchain-experimental": "experimental chains",
    "langchain-aws": "AWS Bedrock provider",
    "langgraph": "multi-agent graph runtime",
    "langgraph-checkpoint-sqlite": "graph checkpoint store",
    "yfinance": "Yahoo Finance data/news",
    "stockstats": "technical indicators",
    "parsel": "HTML/XML scraping",
    "requests": "HTTP client",
    "pandas": "dataframes",
    "pytz": "timezones",
    "redis": "optional cache backend",
    "python-dotenv": ".env loading",
    "questionary": "interactive prompts",
    "rich": "terminal rendering",
    "typer": "CLI framework",
    "tqdm": "progress bars",
    "typing-extensions": "typing backports",
    "setuptools": "packaging",
    "backtrader": "backtesting engine",
    "ruff": "lint",
    "pytest": "tests",
    "pytest-subtests": "subtest support",
}
