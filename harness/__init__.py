"""Isolation harness for the vendored TradingAgents framework.

Stdlib-only by design: maps the framework's dependencies and enforces a
refuse-by-default safety policy for local, network-isolated execution.
"""
from __future__ import annotations

from harness.depmap import Dependency, load_dependency_map
from harness.safety import EnvSnapshot, SafetyError, SafetyGuard

__all__ = [
    "Dependency",
    "EnvSnapshot",
    "SafetyError",
    "SafetyGuard",
    "load_dependency_map",
]
