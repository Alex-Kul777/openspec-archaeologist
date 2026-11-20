"""Smoke tests — no network, no LLM."""
from __future__ import annotations

from pathlib import Path

from openspec_archaeologist.crew.curator import render_spec_md
from openspec_archaeologist.models import Requirement, Scenario, SpecDraft
from openspec_archaeologist.tools import analyze_repo, detect_languages


def test_analyze_repo_brownfield(tmp_path: Path) -> None:
    (tmp_path / "main.c").write_text("int main(){return 0;}")
    result = analyze_repo(str(tmp_path))
    assert result.has_openspec is False
    assert "brownfield" in result.summary


def test_analyze_repo_with_openspec(tmp_path: Path) -> None:
    spec = tmp_path / "openspec" / "specs" / "core"
    spec.mkdir(parents=True)
    (spec / "spec.md").write_text(
        "### Requirement: X\nThe system SHALL do X.\n\n#### Scenario: s\n- **WHEN** a\n- **THEN** b\n"
    )
    result = analyze_repo(str(tmp_path))
    assert result.has_openspec is True
    assert result.spec_domains == ["core"]
    assert result.shall_count == 1
    assert result.scenario_count == 1


def test_render_strips_duplicate_keywords() -> None:
    spec = SpecDraft(
        domain="demo",
        purpose="p",
        requirements=[
            Requirement(
                name="R1",
                text="The system SHALL work.",
                scenarios=[Scenario(name="s", when="WHEN input arrives", then="THEN it works")],
            )
        ],
    )
    md = render_spec_md(spec)
    assert "**WHEN** input arrives" in md
    assert "WHEN WHEN" not in md
    assert "THEN THEN" not in md


def test_render_delta_heading() -> None:
    spec = SpecDraft(domain="d", purpose="p", requirements=[Requirement(name="R", text="X SHALL Y.")])
    assert "## ADDED Requirements" in render_spec_md(spec, delta=True)
    assert "## ADDED Requirements" not in render_spec_md(spec)


def test_detect_languages(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x=1")
    (tmp_path / "b.c").write_text("int x;")
    langs = detect_languages(str(tmp_path))
    assert langs.get(".py") == 1 and langs.get(".c") == 1
