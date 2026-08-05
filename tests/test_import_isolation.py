"""Slice 4 — import isolation (AC6): harness pulls in no heavy third-party deps."""
from __future__ import annotations

import subprocess
import sys

BANNED = [
    "requests",
    "yfinance",
    "pandas",
    "langchain_core",
    "langchain_openai",
    "langgraph",
    "backtrader",
    "redis",
    "stockstats",
]


def test_harness_imports_no_banned_modules() -> None:
    """Import all harness modules in a fresh interpreter; assert none of the
    banned third-party modules ended up in sys.modules."""
    code = (
        "import importlib, sys\n"
        "for m in ('harness', 'harness.depmap', 'harness.safety', "
        "'harness.cli', 'harness.constants', 'harness.__main__'):\n"
        "    importlib.import_module(m)\n"
        f"banned = {BANNED!r}\n"
        "hit = sorted(b for b in banned if b in sys.modules)\n"
        "print(','.join(hit))\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        cwd=_repo_root(),
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "", f"harness imported banned modules: {proc.stdout}"


def _repo_root() -> str:
    from pathlib import Path

    return str(Path(__file__).resolve().parent.parent)
