"""Tests for SPEC_LANG (ADR-018): default `en`, `ru` via env, glossary injection,
and that a Russian spec stays structurally valid (English keywords retained)."""
from __future__ import annotations

import types

import pytest

from openspec_archaeologist.config import Settings
from openspec_archaeologist.crew.spec_author import _is_russian, _language_directive
from openspec_archaeologist.crew.curator import render_spec_md
from openspec_archaeologist.crew.validator import heuristic_critique
from openspec_archaeologist.models import (
    Critique,
    CritiqueIssue,
    Reconstruction,
    Requirement,
    Scenario,
    SpecDraft,
)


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


# --- SPEC_LANG=ru: full Russification (Phase 1/3/4) ------------------------- #

def test_is_russian_accepts_cyrillic():
    assert _is_russian("Система SHALL загружаться") is True


def test_is_russian_rejects_english():
    assert _is_russian("The system SHALL load without errors") is False


def test_is_russian_handles_identifiers():
    # короткая фраза с длинным код-идентификатором, но кириллицы достаточно
    assert _is_russian("Функция trade_market() SHALL обрабатывать рынок") is True
    # чисто идентификаторы — не русский
    assert _is_russian("title() PAD_LEFT CHR-RAM src/main.c") is False


def test_directive_ru_contains_self_check():
    ru = _language_directive(types.SimpleNamespace(spec_lang="ru", glossary_path=None))
    low = ru.lower()
    assert "самопроверк" in low
    assert "антипример" in low
    assert "кириллиц" in low


def test_heuristic_critique_flags_english_in_ru_mode(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("SPEC_LANG", "ru")
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    recon = Reconstruction(specs=[SpecDraft(
        domain="test",
        purpose="The game SHALL load",  # English — должно быть замечено
        requirements=[Requirement(name="Загрузка", text="Система SHALL работает",
                                  evidence=["x.c"])],
    )])
    c = heuristic_critique(recon)
    kinds = [i.kind for i in c.issues]
    assert "language" in kinds
    # language-issue НЕ блокирует ok (fidelity по evidence = 1.0)
    assert c.ok is True


def test_heuristic_critique_no_language_issues_in_en_mode(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("SPEC_LANG", raising=False)
    recon = Reconstruction(specs=[SpecDraft(
        domain="test",
        purpose="The game loads",
        requirements=[Requirement(name="Boot", text="System SHALL load",
                                  evidence=["x.c"])],
    )])
    c = heuristic_critique(recon)
    assert not any(i.kind == "language" for i in c.issues)


def test_critique_issue_language_kind_valid():
    # Literal должен принимать "language" без ValidationError
    CritiqueIssue(domain="x", kind="language", detail="поле не по-русски")


def test_language_issue_object_does_not_force_not_ok():
    c = Critique(ok=True, fidelity_score=0.9, issues=[
        CritiqueIssue(domain="x", kind="language", detail="purpose in English")])
    assert c.ok is True


def test_render_spec_md_ru_name_in_heading():
    spec = SpecDraft(domain="d", purpose="Цель.",
                     requirements=[Requirement(name="Загрузка системы",
                                               text="Система SHALL загружаться.",
                                               evidence=[])])
    md = render_spec_md(spec)
    assert "### Requirement: Загрузка системы" in md


def test_language_issues_helper_ru(monkeypatch):
    from openspec_archaeologist.crew.validator import _language_issues
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("SPEC_LANG", "ru")
    recon = Reconstruction(specs=[SpecDraft(
        domain="d", purpose="English purpose only",
        requirements=[Requirement(name="Загрузка", text="Система SHALL работать",
                                  evidence=["x.c"])])])
    issues = _language_issues(recon)
    assert any(i.kind == "language" and i.domain == "d" for i in issues)


def test_language_issues_helper_en_empty(monkeypatch):
    from openspec_archaeologist.crew.validator import _language_issues
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("SPEC_LANG", raising=False)
    recon = Reconstruction(specs=[SpecDraft(
        domain="d", purpose="English",
        requirements=[Requirement(name="Boot", text="System SHALL work", evidence=["x.c"])])])
    assert _language_issues(recon) == []
