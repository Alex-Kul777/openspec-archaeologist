"""Runtime configuration — LLM access via Standard Data (litellm), OpenAI-compatible.

Values come from the local ``.env`` (gitignored): ``OPENAI_API_KEY`` (LiteLLM
virtual key, ``sk-…``), ``OPENAI_BASE_URL`` (``https://litellm.standard-data.ru/v1``),
model ids and an optional ``TAVILY_API_KEY``. See ADR-007.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # reads .env from CWD or a parent dir


@dataclass(frozen=True)
class Settings:
    """Immutable snapshot of the runtime configuration."""

    api_key: str
    base_url: str
    model_strong: str
    model_fast: str
    embedding_model: str
    tavily_api_key: str | None
    temperature: float = 0.0

    @classmethod
    def from_env(cls) -> "Settings":
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY не задан — заполните .env (см. .env.example, ADR-007)"
            )
        return cls(
            api_key=api_key,
            base_url=os.environ.get("OPENAI_BASE_URL", "https://litellm.standard-data.ru/v1"),
            model_strong=os.environ.get("MODEL_STRONG", "gpt-5.1"),
            model_fast=os.environ.get("MODEL_FAST", "gpt-5-mini"),
            embedding_model=os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small"),
            tavily_api_key=os.environ.get("TAVILY_API_KEY") or None,
        )
