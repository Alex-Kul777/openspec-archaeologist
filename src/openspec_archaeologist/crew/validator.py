"""Persona: Validator (Critic) — checks fidelity/coverage of the reconstruction.

The reflection driver (pattern 2). Verifies that requirements are grounded in
code, finds missing or malformed ones, and returns a structured Critique with a
verdict (``ok``). Replies over A2A (ADR-006).
"""
from __future__ import annotations

import json

from .. import llm
from ..a2a import A2ATask
from ..memory import rolling_summary, trim_log
from ..models import Critique, Reconstruction
from ..state import ArchaeologistState
from ..tools import CodeIndex
from .. import trace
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


def validate(state: ArchaeologistState) -> dict:
    """Node: produce ``critique`` (Critique); A2A reply; advance Reflector cycle."""
    recon: Reconstruction = state["reconstruction"]
    index: CodeIndex | None = state.get("_index")

    payload = json.dumps(
        [s.model_dump() for s in recon.specs], ensure_ascii=False
    )[:12000]
    contexts = []
    for s in recon.specs[:6]:
        if index is not None:
            hits = index.search(s.domain, k=2)
            contexts.append(f"## {s.domain}\n" + "\n".join(h["path"] for h in hits))
    user = (
        f"Восстановленные спеки (JSON):\n{payload}\n\n"
        f"Файлы-кандидаты по доменам:\n" + "\n".join(contexts)
    )
    critique = llm.structured(SYSTEM, user, Critique)

    task = A2ATask(initiator="spec-author", responder="validator")
    m = task.send("critique", {"ok": critique.ok, "issues": len(critique.issues)}, state="completed")
    a2a = list(state.get("a2a", [])) + task.transcript()

    cycles = int(state.get("cycles", 0)) + 1
    max_cycles = int(state.get("max_cycles", 2))
    branch = router.reflect({**state, "critique": critique, "cycles": cycles})
    note = (
        f"Validator: ok={critique.ok} fidelity={critique.fidelity_score:.2f} "
        f"issues={len(critique.issues)} (cycle {cycles}/{state.get('max_cycles', 2)})"
    )
    log = trim_log(list(state.get("log", [])) + [
        trace.emit(trace.call(llm.structured, "→ Critique")),
        trace.emit(trace.a2a(m.sender, m.receiver, m.performative, m.state, task.id)),
        trace.emit(f"[{note.split(':')[0]}] {note.split(': ', 1)[1]}"),
        trace.emit(f"[Reflector] ok={critique.ok} цикл {cycles}/{max_cycles} → '{branch}'"),
    ])
    scratch = rolling_summary(state.get("scratch", ""), note)
    return {"critique": critique, "a2a": a2a, "cycles": cycles, "log": log, "scratch": scratch}
