#!/usr/bin/env python
"""Build the reuse matrix: notebook → section → adopted block → product code + symbol.

Reads every ``notebooks/adapted/*.ipynb``, extracts each ``_adopted`` block's
declared traceability (requirement + SHALL + "Код в продукте"), separates real
file paths from API fragments, resolves the *exact product symbol* (and its line
number) referenced by the block, checks the declared product paths exist, and writes:

  - ``docs/course/reuse-matrix.json`` (machine-readable)
  - ``docs/course/reuse-matrix.md``   (human table, grouped by notebook)

Exit code is non-zero if any declared product *path* is missing (drift guard).
"""
from __future__ import annotations

import glob as globmod
import json
import re
import ast
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ADAPTED = ROOT / "notebooks" / "adapted"
SRC_PKG = ROOT / "src" / "openspec_archaeologist"

HEAD_RE = re.compile(r"^###\s+(.+?)_adopted\s*$", re.M)
REQ_RE = re.compile(r"course-alignment\s*→\s*(.+?)(?:\s*—|$)", re.M)
WHAT_RE = re.compile(r"\*\*Что это\.\*\*\s*(.+?)(?:\n\n|\n\*\*|$)", re.S)
WHY_RE = re.compile(r"\*\*Зачем в продукте\.\*\*\s*(.+?)(?:\n\n|\n\*\*|$)", re.S)
SHALL_RE = re.compile(r"«(.+?)»", re.S)
PATHY = re.compile(r".+\.(py|md|toml|yaml|yml|json|csv|cfg|ini|txt)$", re.I)
PKG_ATTR = re.compile(r"openspec_archaeologist\.([\w.]+)")
DEF_RE = re.compile(r"^\s*(?:async\s+def|def|class)\s+(\w+)")
ASSIGN_RE = re.compile(r"^([A-Za-z_]\w*)\s*(?::[^=]+)?=")


# --------------------------------------------------------------------------- index
def build_index():
    """module dotted-name -> path, and per-file {symbol: line}."""
    modules: dict[str, pathlib.Path] = {}
    syms: dict[pathlib.Path, dict[str, int]] = {}
    for p in SRC_PKG.rglob("*.py"):
        rel = p.relative_to(SRC_PKG).with_suffix("")
        modules[".".join(rel.parts)] = p
        table: dict[str, int] = {}
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            m = DEF_RE.match(line)
            if m:
                table.setdefault(m.group(1), i)
                continue
            m = ASSIGN_RE.match(line)
            if m and not line.lstrip().startswith(("return", "yield", "assert", "raise")):
                table.setdefault(m.group(1), i)
        syms[p] = table
    return modules, syms


MODULES, SYMS = build_index()

NOTEBOOK_ORDER = [
    "З1", "З2", "З3", "З4доп", "З4", "З5доп", "З5", "З6", "З7", "З8",
    "Доп Мультимодальность", "Доп GigaChat", "Доп Обработка ошибок",
]


def notebook_rank(name: str) -> int:
    for i, key in enumerate(NOTEBOOK_ORDER):
        if name.startswith(key):
            return i
    return len(NOTEBOOK_ORDER)


def symbol_doc(p: pathlib.Path, sym: str):
    """First line of the docstring (or source) of the product symbol, if any."""
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except Exception:
        return None
    node = None
    body = tree.body
    for part in sym.split("."):
        found = None
        for n in body:
            if getattr(n, "name", None) == part:
                found = n
                break
            if isinstance(n, ast.Assign):
                if any(isinstance(t, ast.Name) and t.id == part for t in n.targets):
                    found = n
                    break
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == part:
                found = n
                break
        if found is None:
            return None
        node, body = found, getattr(found, "body", [])
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        doc = ast.get_docstring(node)
        if doc:
            return doc.strip().splitlines()[0]
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        return ast.unparse(node)[:90]
    return None


def _clip(t: str, n: int = 110) -> str:
    t = re.sub(r"\s+", " ", (t or "")).strip()
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def _split_module(dotted: str):
    """greedily split 'crew.spec_author.spec_author' -> ('crew.spec_author','spec_author')."""
    parts = dotted.split(".")
    for k in range(len(parts), 0, -1):
        mod = ".".join(parts[:k])
        if mod in MODULES:
            return mod, ".".join(parts[k:])
    return None, dotted


def resolve_symbol(ref: str):
    """ref examples: 'llm.py::structured', 'metrics.METER', 'pkg.tools.CodeIndex'."""
    ref = ref.strip().strip("`")
    if "::" in ref:
        path_s, sym = ref.split("::", 1)
        p = (ROOT / path_s)
        if not p.exists():
            p = SRC_PKG / pathlib.Path(path_s).name
        if p.exists():
            return p, sym, SYMS.get(p, {}).get(sym)
        return None, sym, None
    dotted = ref.replace("openspec_archaeologist.", "")
    mod, sym = _split_module(dotted)
    if mod:
        p = MODULES[mod]
        return p, sym, SYMS.get(p, {}).get(sym)
    return None, sym, None


def fmt(relpath: pathlib.Path | None, sym: str, line: int | None) -> str:
    if relpath is None:
        return sym
    name = str(relpath.relative_to(ROOT)) if relpath.is_absolute() else str(relpath)
    loc = f":{line}" if line else ""
    return f"{name}::{sym}{loc}"


# --------------------------------------------------------------------------- parse
def parse_block(md: str):
    h = HEAD_RE.search(md)
    section = h.group(1).strip() if h else "?"
    m = REQ_RE.search(md)
    req = m.group(1).strip().strip("`").strip() if m else "—"
    tail = md.split("OpenSpec", 1)[-1]
    s = SHALL_RE.search(tail)
    shall = re.sub(r"\s+", " ", s.group(1)).strip() if s else ""
    mw = WHAT_RE.search(md)
    what = _clip(mw.group(1)) if mw else ""
    my = WHY_RE.search(md)
    why = _clip(my.group(1)) if my else ""
    code_line = next((ln for ln in md.splitlines() if "Код в продукте" in ln), "")
    raw: list[str] = []
    for span in re.findall(r"`([^`]+)`", code_line):
        for tok in span.split(","):
            tok = tok.strip().strip("`").strip()
            if tok:
                raw.append(tok)
    return section, req, shall, raw, what, why


def classify(tokens: list[str]):
    paths, api = [], []
    for t in tokens:
        core = t.split("::")[0].strip().rstrip(".").strip()
        if PATHY.match(core) or core.endswith("/") or ("/" in core and "(" not in core):
            paths.append(t.strip().strip("`"))
        else:
            api.append(t.strip().strip("`"))
    return paths, api


def path_ok(p: str) -> bool:
    p = p.split("::")[0].strip()
    if any(ch in p for ch in "*?"):
        return bool(globmod.glob(str(ROOT / p)))
    if (ROOT / p).exists():
        return True
    if "/" not in p and (SRC_PKG / p).exists():
        return True
    if (SRC_PKG / p).exists():
        return True
    if (SRC_PKG / "crew" / p).exists():
        return True
    return False


def code_refs(code: str) -> list[str]:
    """Resolve product symbols referenced from a demo cell, honouring import aliases."""
    refs: list[str] = [f"openspec_archaeologist.{m}" for m in PKG_ATTR.findall(code)]
    aliases: dict[str, str] = {}
    for m in re.finditer(r"from\s+openspec_archaeologist(?:\.([\w.]+))?\s+import\s+([^\n#]+)", code):
        mod = (m.group(1) or "").strip()
        for item in m.group(2).split(","):
            am = re.match(r"(\w+)(?:\s+as\s+(\w+))?", item.strip())
            if not am:
                continue
            name, alias = am.group(1), (am.group(2) or am.group(1))
            dotted = f"{mod}.{name}".strip(".") if mod else name
            aliases[alias] = dotted
            refs.append(f"openspec_archaeologist.{dotted}")
    for m in re.finditer(r"import\s+openspec_archaeologist(?:\.([\w.]+))?(?:\s+as\s+(\w+))?", code):
        mod = (m.group(1) or "").strip()
        alias = m.group(2) or (mod.split(".")[-1] if mod else "openspec_archaeologist")
        aliases[alias] = mod
    for alias, dotted in aliases.items():
        if not dotted:
            continue
        for m in re.finditer(re.escape(alias) + r"\.(\w+)", code):
            refs.append(f"openspec_archaeologist.{dotted}.{m.group(1)}")
    return refs


def block_symbols(tokens: list[str], api: list[str], code: str):
    """Collect the concrete product symbols a block reuses, with line numbers."""
    refs: list[str] = [t for t in tokens if "::" in t]      # explicit file::symbol
    refs += list(api)                                        # metrics.METER, DomainMap...
    refs += code_refs(code)
    out, seen, docs = [], set(), []
    for r in refs:
        p, sym, line = resolve_symbol(r)
        if not sym or sym in seen or p is None or sym.startswith("__"):
            continue
        seen.add(sym)
        out.append(fmt(p, sym, line))
        if not docs:
            d = symbol_doc(p, sym)
            if d:
                docs.append(_clip(d))
    return out, docs


def main() -> int:
    import nbformat as nbf

    rows, missing = [], []
    ordered = sorted(ADAPTED.glob("*.ipynb"), key=lambda p: (notebook_rank(p.name), p.name))
    for nb_path in ordered:
        nb = nbf.read(str(nb_path), as_version=4)
        cells = nb.cells
        m_idx = 0
        for i, c in enumerate(cells):
            if c.cell_type != "markdown" or "_adopted" not in (c.source or ""):
                continue
            m_idx += 1
            section, req, shall, tokens, what, why = parse_block(c.source)
            paths, api = classify(tokens)
            nxt = cells[i + 1] if i + 1 < len(cells) else None
            code = "".join(nxt.source).strip() if (nxt and nxt.cell_type == "code") else ""
            ok = (all(path_ok(p) for p in paths) if paths else None)
            if paths and not ok:
                missing.append((nb_path.name, section, [p for p in paths if not path_ok(p)]))
            symbols, docs = block_symbols(tokens, api, code)
            rows.append({
                "no": f"{notebook_rank(nb_path.name) + 1}.{m_idx}",
                "notebook": nb_path.name, "cell": i, "section": section,
                "requirement": req, "shall": shall, "product_paths": paths,
                "product_api": api, "product_ok": ok,
                "original_does": what, "product_does": (docs[0] if docs else why),
                "symbols": symbols,
                "reuse": "code" if paths else "concept",
                "demo_uses_pkg": ("openspec_archaeologist" in code),
                "demo_api": (code.splitlines()[0] if code else ""),
            })

    (ROOT / "docs" / "course" / "reuse-matrix.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    out = ["# Матрица переиспользования: ноутбук → раздел → блок → код продукта", "",
           "Авто-генерация: `notebooks/build_reuse_matrix.py` (источник — блоки `_adopted`). "
           f"Всего блоков: **{len(rows)}**; ноутбуков: **{len({r['notebook'] for r in rows})}**.",
           "",
           "Столбцы: **№** (ноутбук.раздел) · раздел (блок) · требование OpenSpec · "
           "**что делает оригинал** (суть кода в ноутбуке) · **что делает в продукте** (docstring символа) · "
           "символ продукта (строка) · файл есть ✅ · демо импортирует пакет.", ""]
    by_nb: dict[str, list] = {}
    for r in rows:
        by_nb.setdefault(r["notebook"], []).append(r)
    for nb, rs in by_nb.items():
        out += [f"## {rs[0]['no'].split('.')[0]}. {nb}", "",
                "| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |",
                "|---|---|---|---|---|---|---|---|"]
        for r in rs:
            sy = ", ".join(f"`{s}`" for s in r["symbols"]) or ("концепт" if r["reuse"] == "concept" else "—")
            flag = "✅" if r["product_ok"] else ("—" if r["product_ok"] is None else "❌")
            demo = "✅" if r["demo_uses_pkg"] else "—"
            od = r["original_does"] or "—"
            pd = r["product_does"] or "—"
            out.append(f"| {r['no']} | {r['section']} | {r['requirement']} | {od} | {pd} | {sy} | {flag} | {demo} |")
        out.append("")
    (ROOT / "docs" / "course" / "reuse-matrix.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    print(f"blocks={len(rows)} notebooks={len(by_nb)} missing_paths={len(missing)}")
    print(f"  code={sum(1 for r in rows if r['reuse']=='code')} "
          f"concept={sum(1 for r in rows if r['reuse']=='concept')} "
          f"with_symbols={sum(1 for r in rows if r['symbols'])} "
          f"demo_pkg={sum(1 for r in rows if r['demo_uses_pkg'])}")
    for m in missing[:20]:
        print("  MISSING:", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
