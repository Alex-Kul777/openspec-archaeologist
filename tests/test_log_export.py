"""Tests for the screencast-logging roadmap: run identity, ANSI colour, JSONL export.

Covers the OpenSpec capability ``cli-observability`` additions:
* run-id + git-sha in the header,
* machine-readable JSONL export (``--log-file``),
* ANSI colour that never leaks into machine formats.
"""
from __future__ import annotations

import json
import re

from openspec_archaeologist import trace


# ----------------------------------------------------------- run identity --- #
def test_run_id_format():
    rid = trace.new_run_id()
    assert re.fullmatch(r"\d{8}T\d{6}-[0-9a-f]{6}", rid), rid


def test_run_id_setter_roundtrip():
    trace.set_run_id("rid-123")
    assert trace.run_id() == "rid-123"
    trace.set_run_id("")


def test_git_sha_returns_string():
    sha = trace.git_sha()  # product repo root → real sha (or "unknown"), never raises
    assert isinstance(sha, str) and sha


def test_git_sha_unknown_for_non_repo(tmp_path):
    assert trace.git_sha(tmp_path) == "unknown"


# ------------------------------------------------------------- ANSI colour --- #
def test_paint_noop_when_disabled():
    trace.set_color(False)
    line = "[00:00:00] ▶ START explore"
    assert trace.paint(line) == line


def test_paint_wraps_when_enabled():
    trace.set_color(True)
    try:
        out = trace.paint("[00:00:00] ▶ START explore")
        assert out.startswith("\033[32m") and out.endswith("\033[0m")
        assert "[00:00:00] ▶ START explore" in out
    finally:
        trace.set_color(False)


def test_kind_classification():
    assert trace.kind_of(trace.start("explore")) == "start"
    assert trace.kind_of(trace.end("explore")) == "end"
    assert trace.kind_of(trace.llm_call("m", 1, 2, 0.0, 0.1, "stop")) == "llm"
    assert trace.kind_of(trace.tool_call("t", {}, 3, 0.1)) == "tool"
    assert trace.kind_of(trace.retry(1, 3, "boom")) == "retry"
    assert trace.kind_of(trace.rule("ЗАПУСК")) == "rule"
    assert trace.kind_of(trace.totals(1, 0.0, 1.0)) == "totals"
    assert trace.kind_of(trace.note("hi")) == "note"


def test_color_never_in_buffer_or_jsonl(tmp_path):
    """The live sink may be painted, but the buffer + JSONL stay plain."""
    seen: list[str] = []
    p = tmp_path / "run.jsonl"
    trace.begin()
    trace.set_color(True)
    trace.set_sink(seen.append)
    trace.set_jsonl(str(p))
    try:
        trace.emit(trace.start("explore"))
        trace.emit(trace.llm_call("m", 1, 2, 0.0, 0.1, "stop"))
    finally:
        trace.close_jsonl()
        trace.set_sink(None)
        trace.set_color(False)

    assert all("\033" not in ln for ln in trace.lines())          # buffer plain
    assert any("\033" in ln for ln in seen)                       # sink painted
    assert all("\033" not in json.loads(x)["line"] for x in p.read_text("utf-8").splitlines())


# ------------------------------------------------------------ JSONL export --- #
def test_jsonl_one_object_per_line(tmp_path):
    p = tmp_path / "run.jsonl"
    trace.begin()
    trace.set_jsonl(str(p))
    try:
        trace.emit(trace.start("explore", note="x"))
        trace.emit(trace.tool_call("read_file", {"p": "a.py"}, 128, 0.02))
        trace.emit(trace.note("две строки\nв одном событии"))
    finally:
        trace.close_jsonl()

    rows = p.read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) == 3
    rec0 = json.loads(rows[0])
    assert rec0["kind"] == "start" and "▶ START" in rec0["line"] and rec0["ts"]
    assert json.loads(rows[1])["kind"] == "tool"
    assert json.loads(rows[2])["kind"] == "note"


def test_jsonl_disabled_writes_nothing(tmp_path):
    p = tmp_path / "run.jsonl"
    trace.begin()
    trace.set_jsonl(None)          # no sink
    trace.emit(trace.note("ignored"))
    trace.close_jsonl()
    assert not p.exists()


def test_jsonl_count_matches_buffer(tmp_path):
    p = tmp_path / "run.jsonl"
    trace.begin()
    trace.set_jsonl(str(p))
    try:
        for i in range(5):
            trace.emit(trace.note(f"строка {i}"))
    finally:
        trace.close_jsonl()
    assert len(p.read_text(encoding="utf-8").strip().splitlines()) == len(trace.lines())
