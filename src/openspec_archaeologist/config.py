"""Runtime configuration — LLM access behind one OpenAI-compatible interface.

Two providers are supported, selected by ``LLM_PROVIDER`` (ADR-007, second
provider per the course's GigaChat material):

* ``litellm`` (default) — the Standard Data LiteLLM gateway:
  ``OPENAI_API_KEY`` (``sk-…``), ``OPENAI_BASE_URL``.
* ``gigachat`` — GigaChat via the Cloud.ru foundation-models endpoint
  (OpenAI-compatible): ``CLOUD_RU_API_KEY``, ``GIGACHAT_BASE_URL``.

Values come from the local ``.env`` (gitignored). The provider swap is invisible
to the agents: they only see the same ``Settings`` fields and the same
``llm.py`` interface. See ADR-007.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # reads .env from CWD or a parent dir

LITELLM_BASE_URL = "https://litellm.standard-data.ru/v1"
GIGACHAT_BASE_URL = "https://foundation-models.api.cloud.ru/v1"


@dataclass(frozen=True)
class Settings:
    """Immutable snapshot of the runtime configuration."""

    provider: str
    api_key: str
    base_url: str
    model_strong: str
    model_fast: str
    embedding_model: str
    tavily_api_key: str | None
    temperature: float = 0.0
    #: Safety caps — guard against runaway generations (see docs/adr/ADR.md).
    #: ``max_tokens`` must be generous enough for the crew's structured spec JSON
    #: (reasoning tokens count toward it); it is a ceiling, not a target.
    max_tokens: int = 16384
    request_timeout: float = 120.0
    max_retries: int = 1
    reasoning_effort: str | None = None   # off by default (gateway rejects it for some models)
    budget_usd: float | None = None
    #: Output language of the reconstructed specs: ``en`` (default — standard
    #: OpenSpec artefact) or ``ru`` (Russian prose for defence/review; structural
    #: keywords SHALL/WHEN/THEN and code identifiers stay English). Set via
    #: ``SPEC_LANG``. See ADR-018 and README «Язык спецификаций».
    spec_lang: str = "en"
    #: Optional glossary file ("term — пояснение" per line) injected into the
    #: SpecAuthor prompt so domain slang stays consistent and explained.
    glossary_path: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        """Build settings for the active provider, failing fast and clearly."""
        provider = os.environ.get("LLM_PROVIDER", "litellm").strip().lower() or "litellm"

        if provider == "gigachat":
            api_key = os.environ.get("CLOUD_RU_API_KEY", "").strip()
            if not api_key:
                raise RuntimeError(
                    "CLOUD_RU_API_KEY не задан (LLM_PROVIDER=gigachat) — заполните .env; "
                    "без токена GigaChat система работает на провайдере по умолчанию "
                    "(LLM_PROVIDER=litellm). См. .env.example, ADR-007."
                )
            base_url = os.environ.get("GIGACHAT_BASE_URL", GIGACHAT_BASE_URL)
            model_strong = os.environ.get("GIGACHAT_MODEL_STRONG", "GigaChat/GigaChat-3-Pro")
            model_fast = os.environ.get("GIGACHAT_MODEL_FAST", "GigaChat/GigaChat-3-Pro")
        else:
            api_key = os.environ.get("OPENAI_API_KEY", "").strip()
            if not api_key:
                raise RuntimeError(
                    "OPENAI_API_KEY не задан — заполните .env (см. .env.example, ADR-007)"
                )
            base_url = os.environ.get("OPENAI_BASE_URL", LITELLM_BASE_URL)
            model_strong = os.environ.get("MODEL_STRONG", "gpt-5.1")
            model_fast = os.environ.get("MODEL_FAST", "gpt-5-mini")

        _lang = (os.environ.get("SPEC_LANG", "en").strip().lower() or "en")
        spec_lang = _lang if _lang in ("en", "ru") else "en"

        return cls(
            provider=provider,
            api_key=api_key,
            base_url=base_url,
            model_strong=model_strong,
            model_fast=model_fast,
            embedding_model=os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small"),
            tavily_api_key=os.environ.get("TAVILY_API_KEY") or None,
            max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "16384")),
            request_timeout=float(os.environ.get("LLM_TIMEOUT_S", "120")),
            max_retries=int(os.environ.get("LLM_MAX_RETRIES", "1")),
            reasoning_effort=(os.environ.get("LLM_REASONING_EFFORT", "").strip() or None),
            budget_usd=(float(os.environ["LLM_BUDGET_USD"]) if os.environ.get("LLM_BUDGET_USD") else None),
            spec_lang=spec_lang,
            glossary_path=(os.environ.get("GLOSSARY_PATH", "").strip() or None),
        )
