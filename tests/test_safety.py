"""Slice 2 — safety guard (AC3, AC4)."""
from __future__ import annotations

import pytest

from harness.safety import EnvSnapshot, SafetyError, SafetyGuard


def _guard(**env: str) -> SafetyGuard:
    return SafetyGuard(EnvSnapshot.from_env(env))


def test_real_cloud_key_is_unsafe() -> None:
    guard = _guard(OPENAI_API_KEY="sk-live-abc123realkey")
    assert guard.evaluate()  # non-empty violations
    with pytest.raises(SafetyError):
        guard.assert_safe()


def test_no_keys_is_safe() -> None:
    guard = _guard()
    assert guard.evaluate() == []
    guard.assert_safe()  # no raise


def test_local_provider_localhost_is_safe() -> None:
    guard = _guard(
        OPENAI_API_KEY="sk-somekeyeventhoughlocal",
        TRADINGAGENTS_LLM_PROVIDER="ollama",
        TRADINGAGENTS_LLM_BACKEND_URL="http://localhost:11434/v1",
    )
    guard.assert_safe()


def test_explicit_offline_ack_is_safe() -> None:
    guard = _guard(ANTHROPIC_API_KEY="sk-ant-realkey123", HARNESS_ALLOW="offline")
    guard.assert_safe()


def test_placeholder_key_is_ignored() -> None:
    for placeholder in ("", "changeme", "your-key", "sk-..."):
        guard = _guard(OPENAI_API_KEY=placeholder)
        assert guard.evaluate() == [], f"{placeholder!r} should not count"


def test_non_localhost_backend_with_key_is_unsafe() -> None:
    guard = _guard(
        GROQ_API_KEY="gsk-realremotekey",
        TRADINGAGENTS_LLM_PROVIDER="openai_compatible",
        TRADINGAGENTS_LLM_BACKEND_URL="https://api.groq.com/openai/v1",
    )
    with pytest.raises(SafetyError):
        guard.assert_safe()


def test_snapshot_lists_present_cloud_keys() -> None:
    snap = EnvSnapshot.from_env(
        {"OPENAI_API_KEY": "sk-real1", "FRED_API_KEY": "freekey"}
    )
    assert "OPENAI_API_KEY" in snap.cloud_keys_present
    # FRED is not a cloud spend key
    assert "FRED_API_KEY" not in snap.cloud_keys_present
