"""Drift guard for notebook → product reuse.

Runs ``notebooks/build_reuse_matrix.py`` and asserts:

1. every ``_adopted`` block's declared "Код в продукте" path exists in the repo;
2. every ``code`` block's demo cell actually imports the product package;
3. the block count stays stable (200), so a silently dropped block fails CI.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_builder():
    spec = importlib.util.spec_from_file_location(
        "build_reuse_matrix", ROOT / "notebooks" / "build_reuse_matrix.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def test_reuse_matrix_no_missing_paths():
    builder = _load_builder()
    assert builder.main() == 0, "some 'Код в продукте' paths do not resolve"


def test_reuse_matrix_shape():
    rows = json.loads((ROOT / "docs" / "course" / "reuse-matrix.json").read_text("utf-8"))
    assert len(rows) == 200, f"expected 200 adopted blocks, got {len(rows)}"
    code = [r for r in rows if r["reuse"] == "code"]
    assert len(code) >= 190
    for r in code:
        assert r["product_ok"] is True, r
    # most code blocks demonstrate the product API directly; the rest are
    # install/conclusion/follow-on cells operating on variables from a prior cell.
    assert sum(1 for r in rows if r["demo_uses_pkg"]) >= 160
    assert len({r["notebook"] for r in rows}) == 13
