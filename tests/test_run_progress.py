"""Tests for cycle progress / ETA markers (change ``add-log-progress-and-ci``)."""
from __future__ import annotations

from openspec_archaeologist import trace


def test_hms_formats():
    assert trace.hms(None) == "—"
    assert trace.hms(0) == "0s"
    assert trace.hms(42) == "42s"
    assert trace.hms(65) == "1m05s"
    assert trace.hms(3720) == "1h02m"


def test_bar_fill():
    assert trace._bar(0, 4) == "░" * 10
    assert trace._bar(4, 4) == "█" * 10
    assert trace._bar(1, 2) == "█" * 5 + "░" * 5
    assert trace._bar(0, 0) == "░" * 10


def test_progress_line_fields():
    line = trace.progress(2, 5, eta=30, unit="домен")
    assert "⟨2/5 домен⟩" in line
    assert "40%" in line
    assert "ETA ~30s" in line
    assert line.startswith("[")  # timestamped


def test_progress_no_eta():
    line = trace.progress(5, 5, unit="домен")
    assert "100%" in line and "ETA" not in line


def test_progress_kind_and_colour():
    assert trace.kind_of(trace.progress(1, 3)) == "progress"
    trace.set_color(True)
    try:
        out = trace.paint(trace.progress(1, 3))
        assert out.startswith("\033[92m") and out.endswith("\033[0m")
    finally:
        trace.set_color(False)
