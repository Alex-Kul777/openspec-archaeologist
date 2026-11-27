"""Memory management — short-term trimming/summarization + long-term store.

Course Занятие 3 (Память и управление состоянием) maps here:

* Short-term: the graph state keeps the running log and the messages channel
  bounded — trim_log / trim_messages cut the tail and rolling_summary maintains
  the scratch channel (the compacted version that goes into prompts instead of
  the full history).
* Long-term: persona observations are appended to plain markdown files in
  memory/ (portable across sessions; no secrets, deterministic — ADR-012).

All functions are deterministic (no LLM calls) so runs stay reproducible.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

#: How many recent log lines survive trimming. Kept generous so the human-facing
#: run log retains the full chronology (Explorer/Analyst/Router/…); the real
#: short-term memory bound is the ``scratch`` rolling summary (SCRATCH_BUDGET).
KEEP_LAST = 100

#: Character budget for the rolling scratch summary (~ tokens * 4).
SCRATCH_BUDGET = 600

#: Long-term store root (relative to CWD by default; overridable for tests).
MEMORY_DIR = Path("memory")

_SECRET_RE = re.compile(r"(api[_-]?key|token|secret|password|authorization)", re.IGNORECASE)


def trim_log(log: list, keep_last: int = KEEP_LAST) -> list:
    """Return the most recent keep_last log lines (short-term trimming)."""
    return list(log[-keep_last:])


def trim_messages(messages: list, keep_last: int = 12) -> list:
    """Return the most recent keep_last messages (dialog short-term memory)."""
    return list(messages[-keep_last:])


def approx_tokens(text: str) -> int:
    """Cheap token estimate (~4 chars per token) — no tokenizer dependency."""
    return max(1, len(text) // 4)


def trim_by_tokens(text: str, budget: int) -> str:
    """Keep the tail of text within an approximate token budget."""
    budget_chars = budget * 4
    if len(text) <= budget_chars:
        return text
    return "…" + text[-budget_chars:]


def rolling_summary(scratch: str, note: str, budget: int = SCRATCH_BUDGET) -> str:
    """Fold note into the rolling summary with oldest-first truncation.

    Instead of feeding the whole research log to the next LLM call, nodes pass
    the compacted summary (course Занятие 3, «Messages summarization»).
    """
    stamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
    line = "[%s] %s" % (stamp, note.strip())
    parts = [p.strip() for p in (scratch or "").splitlines() if p.strip()]
    parts.append(line)
    out = "\n".join(parts)
    while approx_tokens(out) > budget and len(parts) > 1:
        parts.pop(0)  # drop the oldest entry
        out = "\n".join(parts)
    return out


def _slug(name: str) -> str:
    base = Path(name).name if ("/" in name) else name
    return re.sub(r"[^A-Za-z0-9._-]+", "_", base)[:60] or "repo"


def _looks_secret(note: str) -> bool:
    return bool(_SECRET_RE.search(note))


def save_observation(repo: str, note: str, memory_dir=None) -> Path:
    """Append a long-term observation about repo to memory/<repo>.md.

    Observations survive across sessions (file store, course Занятие 3,
    «Управление долгосрочной памятью»). Notes that look like secrets are
    refused, not stored.
    """
    if _looks_secret(note):
        raise ValueError("наблюдение похоже на секрет (key/token/…) — в memory/ не пишем")
    root = Path(memory_dir) if memory_dir else MEMORY_DIR
    root.mkdir(parents=True, exist_ok=True)
    path = root / ("%s.md" % _slug(repo))
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with path.open("a", encoding="utf-8") as fh:
        fh.write("- %s — %s\n" % (stamp, note.strip()))
    return path


def load_observations(repo: str, memory_dir=None) -> str:
    """Read back the long-term observations for repo (empty string if none)."""
    root = Path(memory_dir) if memory_dir else MEMORY_DIR
    path = root / ("%s.md" % _slug(repo))
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()
