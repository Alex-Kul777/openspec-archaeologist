"""Regression tests for the 2026-11-20 code-review fixes.

Each test pins one finding so it cannot silently regress:

- **B1** — Router short-circuits to Curator when the Analyst found no domains;
  ``curate`` must not ``KeyError`` on a missing ``reconstruction``.
- **M2** — reasoning tokens are a *subset* of completion tokens (no double count).
- **N1** — ``with_retry`` retries transient failures but not permanent ones.
- **M4** — the ``call_tools`` helper (≥2-tool step) is exported.
"""
from __future__ import annotations

import pytest

from openspec_archaeologist import llm, memory
from openspec_archaeologist.crew.curator import curate
from openspec_archaeologist.metrics import TokenMeter


def test_curator_empty_domains_does_not_crash(tmp_path, monkeypatch):
    """B1: the empty-domains route must assemble an empty spec set, not crash."""
    monkeypatch.setattr(memory, "MEMORY_DIR", tmp_path / "memory")
    state = {"repo_path": str(tmp_path), "output_dir": str(tmp_path / "out"), "log": []}
    out = curate(state)  # previously: KeyError: 'reconstruction'
    assert out["final_specs"].specs == []
    assert (tmp_path / "out" / "config.yaml").is_file()


def test_with_retry_skips_permanent_error():
    """N1: auth/4xx/validation errors are raised immediately (no wasted retries)."""
    calls = {"n": 0}

    def boom():
        calls["n"] += 1
        raise RuntimeError("401 Unauthorized invalid api key")

    with pytest.raises(RuntimeError):
        llm.with_retry(boom, attempts=3, base_delay=0.0)
    assert calls["n"] == 1


def test_with_retry_retries_transient():
    """N1: transient gateway failures are still retried with backoff."""
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("transient 502")
        return "ok"

    assert llm.with_retry(flaky, attempts=3, base_delay=0.0) == "ok"
    assert calls["n"] == 3


def test_metrics_reasoning_not_double_counted():
    """M2: total = prompt + completion; reasoning is inside completion."""
    m = TokenMeter()
    m.add("gpt-5-mini", prompt_tokens=100, completion_tokens=1000, reasoning_tokens=800)
    snap = m.snapshot()["models"]["gpt-5-mini"]
    assert snap["total_tokens"] == 1100  # not 1900
    # 100 * 0.25/1e6 + 1000 * 2.00/1e6
    assert abs(m.cost_usd() - (0.000025 + 0.002)) < 1e-9


def test_call_tools_exported():
    """M4: the ≥2-tool helper used by SpecAuthor is available."""
    assert callable(llm.call_tools)
