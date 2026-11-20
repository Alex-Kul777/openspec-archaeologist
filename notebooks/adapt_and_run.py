#!/usr/bin/env python3
"""Adapt a course notebook for local execution and run it (phase 3).

- Replaces the Google-Colab / getpass key bootstrap with a `.env` loader.
- Neutralizes `!pip install` / `!apt` shell cells (deps are managed via our venv).
- Executes the notebook with nbclient and writes an executed copy.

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

ENV_BLOCK = """# [adapted] локальный запуск: ключ из .env вместо google.colab / getpass
import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
os.environ.setdefault("OPENAI_BASE_URL", "https://litellm.standard-data.ru/v1")
assert os.environ.get("OPENAI_API_KEY"), "Задайте OPENAI_API_KEY в .env (см. .env.example)"
print("OPENAI_BASE_URL =", os.environ["OPENAI_BASE_URL"])
"""

PIP_RE = re.compile(r"^\s*!\s*(pip|apt|apt-get)\b.*$", re.MULTILINE)


def adapt(nb) -> int:
    changed = 0
    for cell in nb.cells:
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        if "OPENAI_API_KEY" in src and ("userdata" in src or "getpass" in src):
            cell["source"] = ENV_BLOCK
            changed += 1
            continue
        if PIP_RE.search(src):
            cell["source"] = PIP_RE.sub(lambda m: "# [adapted] skipped: " + m.group(0).strip(), src)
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
    print(f"[adapt] patched {n} colab/getpass cell(s); pip cells neutralized")

    client = NotebookClient(nb, timeout=args.timeout, kernel_name="python3", resources={"metadata": {"path": args.cwd}})
    client.execute()
    Path(args.dst).parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, args.dst)
    print(f"[run] executed → {args.dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
