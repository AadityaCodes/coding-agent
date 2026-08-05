"""Parse the vendored TradingAgents pyproject into a classified dependency map."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from harness.constants import NETWORK_CLASS, PURPOSE

# Version-spec separators, longest-first so ">=" wins over ">".
_SEPARATORS = (">=", "==", "<=", "~=", "!=", ">", "<")


@dataclass(frozen=True)
class Dependency:
    """A single declared dependency with its group and network classification."""

    name: str
    spec: str
    group: str  # "runtime" | "dev" | "bedrock" | other optional-group name
    network: str  # "llm" | "market-data" | "cache" | "local"
    purpose: str


def _split_spec(raw: str) -> tuple[str, str]:
    """Split a PEP 508 requirement into (name, version-spec)."""
    text = raw.strip()
    # Drop environment markers / extras for name extraction.
    text = text.split(";", 1)[0].strip()
    for sep in _SEPARATORS:
        if sep in text:
            name, _, rest = text.partition(sep)
            return name.strip(), (sep + rest).strip()
    return text, ""


def _make(raw: str, group: str) -> Dependency:
    name, spec = _split_spec(raw)
    return Dependency(
        name=name,
        spec=spec,
        group=group,
        network=NETWORK_CLASS.get(name, "local"),
        purpose=PURPOSE.get(name, ""),
    )


def load_dependency_map(pyproject_path: str | Path) -> list[Dependency]:
    """Load and classify all dependencies from a pyproject.toml.

    Runtime deps come from ``[project].dependencies``; each optional group under
    ``[project.optional-dependencies]`` keeps its own group name.
    """
    path = Path(pyproject_path)
    data = tomllib.loads(path.read_text())
    project = data.get("project", {})

    deps: list[Dependency] = [
        _make(raw, "runtime") for raw in project.get("dependencies", [])
    ]
    for group, entries in project.get("optional-dependencies", {}).items():
        deps.extend(_make(raw, group) for raw in entries)
    return deps
