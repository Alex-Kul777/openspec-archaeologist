"""Router + Reflector — the two required MAS patterns (course criterion 2).

- **Router** (``route``): decides whether to proceed to generation or stop
  (e.g. nothing to reconstruct).
- **Reflector** (``reflect``): after validation, loops back to SpecAuthor while
  the critique is not ``ok`` and the cycle budget is not exhausted.
"""
from __future__ import annotations

from ..state import ArchaeologistState


def route(state: ArchaeologistState) -> str:
    """Router: go to spec_author, or short-circuit to curator when empty."""
    domains = state.get("domains")
    if not domains or not domains.domains:
        return "curator"
    return "spec_author"


def reflect(state: ArchaeologistState) -> str:
    """Reflector: 'revise' (loop) or 'curate' (done)."""
    critique = state.get("critique")
    cycles = int(state.get("cycles", 0))
    max_cycles = int(state.get("max_cycles", 2))
    if critique and critique.ok:
        return "curate"
    if cycles >= max_cycles:
        return "curate"
    return "revise"
