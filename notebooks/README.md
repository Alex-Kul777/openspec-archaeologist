# Notebooks — course material adapted for local runs (phase 3)

Source: SberUniversity course «Разработка мультиагентных систем» notebooks
(adapted from Google Colab to a local `.env`-driven setup).

- `adapt_and_run.py` — adapter: replaces `google.colab`/`getpass` key bootstrap with
  `.env`, neutralizes `!pip install`, makes `input()`/`getpass` non-interactive, and
  executes the notebook with `nbclient`, writing an executed copy.
- `adapted/*.ipynb` — executed notebooks (10 of 13; the remaining 3 need external
  Postgres / Langfuse / GigaChat credentials).

Run:
```bash
. .venv/bin/activate
python notebooks/adapt_and_run.py <in.ipynb> notebooks/adapted/<name>.ipynb --cwd "$PWD"
```
