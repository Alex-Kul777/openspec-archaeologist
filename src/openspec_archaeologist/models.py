"""Pydantic schemas — structured LLM output and graph state (ADR-005 pattern).

Every LLM step returns a validated object instead of free text (course
criterion 1: controlled generation). Schemas mirror the OpenSpec artefacts we
reconstruct: proposal, ``spec.md`` (Requirement + Scenario), ``design.md``,
``tasks.md``.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


# --------------------------------------------------------------------------- #
# Repository scan
# --------------------------------------------------------------------------- #
class RepoAnalysis(BaseModel):
    """Passive filesystem scan of the target repository (adapted from sdd-trainer).

    ``has_openspec=False`` is valid evidence for a brownfield repo — not an
    error. See ADR-011 / ADR-013.
    """

    repo_path: str
    has_openspec: bool = False
    spec_domains: list[str] = Field(default_factory=list)
    change_names: list[str] = Field(default_factory=list)
    shall_count: int = Field(default=0, ge=0)
    scenario_count: int = Field(default=0, ge=0)
    summary: str = ""


class CodeMap(BaseModel):
    """Structured map of the repository produced by the Explorer persona."""

    languages: dict[str, int] = Field(default_factory=dict, description="ext -> file count")
    top_level: list[str] = Field(default_factory=list, description="top-level entries")
    entry_points: list[str] = Field(default_factory=list, description="likely entry points")
    modules: list[str] = Field(default_factory=list, description="source files/dirs of interest")
    tests: list[str] = Field(default_factory=list)
    readme_excerpt: str = ""
    summary: str = ""


class DomainCandidate(BaseModel):
    """A candidate domain (subsystem) discovered by the Analyst persona."""

    name: str = Field(description="kebab-case domain id, e.g. `trade-market`")
    description: str = Field(description="what this subsystem does, grounded in the code")
    evidence: list[str] = Field(
        default_factory=list, description="file paths / symbols that justify the domain"
    )


class DomainMap(BaseModel):
    """Output of the Analyst persona: the domain decomposition of the repo."""

    domains: list[DomainCandidate]
    out_of_scope: list[str] = Field(
        default_factory=list, description="parts deliberately not speced (and why)"
    )
    summary: str = ""


# --------------------------------------------------------------------------- #
# Spec artefacts
# --------------------------------------------------------------------------- #
class Scenario(BaseModel):
    """A WHEN/THEN scenario attached to a requirement."""

    name: str
    when: str = Field(description="the trigger condition (WHEN …)")
    then: str = Field(description="the observable outcome (THEN …)")


class Requirement(BaseModel):
    """A single requirement expressed with normative SHALL language."""

    name: str
    text: str = Field(description="one sentence containing the word SHALL")
    scenarios: list[Scenario] = Field(default_factory=list)
    evidence: list[str] = Field(
        default_factory=list, description="code paths/symbols backing this requirement"
    )


class TaskItem(BaseModel):
    """An implementation task in the reconstructed change (tasks.md)."""

    text: str
    done: bool = False
    evidence: list[str] = Field(default_factory=list)


class SpecDraft(BaseModel):
    """A reconstructed per-domain spec: proposal + spec + design + tasks."""

    domain: str
    purpose: str = Field(description="the Purpose section of spec.md")
    requirements: list[Requirement]
    design: str = Field(default="", description="design.md body: approach + decisions")
    tasks: list[TaskItem] = Field(default_factory=list)


class Reconstruction(BaseModel):
    """The full set of reconstructed specs for the repository."""

    specs: list[SpecDraft]
    summary: str = ""


class CritiqueIssue(BaseModel):
    """A single problem found by the Validator."""

    domain: str
    kind: Literal["fabricated", "unsupported", "missing", "malformed", "contradiction", "language"] = Field(
        description="fabricated — no code backing; missing — obvious behavior not speced; "
        "language — prose not in the requested SPEC_LANG (non-blocking warning); etc."
    )
    detail: str
    suggestion: str = ""


class Critique(BaseModel):
    """Validator verdict over the reconstructed specs (Reflector loop input)."""

    ok: bool
    fidelity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    coverage_score: float = Field(default=0.0, ge=0.0, le=1.0)
    issues: list[CritiqueIssue] = Field(default_factory=list)
    summary: str = ""
