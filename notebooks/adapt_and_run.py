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
SUDO_RE = re.compile(r"^\s*!\s*(sudo|systemctl|service)\b.*$", re.MULTILINE)
CAPTURE_RE = re.compile(r"^\s*%%capture\b.*$", re.MULTILINE)
INPUT_RE = re.compile(r"(?<![\w.])input\s*\(")
GETPASS_RE = re.compile(r"getpass\.getpass\s*\([^)]*\)")
NGROK_RE = re.compile(r"\bpyngrok\b|\bngrok\b")
MCPURL_RE = re.compile(r"\bmcp_url\b")
#: course notebooks reference models absent from our gateway; map to closest available
MODEL_FIX_RE = re.compile(r"gpt-5\.4-2026-03-05")
#: guard the course's win-rate aggregation against settings with zero pairs
SAFEDIV_RE = re.compile(r"wins/alls\*100")
COLAB_PATH_RE = re.compile(r"/content/sample_data/")
DATA_DIR = Path(__file__).parent / "data"
HOUSING_CSV = "california_housing_train.csv"
HOUSING_URL = "https://storage.googleapis.com/mledu-datasets/california_housing_train.csv"
HOUSING_COLS = ["longitude", "latitude", "housing_median_age", "total_rooms",
                "total_bedrooms", "population", "households", "median_income",
                "median_house_value"]


def ensure_housing_csv() -> None:
    """Provision the Colab sample CSV locally (download, else synthesize)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    dst = DATA_DIR / HOUSING_CSV
    if dst.exists() and dst.stat().st_size > 1000:
        return
    try:
        import urllib.request
        urllib.request.urlretrieve(HOUSING_URL, dst)
    except Exception:
        import csv, random
        random.seed(42)
        with dst.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(HOUSING_COLS)
            for _ in range(1000):
                w.writerow([round(random.uniform(-124, -114), 2), round(random.uniform(32, 42), 2),
                            random.randint(1, 52), random.randint(2, 37937), random.randint(1, 6445),
                            random.randint(3, 35682), random.randint(2, 6082),
                            round(random.uniform(0.5, 15), 4), round(random.uniform(15, 500001), 0)])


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
        if COLAB_PATH_RE.search(src):
            src = COLAB_PATH_RE.sub(str(DATA_DIR) + "/", src)
        if SUDO_RE.search(src):
            # shell admin calls hang headless (sudo asks for a password)
            src = SUDO_RE.sub(lambda m: "# [adapted] skipped: " + m.group(0).strip(), src)
        if INPUT_RE.search(src):
            src = INPUT_RE.sub("_nb_input(", src)
        if GETPASS_RE.search(src):
            # ipykernel rebinds getpass per-cell; rewrite at source level
            src = GETPASS_RE.sub('os.environ.get("NB_INPUT_DEFAULT", "")  # [adapted] getpass', src)
            if "import os" not in src:
                src = "import os\n" + src
        if NGROK_RE.search(src) and cell is not nb.cells[0]:
            # external tunnel service: skipped, MCP is served locally (stdio)
            src = "print('[adapted] skipped: ngrok tunnel — MCP serve локально через stdio (ADR-014)')  # was: " + src.splitlines()[0][:80]
        elif MCPURL_RE.search(src):
            # OpenAI hosted-MCP demo needs the public ngrok URL; see _adopted blocks
            src = "print('[adapted] skipped: hosted-MCP demo (нужен публичный ngrok URL); локальный вызов — в блоке MCP Tool Caller_adopted')  # was: " + src.splitlines()[0][:80]
        if MODEL_FIX_RE.search(src):
            # STRONG course model is not on our gateway; use the closest available
            src = MODEL_FIX_RE.sub("gpt-5.1", src)
        if SAFEDIV_RE.search(src):
            # course win-rate divides by zero for settings with no pairs
            src = SAFEDIV_RE.sub("(wins/alls*100 if alls else 0.0)", src)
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

    ensure_housing_csv()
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
