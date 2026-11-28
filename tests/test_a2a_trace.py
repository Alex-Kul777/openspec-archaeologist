"""Tests: A2A protocol hops are visible in the log (change ``add-a2a-trace``)."""
from __future__ import annotations

from openspec_archaeologist import trace


def test_a2a_line_format():
    line = trace.a2a("spec-author", "validator", "inform", "working", "abc123")
    assert "· a2a spec-author→validator inform (working)" in line
    assert "task=abc123" in line
    assert line.startswith("[")


def test_a2a_kind_and_colour():
    assert trace.kind_of(trace.a2a("a", "b", "critique", "completed")) == "a2a"
    trace.set_color(True)
    try:
        out = trace.paint(trace.a2a("a", "b", "critique", "completed"))
        assert out.startswith("\033[96m") and out.endswith("\033[0m")
    finally:
        trace.set_color(False)


def test_a2a_no_task_suffix():
    assert "task=" not in trace.a2a("x", "y", "done", "completed")
