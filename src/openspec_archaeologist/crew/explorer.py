"""Persona: Explorer — scans the repository and builds a CodeMap.

Deterministic filesystem scan (fast, cheap); no LLM needed for the map
itself. Mirrors the ``crew_template`` idea of a persona with a narrow,
well-bounded job.
"""
from __future__ import annotations

from pathlib import Path

from ..memory import rolling_summary
from ..models import CodeMap
from ..state import ArchaeologistState
from .. import trace
from ..tools import detect_languages, iter_files

ENTRY_HINTS = ("main", "index", "app", "cli", "server", "play", "crt0", "start", "build")
TEST_HINTS = ("test", "spec", "_test", ".test.", "kross-test")


def _is_test(rel: str) -> bool:
    low = rel.lower()
    return any(h in low for h in TEST_HINTS)


def _is_entry(rel: str) -> bool:
    stem = Path(rel).stem.lower()
    return stem in ENTRY_HINTS or any(rel.lower().endswith(x) for x in ("main.c", "crt0.s"))


def explore(state: ArchaeologistState) -> dict:
    """Node: produce ``code_map`` and record the analysis summary."""
    repo = state["repo_path"]
    root = Path(repo)
    files = sorted(str(p.relative_to(root)) for p in iter_files(root))

    top_level = sorted({f.split("/")[0] for f in files})
    modules = [f for f in files if Path(f).suffix.lower() in {".c", ".py", ".js", ".ts", ".s"}]
    tests = [f for f in files if _is_test(f)]
    entries = [f for f in files if _is_entry(f)]

    readme = ""
    for cand in ("README.md", "README_RU.md", "readme.md", "README.rst"):
        if (root / cand).is_file():
            readme = (root / cand).read_text(encoding="utf-8", errors="replace")[:4000]
            break

    code_map = CodeMap(
        languages=detect_languages(repo),
        top_level=top_level,
        entry_points=entries[:20] or modules[:5],
        modules=modules[:60],
        tests=tests[:30],
        readme_excerpt=readme,
        summary=(
            f"{len(files)} файлов, языки: {', '.join(list(detect_languages(repo))[:6])}; "
            f"точек входа ~{len(entries)}; тестов ~{len(tests)}"
        ),
    )
    log = list(state.get("log", []))
    log.append(trace.emit(f"[Explorer] {code_map.summary}"))
    scratch = rolling_summary(state.get("scratch", ""), f"Explorer: {code_map.summary}")
    return {"code_map": code_map, "log": log, "scratch": scratch, "cycles": state.get("cycles", 0) or 0}
