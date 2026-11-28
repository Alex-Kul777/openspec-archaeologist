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

import json
import subprocess
import uuid
from datetime import datetime
from pathlib import Path
from typing import Callable, Sequence, TextIO, Tuple

_sink: Callable[[str], None] | None = None
_buffer: list[str] = []
_verbose: bool = False
_color: bool = False
_jsonl_fh: TextIO | None = None
_run_id: str = ""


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
    """Stream ``line`` to the sink (if any), keep it in the buffer, return it.

    When colour is enabled the *sink* receives the ANSI-painted line while the
    in-memory buffer and the JSONL export keep the plain text, so machine
    formats (``report.json``, ``*.jsonl``) never contain escape codes.
    """
    _buffer.append(line)
    _write_jsonl(line)
    if _sink is not None:
        try:
            _sink(paint(line))
        except Exception:  # noqa: BLE001 - never let output break the run
            pass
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


def a2a(sender: str, receiver: str, performative: str, state: str,
        task: str = "") -> str:
    """An A2A protocol hop: ``· a2a <from>→<to> <performative> (<state>) task=…``."""
    t = f"  task={task}" if task else ""
    return f"[{stamp()}] · a2a {sender}→{receiver} {performative} ({state}){t}"


def issue_summary(issues: Sequence[object]) -> str:
    """Compact breakdown of Validator issues by kind (for a block END marker)."""
    kinds: dict[str, int] = {}
    for it in issues:
        k = getattr(it, "kind", "?")
        kinds[k] = kinds.get(k, 0) + 1
    return ", ".join(f"{k}×{v}" for k, v in kinds.items()) or "нет"


# ------------------------------------------------------- run identity (sha) --- #
def new_run_id() -> str:
    """A sortable, unique run id: ``YYYYMMDDTHHMMSS-<6 hex>`` (correlation key)."""
    return datetime.now().strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]


def set_run_id(rid: str) -> None:
    global _run_id
    _run_id = rid or ""


def run_id() -> str:
    """The current run id (empty until :func:`set_run_id` is called)."""
    return _run_id


def git_sha(path: str | Path | None = None) -> str:
    """Short ``git`` HEAD of the *product* (or ``path``); ``unknown`` if absent.

    Best-effort: a missing ``git`` binary or a non-repo directory must never
    break a run — the header simply shows ``unknown``.
    """
    root = Path(path) if path is not None else Path(__file__).resolve().parents[2]
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5,
        )
        if out.returncode == 0:
            return out.stdout.strip() or "unknown"
    except Exception:  # noqa: BLE001 - identity is informational only
        pass
    return "unknown"


# ------------------------------------------------------------- ANSI colour --- #
_RESET = "\033[0m"
#: Colour per marker kind (kept deliberately low-key so a screencast stays readable).
_COLOR_BY_KIND = {
    "progress": "\033[92m",  # bright green — cycle progress / ETA
    "a2a": "\033[96m",       # bright cyan  — agent-to-agent exchange
    "start": "\033[32m",     # green   — block begins
    "end": "\033[36m",       # cyan    — block ends
    "llm": "\033[35m",       # magenta — LLM call detail
    "tool": "\033[34m",      # blue    — tool call detail
    "rag": "\033[34m",       # blue    — RAG search detail
    "retry": "\033[33m",     # yellow  — transient retry
    "rule": "\033[1m",       # bold    — section rule
    "totals": "\033[2m",     # dim     — running totals
    "artifact": "\033[2m",   # dim     — artefact written
    "note": "\033[2m",       # dim     — free-form note
}


def set_color(flag: bool) -> None:
    """Enable/disable ANSI colour on the live sink."""
    global _color
    _color = bool(flag)


def color_enabled() -> bool:
    return _color


def kind_of(line: str) -> str:
    """Classify a trace line into a marker kind (used for colour + JSONL)."""
    if "⟨" in line:
        return "progress"
    if "▶ START" in line:
        return "start"
    if "■ END" in line:
        return "end"
    if "· a2a" in line:
        return "a2a"
    if "· LLM" in line:
        return "llm"
    if "· tool" in line:
        return "tool"
    if "· RAG" in line:
        return "rag"
    if "! retry" in line:
        return "retry"
    if "═" in line:
        return "rule"
    if "Σ" in line:
        return "totals"
    if "• записан" in line:
        return "artifact"
    return "note"


def paint(line: str) -> str:
    """Wrap ``line`` in ANSI colour for its kind (no-op when colour is off)."""
    if not _color:
        return line
    code = _COLOR_BY_KIND.get(kind_of(line))
    return f"{code}{line}{_RESET}" if code else line


# -------------------------------------------------------------- JSONL sink --- #
def set_jsonl(path: str | None) -> None:
    """Open ``path`` for the machine-readable JSONL log (one JSON object/line).

    Passing ``None`` closes any open file. Each emitted line is mirrored here as
    ``{"ts": <iso>, "kind": <marker kind>, "line": <plain text>}``.
    """
    global _jsonl_fh
    close_jsonl()
    if path:
        _jsonl_fh = open(path, "w", encoding="utf-8")


def close_jsonl() -> None:
    """Flush and close the JSONL sink (idempotent)."""
    global _jsonl_fh
    if _jsonl_fh is not None:
        try:
            _jsonl_fh.close()
        finally:
            _jsonl_fh = None


def jsonl_open() -> bool:
    return _jsonl_fh is not None


def _write_jsonl(line: str) -> None:
    if _jsonl_fh is None:
        return
    rec = {"ts": datetime.now().isoformat(timespec="seconds"),
           "kind": kind_of(line), "line": line}
    _jsonl_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    _jsonl_fh.flush()


# ------------------------------------------------------ cycle progress/ETA --- #
def _bar(done: int, total: int, width: int = 10) -> str:
    """A fixed-width ``█/░`` bar for ``done``/``total``."""
    if total <= 0:
        return "░" * width
    filled = max(0, min(width, int(round(width * done / total))))
    return "█" * filled + "░" * (width - filled)


def hms(sec: float | None) -> str:
    """Human duration: ``42s`` / ``3m05s`` / ``1h02m``."""
    if sec is None:
        return "—"
    sec = max(0.0, float(sec))
    if sec < 60:
        return f"{sec:.0f}s"
    m, s = divmod(int(round(sec)), 60)
    if m < 60:
        return f"{m}m{s:02d}s"
    h, m = divmod(m, 60)
    return f"{h}h{m:02d}m"


def progress(done: int, total: int, eta: float | None = None, unit: str = "",
             extra: str = "") -> str:
    """A cycle progress line with bar, percent and ETA (for long domain loops)."""
    pct = int(round(100 * done / total)) if total else 0
    u = f" {unit}" if unit else ""
    eta_s = f"  ETA ~{hms(eta)}" if eta is not None else ""
    return f"[{stamp()}] ⟨{done}/{total}{u}⟩ {_bar(done, total)} {pct}%{eta_s}{extra}"
