"""LangGraph wiring — the agent crew as a stateful graph (ADR-009).

Flow::

    START → explore → analyze →「Router」→ spec_author → validate →「Reflector」→ curator → END

Conditional edges implement the Router and Reflector patterns (criterion 2).
"""
from __future__ import annotations

from functools import partial

from langgraph.graph import END, START, StateGraph

from .crew import analyst, curator, explorer, router, spec_author, validator
from .state import ArchaeologistState


def build_graph():
    """Compile and return the archaeologist graph."""
    g = StateGraph(ArchaeologistState)

    g.add_node("explore", explorer.explore)
    g.add_node("analyze", analyst.analyze)
    g.add_node("spec_author", spec_author.spec_author)
    g.add_node("validate", validator.validate)
    g.add_node("curator", curator.curate)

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
