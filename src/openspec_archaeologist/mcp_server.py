"""MCP server: crew tools exposed to external hosts (course Занятие 6, ADR-014).

Runs the Model Context Protocol over stdio so any external MCP host (Claude
Desktop, IDE agents, other crews) can call the archaeologist's tools without
importing the package:

    python -m openspec_archaeologist.mcp_server

Two layers of tools are exposed:

* **file/inspection** (no LLM, no network): ``analyze_repo``, ``read_file``,
  ``list_tree``, ``detect_languages`` — mirror ``tools.py``;
* **full-cycle facade** (A, change ``extend-mcp-runtime``): ``run_analysis``
  (whole crew run), ``search_code`` (RAG over code), ``read_report`` plus the
  ``openspec://last-report`` MCP resource. These need the host's provider /
  embedding keys in the server process env (documented; not executed in tests).
"""
from __future__ import annotations

import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from . import tools

mcp = FastMCP("openspec-archaeologist")


# ------------------------------------------------------------- file tools --- #
@mcp.tool()
def analyze_repo(repo_path: str) -> dict:
    """Scan a repository: OpenSpec presence, spec domains, SHALL/scenario counts."""
    return tools.analyze_repo(repo_path).model_dump()


@mcp.tool()
def read_file(repo_path: str, rel_path: str, max_chars: int = 20000) -> str:
    """Read one text file inside the repository (bounded, traversal-safe)."""
    return tools.read_file(repo_path, rel_path, max_chars)


@mcp.tool()
def list_tree(repo_path: str, max_files: int = 4000) -> list[str]:
    """Relative paths of all files under the repository (bounded)."""
    return tools.list_tree(repo_path, max_files)


@mcp.tool()
def detect_languages(repo_path: str) -> dict:
    """Count files per extension."""
    return tools.detect_languages(repo_path)


# ------------------------------------------------------ full-cycle facade --- #
def _reports_dir() -> Path:
    """Directory where run reports live (``OA_REPORTS_DIR``, default ``out``)."""
    return Path(os.environ.get("OA_REPORTS_DIR", "out")).resolve()


def _latest_report(reports_dir: str | Path | None = None) -> str:
    """Newest ``*.json`` report in the directory (by mtime); "" if none."""
    d = Path(reports_dir).resolve() if reports_dir else _reports_dir()
    if not d.is_dir():
        return ""
    files = [p for p in d.glob("*.json") if p.is_file()]
    if not files:
        return ""
    return str(max(files, key=lambda p: p.stat().st_mtime))


@mcp.tool()
def search_code(repo_path: str, query: str, k: int = 5) -> list[dict]:
    """RAG search over the repository source (cosine over embeddings).

    Needs embedding credentials in the server process env (host key).
    """
    from .tools import CodeIndex

    index = CodeIndex(repo_path).build()
    return index.search(query, k=k)


@mcp.tool()
def run_analysis(repo: str, out: str = "", report: str = "", max_cycles: int = 2,
                 rag: bool = True) -> dict:
    """Run the full archaeologist crew on a repository and return a short digest.

    Long-running and billable: needs the provider (and embedding) keys in the
    server process env. Returns fidelity/coverage/ok + token/cost totals.
    """
    import json as _json

    from . import metrics
    from .graph import run

    index = tools.CodeIndex(repo).build() if rag else None
    final = run(repo, output_dir=out, max_cycles=max_cycles, index=index)
    critique = final.get("critique")
    snap = metrics.METER.snapshot()
    totals = snap.get("totals", {})
    digest = {
        "ok": bool(critique and critique.ok),
        "fidelity": round(critique.fidelity_score, 3) if critique else None,
        "coverage": round(critique.coverage_score, 3) if critique else None,
        "issues": len(critique.issues) if critique else None,
        "tokens": totals.get("total_tokens", 0),
        "calls": totals.get("calls", 0),
        "cost_usd": round(snap.get("cost_usd", 0.0), 4),
        "output_dir": final.get("output_dir", ""),
    }
    if report:
        Path(report).write_text(_json.dumps(final.get("report", digest), ensure_ascii=False, indent=2),
                                encoding="utf-8")
        digest["report"] = report
    return digest


@mcp.tool()
def read_report(path: str, max_chars: int = 60000) -> str:
    """Read a run report JSON (bounded, restricted to the reports directory)."""
    p = Path(path).resolve()
    root = _reports_dir()
    if root not in p.parents and p != root:
        raise ValueError(f"отчёт вне OA_REPORTS_DIR ({root}) — отказано")
    if not p.is_file():
        raise FileNotFoundError(str(p))
    return p.read_text(encoding="utf-8")[:max_chars]


@mcp.resource("openspec://last-report")
def last_report() -> str:
    """Most recent run report (JSON) from OA_REPORTS_DIR."""
    path = _latest_report()
    if not path:
        return f"Нет отчётов в {_reports_dir()} (задайте OA_REPORTS_DIR или положите *.json)."
    return Path(path).read_text(encoding="utf-8")[:60000]


def main() -> None:
    """Entry point: serve MCP over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
