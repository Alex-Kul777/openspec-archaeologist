"""Persona: Validator (Critic) — checks fidelity/coverage of the reconstruction.

The reflection driver (pattern 2). Verifies that requirements are grounded in
code, finds missing or malformed ones, and returns a structured Critique with a
verdict (``ok``). Replies over A2A (ADR-006).

Transport (change ``mcp-a2a-transport``): the *judging* can run in-process
(default) or be delegated to a separate **MCP validator service**
(``mcp_validator_server.py``) so the SpecAuthor↔Validator A2A exchange is truly
inter-process. Switch with ``A2A_TRANSPORT=inproc|mcp``; the MCP path falls back
to the in-process judge if the service is unavailable.
"""
from __future__ import annotations

import json
import os
import shlex
import sys

from .. import llm
from .. import trace
from ..a2a import A2ATask
from ..memory import rolling_summary, trim_log
from ..models import Critique, CritiqueIssue, Reconstruction
from ..state import ArchaeologistState
from ..tools import CodeIndex
from . import router  # Reflector pattern (criterion 2): log the loop decision

SYSTEM = """Ты — Validator (критик) в агентской крю OpenSpec Archaeologist.
Ты проверяешь восстановленные спецификации на верность реальному коду.

Оцени:
- fidelity_score (0..1): доля требований, подтверждаемых кодом (не выдуманных).
- coverage_score (0..1): насколько полно покрыты ключевые подсистемы.
- issues: конкретные проблемы. kind ∈
  fabricated (нет опоры в коде), unsupported (слабая опора),
  missing (очевидное поведение не описано), malformed (нет SHALL / нет WHEN-THEN),
  contradiction (противоречие коду).
- ok=true, только если fidelity_score ≥ 0.8 и нет issues kind=fabricated/contradiction.

Будь строг, но справедлив: не придирайся к стилю."""


# ------------------------------------------------------------------ judging --- #
def _contexts(recon: Reconstruction, index: CodeIndex | None) -> str:
    """Candidate files per domain (RAG top-2 paths) — the judge's grounding."""
    contexts = []
    for s in recon.specs[:6]:
        if index is not None:
            hits = index.search(s.domain, k=2)
            contexts.append(f"## {s.domain}\n" + "\n".join(h["path"] for h in hits))
    return "\n".join(contexts)


def _user_prompt(recon: Reconstruction, contexts: str) -> str:
    payload = json.dumps([s.model_dump() for s in recon.specs], ensure_ascii=False)[:12000]
    return (
        f"Восстановленные спеки (JSON):\n{payload}\n\n"
        f"Файлы-кандидаты по доменам:\n{contexts}"
    )


def _language_issues(recon: Reconstruction) -> list[CritiqueIssue]:
    """SPEC_LANG=ru: список НЕ блокирующих замечаний о полях без кириллицы.

    Дублируются и в LLM-judge, и в эвристике. ``kind="language"`` НЕ участвует
    в вычислении ``ok`` — это сигнал для Reflector/ревью, не блокер.
    """
    try:
        from ..config import Settings as _Settings
        lang = _Settings.from_env().spec_lang
    except Exception:  # noqa: BLE001 - config optional in offline tests
        lang = "en"
    if lang != "ru":
        return []
    try:
        from .spec_author import _is_russian as _ru_ok
    except Exception:  # noqa: BLE001
        return []
    out: list[CritiqueIssue] = []

    def _flag(dom: str, label: str, val: str) -> None:
        if val and not _ru_ok(val):
            out.append(CritiqueIssue(
                domain=dom, kind="language",
                detail=f"поле не по-русски при SPEC_LANG=ru: {label}",
                suggestion="Переведите прозу на русский, сохранив идентификаторы и SHALL",
            ))

    for s in recon.specs:
        _flag(s.domain, "purpose", s.purpose)
        for r in s.requirements:
            _flag(s.domain, f"name:{r.name}", r.name)
            _flag(s.domain, f"text:{r.name}", r.text)
            for sc in r.scenarios:
                _flag(s.domain, f"scenario.name:{sc.name}", sc.name)
                _flag(s.domain, f"scenario.when:{sc.name}", sc.when)
                _flag(s.domain, f"scenario.then:{sc.name}", sc.then)
    return out


def judge(recon: Reconstruction, index: CodeIndex | None = None,
          contexts: str | None = None) -> Critique:
    """LLM judge (in-process). ``contexts`` lets a remote caller pre-compute them."""
    if contexts is None:
        contexts = _contexts(recon, index)
    critique = llm.structured(SYSTEM, _user_prompt(recon, contexts), Critique)
    # SPEC_LANG=ru: добавляем НЕ блокирующие language-замечания (сигнал, не ok).
    critique.issues.extend(_language_issues(recon))
    return critique


def heuristic_critique(recon: Reconstruction) -> Critique:
    """Deterministic no-LLM judge (offline tests / graceful degradation).

    Fidelity = share of requirements whose ``evidence`` is non-empty; coverage is
    a coarse ratio of reconstructed domains; malformed = requirement without the
    word SHALL. No network, fully deterministic.
    """
    reqs = [r for s in recon.specs for r in s.requirements]
    total = len(reqs)
    backed = sum(1 for r in reqs if r.evidence)
    issues: list[CritiqueIssue] = []
    for s in recon.specs:
        for r in s.requirements:
            if "SHALL" not in r.text.upper():
                issues.append(CritiqueIssue(
                    domain=s.domain, kind="malformed",
                    detail=f"требование без SHALL: {r.name}",
                    suggestion="Переформулируйте с нормативным SHALL",
                ))
    # SPEC_LANG=ru: диагностируем поля без кириллицы (не блокирует ok).
    issues.extend(_language_issues(recon))
    fidelity = (backed / total) if total else 0.0
    coverage = min(1.0, len(recon.specs) / 5.0)
    ok = fidelity >= 0.8 and not any(i.kind in ("fabricated", "contradiction") for i in issues)
    return Critique(ok=ok, fidelity_score=round(fidelity, 3),
                    coverage_score=round(coverage, 3), issues=issues,
                    summary="heuristic (no-LLM judge)")


# ---------------------------------------------------------------- transport --- #
def a2a_transport() -> str:
    """Selected A2A judging transport: ``inproc`` (default) or ``mcp``."""
    return (os.environ.get("A2A_TRANSPORT", "inproc").strip().lower() or "inproc")


def validator_cmd() -> list[str]:
    """argv of the validator MCP service (``VALIDATOR_MCP_CMD`` or ``python -m …``)."""
    raw = os.environ.get("VALIDATOR_MCP_CMD", "").strip()
    if raw:
        return shlex.split(raw)
    return [sys.executable, "-m", "openspec_archaeologist.mcp_validator_server"]


def _validate_via_mcp(recon: Reconstruction, index: CodeIndex | None) -> Critique:
    """Ask the external validator MCP service for a Critique (inter-process A2A)."""
    from ..mcp_client import call_server_tool_argv

    contexts = _contexts(recon, index)
    raw = call_server_tool_argv(
        validator_cmd(), "validate_critique",
        {"specs": [s.model_dump() for s in recon.specs], "contexts": contexts},
        timeout=180,
    )
    return Critique(**json.loads(raw))


# --------------------------------------------------------------------- node --- #
def validate(state: ArchaeologistState) -> dict:
    """Node: produce ``critique`` (Critique); A2A reply; advance Reflector cycle."""
    recon: Reconstruction = state["reconstruction"]
    index: CodeIndex | None = state.get("_index")

    via = a2a_transport()
    critique: Critique
    if via == "mcp":
        try:
            critique = _validate_via_mcp(recon, index)
        except Exception as exc:  # noqa: BLE001 - graceful fallback to in-process judge
            critique = judge(recon, index)
            via = "inproc"
            trace.emit(trace.note(f"A2A mcp недоступен ({exc}) → inproc"))
        critique_line = trace.note("Validator: Critique via MCP (external service)")
    else:
        critique = judge(recon, index)
        critique_line = trace.call(llm.structured, "→ Critique")

    task = A2ATask(initiator="spec-author", responder="validator")
    m = task.send("critique", {"ok": critique.ok, "issues": len(critique.issues), "via": via},
                  state="completed")
    a2a = list(state.get("a2a", [])) + task.transcript()

    cycles = int(state.get("cycles", 0)) + 1
    max_cycles = int(state.get("max_cycles", 2))
    branch = router.reflect({**state, "critique": critique, "cycles": cycles})
    note = (
        f"Validator: ok={critique.ok} fidelity={critique.fidelity_score:.2f} "
        f"issues={len(critique.issues)} (cycle {cycles}/{state.get('max_cycles', 2)}, via={via})"
    )
    log = trim_log(list(state.get("log", [])) + [
        trace.emit(critique_line),
        trace.emit(trace.a2a(m.sender, m.receiver, m.performative, m.state, task.id)),
        trace.emit(f"[{note.split(':')[0]}] {note.split(': ', 1)[1]}"),
        trace.emit(f"[Reflector] ok={critique.ok} цикл {cycles}/{max_cycles} → '{branch}'"),
    ])
    scratch = rolling_summary(state.get("scratch", ""), note)
    return {"critique": critique, "a2a": a2a, "cycles": cycles, "log": log, "scratch": scratch}
