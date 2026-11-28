"""LangGraph wiring — the agent crew as a stateful graph (ADR-009).

Flow::

    START → explore → analyze →「Router」→ spec_author → validate →「Reflector」→ curator → END

Conditional edges implement the Router and Reflector patterns (criterion 2).
"""
from __future__ import annotations

import time
from functools import partial

from langgraph.graph import END, START, StateGraph

from . import metrics, trace
from .crew import analyst, curator, explorer, router, spec_author, validator
from .state import ArchaeologistState


#: Per-node "key moment" metadata: (criterion from the alignment matrix, brief).
#: The brief extracts concrete evidence from the node's output for the END marker.
_NODE_META = {
    "explore": (
        "критерий 1 — LangGraph-узел / состояние",
        lambda o: o["code_map"].summary,
    ),
    "analyze": (
        "критерии 1,2 — structured-генерация + Router",
        lambda o: f"доменов={len(o['domains'].domains)}",
    ),
    "spec_author": (
        "критерии 4,5 — A2A + tool-calls (RAG)",
        lambda o: o["reconstruction"].summary,
    ),
    "validate": (
        "критерии 2,6 — Reflector + fidelity/coverage",
        lambda o: (f"ok={o['critique'].ok} fidelity={o['critique'].fidelity_score:.2f} "
                   f"coverage={o['critique'].coverage_score:.2f} issues: {trace.issue_summary(o['critique'].issues)}"),
    ),
    "curator": (
        "критерии 3,6 — память + отчёт",
        lambda o: f"out={o.get('output_dir', '')}",
    ),
}


def _tokens() -> int:
    return metrics.METER.snapshot()["totals"]["total_tokens"]


#: Run start time (set in :func:`run`) for cumulative elapsed in block markers.
_T0 = time.time()


def _instrumented(name: str, fn):
    """Wrap a graph node so the log shows explicit block boundaries + metrics.

    Emits ``▶ START <name>  (<criterion>)`` before the node and
    ``■ END   <name>  (<evidence>)  +N tok · T s`` after it — the start/end of
    each block, its name, and its metrics (tokens + wall time). This is what
    makes the alignment-matrix moments *evidence* rather than assertions.
    """
    criterion, brief = _NODE_META[name]

    def node(state: ArchaeologistState) -> dict:
        step = int(state.get("_step", 0)) + 1
        state2 = dict(state)
        state2["_step"] = step
        state2["log"] = list(state.get("log", [])) + [
            trace.emit(trace.start(name, fn, criterion, step=step))
        ]
        t0 = time.time()
        tok0 = _tokens()
        out = fn(state2)
        dt = time.time() - t0
        tok = _tokens() - tok0
        try:
            evidence = brief(out)
        except Exception:  # noqa: BLE001 - the marker must never break the run
            evidence = ""
        out = dict(out)
        out["_step"] = step
        log = list(out.get("log", state2["log"]))
        log.append(trace.emit(trace.end(name, evidence, tok, dt)))
        snap = metrics.METER.snapshot()
        log.append(trace.emit(trace.totals(
            snap["totals"]["total_tokens"], snap["cost_usd"], time.time() - _T0)))
        out["log"] = log
        return out

    node.__name__ = f"{name}_node"
    return node


def build_graph():
    """Compile and return the archaeologist graph."""
    g = StateGraph(ArchaeologistState)

    g.add_node("explore", _instrumented("explore", explorer.explore))
    g.add_node("analyze", _instrumented("analyze", analyst.analyze))
    g.add_node("spec_author", _instrumented("spec_author", spec_author.spec_author))
    g.add_node("validate", _instrumented("validate", validator.validate))
    g.add_node("curator", _instrumented("curator", curator.curate))

    g.add_edge(START, "explore")
    g.add_edge("explore", "analyze")
    g.add_conditional_edges("analyze", router.route, {"spec_author": "spec_author", "curator": "curator"})
    g.add_edge("spec_author", "validate")
    g.add_conditional_edges("validate", router.reflect, {"revise": "spec_author", "curate": "curator"})
    g.add_edge("curator", END)

    return g.compile()


def run(repo_path: str, *, repo_url: str = "", output_dir: str = "", max_cycles: int = 2, index=None):
    """Execute the graph once and return the final state."""
    from .tools import analyze_repo

    global _T0
    _T0 = time.time()
    graph = build_graph()
    state: ArchaeologistState = {
        "repo_path": repo_path,
        "repo_url": repo_url,
        "analysis": analyze_repo(repo_path),
        "cycles": 0,
        "max_cycles": max_cycles,
        "log": [],
        "a2a": [],
        "metrics": {},
        "_index": index,
    }
    if output_dir:
        state["output_dir"] = output_dir
    return graph.invoke(state, config={"recursion_limit": 50})
