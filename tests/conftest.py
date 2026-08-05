"""Shared fixtures for harness tests (stdlib-only, no framework imports)."""
from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
VENDORED_PYPROJECT = REPO_ROOT / "vendor" / "TradingAgents" / "pyproject.toml"


@pytest.fixture
def fixture_pyproject(tmp_path: Path) -> Path:
    """A minimal pyproject with known runtime/dev/optional deps."""
    content = textwrap.dedent(
        """
        [project]
        name = "demo"
        dependencies = [
            "langchain-openai>=0.3.23",
            "yfinance>=1.4.1",
            "pandas>=2.3.0",
            "redis>=6.2.0",
        ]

        [project.optional-dependencies]
        dev = ["ruff>=0.15", "pytest>=8.0"]
        bedrock = ["langchain-aws>=1.5.0"]
        """
    )
    p = tmp_path / "pyproject.toml"
    p.write_text(content)
    return p
