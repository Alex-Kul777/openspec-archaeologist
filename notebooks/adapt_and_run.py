#!/usr/bin/env python3
"""Adapt a course notebook for local execution and run it (phase 3).

Adaptation (surgical, preserves the rest of the setup cell):
- `from google.colab import userdata` → removed;
- `userdata.get("OPENAI_API_KEY")` / `OPENAI_API_KEY = getpass.getpass(...)`
  → `os.environ.get("OPENAI_API_KEY")` (loaded from `.env`);
- `!pip install` / `!apt` shell cells neutralized (deps managed via our venv);
- a preamble cell makes `input()`/`getpass` non-interactive (headless run).

Usage:
    python notebooks/adapt_and_run.py <input.ipynb> <output.ipynb> [--timeout 600]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

PREAMBLE = """# [adapted] headless preamble: non-interactive input/getpass + .env
import os, builtins
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
os.environ.setdefault("OPENAI_BASE_URL", "https://litellm.standard-data.ru/v1")
def _nb_input(prompt=""):
    return os.environ.get("NB_INPUT_DEFAULT", "yes")
builtins.input = _nb_input
_builtins_input = _nb_input
try:
    import getpass as _gp
    _gp.getpass = lambda *a, **k: os.environ.get("NB_INPUT_DEFAULT", "")
except Exception:
    pass
print("[adapted] OPENAI_BASE_URL =", os.environ["OPENAI_BASE_URL"], "| key set:", bool(os.environ.get("OPENAI_API_KEY")))
"""

COLAB_RE = re.compile(r"^\s*from google\.colab import userdata\s*$", re.MULTILINE)
USERDATA_RE = re.compile(r"userdata\.get\(\s*[\"']OPENAI_API_KEY[\"']\s*\)")
KEYLINE_RE = re.compile(r"^\s*OPENAI_API_KEY\s*=\s*getpass\.getpass\([^\n]*\)\s*$", re.MULTILINE)
PIP_RE = re.compile(r"^\s*!\s*(pip|apt|apt-get)\b.*$", re.MULTILINE)
PIP_MAGIC_RE = re.compile(r"^\s*%{1,2}\s*(pip|conda)\b.*$", re.MULTILINE)
APT_RE = re.compile(r"^\s*!\s*(apt|apt-get)\b.*$", re.MULTILINE)
CAPTURE_RE = re.compile(r"^\s*%%capture\b.*$", re.MULTILINE)
INPUT_RE = re.compile(r"(?<![\w.])input\s*\(")


def adapt(nb) -> int:
    changed = 0
    for cell in nb.cells:
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        orig = src
        if ("google.colab" in src) or ("userdata" in src) or ("getpass" in src and "OPENAI_API_KEY" in src):
            src = COLAB_RE.sub("# [adapted] google.colab removed", src)
            src = USERDATA_RE.sub('os.environ.get("OPENAI_API_KEY", "")', src)
            src = KEYLINE_RE.sub('OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")', src)
            if "import os" not in src:
                src = "import os\n" + src
            if src != orig:
                changed += 1
        if PIP_RE.search(src) or PIP_MAGIC_RE.search(src) or APT_RE.search(src):
            src = PIP_RE.sub(lambda m: "# [adapted] skipped: " + m.group(0).strip(), src)
            src = PIP_MAGIC_RE.sub(lambda m: "# [adapted] skipped: " + m.group(0).strip(), src)
            src = APT_RE.sub(lambda m: "# [adapted] skipped: " + m.group(0).strip(), src)
            src = CAPTURE_RE.sub("# [adapted] capture removed", src)
        if INPUT_RE.search(src):
            src = INPUT_RE.sub("_nb_input(", src)
        if src != orig:
            cell["source"] = src
    nb.cells.insert(0, nbformat.v4.new_code_cell(PREAMBLE))
    return changed


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--cwd", default=".")
    args = ap.parse_args(argv)

    nb = nbformat.read(args.src, as_version=4)
    n = adapt(nb)
    print(f"[adapt] patched {n} key cell(s); pip cells neutralized")

    client = NotebookClient(
        nb, timeout=args.timeout, kernel_name="python3",
        resources={"metadata": {"path": args.cwd}}, allow_errors=False,
    )
    client.execute()
    Path(args.dst).parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, args.dst)
    print(f"[run] executed -> {args.dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
