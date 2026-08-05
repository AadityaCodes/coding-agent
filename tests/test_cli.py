"""Slice 3 — preflight / depmap CLI (AC5)."""
from __future__ import annotations

import json

import pytest

from harness.cli import main


def test_preflight_unsafe_exit_nonzero(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["preflight"], environ={"OPENAI_API_KEY": "sk-realkey123456"})
    assert code != 0
    assert "UNSAFE" in capsys.readouterr().out


def test_preflight_safe_exit_zero(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["preflight"], environ={})
    assert code == 0
    assert "SAFE" in capsys.readouterr().out


def test_preflight_json(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["preflight", "--json"], environ={"OPENAI_API_KEY": "sk-realkey123"})
    payload = json.loads(capsys.readouterr().out)
    assert payload["safe"] is False
    assert payload["violations"]
    assert code != 0


def test_depmap_lists_deps(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["depmap"], environ={})
    out = capsys.readouterr().out
    assert code == 0
    assert "langgraph" in out
    assert "yfinance" in out


def test_depmap_json(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["depmap", "--json"], environ={})
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    names = {d["name"] for d in payload}
    assert "backtrader" in names
