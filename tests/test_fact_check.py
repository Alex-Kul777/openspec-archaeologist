"""Tests: the fact-check (product ↔ course notebooks) runs clean and detects drift."""
from __future__ import annotations

import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("fact_check", ROOT / "notebooks" / "fact_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def test_fact_check_runs_clean():
    mod = _load()
    rep = mod.run()
    assert rep["ok"] is True, rep
    assert rep["notebook_symbols"]["checked"] >= 50
    assert rep["declared_paths"]["checked"] == 200
    assert all(c["ok"] for c in rep["claims"])


def test_symbol_and_stub_detector(tmp_path):
    mod = _load()
    p = tmp_path / "m.py"
    p.write_text(
        "def real():\n    return 1\n\n"
        "def stub():\n    pass\n\n"
        "def dots():\n    ...\n\n"
        "def nope():\n    raise NotImplementedError\n"
    )
    assert mod._symbol_exists(p, "real") and not mod._symbol_exists(p, "missing")
    assert mod._is_stub(p, "stub") and mod._is_stub(p, "dots") and mod._is_stub(p, "nope")
    assert mod._is_stub(p, "real") is False


def test_method_resolution(tmp_path):
    mod = _load()
    p = tmp_path / "m.py"
    p.write_text("class A:\n    def m(self):\n        return 1\n")
    assert mod._symbol_exists(p, "A") and mod._symbol_exists(p, "A.m")
    assert not mod._symbol_exists(p, "A.zzz")
    assert mod._is_stub(p, "A.m") is False
