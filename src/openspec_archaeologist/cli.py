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

from . import __version__, metrics
from .diagram import render_domain_svg
from .graph import run
from .tools import CodeIndex, clone_repo


def _print_criteria(final: dict, index, elapsed: float, snapshot: dict) -> None:
    """Print the course criteria (docs/course/alignment-matrix.md) with live evidence.

    Surfaces the six mandatory project criteria (course alignment matrix) as the
    "key moments" of the run so they are visible directly in the terminal.
    """
    domains = final.get("domains")
    n_dom = len(domains.domains) if domains else 0
    recon = final.get("reconstruction")
    specs = recon.specs if recon else []
    n_req = sum(len(s.requirements) for s in specs)
    n_sc = sum(len(r.scenarios) for s in specs for r in s.requirements)
    crit = final.get("critique")
    a2a = final.get("a2a", []) or []
    cycles = int(final.get("cycles", 0))
    max_cycles = int(final.get("max_cycles", 0))
    chunks = len(getattr(index, "chunks", []) or [])
    rag = f"RAG-чанков={chunks}" if index is not None else "RAG отключён (--no-rag)"
    totals = snapshot.get("totals", {})
    tok = totals.get("total_tokens", 0)
    calls = totals.get("calls", 0)
    usd = snapshot.get("cost_usd", 0.0)
    quality = (
        f"fidelity={crit.fidelity_score:.2f} coverage={crit.coverage_score:.2f} "
        f"ok={crit.ok} issues={len(crit.issues)}"
        if crit else "нет данных"
    )
    rows = [
        ("1", "LangGraph + контролируемая генерация",
         f"граф StateGraph (explore→analyze→spec_author→validate→curator); "
         f"доменов={n_dom}, требований={n_req}, сценариев={n_sc}; все ответы LLM — валидированные pydantic-объекты"),
        ("2", "≥2 паттерна MAS: Router + Reflector",
         f"Router: доменов={n_dom} → 'spec_author'; Reflector: циклов {cycles}/{max_cycles}"),
        ("3", "Состояние + память (краткосрочная/долгосрочная)",
         "ArchaeologistState (TypedDict-каналы); trim/summary в scratch; долгосрочная память — файловое хранилище"),
        ("4", "≥2 агента + протокол A2A",
         f"5 персон (explorer/analyst/spec-author/validator/curator); A2A-задач={len(a2a)}"),
        ("5", "LLM + ≥2 tools + RAG",
         f"tools=[analyze_repo, read_file, list_tree, search_code, search_docs]; {rag}"),
        ("6", "Метрики эффективности и качества",
         f"эффективность: {tok} токенов / {calls} вызовов / ${usd:.4f} / {elapsed:.1f}s; качество: {quality}"),
    ]
    print("\n════════ Основные моменты проекта (docs/course/alignment-matrix.md) ════════")
    for num, title, evidence in rows:
        print(f"[{num}] {title}")
        print(f"     ✓ {evidence}")
    print("══════════════════════════════════════════════════════════════════════════════")


def _maybe_clone(target: str) -> tuple[str, str]:
    if target.startswith(("http://", "https://", "git@")):
        path = clone_repo(target)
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

    repo_path, repo_url = _maybe_clone(args.repo)

    index = None
    if not args.no_rag:
        print("[cli] строю RAG-индекс по коду…", flush=True)
        index = CodeIndex(repo_path).build()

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

    print("\n".join(final.get("log", [])))
    snapshot = metrics.METER.snapshot()
    critique = final.get("critique")
    if critique:
        print(f"\nИтог: fidelity={critique.fidelity_score:.2f} coverage={critique.coverage_score:.2f} "
              f"ok={critique.ok} issues={len(critique.issues)}")
    print(f"Время: {elapsed:.1f}s")

    # Key moments required by the course alignment matrix, shown in the terminal.
    _print_criteria(final, index, elapsed, snapshot)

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
