"""LLM access — one OpenAI-compatible client, structured output via pydantic.

Thin wrapper over ``langchain_openai.ChatOpenAI`` pointed at one of two
OpenAI-compatible endpoints selected by ``LLM_PROVIDER`` (ADR-007): the Standard
Data LiteLLM gateway (default) or GigaChat via Cloud.ru (second provider per the
course's GigaChat material). ``structured`` uses tool-calling under the hood
(course criterion 1: controlled generation). Deterministic by default
(temperature 0) so evaluation is reproducible (ADR-012).
"""
from __future__ import annotations

import os
import time
from functools import lru_cache
from typing import Callable, TypeVar

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from .config import Settings

T = TypeVar("T", bound=BaseModel)

#: Providers the LLM layer can speak to (same interface for both — agents unaware).
PROVIDERS = ("litellm", "gigachat")


def active_provider() -> str:
    """Return the selected provider (``litellm`` | ``gigachat``)."""
    return Settings.from_env().provider


def available_providers() -> list[str]:
    """Providers that are configured *right now* (have a usable token).

    Used to degrade gracefully: an agent can fall back to a configured provider
    when the selected one has no token (course GigaChat scenario).
    """
    ok: list[str] = []
    if os.environ.get("OPENAI_API_KEY", "").strip():
        ok.append("litellm")
    if os.environ.get("CLOUD_RU_API_KEY", "").strip():
        ok.append("gigachat")
    return ok


@lru_cache(maxsize=8)
def _client(provider: str, model: str, base_url: str, api_key: str, temperature: float) -> ChatOpenAI:
    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
    )


def with_retry(fn: Callable[[], T], *, attempts: int = 3, base_delay: float = 0.5) -> T:
    """Run ``fn`` with bounded exponential-backoff retries (course: error handling).

    Guards LLM calls against transient gateway failures (5xx/timeouts): the very
    failure the adapted З8 run hit as a one-off ``502``. The last exception is
    re-raised so real errors still surface (no silent swallowing).
    """
    last: Exception | None = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - deliberate broad retry
            last = exc
            if i < attempts - 1:
                time.sleep(base_delay * (2 ** i))
    assert last is not None
    raise last


def strong(temperature: float = 0.0) -> ChatOpenAI:
    """Client for reasoning-heavy steps (Analyst, SpecAuthor, Validator)."""
    s = Settings.from_env()
    return _client(s.provider, s.model_strong, s.base_url, s.api_key, temperature)


def fast(temperature: float = 0.0) -> ChatOpenAI:
    """Client for cheap steps (routing, extraction)."""
    s = Settings.from_env()
    return _client(s.provider, s.model_fast, s.base_url, s.api_key, temperature)


def ask(system: str, user: str, *, model: str = "strong", temperature: float = 0.0) -> str:
    """Plain text completion."""
    llm = strong(temperature) if model == "strong" else fast(temperature)
    reply = with_retry(lambda: llm.invoke([SystemMessage(content=system), HumanMessage(content=user)]))
    from . import metrics

    metrics.METER.record(reply, getattr(llm, "model_name", "unknown"))
    return reply.content if isinstance(reply.content, str) else str(reply.content)


def structured(
    system: str,
    user: str,
    schema: type[T],
    *,
    model: str = "strong",
    temperature: float = 0.0,
) -> T:
    """Return a validated ``schema`` instance (structured/controlled generation)."""
    llm = strong(temperature) if model == "strong" else fast(temperature)
    runnable = llm.with_structured_output(schema)
    return with_retry(lambda: runnable.invoke([SystemMessage(content=system), HumanMessage(content=user)]))
