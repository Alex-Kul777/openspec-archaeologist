"""Tests for SPEC_LANG (ADR-018): default `en`, `ru` via env, glossary injection,
and that a Russian spec stays structurally valid (English keywords retained)."""
from __future__ import annotations

import types

import pytest

from openspec_archaeologist.config import Settings
from openspec_archaeologist.crew.spec_author import _language_directive
from openspec_archaeologist.crew.curator import render_spec_md
from openspec_archaeologist.models import Requirement, Scenario, SpecDraft


@pytest.fixture
def base_env(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("SPEC_LANG", raising=False)
    monkeypatch.delenv("GLOSSARY_PATH", raising=False)


def test_spec_lang_default_is_en(base_env):
    assert Settings.from_env().spec_lang == "en"


def test_spec_lang_ru_from_env(base_env, monkeypatch):
    monkeypatch.setenv("SPEC_LANG", "RU")  # case-insensitive
    assert Settings.from_env().spec_lang == "ru"


def test_spec_lang_invalid_falls_back_to_en(base_env, monkeypatch):
    monkeypatch.setenv("SPEC_LANG", "fr")
    assert Settings.from_env().spec_lang == "en"


def test_glossary_path_from_env(base_env, monkeypatch, tmp_path):
    g = tmp_path / "glossary.md"
    g.write_text("warp_fx() — эффект варп-перехода\n", encoding="utf-8")
    monkeypatch.setenv("GLOSSARY_PATH", str(g))
    assert Settings.from_env().glossary_path == str(g)


def test_directive_ru_keeps_shall_and_identifiers():
    ru = _language_directive(types.SimpleNamespace(spec_lang="ru", glossary_path=None))
    en = _language_directive(types.SimpleNamespace(spec_lang="en", glossary_path=None))
    assert "РУССК" in ru.upper()
    assert "SHALL" in ru  # normative token must be preserved verbatim
    assert "АНГЛИЙ" in en.upper()
    assert ru != en


def test_glossary_injected_into_directive(tmp_path):
    g = tmp_path / "glossary.md"
    g.write_text("warp_fx() — эффект варп-перехода\n", encoding="utf-8")
    d = _language_directive(types.SimpleNamespace(spec_lang="ru", glossary_path=str(g)))
    assert "warp_fx()" in d and "варп" in d


def test_render_russian_spec_stays_structural():
    spec = SpecDraft(
        domain="example",
        purpose="Домен описывает поведение системы.",
        requirements=[
            Requirement(
                name="Загрузка",
                text="Система SHALL загружаться без ошибок.",
                scenarios=[Scenario(name="Старт", when="запуск", then="система SHALL готова")],
                evidence=["src/main.py"],
            )
        ],
    )
    md = render_spec_md(spec)
    # Russian prose...
    assert "### Requirement: Загрузка" in md
    assert "Система SHALL загружаться" in md
    # ...but English structural keywords are intact for the validator/parser.
    assert "## Purpose" in md
    assert "#### Scenario: Старт" in md
    assert "- **WHEN** запуск" in md
    assert "- **THEN**" in md
