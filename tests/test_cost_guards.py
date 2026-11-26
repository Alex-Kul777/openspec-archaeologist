"""Cost-control guards (2026-11-20): cap output, timeout, and a budget stop.

A single unbounded call once produced 128k output tokens ($3.07 ≈ 31% of the
gateway key's whole budget), so the client now carries hard caps and the meter
aborts a run that passes a configured budget.
"""
from __future__ import annotations

import pytest

from openspec_archaeologist import llm
from openspec_archaeologist.config import Settings
from openspec_archaeologist.metrics import BudgetExceeded, TokenMeter


def test_settings_expose_cost_caps(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("LLM_MAX_TOKENS", "1024")
    monkeypatch.setenv("LLM_TIMEOUT_S", "90")
    monkeypatch.setenv("LLM_BUDGET_USD", "0.5")
    monkeypatch.setenv("LLM_REASONING_EFFORT", "low")
    s = Settings.from_env()
    assert s.max_tokens == 1024
    assert s.request_timeout == 90.0
    assert s.budget_usd == 0.5
    assert s.reasoning_effort == "low"


def test_client_carries_caps(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("LLM_MAX_TOKENS", "1500")
    monkeypatch.setenv("LLM_TIMEOUT_S", "42")
    s = Settings.from_env()
    c = llm.strong()
    assert c.max_tokens == 1500
    assert c.request_timeout == 42
    assert c.max_retries == s.max_retries


def test_reasoning_effort_off_by_default(monkeypatch):
    """Gateway rejects reasoning_effort for some models (400) — must be opt-in."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("LLM_REASONING_EFFORT", raising=False)
    s = Settings.from_env()
    assert s.reasoning_effort is None
    assert llm.strong().reasoning_effort is None


def test_reasoning_effort_only_for_reasoning_models(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("LLM_REASONING_EFFORT", "low")
    # gpt-5.1 accepts reasoning_effort; a non-reasoning model must not receive it
    assert llm._client("litellm", "gpt-5.1", "u", "k", 0.0, None, None, None, "low").reasoning_effort == "low"
    assert llm._client("litellm", "gpt-4o", "u", "k", 0.0, None, None, None, "low").reasoning_effort is None


def test_budget_stop_raises():
    m = TokenMeter(budget_usd=0.001)
    with pytest.raises(BudgetExceeded):
        for _ in range(10):
            m.add("gpt-5.1", prompt_tokens=1000, completion_tokens=1000)


def test_budget_exceeded_is_not_retried():
    calls = {"n": 0}

    def boom():
        calls["n"] += 1
        raise BudgetExceeded("budget exceeded")

    with pytest.raises(BudgetExceeded):
        llm.with_retry(boom, attempts=3, base_delay=0.0)
    assert calls["n"] == 1
