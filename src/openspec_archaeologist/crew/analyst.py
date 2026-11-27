"""Persona: Analyst — decomposes the repository into domains.

Reads the CodeMap (+ README excerpt) and proposes kebab-case domains with
grounded evidence. Structured output (ADR-005).
"""
from __future__ import annotations

import json

from .. import llm
from ..models import CodeMap, DomainMap, RepoAnalysis
from ..state import ArchaeologistState
from .. import trace
from . import router  # Router pattern (criterion 2): log the chosen branch

SYSTEM = """Ты — Analyst в агентской крю OpenSpec Archaeologist.
Твоя задача — разложить brownfield-репозиторий на домены (подсистемы), каждому
из которых потом будет соответствовать openspec/specs/<domain>/spec.md.

Правила:
- domain — kebab-case id на английском (например: trade-market, ship-upgrades).
- Каждый домен должен опираться на реальные файлы/символы из карты кода (evidence).
- 3–7 доменов; слишком мелкие не выделяй, слишком крупные — дроби.
- Если часть репозитория сознательно не специфицируется (сборка, вендорные
  библиотеки) — вынеси в out_of_scope.
- Не выдумывай поведение, которого нет в коде/README."""


def _user(code_map: CodeMap, analysis: RepoAnalysis, scratch: str = "") -> str:
    mem = f"\nКраткосрочная память (scratch):\n{scratch}\n" if scratch else ""
    return (
        f"Анализ openspec/: {analysis.summary}\n\n"
        f"Языки: {json.dumps(code_map.languages, ensure_ascii=False)}\n"
        f"Top-level: {', '.join(code_map.top_level)}\n"
        f"Точки входа: {', '.join(code_map.entry_points)}\n"
        f"Модули: {', '.join(code_map.modules)}\n"
        f"Тесты: {', '.join(code_map.tests)}\n\n"
        f"README (фрагмент):\n{code_map.readme_excerpt}\n"
        f"{mem}"
    )


def analyze(state: ArchaeologistState) -> dict:
    """Node: produce ``domains`` (DomainMap) via structured LLM output."""
    code_map = state["code_map"]
    analysis = state["analysis"]
    scratch = (state.get("scratch") or "")[:800]  # short-term memory into the prompt
    result = llm.structured(SYSTEM, _user(code_map, analysis, scratch), DomainMap)
    branch = router.route({**state, "domains": result})
    log = list(state.get("log", []))
    log.append(trace.emit(trace.call(llm.structured, "→ DomainMap")))
    log.append(trace.emit(f"[Analyst] домены ({len(result.domains)}): {', '.join(d.name for d in result.domains) or '—'}"))
    log.append(trace.emit(f"[Router] доменов={len(result.domains)} → ветка '{branch}'"))
    return {"domains": result, "log": log}
