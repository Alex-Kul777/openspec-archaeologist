"""Graph state (course criterion 3: state + short-term memory).

``messages`` uses ``add_messages`` so the reflective loop keeps a bounded
short-term memory of the critique↔revision exchange; ``scratch`` holds the
rolling summary used to keep the prompt within budget.
"""
from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

from .models import CodeMap, Critique, DomainMap, Reconstruction, RepoAnalysis


class ArchaeologistState(TypedDict, total=False):
    """Shared state threaded through the agent crew."""

    repo_path: str
    repo_url: str
    analysis: RepoAnalysis
    code_map: CodeMap
    domains: DomainMap
    reconstruction: Reconstruction
    critique: Critique
    final_specs: Reconstruction
    route: str            # Router decision
    cycles: int           # Reflector loop counter
    max_cycles: int
    scratch: str          # rolling short-term memory summary
    messages: Annotated[list[AnyMessage], add_messages]
    output_dir: str
    log: list[str]
    a2a: list[dict]
    metrics: dict[str, Any]
    _index: Any          # CodeIndex, injected by the runner (not serialised)
