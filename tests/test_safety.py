"""Slice 2 (revised) — Gemini-only safety guard (AC3, AC4)."""
from __future__ import annotations

import pytest

from harness.safety import EnvSnapshot, SafetyError, SafetyGuard


def _guard(**env: str) -> SafetyGuard:
    return SafetyGuard(EnvSnapshot.from_env(env))


def test_non_gemini_cloud_key_is_unsafe() -> None:
    guard = _guard(OPENAI_API_KEY="sk-live-abc123realkey")
    assert guard.evaluate()
    with pytest.raises(SafetyError):
        guard.assert_safe()


def test_gemini_key_is_safe() -> None:
    guard = _guard(GOOGLE_API_KEY="AIzaSyRealGeminiKey123")
    assert guard.evaluate() == []
    guard.assert_safe()


def test_gemini_key_with_google_provider_is_safe() -> None:
    guard = _guard(
        GOOGLE_API_KEY="AIzaSyRealGeminiKey123",
        TRADINGAGENTS_LLM_PROVIDER="google",
    )
    guard.assert_safe()


def test_no_keys_is_safe() -> None:
    guard = _guard()
    assert guard.evaluate() == []
    guard.assert_safe()


def test_non_google_provider_is_unsafe() -> None:
    guard = _guard(
        GOOGLE_API_KEY="AIzaSyRealGeminiKey123",
        TRADINGAGENTS_LLM_PROVIDER="openai",
    )
    with pytest.raises(SafetyError):
        guard.assert_safe()


def test_gemini_plus_other_cloud_key_is_unsafe() -> None:
    guard = _guard(
        GOOGLE_API_KEY="AIzaSyRealGeminiKey123",
        ANTHROPIC_API_KEY="sk-ant-realkey123",
    )
    with pytest.raises(SafetyError):
        guard.assert_safe()


def test_placeholder_key_is_ignored() -> None:
    for placeholder in ("", "changeme", "your-key", "sk-..."):
        guard = _guard(OPENAI_API_KEY=placeholder)
        assert guard.evaluate() == [], f"{placeholder!r} should not count"


def test_snapshot_separates_gemini_from_disallowed() -> None:
    snap = EnvSnapshot.from_env(
        {
            "GOOGLE_API_KEY": "AIzaSyReal",
            "OPENAI_API_KEY": "sk-real1",
            "FRED_API_KEY": "freekey",
        }
    )
    assert snap.gemini_key_present is True
    assert "OPENAI_API_KEY" in snap.disallowed_keys_present
    # Gemini is the sanctioned key; FRED is not a cloud LLM spend key.
    assert "GOOGLE_API_KEY" not in snap.disallowed_keys_present
    assert "FRED_API_KEY" not in snap.disallowed_keys_present
