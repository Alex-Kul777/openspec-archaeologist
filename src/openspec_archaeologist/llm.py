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
from . import trace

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
def _client(
    provider: str, model: str, base_url: str, api_key: str, temperature: float,
    max_tokens: int | None = None, request_timeout: float | None = None,
    max_retries: int | None = None, reasoning_effort: str | None = None,
) -> ChatOpenAI:
    """Build a client with hard safety caps (cost control, course 7 / ADR).

    ``max_tokens`` prevents runaway generations (a single unbounded call once
    produced 128k output tokens), ``request_timeout`` caps hangs, and
    ``reasoning_effort`` keeps reasoning-model output (and cost) bounded.
    """
    kwargs: dict = {
        "model": model,
        "api_key": api_key,
        "base_url": base_url,
        "temperature": temperature,
    }
    if max_tokens:
        kwargs["max_tokens"] = max_tokens
    if request_timeout:
        kwargs["request_timeout"] = request_timeout
    if max_retries is not None:
        kwargs["max_retries"] = max_retries
    # reasoning_effort is only accepted by reasoning models (gpt-5.x / o-series).
    if reasoning_effort and model.split("/")[-1].startswith(("gpt-5", "o1", "o3", "o4")):
        kwargs["reasoning_effort"] = reasoning_effort
    return ChatOpenAI(**kwargs)


#: Obvious permanent client errors that must NOT be retried (bad keys, 4xx, schema errors).
_PERMANENT_HINTS = (
    "401", "403", "400", "unauthorized", "forbidden", "invalid api key",
    "invalid_api_key", "authentication", "permission denied", "validation error",
    "bad request", "budget exceeded", "budget_exceeded", "budgetexceeded",
)


def _log_call(reply, llm, dt: float) -> None:
    """Emit a per-call detail line (model, tokens, $, latency, finish reason)."""
    from . import metrics

    um = getattr(reply, "usage_metadata", None) or {}
    ptok = um.get("input_tokens", 0)
    ctok = um.get("output_tokens", 0)
    model = getattr(llm, "model_name", "unknown")
    usd = metrics.cost_for(model, ptok, ctok)
    finish = (getattr(reply, "response_metadata", {}) or {}).get("finish_reason", "") or ""
    trace.emit(trace.llm_call(model, ptok, ctok, usd, dt, finish))


def _retryable(exc: Exception) -> bool:
    """Retry transient failures only; skip permanent client/schema errors (N1)."""
    msg = f"{type(exc).__name__}: {exc}".lower()
    return not any(h in msg for h in _PERMANENT_HINTS)


def with_retry(
    fn: Callable[[], T],
    *,
    attempts: int = 3,
    base_delay: float = 0.5,
    retryable: Callable[[Exception], bool] | None = _retryable,
) -> T:
    """Run ``fn`` with bounded exponential-backoff retries (course: error handling).

    Guards LLM calls against transient gateway failures (5xx/timeouts): the very
    failure the adapted З8 run hit as a one-off ``502``. Obvious permanent errors
    (auth/4xx/pydantic validation) are re-raised immediately — retrying them just
    wastes calls. The last exception is re-raised so real errors still surface.
    Pass ``retryable=None`` to retry on any exception.
    """
    last: Exception | None = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - deliberate broad retry
            if retryable is not None and not retryable(exc):
                raise
            last = exc
            if i < attempts - 1:
                trace.emit(trace.retry(i + 1, attempts, f"{type(exc).__name__}: {exc}"))
                time.sleep(base_delay * (2 ** i))
    assert last is not None
    raise last


def strong(temperature: float = 0.0) -> ChatOpenAI:
    """Client for reasoning-heavy steps (Analyst, SpecAuthor, Validator)."""
    s = Settings.from_env()
    return _client(s.provider, s.model_strong, s.base_url, s.api_key, temperature,
                   s.max_tokens, s.request_timeout, s.max_retries, s.reasoning_effort)


def fast(temperature: float = 0.0) -> ChatOpenAI:
    """Client for cheap steps (routing, extraction)."""
    s = Settings.from_env()
    return _client(s.provider, s.model_fast, s.base_url, s.api_key, temperature,
                   s.max_tokens, s.request_timeout, s.max_retries, s.reasoning_effort)


def ask(system: str, user: str, *, model: str = "strong", temperature: float = 0.0) -> str:
    """Plain text completion."""
    llm = strong(temperature) if model == "strong" else fast(temperature)
    t0 = time.time()
    reply = with_retry(lambda: llm.invoke([SystemMessage(content=system), HumanMessage(content=user)]))
    from . import metrics

    metrics.METER.record(reply, getattr(llm, "model_name", "unknown"))
    _log_call(reply, llm, time.time() - t0)
    return reply.content if isinstance(reply.content, str) else str(reply.content)


def structured(
    system: str,
    user: str,
    schema: type[T],
    *,
    model: str = "strong",
    temperature: float = 0.0,
) -> T:
    """Return a validated ``schema`` instance (structured/controlled generation).

    Uses ``include_raw=True`` so the underlying ``AIMessage`` is still available:
    this is what lets ``structured`` feed the efficiency meter (``METER``), which
    is the path every crew node actually takes (fix M1 — previously only ``ask``
    metered, so the headline token/cost metric read zero on real runs).
    """
    llm = strong(temperature) if model == "strong" else fast(temperature)
    runnable = llm.with_structured_output(schema, include_raw=True)
    t0 = time.time()
    result = with_retry(
        lambda: runnable.invoke([SystemMessage(content=system), HumanMessage(content=user)])
    )
    from . import metrics

    raw = result.get("raw") if isinstance(result, dict) else None
    if raw is not None:
        metrics.METER.record(raw, getattr(llm, "model_name", "unknown"))
        _log_call(raw, llm, time.time() - t0)
    parsed = result.get("parsed") if isinstance(result, dict) else result
    if parsed is None:
        err = result.get("parsing_error") if isinstance(result, dict) else None
        raise ValueError(f"structured() не вернул объект схемы {schema.__name__}: {err}")
    return parsed


def call_tools(
    system: str,
    user: str,
    tool_map: dict[str, Callable[..., object]],
    *,
    model: str = "strong",
    max_steps: int = 3,
) -> tuple[list[dict], str]:
    """Bounded tool-calling loop (course criterion 5: ≥2 tools in one LLM step).

    The model itself decides which tools to call; each call is executed and fed
    back as a ``ToolMessage``. Returns ``(invocations, final_text)`` where each
    invocation is ``{tool, args, result}``. This makes "≥2 tools incl. RAG in one
    call" a real tool-calling turn, not just prompt pre-injection.
    """
    from langchain_core.messages import ToolMessage

    llm = strong() if model == "strong" else fast()
    bound = llm.bind_tools(list(tool_map.values()))
    messages: list = [SystemMessage(content=system), HumanMessage(content=user)]
    invocations: list[dict] = []
    for _ in range(max_steps):
        t0 = time.time()
        reply = with_retry(lambda: bound.invoke(messages))
        from . import metrics

        metrics.METER.record(reply, getattr(llm, "model_name", "unknown"))
        _log_call(reply, llm, time.time() - t0)
        calls = getattr(reply, "tool_calls", None) or []
        if not calls:
            text = reply.content if isinstance(reply.content, str) else str(reply.content)
            return invocations, text
        messages.append(reply)
        for c in calls:
            name = c.get("name", "")
            args = c.get("args") or {}
            fn = tool_map.get(name)
            tt0 = time.time()
            try:
                out = fn(**args) if fn else f"неизвестный инструмент: {name}"
            except Exception as exc:  # noqa: BLE001 - a tool error must not kill the step
                out = f"ошибка инструмента {name}: {exc}"
            trace.emit(trace.tool_call(name, args, len(str(out)), time.time() - tt0))
            invocations.append({"tool": name, "args": args, "result": str(out)[:2000]})
            messages.append(ToolMessage(content=str(out)[:6000], tool_call_id=c.get("id", "")))
    return invocations, ""
