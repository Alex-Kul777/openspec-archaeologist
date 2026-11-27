"""CLI entry point.

Usage::

    python -m openspec_archaeologist.cli <repo_path_or_url> [--out DIR] [--no-rag]

Clones a URL if needed, builds the RAG index, runs the crew, and writes a
JSON report (reconstruction + critique + A2A transcript + metrics).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from . import __version__, metrics, trace
from .diagram import render_domain_svg
from .graph import run
from .tools import CodeIndex, clone_repo


def _maybe_clone(target: str) -> tuple[str, str]:
    if target.startswith(("http://", "https://", "git@")):
        trace.emit(trace.start("clone_repo", clone_repo, target))
        path = clone_repo(target)
        trace.emit(trace.end("clone_repo", Path(path).name))
        return path, target
    return target, ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="openspec-archaeologist", description=__doc__)
    ap.add_argument("repo", help="path or URL of the brownfield repository")
    ap.add_argument("--out", default="", help="output dir for the reconstructed openspec/")
    ap.add_argument("--max-cycles", type=int, default=2, help="Reflector loop budget")
    ap.add_argument("--no-rag", action="store_true", help="disable the code RAG index")
    ap.add_argument("--report", default="", help="where to write the JSON report")
    args = ap.parse_args(argv)

    # Stream every trace line live to the terminal (so long stages show progress).
    trace.set_sink(lambda line: print(line, flush=True))
    trace.emit(trace.note("старт: openspec-archaeologist"))

    repo_path, repo_url = _maybe_clone(args.repo)

    index = None
    if not args.no_rag:
        trace.emit(trace.start("build_rag_index", CodeIndex.build, repo_path))
        index = CodeIndex(repo_path).build()
        trace.emit(trace.end("build_rag_index", f"чанков={len(index.chunks)}"))

    t0 = time.time()
    final = run(
        repo_path,
        repo_url=repo_url,
        output_dir=args.out,
        max_cycles=args.max_cycles,
        index=index,
    )
    elapsed = time.time() - t0

    # Multimodal artefact: architecture diagram of the reconstructed domains.
    diagram_path = ""
    if final.get("domains"):
        target_dir = Path(args.out) if args.out else Path(".")
        diagram_path = str(render_domain_svg(final["domains"], target_dir / "architecture.svg"))
        print(f"Диаграмма: {diagram_path}")

    snapshot = metrics.METER.snapshot()
    critique = final.get("critique")
    if critique:
        print(f"\nИтог: fidelity={critique.fidelity_score:.2f} coverage={critique.coverage_score:.2f} "
              f"ok={critique.ok} issues={len(critique.issues)}")
    totals = snapshot.get("totals", {})
    print(
        f"Итого: {totals.get('total_tokens', 0)} токенов / {totals.get('calls', 0)} вызовов "
        f"/ ${snapshot.get('cost_usd', 0.0):.4f} / {elapsed:.1f}s"
    )

    report = {
        "version": __version__,
        "repo_path": repo_path,
        "repo_url": repo_url,
        "elapsed_sec": round(elapsed, 1),
        "analysis": final["analysis"].model_dump(),
        "domains": final["domains"].model_dump() if final.get("domains") else None,
        "reconstruction": final["reconstruction"].model_dump() if final.get("reconstruction") else None,
        "critique": critique.model_dump() if critique else None,
        "a2a": final.get("a2a", []),
        "log": final.get("log", []),
        "output_dir": final.get("output_dir", ""),
        "diagram": diagram_path,
        # Efficiency accounting (course 7 / ADR-012): tokens + USD per model.
        "usage": metrics.METER.snapshot(),
    }
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Отчёт: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
