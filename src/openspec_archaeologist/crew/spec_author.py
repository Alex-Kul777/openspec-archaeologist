"""Persona: SpecAuthor — writes proposal + specs (SHALL/WHEN-THEN) + design + tasks.

Per domain, grounded in RAG-retrieved code chunks (criterion 5: tools). On a
revision pass it receives the Validator's issues (Reflector loop) and must
address them. Communicates with the Validator over the A2A protocol (ADR-006).
"""
from __future__ import annotations

from .. import llm
from ..a2a import A2ATask
from ..models import Critique, DomainMap, Reconstruction, SpecDraft
from ..state import ArchaeologistState
from ..tools import CodeIndex

SYSTEM = """Ты — SpecAuthor в агентской крю OpenSpec Archaeologist.
Ты восстанавливаешь спецификации OpenSpec по реальному коду brownfield-репозитория.

Для КАЖДОГО домена выдай:
- purpose — секция Purpose (1–3 предложения).
- requirements — 2–5 требований. Текст требования ОБЯЗАН содержать слово SHALL и
  описывать только то, что подтверждается фрагментами кода ниже (никаких выдумок).
  К каждому требованию — 1–2 сценария с WHEN/THEN.
- design — краткий design.md: подход и технические решения, видимые из кода.
- tasks — 3–6 задач реализации (что нужно было бы сделать, чтобы код появился),
  с evidence (пути файлов).

Опирайся ТОЛЬКО на приведённые фрагменты кода. Если чего-то не хватает — не
додумывай, формулируй осторожно."""


def _feedback(critique: Critique | None) -> str:
    if not critique or critique.ok or not critique.issues:
        return ""
    lines = [f"- ({i.kind}) {i.domain}: {i.detail} → {i.suggestion}" for i in critique.issues]
    return "\n\nЗамечания Validator'а, которые НАДО исправить:\n" + "\n".join(lines)


def spec_author(state: ArchaeologistState) -> dict:
    """Node: produce ``reconstruction`` (Reconstruction) for all domains."""
    domains: DomainMap = state["domains"]
    critique = state.get("critique")
    index = state.get("_index")  # injected by the runner (optional)

    specs: list[SpecDraft] = []
    for d in domains.domains[:6]:
        evidence = ""
        if index is not None:
            hits = index.search(f"{d.name} {d.description}", k=4)
            evidence = "\n\n".join(
                f"### {h['path']}\n{h['text'][:1500]}" for h in hits
            )
        user = (
            f"Домен: {d.name}\nОписание: {d.description}\n"
            f"Файлы: {', '.join(d.evidence)}\n\n"
            f"Фрагменты кода:\n{evidence}{_feedback(critique)}"
        )
        draft = llm.structured(SYSTEM, user, SpecDraft)
        draft.domain = d.name
        specs.append(draft)

    recon = Reconstruction(
        specs=specs,
        summary=f"Реконструировано доменов: {len(specs)}; требований: "
        f"{sum(len(s.requirements) for s in specs)}",
    )

    # --- A2A: hand the draft to the Validator ------------------------------ #
    task = A2ATask(initiator="spec-author", responder="validator")
    task.send("inform", {"domains": [s.domain for s in specs]}, state="working")
    task.reply("input-required", {"need": "critique"}, state="input-required")
    a2a = list(state.get("a2a", [])) + task.transcript()

    log = list(state.get("log", []))
    log.append(f"[SpecAuthor] {recon.summary} (A2A task {task.id})")
    return {"reconstruction": recon, "a2a": a2a, "log": log}
