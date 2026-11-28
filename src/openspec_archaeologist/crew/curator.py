"""Persona: Curator — assembles the reconstructed OpenSpec directory on disk.

Writes ``openspec/specs/<domain>/spec.md`` (Requirement + Scenario), a change
folder with ``proposal.md`` / ``design.md`` / ``tasks.md``, and a
``config.yaml`` marker (ADR-005: full change-cycle artefacts).
"""
from __future__ import annotations

from pathlib import Path

import re

from ..memory import load_observations, save_observation
from ..models import Reconstruction, SpecDraft
from ..state import ArchaeologistState
from .. import trace

CHANGE_NAME = "reconstruct-base-specs"


def _strip_kw(s: str, kw: str) -> str:
    """Drop a leading WHEN/THEN keyword the model may have already included."""
    return re.sub(rf"^\s*{kw}\s*", "", s or "", flags=re.IGNORECASE).strip()


def render_spec_md(spec: SpecDraft, *, delta: bool = False) -> str:
    """Render one ``spec.md`` in OpenSpec style.

    ``delta=True`` emits the change-delta form (``## ADDED Requirements``),
    required under ``openspec/changes/**/specs/``; the stable form uses
    ``## Requirements``.
    """
    req_heading = "## ADDED Requirements" if delta else "## Requirements"
    parts = [f"# {spec.domain} Specification", "", "## Purpose", spec.purpose, "", req_heading, ""]
    for r in spec.requirements:
        parts += [f"### Requirement: {r.name}", r.text, ""]
        for sc in r.scenarios:
            parts += [
                f"#### Scenario: {sc.name}",
                f"- **WHEN** {_strip_kw(sc.when, 'WHEN')}",
                f"- **THEN** {_strip_kw(sc.then, 'THEN')}",
                "",
            ]
        if r.evidence:
            parts += [f"_Evidence: {', '.join(r.evidence)}_", ""]
    return "\n".join(parts).rstrip() + "\n"


def render_proposal(recon: Reconstruction) -> str:
    domains = ", ".join(s.domain for s in recon.specs)
    return (
        "# Reconstruct Base Specs\n\n"
        "## Why\n\nThis repository predates Spec-Driven Development and has no `openspec/`. "
        "Reconstructed automatically from the code by OpenSpec Archaeologist.\n\n"
        f"## What Changes\n\nEstablish base specifications for domains: {domains}.\n\n"
        f"## Impact\n\n{recon.summary}\n"
    )


def render_design(recon: Reconstruction) -> str:
    parts = ["# Design\n"]
    for s in recon.specs:
        parts += [f"## {s.domain}", s.design or "_(no design notes)_", ""]
    return "\n".join(parts).rstrip() + "\n"


def render_tasks(recon: Reconstruction) -> str:
    parts = ["# Tasks\n"]
    for s in recon.specs:
        parts.append(f"## {s.domain}")
        for t in s.tasks:
            mark = "x" if t.done else " "
            ev = f" _(evidence: {', '.join(t.evidence)})_" if t.evidence else ""
            parts.append(f"- [{mark}] {t.text}{ev}")
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def curate(state: ArchaeologistState) -> dict:
    """Node: write the reconstructed ``openspec/`` tree; finalise ``final_specs``."""
    # Router short-circuits here when the Analyst found no domains (route()
    # "curator" branch) — in that path ``spec_author`` never ran and
    # ``reconstruction`` is absent. Guard instead of KeyError-ing (spec: Router
    # "маршрутизирует … к сборке (если домены пусты)").
    recon: Reconstruction = state.get("reconstruction") or Reconstruction(
        specs=[], summary="домены не найдены — спецификации не порождаются"
    )
    out = Path(state.get("output_dir") or (Path(state["repo_path"]) / "openspec-reconstructed"))
    (out / "specs").mkdir(parents=True, exist_ok=True)
    change = out / "changes" / CHANGE_NAME
    (change / "specs").mkdir(parents=True, exist_ok=True)

    for s in recon.specs:
        dom_dir = out / "specs" / s.domain
        dom_dir.mkdir(parents=True, exist_ok=True)
        (dom_dir / "spec.md").write_text(render_spec_md(s), encoding="utf-8")
        (change / "specs" / s.domain).mkdir(parents=True, exist_ok=True)
        (change / "specs" / s.domain / "spec.md").write_text(
            render_spec_md(s, delta=True), encoding="utf-8"
        )

    (change / "proposal.md").write_text(render_proposal(recon), encoding="utf-8")
    (change / "design.md").write_text(render_design(recon), encoding="utf-8")
    (change / "tasks.md").write_text(render_tasks(recon), encoding="utf-8")
    (out / "config.yaml").write_text(
        'schema: spec-driven\ncontext: |\n  Reconstructed from code by OpenSpec Archaeologist.\n',
        encoding="utf-8",
    )

    log = list(state.get("log", []))
    log.append(trace.emit(f"[Curator] записано: {out}"))
    for fp in sorted(out.rglob("*")):
        if fp.is_file() and fp.name not in ("run.log",):
            log.append(trace.emit(trace.artifact(str(fp), fp.stat().st_size)))

    # Long-term persona memory: keep a durable observation about this repo
    # (course Занятие 3 «Управление долгосрочной памятью»); file store, no secrets.
    repo_name = Path((state.get("repo_url") or state["repo_path"]).rstrip("/").removesuffix(".git")).name
    try:
        memo = save_observation(repo_name, recon.summary[:300])
        log.append(trace.emit(f"[Curator] долгосрочная память: {memo}"))
    except Exception as exc:  # memory is auxiliary — reconstruction stays the deliverable
        log.append(trace.emit(f"[Curator] долгосрочная память пропущена: {exc}"))

    prior = load_observations(repo_name)
    return {"final_specs": recon, "log": log, "output_dir": str(out), "scratch": (state.get("scratch", "") + ("\n" + prior if prior else ""))[:2000]}
