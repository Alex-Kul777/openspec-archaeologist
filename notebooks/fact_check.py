#!/usr/bin/env python
"""Fact-check: what is actually in the product vs what the course notebooks planned.

Three layers are cross-checked and written to ``docs/course/fact-check.{md,json}``:

1. **Notebooks → product.** Every ``path::symbol`` declared in an ``_adopted``
   «Код в продукте» line must resolve to a real, existing symbol (drift guard).
2. **No stub declarations.** A referenced symbol must not be an empty
   ``pass``/``...``/``NotImplementedError`` stub (the reviewer's
   ``read_openspec_examples`` lesson: declaration must match code).
3. **Product claims → code.** Capabilities stated in README / the course criteria
   (MCP client+server, Postgres long-term memory, native tool-calling, tools,
   A2A) must map to real, wired code.

Exit code is non-zero if any check fails, so this doubles as a CI drift guard.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "openspec_archaeologist"
ADAPTED = ROOT / "notebooks" / "adapted"
OUT_MD = ROOT / "docs" / "course" / "fact-check.md"
OUT_JSON = ROOT / "docs" / "course" / "fact-check.json"


def _load_builder():
    spec = importlib.util.spec_from_file_location("build_reuse_matrix", ROOT / "notebooks" / "build_reuse_matrix.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


B = _load_builder()


def read(p: pathlib.Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _symbol_exists(path: pathlib.Path, sym: str) -> bool:
    """True if ``sym`` (possibly ``Class.method`` / ``Class.attr``) exists in the file.

    Walks nested class bodies and accepts module-level imported names (so a
    declared ``cli.py::run`` counts because ``run`` is imported there).
    """
    try:
        tree = ast.parse(read(path))
    except SyntaxError:
        return False
    imported: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            imported |= {a.asname or a.name for a in n.names}
        elif isinstance(n, ast.Import):
            imported |= {(a.asname or a.name).split(".")[0] for a in n.names}
    scope = tree.body
    for i, part in enumerate(sym.split(".")):
        found = None
        for n in scope:
            if getattr(n, "name", None) == part:
                found = n
                break
            if isinstance(n, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == part for t in n.targets):
                found = n
                break
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == part:
                found = n
                break
        if found is None:
            return i == 0 and part in imported
        scope = getattr(found, "body", [])
    return True


def _is_stub(path: pathlib.Path, sym: str) -> bool:
    """True if the symbol's body is only pass/.../NotImplementedError."""
    try:
        tree = ast.parse(read(path))
    except SyntaxError:
        return False
    scope = tree.body
    node = None
    for part in sym.split("."):
        node = None
        for n in scope:
            if getattr(n, "name", None) == part:
                node = n
                break
        if node is None:
            return False
        scope = getattr(node, "body", [])
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return False
    body = [n for n in node.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
    if not body or all(isinstance(n, ast.Pass) for n in body):
        return True
    if len(body) == 1 and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and body[0].value.value is Ellipsis:
        return True
    if len(body) == 1 and isinstance(body[0], ast.Raise) and "NotImplementedError" in ast.dump(body[0]):
        return True
    return False


def check_notebook_symbols():
    """Return (ok, checked, failures[]) over every ``path::symbol`` reference."""
    import nbformat as nbf
    failures, checked = [], 0
    for nb_path in sorted(ADAPTED.glob("*.ipynb")):
        doc = nbf.read(str(nb_path), as_version=4)
        for c in doc.cells:
            src = c.source or ""
            if c.cell_type != "markdown" or "_adopted" not in src:
                continue
            _sec, _req, _shall, tokens, _what, _why = B.parse_block(src)
            for t in tokens:
                if "::" not in t:
                    continue
                ref = t.strip().strip("`")
                path_s, sym = ref.split("::", 1)
                sym = sym.split(":")[0].strip()
                p = ROOT / path_s
                if not p.exists():
                    p = SRC / pathlib.Path(path_s).name
                checked += 1
                if not p.exists():
                    failures.append({"where": f"{nb_path.name} :: {ref}", "why": "path missing"})
                    continue
                # only package files have an indexed symbol table
                if SRC in p.parents or p.parent == SRC:
                    alts = [s for s in sym.split("/") if s] or [sym]
                    if not any(_symbol_exists(p, s) for s in alts):
                        failures.append({"where": f"{nb_path.name} :: {ref}", "why": "symbol not found"})
                    elif all(_is_stub(p, s) for s in alts):
                        failures.append({"where": f"{nb_path.name} :: {ref}", "why": "stub declaration (pass/…)"})
    return (not failures), checked, failures


def check_paths():
    """All declared «Код в продукте» paths exist (reuse the builder's rows)."""
    rows = json.loads((ROOT / "docs" / "course" / "reuse-matrix.json").read_text("utf-8"))
    bad = [r for r in rows if r["product_ok"] is False]
    return (not bad), len(rows), [{"where": f"{r['notebook']} :: {r['section']}", "why": "path missing"} for r in bad]


SRC_MCP = read(SRC / "mcp_server.py")
SRC_MCPC = read(SRC / "mcp_client.py")
SRC_MEM = read(SRC / "memory.py")
SRC_LLM = read(SRC / "llm.py")
SRC_SPECA = read(SRC / "crew" / "spec_author.py")
SRC_A2A = read(SRC / "a2a.py")
PYPROJECT = read(ROOT / "pyproject.toml")
README = read(ROOT / "README.md")


def _claims():
    """(name, ok, evidence) — claims that must map to real, wired code."""
    return [
        ("MCP-сервер (FastMCP)",
         ("@mcp.tool()" in SRC_MCP and "FastMCP" in SRC_MCP),
         "src/openspec_archaeologist/mcp_server.py"),
        ("MCP-клиент (stdio round-trip)",
         ("StdioServerParameters" in SRC_MCPC and "list_tools" in SRC_MCPC),
         "src/openspec_archaeologist/mcp_client.py"),
        ("MCP-клиент console-script",
         ("openspec-archaeologist-mcp-client" in PYPROJECT),
         "pyproject.toml [project.scripts]"),
        ("Native function calling (bind_tools/tool_calls)",
         ("bind_tools" in SRC_LLM and "tool_calls" in SRC_LLM),
         "src/openspec_archaeologist/llm.py::call_tools"),
        ("Инструменты узла (search_code + read_file)",
         ("search_code" in SRC_SPECA and "read_file" in SRC_SPECA),
         "src/openspec_archaeologist/crew/spec_author.py::_evidence_tools"),
        ("Инструмент search_docs (опц., Tavily)",
         ("search_docs" in SRC_SPECA and "def search_docs" in read(SRC / "tools.py")),
         "tools.search_docs + spec_author._evidence_tools"),
        ("Долговременная память в PostgreSQL",
         ("long_term_memory" in SRC_MEM and "psycopg" in SRC_MEM),
         "src/openspec_archaeologist/memory.py"),
        ("Кратковременная память (rolling-summary)",
         ("rolling_summary" in SRC_MEM and "trim_log" in SRC_MEM),
         "src/openspec_archaeologist/memory.py"),
        ("A2A-протокол (lifecycle)",
         ("A2ATask" in SRC_A2A and "input-required" in SRC_A2A),
         "src/openspec_archaeologist/a2a.py"),
        ("README: инструменты задокументированы",
         ("native function calling" in README and "search_docs" in README),
         "README.md → Инструменты"),
    ]


def run():
    nb_ok, nb_n, nb_fail = check_notebook_symbols()
    p_ok, p_n, p_fail = check_paths()
    claims = _claims()
    claims_ok = all(c[1] for c in claims)
    ok = nb_ok and p_ok and claims_ok
    report = {
        "ok": ok,
        "notebook_symbols": {"checked": nb_n, "failures": nb_fail},
        "declared_paths": {"checked": p_n, "failures": p_fail},
        "claims": [{"name": n, "ok": bool(v), "evidence": e} for n, v, e in claims],
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# Fact-check: продукт ↔ учебные ноутбуки", "",
             f"**Итог:** {'✅ всё сходится' if ok else '❌ есть расхождения'}", "",
             "## 1. Ноутбуки → продукт (`path::symbol`)",
             f"- проверено ссылок: **{nb_n}**, провалов: **{len(nb_fail)}**", ""]
    for f in nb_fail:
        lines.append(f"- ❌ {f['where']} — {f['why']}")
    lines += ["", "## 2. Заявленные пути «Код в продукте»",
              f"- проверено блоков: **{p_n}**, провалов: **{len(p_fail)}**", ""]
    for f in p_fail:
        lines.append(f"- ❌ {f['where']} — {f['why']}")
    lines += ["", "## 3. Заявленное в продукте ↔ код", ""]
    for n, v, e in claims:
        lines.append(f"- {'✅' if v else '❌'} **{n}** — `{e}`")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def main() -> int:
    rep = run()
    n_fail = len(rep["notebook_symbols"]["failures"]) + len(rep["declared_paths"]["failures"]) \
        + sum(1 for c in rep["claims"] if not c["ok"])
    print(f"fact-check: {'OK' if rep['ok'] else 'FAIL'} ({n_fail} issues) → {OUT_MD.relative_to(ROOT)}")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
