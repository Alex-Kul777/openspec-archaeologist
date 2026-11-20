"""Tests for the multimodal artefact (SVG architecture diagram) and LLM retry."""
from pathlib import Path

from openspec_archaeologist.diagram import domain_relations, mermaid, render_domain_svg
from openspec_archaeologist.llm import with_retry
from openspec_archaeologist.models import DomainCandidate, DomainMap


def _dm() -> DomainMap:
    return DomainMap(domains=[
        DomainCandidate(name="memory", description="short-term memory", evidence=["src/memory.py"]),
        DomainCandidate(name="mcp", description="tool exposure",
                        evidence=["src/mcp_server.py", "src/memory.py"]),
        DomainCandidate(name="metrics", description="efficiency", evidence=["src/metrics.py"]),
    ])


def test_relations_from_shared_evidence():
    assert domain_relations(_dm()) == [("memory", "mcp")]


def test_mermaid_contains_nodes_and_edge():
    m = mermaid(_dm())
    assert m.startswith("graph LR")
    assert 'memory["memory"]' in m
    assert "memory --> mcp" in m


def test_render_svg(tmp_path: Path):
    out = render_domain_svg(_dm(), tmp_path / "arch.svg")
    svg = out.read_text(encoding="utf-8")
    assert out.exists() and svg.startswith("<svg")
    assert 'stroke="#3b5bdb"' in svg  # domain boxes
    assert svg.count("<rect") >= 3


def test_render_svg_empty_map(tmp_path: Path):
    out = render_domain_svg(DomainMap(domains=[]), tmp_path / "empty.svg")
    assert out.exists() and out.read_text(encoding="utf-8").startswith("<svg")


def test_with_retry_succeeds_after_failures():
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("transient 502")
        return "ok"

    assert with_retry(flaky, attempts=3, base_delay=0.0) == "ok"
    assert calls["n"] == 3


def test_with_retry_reraises_last_error():
    import pytest

    def always_fail():
        raise ValueError("permanent")

    with pytest.raises(ValueError):
        with_retry(always_fail, attempts=2, base_delay=0.0)
