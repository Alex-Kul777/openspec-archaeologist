"""Tests: the tools declared in the README match the code (reviewer lesson).

Change ``add-reviewer-feedback-alignment``: ``search_docs`` (Tavily) is exposed
to the model only when a key is configured — no stub/never-called declaration.
"""
from __future__ import annotations

from openspec_archaeologist import config, tools as tools_mod
from openspec_archaeologist.crew import spec_author


class _S:
    def __init__(self, key):
        self.tavily_api_key = key


def test_tavily_enabled_reflects_key(monkeypatch):
    monkeypatch.setattr(config.Settings, "from_env", staticmethod(lambda: _S(None)))
    assert spec_author._tavily_enabled() is False
    monkeypatch.setattr(config.Settings, "from_env", staticmethod(lambda: _S("key")))
    assert spec_author._tavily_enabled() is True


def test_tavily_enabled_swallows_errors(monkeypatch):
    def boom():
        raise RuntimeError("no key")

    monkeypatch.setattr(config.Settings, "from_env", staticmethod(boom))
    assert spec_author._tavily_enabled() is False


def test_evidence_tools_local_only_without_key(monkeypatch):
    monkeypatch.setattr(spec_author, "_tavily_enabled", lambda: False)
    tm = spec_author._evidence_tools("/tmp", None)
    assert set(tm) == {"search_code", "read_file"}


def test_evidence_tools_adds_search_docs_with_key(monkeypatch):
    monkeypatch.setattr(spec_author, "_tavily_enabled", lambda: True)
    seen = {}

    def fake_search(query, max_results=5):
        seen["q"] = query
        return [{"title": "T", "url": "http://u", "content": "c"}]

    monkeypatch.setattr(tools_mod, "search_docs", fake_search)
    tm = spec_author._evidence_tools("/tmp", None)
    assert "search_docs" in tm
    out = tm["search_docs"]("openspec")
    assert "T" in out and "http://u" in out
    assert seen["q"] == "openspec"


def test_evidence_tools_search_docs_empty(monkeypatch):
    monkeypatch.setattr(spec_author, "_tavily_enabled", lambda: True)
    monkeypatch.setattr(tools_mod, "search_docs", lambda q, max_results=5: [])
    out = spec_author._evidence_tools("/tmp", None)["search_docs"]("x")
    assert out == "нет результатов"
