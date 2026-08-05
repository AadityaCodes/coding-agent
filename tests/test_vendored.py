"""Slice 0/AC1 — the upstream framework is vendored and de-gitted."""
from __future__ import annotations

from pathlib import Path

VENDOR = Path(__file__).resolve().parent.parent / "vendor" / "TradingAgents"


def test_vendored_key_files_present() -> None:
    for rel in ("pyproject.toml", "main.py", "tradingagents/default_config.py", "LICENSE"):
        assert (VENDOR / rel).is_file(), f"missing vendored file: {rel}"


def test_no_nested_git_dir() -> None:
    assert not (VENDOR / ".git").exists(), "vendored repo still has a nested .git"
