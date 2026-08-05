"""Gemini-only safety guard for isolated local TradingAgents runs.

The single sanctioned LLM provider is **Google Gemini**. An environment is SAFE
to run the framework locally iff BOTH:
  * no non-Gemini cloud LLM key is present (real value); AND
  * the configured LLM provider is unset or ``google``.

Otherwise the guard raises :class:`SafetyError`. Presence of ``GOOGLE_API_KEY``
is permitted (it is the sanctioned key) — and required to actually run, though
its absence does not by itself make the environment *unsafe* to isolate.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from harness.constants import (
    DISALLOWED_LLM_KEYS,
    GEMINI_KEY,
    GEMINI_PROVIDER,
    PLACEHOLDER_VALUES,
)


class SafetyError(RuntimeError):
    """Raised when the environment is unsafe for isolated local execution."""


def _is_real_key(value: str) -> bool:
    return value.strip().lower() not in PLACEHOLDER_VALUES and value.strip() != ""


@dataclass(frozen=True)
class EnvSnapshot:
    """Immutable view of the trust-relevant parts of an environment."""

    disallowed_keys_present: tuple[str, ...]
    gemini_key_present: bool
    llm_provider: str | None

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> EnvSnapshot:
        disallowed = tuple(
            k for k in DISALLOWED_LLM_KEYS if _is_real_key(environ.get(k, ""))
        )
        provider = environ.get("TRADINGAGENTS_LLM_PROVIDER") or None
        return cls(
            disallowed_keys_present=disallowed,
            gemini_key_present=_is_real_key(environ.get(GEMINI_KEY, "")),
            llm_provider=provider.lower() if provider else None,
        )


class SafetyGuard:
    """Evaluates an :class:`EnvSnapshot` against the Gemini-only policy."""

    def __init__(self, env: EnvSnapshot) -> None:
        self._env = env

    def evaluate(self) -> list[str]:
        """Return a list of human-readable violations (empty == safe)."""
        env = self._env
        violations: list[str] = []
        if env.disallowed_keys_present:
            keys = ", ".join(env.disallowed_keys_present)
            violations.append(
                f"non-Gemini cloud LLM key(s) active ({keys}) — only "
                f"{GEMINI_KEY} (Google Gemini) is sanctioned for isolated runs"
            )
        if env.llm_provider is not None and env.llm_provider != GEMINI_PROVIDER:
            violations.append(
                f"LLM provider is {env.llm_provider!r} — must be "
                f"{GEMINI_PROVIDER!r} (Gemini-only)"
            )
        return violations

    def assert_safe(self) -> None:
        violations = self.evaluate()
        if violations:
            raise SafetyError(
                "unsafe environment for isolated local execution:\n  - "
                + "\n  - ".join(violations)
                + f"\nRemedy: unset every non-Gemini cloud key, set "
                f"TRADINGAGENTS_LLM_PROVIDER={GEMINI_PROVIDER}, and provide "
                f"{GEMINI_KEY}."
            )
