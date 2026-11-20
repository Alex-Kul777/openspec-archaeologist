#!/usr/bin/env python
"""Build the reuse matrix: notebook → section → adopted block → product code.

Reads every ``notebooks/adapted/*.ipynb``, extracts each ``_adopted`` block's
declared traceability (requirement + SHALL + "Код в продукте"), separates real
file paths from API fragments, checks the declared product paths exist, and writes:

  - ``docs/course/reuse-matrix.json`` (machine-readable)
  - ``docs/course/reuse-matrix.md``   (human table, grouped by notebook)

Exit code is non-zero if any declared product *path* is missing (drift guard).
"""
from __future__ import annotations

import glob as globmod
import json
import re
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ADAPTED = ROOT / "notebooks" / "adapted"
SRC_PKG = ROOT / "src" / "openspec_archaeologist"

HEAD_RE = re.compile(r"^###\s+(.+?)_adopted\s*$", re.M)
REQ_RE = re.compile(r"course-alignment\s*→\s*(.+?)(?:\s*—|$)", re.M)
SHALL_RE = re.compile(r"«(.+?)»", re.S)
PATHY = re.compile(r".+\.(py|md|toml|yaml|yml|json|csv|cfg|ini|txt)$", re.I)


def parse_block(md: str):
    h = HEAD_RE.search(md)
    section = h.group(1).strip() if h else "?"
    m = REQ_RE.search(md)
    req = m.group(1).strip().strip("`").strip() if m else "—"
    tail = md.split("OpenSpec", 1)[-1]
    s = SHALL_RE.search(tail)
    shall = re.sub(r"\s+", " ", s.group(1)).strip() if s else ""
    code_line = next((ln for ln in md.splitlines() if "Код в продукте" in ln), "")
    tokens: list[str] = []
    for span in re.findall(r"`([^`]+)`", code_line):
        for tok in span.split(","):
            tok = tok.split("::")[0].strip().strip("`").strip()
            if tok:
                tokens.append(tok)
    return section, req, shall, tokens


def classify(tokens: list[str]):
    paths, api = [], []
    for t in tokens:
        core = t.strip().rstrip(".").strip()
        if PATHY.match(core) or core.endswith("/") or ("/" in core and "(" not in core):
            paths.append(core)
        else:
            api.append(core)
    return paths, api


def path_ok(p: str) -> bool:
    p = p.strip()
    if any(ch in p for ch in "*?"):
        return bool(globmod.glob(str(ROOT / p)))
    cand = ROOT / p
    if cand.exists():
        return True
    # bare filename → try inside the package
    if "/" not in p:
        if (SRC_PKG / p).exists():
            return True
        if (ROOT / "notebooks" / p).exists():
            return True
    # package-relative path (e.g. crew/router.py) → resolve under the package
    if (SRC_PKG / p).exists():
        return True
    if (SRC_PKG / "crew" / p).exists():
        return True
    return False


def main() -> int:
    import nbformat as nbf

    rows, missing = [], []
    for nb_path in sorted(ADAPTED.glob("*.ipynb")):
        nb = nbf.read(str(nb_path), as_version=4)
        cells = nb.cells
        for i, c in enumerate(cells):
            if c.cell_type != "markdown" or "_adopted" not in (c.source or ""):
                continue
            section, req, shall, tokens = parse_block(c.source)
            paths, api = classify(tokens)
            nxt = cells[i + 1] if i + 1 < len(cells) else None
            code = "".join(nxt.source).strip() if (nxt and nxt.cell_type == "code") else ""
            ok = (all(path_ok(p) for p in paths) if paths else None)
            if paths and not ok:
                missing.append((nb_path.name, section, [p for p in paths if not path_ok(p)]))
            uses_pkg = ("openspec_archaeologist" in code)
            rows.append({
                "notebook": nb_path.name, "cell": i, "section": section,
                "requirement": req, "shall": shall, "product_paths": paths,
                "product_api": api, "product_ok": ok,
                "reuse": "code" if paths else "concept",
                "demo_uses_pkg": uses_pkg,
                "demo_api": (code.splitlines()[0] if code else ""),
            })

    (ROOT / "docs" / "course" / "reuse-matrix.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    out = ["# Матрица переиспользования: ноутбук → раздел → блок → код продукта", "",
           "Авто-генерация: `notebooks/build_reuse_matrix.py` (источник — блоки `_adopted`). "
           f"Всего блоков: **{len(rows)}**; ноутбуков: **{len({r['notebook'] for r in rows})}**.",
           "",
           "Столбцы: раздел (блок `_adopted`) · требование OpenSpec · файл(ы) продукта, которые "
           "переиспользуют код · ✅ — путь существует.", ""]
    by_nb: dict[str, list] = {}
    for r in rows:
        by_nb.setdefault(r["notebook"], []).append(r)
    for nb, rs in by_nb.items():
        out += [f"## {nb}", "", "| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |", "|---|---|---|---|---|---|"]
        for r in rs:
            pc = ", ".join(f"`{p}`" for p in r["product_paths"]) or "концепт (без прямого кода)"
            flag = "✅" if r["product_ok"] else ("—" if r["product_ok"] is None else "❌")
            demo = "✅" if r["demo_uses_pkg"] else "—"
            out.append(f"| {r['section']} | {r['requirement']} | {r['reuse']} | {pc} | {flag} | {demo} |")
        out.append("")
    (ROOT / "docs" / "course" / "reuse-matrix.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    print(f"blocks={len(rows)} notebooks={len(by_nb)} missing_paths={len(missing)}")
    print(f"  code-blocks={sum(1 for r in rows if r['reuse']=='code')} "
          f"concept-blocks={sum(1 for r in rows if r['reuse']=='concept')} "
          f"demo-imports-pkg={sum(1 for r in rows if r['demo_uses_pkg'])}")
    for m in missing[:20]:
        print("  MISSING:", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
