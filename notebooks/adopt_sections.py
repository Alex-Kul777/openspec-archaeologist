#!/usr/bin/env python3
"""Inject ``_adopted`` mirror sections into a course notebook.

For every original markdown heading listed in ``ADOPTED[notebook]`` a mirror
section ``<title>_adopted`` is inserted right after that section's content
(i.e. just before the next markdown heading of the same-or-higher level; the
parent section's adopted block lands *after* its children).

Each adopted section carries a standard header:
    > Примечание. What it is and why it matters in the target product.
    - Код в продукте: <path>
    - Требование OpenSpec: <change → requirement> — SHALL…, WHEN/THEN
followed by a runnable example code cell importing from ``openspec_archaeologist``.

Usage:
    python notebooks/adopt_sections.py <in.ipynb> <out.ipynb> <notebook-key>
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
                   "> **Примечание.** `openspec-archaeologist` — агентская крю на LangGraph, которая "
                   "восстанавливает базовый набор OpenSpec-спек из brownfield-репозитория. Раздел «Введение» "
                   "объясняет, что такое LLM-приложение; в продукте это точка входа и единая LLM-обёртка.\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/__init__.py`, `graph.py`, `llm.py`\n"
                   "- **Требование OpenSpec:** `course-alignment → Матрица соответствия разделам` — "
                   "_«Проект SHALL содержать матрицу „раздел → как используется → … → требование“»._"),
            ("code", "import openspec_archaeologist as oa\n"
                     "print('Продукт:', oa.__file__)\n"
                     "import openspec_archaeologist.llm as _llm\n"
                     "print('llm API:', [f for f in ('ask', 'structured', 'strong', 'fast') if hasattr(_llm, f)])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "> **Примечание.** В продукте зависимости объявлены в `pyproject.toml` и ставятся пакетом "
                   "(`pip install -e .`), а не по одной, как в занятии — это и делает запуск воспроизводимым.\n"
                   "- **Код в продукте:** `pyproject.toml`\n"
                   "- **Требование OpenSpec:** `course-alignment → Воспроизводимость ноутбуков курса` — "
                   "_«Ноутбуки SHALL быть адаптированы и прогнаны до рабочих выводов (без `google.colab`-зависимостей)»._\n"
                   "  - **WHEN** ноутбук запускается локально → **THEN** он берёт ключ из `.env` и завершается с результатом."),
            ("code", "# В продукте:  pip install -e .   (langchain-openai, pydantic, langgraph, chromadb, ...)\n"
                     "import importlib.metadata as md\n"
                     "try:\n"
                     "    print('openspec-archaeologist', md.version('openspec-archaeologist'))\n"
                     "except Exception as e:\n"
                     "    print('version metadata:', e)"),
        ],
        "Как работают LLM": [
            ("md", "### Как работают LLM_adopted\n\n"
                   "> **Примечание.** Инструктивный вызов LLM в продукте спрятан за тонкой функцией "
                   "`llm.ask(system, user)` (обёртка над `ChatOpenAI`, шлюз litellm) — агенты не зависят от SDK.\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py::ask`\n"
                   "- **Требование OpenSpec:** `course-alignment → Структурированный вывод LLM` — "
                   "_«Каждый шаг LLM SHALL возвращать валидированный pydantic-объект (без парсинга свободного текста)»._"),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('You are a concise assistant.',\n"
                     "          'In one sentence, what is a large language model?'))"),
        ],
        "Инструктивная LLM": [
            ("md", "### Инструктивная LLM_adopted\n\n"
                   "> **Примечание.** Инструкция = `system`-сообщение. В продукте каждая персона "
                   "(Analyst/SpecAuthor/…) задаёт строгую роль, чтобы извлекать структуру, а не рассуждать свободно.\n"
                   "- **Код в продукте:** `crew/analyst.py`, `crew/spec_author.py` (system-промпты)\n"
                   "- **Требование OpenSpec:** `course-alignment → Структурированный вывод LLM`."),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('You are a strict software architect. Answer as a short list.',\n"
                     "          'Name 3 signals that a repository lacks formal specifications.'))"),
        ],
        "API Open AI": [
            ("md", "### API Open AI_adopted\n\n"
                   "> **Примечание.** Продукт ходит в OpenAI-совместимый шлюз двумя моделями (`strong` для "
                   "рассуждений, `fast` для дешёвых шагов). Единый интерфейс — залог смены провайдера без правок агентов.\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/config.py`, `llm.py`\n"
                   "- **Требование OpenSpec:** `course-alignment → Второй провайдер LLM` — "
                   "_«LLM-слой SHALL поддерживать второго провайдера (GigaChat) за тем же интерфейсом»._"),
            ("code", "from openspec_archaeologist.config import Settings\n"
                     "s = Settings.from_env()\n"
                     "print('base_url   :', s.base_url)\n"
                     "print('strong     :', s.model_strong)\n"
                     "print('fast       :', s.model_fast)\n"
                     "print('temperature:', s.temperature)"),
        ],
        "Диалоговый режим": [
            ("md", "### Диалоговый режим_adopted\n\n"
                   "> **Примечание.** История диалога в продукте живёт в состоянии графа — канал `messages` "
                   "(`Annotated[list, add_messages]`), а не в списке внутри ячейки; это основа рефлексии и памяти.\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`\n"
                   "- **Требование OpenSpec:** `course-alignment → Состояние и краткосрочная память` — "
                   "_«Система SHALL хранить состояние в графе и управлять краткосрочной памятью через обрезку/суммаризацию»._"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print('messages channel:', ArchaeologistState.__annotations__['messages'])\n"
                     "from langchain_core.messages import HumanMessage, AIMessage\n"
                     "from langgraph.graph.message import add_messages\n"
                     "print(add_messages([HumanMessage('hi')], [AIMessage('hello')]))"),
        ],
        "Структурированная генерация LLM": [
            ("md", "### Структурированная генерация LLM_adopted\n\n"
                   "> **Примечание.** Структурированный вывод — фундамент продукта: все схемы собраны в "
                   "`models.py` и валидируются pydantic, поэтому брак LLM отсекается сразу.\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/models.py`, `llm.py::structured`\n"
                   "- **Требование OpenSpec:** `course-alignment → Структурированный вывод LLM`."),
            ("code", "from openspec_archaeologist import models\n"
                     "import json\n"
                     "print('схемы:', [c for c in dir(models) if c[:1].isupper()])\n"
                     "print(json.dumps(models.DomainCandidate.model_json_schema(), ensure_ascii=False)[:400], '...')"),
        ],
        "Контролируемая генерация": [
            ("md", "### Контролируемая генерация_adopted\n\n"
                   "> **Примечание.** Контролируемая генерация = валидированный pydantic-объект "
                   "(критерий курса 1). Проверяем на реальном вызове продукта.\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py::structured`\n"
                   "- **Требование OpenSpec:** `course-alignment → Структурированный вывод LLM`.\n"
                   "  - **WHEN** узел графа обращается к LLM за доменами/требованиями/критикой → "
                   "**THEN** результат приходит как экземпляр схемы и проходит валидацию pydantic."),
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
                   "> **Примечание.** Итог занятия 1 → критерий курса **1** (контролируемая генерация). "
                   "Ниже — трассировка «раздел → код → требование».\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py`, `models.py`\n"
                   "- **Требования OpenSpec:** `course-alignment → Структурированный вывод LLM`, "
                   "`course-alignment → Матрица соответствия разделам`.\n"
                   "- **Файл требований:** `openspec/changes/add-course-alignment/specs/course-alignment/spec.md`."),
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
