#!/usr/bin/env python3
"""Inject ``_adopted`` mirror sections into a course notebook.

For every original markdown heading listed in ``ADOPTED[notebook]`` a mirror
section ``<title>_adopted`` is inserted right after that section's content
(i.e. just before the next markdown heading of the same-or-higher level).
Each adopted section carries product specifics: how the course concept maps to
``openspec_archaeologist`` + a runnable example code cell.

Usage:
    python notebooks/adopt_sections.py <in.ipynb> <out.ipynb> <notebook-key>

Then feed ``<out.ipynb>`` to ``notebooks/adapt_and_run.py`` so the adopted
cells are executed together with the rest.
"""
from __future__ import annotations

import re
import sys

import nbformat as nbf

# notebook-key -> { section title (exact, without leading '#') : [ ("md"|"code", text), ... ] }
ADOPTED: dict[str, dict[str, list[tuple[str, str]]]] = {
    "З1": {
        "Введение": [
            ("md", "### Введение_adopted\n\n"
                   "**Как это у нас.** `openspec-archaeologist` — агентская крю на LangGraph, "
                   "которая реконструирует базовый набор OpenSpec-спек из brownfield-репозитория. "
                   "Раздел «Введение» отвечает на вопрос «что такое LLM-приложение»; у нас это "
                   "единая обёртка `llm.py` и граф персон (Explorer/Analyst/SpecAuthor/Validator/Curator)."),
            ("code", "import openspec_archaeologist as oa\n"
                     "print('Продукт:', oa.__file__)\n"
                     "import openspec_archaeologist.llm as _llm\n"
                     "print('llm API:', [f for f in ('ask', 'structured', 'strong', 'fast') if hasattr(_llm, f)])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "В продукте зависимости объявлены в `pyproject.toml` и ставятся пакетом "
                   "(`pip install -e .`), а не по одной, как в занятии."),
            ("code", "# В продукте:  pip install -e .   (langchain-openai, pydantic, langgraph, chromadb, ...)\n"
                     "import importlib.metadata as md\n"
                     "try:\n"
                     "    print('openspec-archaeologist', md.version('openspec-archaeologist'))\n"
                     "except Exception as e:\n"
                     "    print('version metadata:', e)"),
        ],
        "Как работают LLM": [
            ("md", "### Как работают LLM_adopted\n\n"
                   "Инструктивный вызов LLM у нас — тонкая функция `llm.ask(system, user)` "
                   "(обёртка над `ChatOpenAI`, шлюз litellm)."),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('You are a concise assistant.',\n"
                     "          'In one sentence, what is a large language model?'))"),
        ],
        "Инструктивная LLM": [
            ("md", "### Инструктивная LLM_adopted\n\n"
                   "Инструкция = `system`-сообщение. В продукте Analyst задаёт строгую роль, "
                   "чтобы извлекать домены, а не рассуждать свободно."),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('You are a strict software architect. Answer as a short list.',\n"
                     "          'Name 3 signals that a repository lacks formal specifications.'))"),
        ],
        "API Open AI": [
            ("md", "### API Open AI_adopted\n\n"
                   "Продукт ходит в OpenAI-совместимый шлюз двумя моделями: `strong` (рассуждения) "
                   "и `fast` (дешёвые шаги)."),
            ("code", "from openspec_archaeologist.config import Settings\n"
                     "s = Settings.from_env()\n"
                     "print('base_url   :', s.base_url)\n"
                     "print('strong     :', s.model_strong)\n"
                     "print('fast       :', s.model_fast)\n"
                     "print('temperature:', s.temperature)"),
        ],
        "Диалоговый режим": [
            ("md", "### Диалоговый режим_adopted\n\n"
                   "История диалога живёт в состоянии графа — канал `messages` "
                   "(`Annotated[list, add_messages]`), а не в списке в ячейке."),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print('messages channel:', ArchaeologistState.__annotations__['messages'])\n"
                     "from langchain_core.messages import HumanMessage, AIMessage\n"
                     "from langgraph.graph.message import add_messages\n"
                     "print(add_messages([HumanMessage('hi')], [AIMessage('hello')]))"),
        ],
        "Структурированная генерация LLM": [
            ("md", "### Структурированная генерация LLM_adopted\n\n"
                   "Структурированный вывод — основа продукта: все схемы собраны в `models.py` "
                   "и валидируются pydantic."),
            ("code", "from openspec_archaeologist import models\n"
                     "import json\n"
                     "print('схемы:', [c for c in dir(models) if c[:1].isupper()])\n"
                     "print(json.dumps(models.DomainCandidate.model_json_schema(), ensure_ascii=False)[:400], '...')"),
        ],
        "Контролируемая генерация": [
            ("md", "### Контролируемая генерация_adopted\n\n"
                   "Контролируемая генерация = валидированный pydantic-объект (критерий курса 1). "
                   "Проверим на реальном вызове продукта."),
            ("code", "from pydantic import BaseModel, Field\n"
                     "from openspec_archaeologist.llm import structured\n\n"
                     "class Planet(BaseModel):\n"
                     "    name: str = Field(description='planet name')\n"
                     "    radius_km: int = Field(description='mean radius in km')\n\n"
                     "p = structured('Return facts.', 'Describe Jupiter.', Planet, model='fast')\n"
                     "print(type(p).__name__, '->', p)"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n"
                   "Соответствие занятию 1 → критерий курса **1** (LangGraph + контролируемая генерация):\n\n"
                   "- LLM-доступ: `src/openspec_archaeologist/llm.py`\n"
                   "- Схемы: `src/openspec_archaeologist/models.py`\n"
                   "- Требование change: «Структурированный вывод LLM» "
                   "(`openspec/changes/add-course-alignment/specs/course-alignment/spec.md`)."),
        ],
    },
}

HEAD_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


def _heading_level(cell) -> tuple[int, str] | None:
    if cell.cell_type != "markdown":
        return None
    for line in "".join(cell.source).splitlines():
        m = HEAD_RE.match(line.strip())
        if m:
            return len(m.group(1)), m.group(2)
    return None


def inject(nb, content: dict[str, list[tuple[str, str]]]):
    cells = nb.cells
    heads = []
    for i, c in enumerate(cells):
        h = _heading_level(c)
        if h:
            heads.append((i, h[0], h[1]))
    insert_before: dict[int, list[tuple[int, list]]] = {}
    tail: list[tuple[int, list]] = []
    for hi, (idx, lvl, txt) in enumerate(heads):
        if txt not in content:
            continue
        insert_at = None
        for j in range(hi + 1, len(heads)):
            if heads[j][1] <= lvl:
                insert_at = heads[j][0]
                break
        block = []
        for kind, text in content[txt]:
            block.append(nbf.v4.new_markdown_cell(text) if kind == "md" else nbf.v4.new_code_cell(text))
        if insert_at is None:
            tail.append((lvl, block))
        else:
            insert_before.setdefault(insert_at, []).append((lvl, block))
    out: list = []
    for i, c in enumerate(cells):
        if i in insert_before:
            for _lvl, block in sorted(insert_before[i], key=lambda x: -x[0]):
                out.extend(block)
        out.append(c)
    for _lvl, block in sorted(tail, key=lambda x: -x[0]):
        out.extend(block)
    nb.cells = out
    return nb


def main() -> None:
    inp, out, key = sys.argv[1], sys.argv[2], sys.argv[3]
    nb = nbf.read(inp, as_version=4)
    mapping = ADOPTED.get(key)
    if mapping is None:
        raise SystemExit(f"no ADOPTED entry for key={key!r}")
    n_before = len(nb.cells)
    inject(nb, mapping)
    nbf.write(nb, out)
    print(f"[adopt] {key}: {n_before} -> {len(nb.cells)} cells (+{len(nb.cells) - n_before})")


if __name__ == "__main__":
    main()
