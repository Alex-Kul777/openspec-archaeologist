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

import os
import re
import shlex
from datetime import datetime, timezone
from pathlib import Path

#: How many recent log lines survive trimming. Kept generous so the human-facing
#: run log retains the full chronology (Explorer/Analyst/Router/…); the real
#: short-term memory bound is the ``scratch`` rolling summary (SCRATCH_BUDGET).
KEEP_LAST = 100

#: Character budget for the rolling scratch summary (~ tokens * 4).
SCRATCH_BUDGET = 600

#: Long-term store root (relative to CWD by default; overridable for tests/server).
MEMORY_DIR = Path(os.environ.get("MEMORY_DIR", "memory"))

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


# --------------------------------------------------- long-term (PostgreSQL) --- #
def postgres_dsn() -> str | None:
    """DSN for the long-term memory DB (``DATABASE_URL`` or ``POSTGRES_DSN``)."""
    return (os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_DSN") or "").strip() or None


def _pg_conn(dsn: str):
    """Open a psycopg connection and ensure the long-term memory schema."""
    import psycopg

    conn = psycopg.connect(dsn, connect_timeout=5)
    with conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS long_term_memory ("
            "id BIGSERIAL PRIMARY KEY, repo TEXT NOT NULL, "
            "ts TIMESTAMPTZ NOT NULL DEFAULT now(), note TEXT NOT NULL)"
        )
        cur.execute("CREATE INDEX IF NOT EXISTS ltm_repo_idx ON long_term_memory (repo)")
    conn.commit()
    return conn


def pg_save_observation(repo: str, note: str, dsn: str | None = None) -> str:
    """Append one long-term observation about repo to the Postgres store."""
    if _looks_secret(note):
        raise ValueError("наблюдение похоже на секрет (key/token/…) — в БД не пишем")
    dsn = dsn or postgres_dsn()
    if not dsn:
        raise RuntimeError("DATABASE_URL/POSTGRES_DSN не задан")
    conn = _pg_conn(dsn)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO long_term_memory (repo, note) VALUES (%s, %s)",
                (repo, note.strip()),
            )
        conn.commit()
    finally:
        conn.close()
    return f"postgres:long_term_memory[{repo}]"


def pg_load_observations(repo: str, dsn: str | None = None, limit: int = 50) -> str:
    """Read back the most recent long-term observations for repo (oldest first)."""
    dsn = dsn or postgres_dsn()
    if not dsn:
        raise RuntimeError("DATABASE_URL/POSTGRES_DSN не задан")
    conn = _pg_conn(dsn)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT ts, note FROM long_term_memory WHERE repo=%s ORDER BY ts DESC LIMIT %s",
                (repo, limit),
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    return "\n".join(f"- {ts.isoformat(timespec='seconds')} — {note}" for ts, note in reversed(rows))


def store_save(repo: str, note: str, *, dsn: str | None = None, use_db: bool = True) -> str:
    """Save directly to the store (Postgres if DSN, else file) — no MCP dispatch."""
    dsn = dsn or postgres_dsn()
    if use_db and dsn:
        try:
            return pg_save_observation(repo, note, dsn)
        except Exception:  # noqa: BLE001 - DB is an enhancement; never break the run
            pass
    return str(save_observation(repo, note))


def store_load(repo: str, *, dsn: str | None = None, use_db: bool = True) -> str:
    """Read directly from the store (Postgres if DSN, else file) — no MCP dispatch."""
    dsn = dsn or postgres_dsn()
    if use_db and dsn:
        try:
            value = pg_load_observations(repo, dsn)
            if value:
                return value
        except Exception:  # noqa: BLE001 - fall back to files
            pass
    return load_observations(repo)


def store_list(*, dsn: str | None = None, use_db: bool = True) -> list[str]:
    """Distinct repo identifiers present in the store."""
    dsn = dsn or postgres_dsn()
    if use_db and dsn:
        try:
            conn = _pg_conn(dsn)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT DISTINCT repo FROM long_term_memory ORDER BY repo")
                    return [r[0] for r in cur.fetchall()]
            finally:
                conn.close()
        except Exception:  # noqa: BLE001 - fall back to files
            pass
    root = MEMORY_DIR
    if not root.is_dir():
        return []
    return sorted(p.stem for p in root.glob("*.md"))


def memory_mcp_cmd() -> list[str] | None:
    """argv of the memory MCP server from ``MEMORY_MCP_CMD`` (None if unset)."""
    raw = os.environ.get("MEMORY_MCP_CMD", "").strip()
    return shlex.split(raw) if raw else None


def remember(repo: str, note: str, *, dsn: str | None = None, use_db: bool = True) -> str:
    """Save a long-term observation: via memory-MCP server if configured, else store."""
    cmd = memory_mcp_cmd()
    if cmd:
        try:
            from .mcp_client import call_server_tool_argv
            return call_server_tool_argv(cmd, "mem_save", {"repo": repo, "note": note}, timeout=30)
        except Exception:  # noqa: BLE001 - MCP is optional; fall back to the store
            pass
    return store_save(repo, note, dsn=dsn, use_db=use_db)


def recall(repo: str, *, dsn: str | None = None, use_db: bool = True) -> str:
    """Read long-term observations: via memory-MCP server if configured, else store."""
    cmd = memory_mcp_cmd()
    if cmd:
        try:
            from .mcp_client import call_server_tool_argv
            return call_server_tool_argv(cmd, "mem_load", {"repo": repo}, timeout=30)
        except Exception:  # noqa: BLE001 - MCP is optional; fall back to the store
            pass
    return store_load(repo, dsn=dsn, use_db=use_db)
