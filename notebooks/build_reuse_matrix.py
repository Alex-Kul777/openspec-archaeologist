#!/usr/bin/env python
"""Build two reuse views: an audit trail and a product-facing capability list.

Reads every ``notebooks/adapted/*.ipynb`` and extracts each ``_adopted`` block's
traceability (requirement + "Код в продукте" + RU смыслы). For every block it
resolves the exact product symbol (and its line) and classifies the block's
*contribution*:

  unique | partial | duplicate | concept | infra

Writes:
  - ``docs/course/reuse-matrix.json``          machine-readable (all blocks)
  - ``docs/course/reuse-matrix.md``            audit trail (all 200 blocks, RU)
  - ``docs/course/reuse-matrix-product.md``    product-facing: one row per unique
                                               product symbol (what to carry)

Exit code non-zero if any declared product path is missing (drift guard).
"""
from __future__ import annotations

import ast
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
WHAT_RE = re.compile(r"\*\*Что это\.\*\*\s*(.+?)(?:\n\n|\n\*\*|$)", re.S)
WHY_RE = re.compile(r"\*\*Зачем в продукте\.\*\*\s*(.+?)(?:\n\n|\n\*\*|$)", re.S)
PATHY = re.compile(r".+\.(py|md|toml|yaml|yml|json|csv|cfg|ini|txt)$", re.I)
PKG_ATTR = re.compile(r"openspec_archaeologist\.([\w.]+)")
DEF_RE = re.compile(r"^\s*(?:async\s+def|def|class)\s+(\w+)")
ASSIGN_RE = re.compile(r"^([A-Za-z_]\w*)\s*(?::[^=]+)?=")
INFRA_RE = re.compile(r"Установка зависимостей|Устанавлива", re.I)

NOTEBOOK_ORDER = ["З1", "З2", "З3", "З4доп", "З4", "З5доп", "З5", "З6", "З7", "З8",
                  "Доп Мультимодальность", "Доп GigaChat", "Доп Обработка ошибок"]


def notebook_rank(name: str) -> int:
    for i, key in enumerate(NOTEBOOK_ORDER):
        if name.startswith(key):
            return i
    return len(NOTEBOOK_ORDER)


# --------------------------------------------------------------------------- index
def build_index():
    modules, syms = {}, {}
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


def _split_module(dotted: str):
    parts = dotted.split(".")
    for k in range(len(parts), 0, -1):
        mod = ".".join(parts[:k])
        if mod in MODULES:
            return mod, ".".join(parts[k:])
    return None, dotted


def resolve_symbol(ref: str):
    ref = ref.strip().strip("`")
    if "::" in ref:
        path_s, sym = ref.split("::", 1)
        p = ROOT / path_s
        if not p.exists():
            p = SRC_PKG / pathlib.Path(path_s).name
        return (p, sym, SYMS.get(p, {}).get(sym)) if p.exists() else (None, sym, None)
    dotted = ref.replace("openspec_archaeologist.", "")
    mod, sym = _split_module(dotted)
    if mod:
        p = MODULES[mod]
        return p, sym, SYMS.get(p, {}).get(sym)
    return None, sym, None


def fmt(p, sym, line):
    if p is None:
        return sym
    return f"{p.relative_to(ROOT)}::{sym}{':' + str(line) if line else ''}"


def symbol_doc(p: pathlib.Path, sym: str):
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except Exception:
        return None
    node, body = None, tree.body
    for part in sym.split("."):
        found = None
        for n in body:
            if getattr(n, "name", None) == part:
                found = n
                break
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == part for t in n.targets):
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
    return None


def _clip(t: str, n: int = 120) -> str:
    t = re.sub(r"\s+", " ", (t or "")).strip()
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def parse_block(md: str):
    h = HEAD_RE.search(md)
    section = h.group(1).strip() if h else "?"
    m = REQ_RE.search(md)
    req = m.group(1).strip().strip("`").strip() if m else "—"
    tail = md.split("OpenSpec", 1)[-1]
    s = SHALL_RE.search(tail)
    shall = re.sub(r"\s+", " ", s.group(1)).strip() if s else ""
    mw, my = WHAT_RE.search(md), WHY_RE.search(md)
    code_line = next((ln for ln in md.splitlines() if "Код в продукте" in ln), "")
    raw = []
    for span in re.findall(r"`([^`]+)`", code_line):
        for tok in span.split(","):
            tok = tok.strip().strip("`").strip()
            if tok:
                raw.append(tok)
    return section, req, shall, raw, (_clip(mw.group(1)) if mw else ""), (_clip(my.group(1)) if my else "")


def classify(tokens):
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
    return ((ROOT / p).exists() or (SRC_PKG / p).exists()
            or (SRC_PKG / "crew" / p).exists())


def code_refs(code: str):
    refs = [f"openspec_archaeologist.{m}" for m in PKG_ATTR.findall(code)]
    aliases: dict[str, str] = {}
    for m in re.finditer(r"from\s+openspec_archaeologist(?:\.([\w.]+))?\s+import\s+([^\n#]+)", code):
        mod = (m.group(1) or "").strip()
        for item in m.group(2).split(","):
            am = re.match(r"(\w+)(?:\s+as\s+(\w+))?", item.strip())
            if not am:
                continue
            dotted = f"{mod}.{am.group(1)}".strip(".")
            aliases[am.group(2) or am.group(1)] = dotted
            refs.append(f"openspec_archaeologist.{dotted}")
    for m in re.finditer(r"import\s+openspec_archaeologist(?:\.([\w.]+))?(?:\s+as\s+(\w+))?", code):
        mod = (m.group(1) or "").strip()
        aliases[m.group(2) or (mod.split(".")[-1] if mod else "openspec_archaeologist")] = mod
    for alias, dotted in aliases.items():
        if not dotted:
            continue
        for m in re.finditer(re.escape(alias) + r"\.(\w+)", code):
            refs.append(f"openspec_archaeologist.{dotted}.{m.group(1)}")
    return refs


def block_symbols(tokens, api, code):
    refs = [t for t in tokens if "::" in t] + list(api) + code_refs(code)
    out, seen, doc = [], set(), ""
    for r in refs:
        p, sym, line = resolve_symbol(r)
        if not sym or sym in seen or p is None or sym.startswith("__") or _NOISE.search(sym):
            continue
        seen.add(sym)
        out.append(fmt(p, sym, line))
        if not doc:
            doc = _clip(symbol_doc(p, sym) or "")
    return out, doc


def norm(sym: str) -> str:
    return re.sub(r":\d+$", "", sym)


def no_key(no: str):
    """Sort '1.x' < '2.x' < '10.x' by (notebook, position) numerically."""
    a, _, b = no.partition(".")
    return (int(a), int(b or 0))


#: Attribute-access pseudo-symbols that are not real product code artifacts.
_NOISE = re.compile(r"\.(__\w+__|model_fields|__dataclass_fields__)$")


def main() -> int:
    import nbformat as nbf

    rows, missing = [], []
    ordered = sorted(ADAPTED.glob("*.ipynb"), key=lambda p: (notebook_rank(p.name), p.name))
    for nb_path in ordered:
        nb = nbf.read(str(nb_path), as_version=4)
        cells, m_idx = nb.cells, 0
        for i, c in enumerate(cells):
            if c.cell_type != "markdown" or "_adopted" not in (c.source or ""):
                continue
            m_idx += 1
            section, req, shall, tokens, what, why = parse_block(c.source)
            paths, api = classify(tokens)
            nxt = cells[i + 1] if i + 1 < len(cells) else None
            code = "".join(nxt.source).strip() if (nxt and nxt.cell_type == "code") else ""
            ok = all(path_ok(p) for p in paths) if paths else None
            if paths and not ok:
                missing.append((nb_path.name, section, [p for p in paths if not path_ok(p)]))
            symbols, doc = block_symbols(tokens, api, code)
            rows.append({
                "no": f"{notebook_rank(nb_path.name) + 1}.{m_idx}",
                "notebook": nb_path.name, "cell": i, "section": section,
                "requirement": req, "shall": shall, "product_paths": paths,
                "product_ok": ok, "original_ru": what,
                "product_ru": why or doc,          # RU смысл; англ. docstring — запасной
                "product_doc": doc,                # англ. docstring символа (если есть)
                "symbols": symbols, "reuse": "code" if paths else "concept",
                "demo_uses_pkg": ("openspec_archaeologist" in code),
            })

    # ---- contribution status (unique / partial / duplicate / concept / infra)
    seen: set[str] = set()
    for r in rows:
        keys = [norm(s) for s in r["symbols"]]
        if not keys:
            r["status"] = "инфра" if INFRA_RE.search(r["section"]) else "концепт"
            continue
        new = [k for k in keys if k not in seen]
        seen.update(keys)
        r["status"] = "уникальный" if len(new) == len(keys) else ("частично" if new else "дубль")

    # ---- unique product symbols (the "what to carry" view)
    owners: dict[str, dict] = {}
    for r in rows:
        if r["status"] in ("дубль", "концепт", "инфра"):
            continue
        for s in r["symbols"]:
            k = norm(s)
            if k not in owners:
                owners[k] = {"symbol": s, "no": r["no"], "section": r["section"],
                             "notebook": r["notebook"], "does": r["product_ru"] or r["product_doc"],
                             "refs": [r["no"]]}
            else:
                owners[k]["refs"].append(r["no"])

    (ROOT / "docs" / "course" / "reuse-matrix.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- audit trail (all blocks, RU text)
    out = ["# Матрица переиспользования — аудит (все блоки)", "",
           "Авто: `notebooks/build_reuse_matrix.py`. Блоков: "
           f"**{len(rows)}**; уникальных символов продукта: **{len(owners)}**.", "",
           "Столбец **Вклад**: `уникальный` — блок первым вводит символ в продукт; "
           "`частично` — часть символов новая; `дубль` — символ уже был назван выше; "
           "`концепт` — объяснение без кода; `инфра` — установка/окружение.", ""]
    by_nb: dict[str, list] = {}
    for r in rows:
        by_nb.setdefault(r["notebook"], []).append(r)
    for nb, rs in by_nb.items():
        out += [f"## {rs[0]['no'].split('.')[0]}. {nb}", "",
                "| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |",
                "|---|---|---|---|---|---|"]
        for r in rs:
            sy = ", ".join(f"`{s}`" for s in r["symbols"]) or "—"
            out.append(f"| {r['no']} | {r['section']} | {r['status']} | {r['original_ru'] or '—'} | "
                       f"{r['product_ru'] or '—'} | {sy} |")
        out.append("")
    (ROOT / "docs" / "course" / "reuse-matrix.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    # ---- product-facing (one row per unique symbol)
    prod = ["# Что несём в продукт — по уникальным символам", "",
            "По одной строке на **уникальный** символ продукта (первый блок-источник). "
            f"Всего: **{len(owners)}** (из {len(rows)} блоков курса). Дубли, «инфра» и "
            "чистые концепты исключены — это аудит, а не продукт.", "",
            "| № источника | Раздел (блок) | Что делает в продукте | Символ продукта (строка) | Ещё ссылок |",
            "|---|---|---|---|---|"]
    for k in sorted(owners, key=lambda k: no_key(owners[k]["no"])):
        o = owners[k]
        extra = len(o["refs"]) - 1
        prod.append(f"| {o['no']} | {o['section']} | {o['does'] or '—'} | `{o['symbol']}` | {extra if extra else '—'} |")
    (ROOT / "docs" / "course" / "reuse-matrix-product.md").write_text("\n".join(prod) + "\n", encoding="utf-8")

    import collections
    c = collections.Counter(r["status"] for r in rows)
    print(f"blocks={len(rows)} unique_symbols={len(owners)} missing_paths={len(missing)}")
    print("  status:", dict(c))
    for m in missing[:20]:
        print("  MISSING:", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
