"""Refuse-by-default safety guard for local, isolated TradingAgents runs.

An environment is SAFE to run the framework locally iff any of:
  * no real cloud LLM key is present; OR
  * the LLM provider is local (ollama / openai_compatible) pointed at a
    loopback backend URL; OR
  * ``HARNESS_ALLOW=offline`` is set (explicit operator acknowledgement).

Otherwise the guard raises :class:`SafetyError`.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import urlparse

from harness.constants import (
    CLOUD_LLM_KEYS,
    LOCAL_HOSTS,
    LOCAL_PROVIDERS,
    PLACEHOLDER_VALUES,
)


class SafetyError(RuntimeError):
    """Raised when the environment is unsafe for isolated local execution."""


def _is_real_key(value: str) -> bool:
    return value.strip().lower() not in PLACEHOLDER_VALUES and value.strip() != ""


def _is_local_url(url: str | None) -> bool:
    if not url:
        return False
    host = urlparse(url).hostname
    return host in LOCAL_HOSTS


@dataclass(frozen=True)
class EnvSnapshot:
    """Immutable view of the trust-relevant parts of an environment."""

    cloud_keys_present: tuple[str, ...]
    llm_provider: str | None
    backend_url: str | None
    allow: str | None

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> EnvSnapshot:
        present = tuple(
            k for k in CLOUD_LLM_KEYS if _is_real_key(environ.get(k, ""))
        )
        provider = environ.get("TRADINGAGENTS_LLM_PROVIDER") or None
        return cls(
            cloud_keys_present=present,
            llm_provider=provider.lower() if provider else None,
            backend_url=environ.get("TRADINGAGENTS_LLM_BACKEND_URL") or None,
            allow=(environ.get("HARNESS_ALLOW") or None),
        )


class SafetyGuard:
    """Evaluates an :class:`EnvSnapshot` against the safe-mode policy."""

    def __init__(self, env: EnvSnapshot) -> None:
        self._env = env

    def evaluate(self) -> list[str]:
        """Return a list of human-readable violations (empty == safe)."""
        env = self._env
        if not env.cloud_keys_present:
            return []
        # Real cloud keys are present — only an explicit local/offline mode saves it.
        if env.allow == "offline":
            return []
        if env.llm_provider in LOCAL_PROVIDERS and _is_local_url(env.backend_url):
            return []
        keys = ", ".join(env.cloud_keys_present)
        reasons = [
            f"real cloud LLM key(s) active ({keys}) with no local/offline mode "
            "declared — runs would reach paid third-party APIs"
        ]
        if env.llm_provider in LOCAL_PROVIDERS and not _is_local_url(env.backend_url):
            reasons.append(
                f"provider {env.llm_provider!r} set but backend URL "
                f"{env.backend_url!r} is not loopback"
            )
        return reasons

    def assert_safe(self) -> None:
        violations = self.evaluate()
        if violations:
            raise SafetyError(
                "unsafe environment for isolated local execution:\n  - "
                + "\n  - ".join(violations)
                + "\nRemedy: unset the cloud key(s), point at a local provider "
                "(ollama / openai_compatible + http://localhost...), or set "
                "HARNESS_ALLOW=offline to acknowledge."
            )
