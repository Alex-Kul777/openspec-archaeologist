"""Tiny run-trace helpers — timestamped markers that name the module/method.

The terminal log should *prove* the pipeline's work (course alignment matrix)
**live**: every block boundary carries a wall-clock stamp (``ЧЧ:ММ:СС``) and the
exact callable being invoked (``module.method``), so a reviewer can follow which
code runs at each moment — and long stages no longer look "frozen", because each
line is emitted the moment it happens.

A global *sink* is set by the CLI (``set_sink(print)``) so markers stream to the
terminal immediately; with no sink (tests, library use) the helpers are pure and
just return the formatted line.
"""
from __future__ import annotations

from datetime import datetime
from typing import Callable

_sink: Callable[[str], None] | None = None


def set_sink(fn: Callable[[str], None] | None) -> None:
    """Install (or clear) the live output sink used by :func:`emit`."""
    global _sink
    _sink = fn


def emit(line: str) -> str:
    """Push a line to the live sink (if any) and return it unchanged.

    Callers do ``log.append(emit(...))`` so the same line both streams live to
    the terminal and is kept in the run log (and thus the JSON report).
    """
    if _sink is not None:
        try:
            _sink(line)
        except Exception:  # noqa: BLE001 - never let output break the run
            pass
    return line


def stamp() -> str:
    """Local wall-clock time as ``HH:MM:SS``."""
    return datetime.now().strftime("%H:%M:%S")


def where(obj) -> str:
    """Dotted ``module.method`` for a callable (package prefix stripped)."""
    if isinstance(obj, str):
        return obj
    mod = (getattr(obj, "__module__", "") or "").replace("openspec_archaeologist.", "")
    qual = getattr(obj, "__qualname__", None) or getattr(obj, "__name__", str(obj))
    return f"{mod}.{qual}" if mod else qual


def start(name: str, obj=None, note: str = "") -> str:
    """``[HH:MM:SS] ▶ START <name>  ⇐ module.method  (note)``."""
    src = f"  ⇐ {where(obj)}" if obj is not None else ""
    extra = f"  ({note})" if note else ""
    return f"[{stamp()}] ▶ START {name}{src}{extra}"


def end(name: str, evidence: str = "", tok: int | None = None, dt: float | None = None) -> str:
    """``[HH:MM:SS] ■ END   <name>  (evidence)  +N tok  T s``."""
    parts: list[str] = []
    if evidence:
        parts.append(f"({evidence})")
    if tok is not None:
        parts.append(f"+{tok} tok")
    if dt is not None:
        parts.append(f"{dt:.1f}s")
    return f"[{stamp()}] ■ END   {name}  {'  '.join(parts)}".rstrip()


def call(obj, note: str = "") -> str:
    """``[HH:MM:SS] · module.method  (note)`` — a named sub-call inside a block."""
    extra = f"  ({note})" if note else ""
    return f"[{stamp()}] · {where(obj)}{extra}"


def note(text: str) -> str:
    """``[HH:MM:SS] • text`` — a free-form progress note inside a block."""
    return f"[{stamp()}] • {text}"
