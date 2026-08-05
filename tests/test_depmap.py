"""Slice 1 — dependency map (AC2)."""
from __future__ import annotations

import dataclasses
import tomllib
from pathlib import Path

import pytest

from harness.depmap import Dependency, load_dependency_map
from tests.conftest import VENDORED_PYPROJECT


def test_parses_groups(fixture_pyproject: Path) -> None:
    deps = load_dependency_map(fixture_pyproject)
    by_group: dict[str, set[str]] = {}
    for d in deps:
        by_group.setdefault(d.group, set()).add(d.name)
    assert by_group["runtime"] == {"langchain-openai", "yfinance", "pandas", "redis"}
    assert by_group["dev"] == {"ruff", "pytest"}
    assert by_group["bedrock"] == {"langchain-aws"}


def test_network_classification(fixture_pyproject: Path) -> None:
    deps = {d.name: d for d in load_dependency_map(fixture_pyproject)}
    assert deps["langchain-openai"].network == "llm"
    assert deps["yfinance"].network == "market-data"
    assert deps["redis"].network == "cache"
    assert deps["pandas"].network == "local"


def test_dependency_is_frozen(fixture_pyproject: Path) -> None:
    d = load_dependency_map(fixture_pyproject)[0]
    assert isinstance(d, Dependency)
    with pytest.raises(dataclasses.FrozenInstanceError):
        d.name = "mutated"  # type: ignore[misc]


def test_matches_vendored_runtime_deps() -> None:
    """The parsed runtime deps must equal the vendored pyproject's declared set."""
    assert VENDORED_PYPROJECT.exists(), "vendored pyproject missing"
    raw = tomllib.loads(VENDORED_PYPROJECT.read_text())
    declared = {
        _name(spec) for spec in raw["project"]["dependencies"]
    }
    parsed = {
        d.name for d in load_dependency_map(VENDORED_PYPROJECT) if d.group == "runtime"
    }
    assert parsed == declared


def _name(spec: str) -> str:
    for sep in (">=", "==", "<=", "~=", ">", "<", "!="):
        if sep in spec:
            return spec.split(sep)[0].strip()
    return spec.strip()
