"""LLM access — one OpenAI-compatible client, structured output via pydantic.

Thin wrapper over ``langchain_openai.ChatOpenAI`` pointed at the Standard Data
LiteLLM gateway (ADR-007). ``structured`` uses tool-calling under the hood
(course criterion 1: controlled generation). Deterministic by default
(temperature 0) so evaluation is reproducible (ADR-012).
"""
from __future__ import annotations

from functools import lru_cache
from typing import TypeVar

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from .config import Settings

T = TypeVar("T", bound=BaseModel)


@lru_cache(maxsize=4)
def _client(model: str, temperature: float) -> ChatOpenAI:
    s = Settings.from_env()
    return ChatOpenAI(
        model=model,
        api_key=s.api_key,
        base_url=s.base_url,
        temperature=temperature,
    )


def strong(temperature: float = 0.0) -> ChatOpenAI:
    """Client for reasoning-heavy steps (Analyst, SpecAuthor, Validator)."""
    return _client(Settings.from_env().model_strong, temperature)


def fast(temperature: float = 0.0) -> ChatOpenAI:
    """Client for cheap steps (routing, extraction)."""
    return _client(Settings.from_env().model_fast, temperature)


def ask(system: str, user: str, *, model: str = "strong", temperature: float = 0.0) -> str:
    """Plain text completion."""
    llm = strong(temperature) if model == "strong" else fast(temperature)
    reply = llm.invoke([SystemMessage(content=system), HumanMessage(content=user)])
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
    return runnable.invoke([SystemMessage(content=system), HumanMessage(content=user)])
