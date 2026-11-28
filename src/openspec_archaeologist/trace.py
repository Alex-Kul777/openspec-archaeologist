"""Run-trace helpers — live, timestamped, *detailed* markers that name the code.

Design goals (course alignment-matrix + screencast):

* **Evidence, not assertions** — every block boundary is a `▶ START`/`■ END`
  marker with wall-clock time (``ЧЧ:ММ:СС``) and the invoked ``module.method``.
* **Live** — a global *sink* (set by the CLI) prints each line immediately, so a
  long stage shows progress instead of looking frozen.
* **Detailed** — LLM calls (model, tokens, $, latency, finish), tool calls
  (name, args, size, latency), RAG (query → hits), running totals, artifacts and
  retries — everything a screencast needs to narrate the run.

With no sink (tests, library use) the helpers are pure and just return lines;
``emit`` also appends to an in-memory capture buffer so the JSON report keeps the
full stream (untrimmed).
"""
from __future__ import annotations

from datetime import datetime
from typing import Callable, Sequence, Tuple

_sink: Callable[[str], None] | None = None
_buffer: list[str] = []
_verbose: bool = False


# --------------------------------------------------------------------- sink --- #
def set_sink(fn: Callable[[str], None] | None) -> None:
    """Install (or clear) the live output sink used by :func:`emit`."""
    global _sink
    _sink = fn


def set_verbose(flag: bool) -> None:
    """Toggle extra detail (full args, hit lists) in some markers."""
    global _verbose
    _verbose = bool(flag)


def verbose() -> bool:
    return _verbose


def begin() -> None:
    """Start a fresh capture buffer (one per run)."""
    _buffer.clear()


def lines() -> list[str]:
    """Lines emitted so far (for the JSON report)."""
    return list(_buffer)


def emit(line: str) -> str:
    """Stream ``line`` to the sink (if any), keep it in the buffer, return it."""
    if _sink is not None:
        try:
            _sink(line)
        except Exception:  # noqa: BLE001 - never let output break the run
            pass
    _buffer.append(line)
    return line


# ------------------------------------------------------------------ format --- #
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


def rule(title: str) -> str:
    """A section rule ``[HH:MM:SS] ═════ ═ <title> ═ ═════``."""
    return f"[{stamp()}] {'═' * 4} {title} {'═' * 4}"


def kv(label: str, value: object) -> str:
    """A ``key: value`` config line ``[HH:MM:SS]   <label>: <value>``."""
    return f"[{stamp()}]   {label}: {value}"


def start(name: str, obj=None, note: str = "", step: int | None = None) -> str:
    """``[HH:MM:SS] ▶ START [#s] <name>  ⇐ module.method  (note)``."""
    src = f"  ⇐ {where(obj)}" if obj is not None else ""
    extra = f"  ({note})" if note else ""
    seq = f"[#{step}] " if step is not None else ""
    return f"[{stamp()}] ▶ START {seq}{name}{src}{extra}"


def end(name: str, evidence: str = "", tok: int | None = None, dt: float | None = None,
        extra: str = "") -> str:
    """``[HH:MM:SS] ■ END   <name>  (evidence)  +N tok  T s  extra``."""
    parts: list[str] = []
    if evidence:
        parts.append(f"({evidence})")
    if tok is not None:
        parts.append(f"+{tok} tok")
    if dt is not None:
        parts.append(f"{dt:.1f}s")
    if extra:
        parts.append(extra)
    return f"[{stamp()}] ■ END   {name}  {'  '.join(parts)}".rstrip()


def call(obj, note: str = "") -> str:
    """``[HH:MM:SS] · module.method  (note)`` — a named sub-call inside a block."""
    extra = f"  ({note})" if note else ""
    return f"[{stamp()}] · {where(obj)}{extra}"


def note(text: str) -> str:
    """``[HH:MM:SS] • text`` — a free-form progress note inside a block."""
    return f"[{stamp()}] • {text}"


# -------------------------------------------------------------- rich detail --- #
def llm_call(model: str, ptok: int, ctok: int, usd: float, dt: float,
             finish: str = "") -> str:
    """Per-LLM-call detail: model, tokens, cost, latency, finish reason."""
    total = ptok + ctok
    fin = f"  finish={finish}" if finish else ""
    return (f"[{stamp()}] · LLM {model}  in={ptok} out={ctok} total={total}"
            f"  ${usd:.4f}  {dt:.1f}s{fin}")


def tool_call(name: str, args: object, n_chars: int, dt: float) -> str:
    """Per-tool-call detail: name, (truncated) args, result size, latency."""
    a = str(args)
    if not _verbose and len(a) > 80:
        a = a[:77] + "…"
    return f"[{stamp()}] · tool {name}({a})  → {n_chars} chars  {dt:.2f}s"


def rag(query: str, hits: Sequence[Tuple[str, float]]) -> str:
    """RAG search detail: query → top-k hits with scores."""
    if not hits:
        return f'[{stamp()}] · RAG "{query}"  → 0 hits'
    shown = hits if _verbose else hits[:4]
    items = ", ".join(f"{p}({s:.2f})" for p, s in shown)
    more = "" if len(hits) <= len(shown) else f" +{len(hits) - len(shown)}"
    return f'[{stamp()}] · RAG "{query}"  → {len(hits)} hits: {items}{more}'


def totals(tok: int, usd: float, sec: float, prefix: str = "Σ накоплено") -> str:
    """Running totals after a block."""
    return f"[{stamp()}] • {prefix}: tokens={tok}  ${usd:.4f}  t={sec:.0f}s"


def artifact(path: str, size: int | None = None) -> str:
    """An artifact written to disk."""
    sz = f"  ({size} B)" if size is not None else ""
    return f"[{stamp()}] • записан {path}{sz}"


def retry(attempt: int, attempts: int, err: str) -> str:
    """A retry of a transient failure."""
    return f"[{stamp()}] ! retry {attempt}/{attempts}: {err[:120]}"


def issue_summary(issues: Sequence[object]) -> str:
    """Compact breakdown of Validator issues by kind (for a block END marker)."""
    kinds: dict[str, int] = {}
    for it in issues:
        k = getattr(it, "kind", "?")
        kinds[k] = kinds.get(k, 0) + 1
    return ", ".join(f"{k}×{v}" for k, v in kinds.items()) or "нет"
