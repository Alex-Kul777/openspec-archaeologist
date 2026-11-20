#!/usr/bin/env python3
"""Inject ``_adopted`` mirror sections into a course notebook.

For every original markdown heading listed in ``ADOPTED[notebook]`` a mirror
section ``<title>_adopted`` is inserted right after that section's content
(just before the next heading of the same-or-higher level; a parent section's
adopted block lands *after* its children).

Every adopted block uses the standard header::

    ### <title>_adopted
    **Что это.** <concept from the course section>
    **Зачем в продукте.** <role in the target product>
    **→ Что идёт в OpenSpec.** `course-alignment → <Requirement>` — _SHALL…_
    - **Код в продукте:** `<path>`

followed by a runnable example code cell importing from ``openspec_archaeologist``.

Usage:
    python notebooks/adopt_sections.py <in.ipynb> <out.ipynb> <notebook-key>
"""
from __future__ import annotations

import re
import sys

import nbformat as nbf

# notebook-key -> { section title (exact) : [ ("md"|"code", text), ... ] }
ADOPTED: dict[str, dict[str, list[tuple[str, str]]]] = {
    "З1": {
        "Введение": [
            ("md", "### Введение_adopted\n\n"
                   "**Что это.** Вводный раздел занятия: что такое LLM-приложение и из чего оно состоит.\n\n"
                   "**Зачем в продукте.** Задаёт рамку `openspec-archaeologist` — агентская крю на LangGraph, "
                   "восстанавливающая базовый набор OpenSpec-спек из brownfield-репозитория.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам` — "
                   "_«Проект SHALL содержать матрицу „раздел → как используется → … → требование“»._\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/__init__.py`, `graph.py`, `llm.py`"),
            ("code", "import openspec_archaeologist as oa\n"
                     "print('Продукт:', oa.__file__)\n"
                     "import openspec_archaeologist.llm as _llm\n"
                     "print('llm API:', [f for f in ('ask', 'structured', 'strong', 'fast') if hasattr(_llm, f)])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "**Что это.** Установка зависимостей ноутбука (в Colab — командой `pip`).\n\n"
                   "**Зачем в продукте.** Зависимости объявлены в `pyproject.toml` и ставятся пакетом "
                   "(`pip install -e .`) — это делает запуск воспроизводимым и на чужой машине.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса` — "
                   "_«Ноутбуки SHALL быть адаптированы и прогнаны до рабочих выводов (без `google.colab`-зависимостей)»._\n\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "# В продукте:  pip install -e .   (langchain-openai, pydantic, langgraph, chromadb, ...)\n"
                     "import importlib.metadata as md\n"
                     "try:\n"
                     "    print('openspec-archaeologist', md.version('openspec-archaeologist'))\n"
                     "except Exception as e:\n"
                     "    print('version metadata:', e)"),
        ],
        "Как работают LLM": [
            ("md", "### Как работают LLM_adopted\n\n"
                   "**Что это.** Базовый инструктивный вызов чат-модели.\n\n"
                   "**Зачем в продукте.** Спрятан за тонкой функцией `llm.ask(system, user)` "
                   "(обёртка над `ChatOpenAI`, шлюз litellm) — агенты не зависят от конкретного SDK.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM` — "
                   "_«Каждый шаг LLM SHALL возвращать валидированный pydantic-объект (без парсинга свободного текста)»._\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py::ask`"),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('You are a concise assistant.',\n"
                     "          'In one sentence, what is a large language model?'))"),
        ],
        "Инструктивная LLM": [
            ("md", "### Инструктивная LLM_adopted\n\n"
                   "**Что это.** Инструктивная LLM — управление поведением через `system`-сообщение.\n\n"
                   "**Зачем в продукте.** Каждая персона (Analyst/SpecAuthor/…) задаёт строгую роль, "
                   "чтобы извлекать структуру, а не рассуждать свободно.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n\n"
                   "- **Код в продукте:** `crew/analyst.py`, `crew/spec_author.py` (system-промпты)"),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('You are a strict software architect. Answer as a short list.',\n"
                     "          'Name 3 signals that a repository lacks formal specifications.'))"),
        ],
        "API Open AI": [
            ("md", "### API Open AI_adopted\n\n"
                   "**Что это.** Подключение к API модели: клиент, ключ, выбор модели.\n\n"
                   "**Зачем в продукте.** Единый OpenAI-совместимый интерфейс (шлюз litellm) с двумя моделями "
                   "(`strong` для рассуждений, `fast` для дешёвых шагов) — залог смены провайдера без правок агентов.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Второй провайдер LLM` — "
                   "_«LLM-слой SHALL поддерживать второго провайдера (GigaChat) за тем же интерфейсом»._\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/config.py`, `llm.py`"),
            ("code", "from openspec_archaeologist.config import Settings\n"
                     "s = Settings.from_env()\n"
                     "print('base_url   :', s.base_url)\n"
                     "print('strong     :', s.model_strong)\n"
                     "print('fast       :', s.model_fast)\n"
                     "print('temperature:', s.temperature)"),
        ],
        "Диалоговый режим": [
            ("md", "### Диалоговый режим_adopted\n\n"
                   "**Что это.** Диалоговый режим — передача истории сообщений между вызовами.\n\n"
                   "**Зачем в продукте.** История живёт в состоянии графа — канал `messages` "
                   "(`Annotated[list, add_messages]`), а не в списке внутри ячейки; это основа рефлексии и памяти.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память` — "
                   "_«Система SHALL хранить состояние в графе и управлять краткосрочной памятью через обрезку/суммаризацию»._\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print('messages channel:', ArchaeologistState.__annotations__['messages'])\n"
                     "from langchain_core.messages import HumanMessage, AIMessage\n"
                     "from langgraph.graph.message import add_messages\n"
                     "print(add_messages([HumanMessage('hi')], [AIMessage('hello')]))"),
        ],
        "Структурированная генерация LLM": [
            ("md", "### Структурированная генерация LLM_adopted\n\n"
                   "**Что это.** Структурированная генерация — ответ модели по заданной JSON-схеме.\n\n"
                   "**Зачем в продукте.** Это фундамент: все схемы собраны в `models.py` и валидируются pydantic, "
                   "поэтому брак LLM отсекается сразу.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/models.py`, `llm.py::structured`"),
            ("code", "from openspec_archaeologist import models\n"
                     "import json\n"
                     "print('схемы:', [c for c in dir(models) if c[:1].isupper()])\n"
                     "print(json.dumps(models.DomainCandidate.model_json_schema(), ensure_ascii=False)[:400], '...')"),
        ],
        "Контролируемая генерация": [
            ("md", "### Контролируемая генерация_adopted\n\n"
                   "**Что это.** Контролируемая генерация — получение сразу валидированного объекта (без парсинга текста).\n\n"
                   "**Зачем в продукте.** Это критерий курса **1**: результат приходит как pydantic-объект, "
                   "невалидный ответ отклоняется до попадания в пайплайн.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n"
                   "> **WHEN** узел графа обращается к LLM за доменами/требованиями/критикой → "
                   "**THEN** результат приходит как экземпляр схемы и проходит валидацию pydantic.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py::structured`"),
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
                   "**Что это.** Итоги занятия 1.\n\n"
                   "**Зачем в продукте.** Замыкает трассировку «раздел → код → требование» для критерия курса **1**.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`, "
                   "`course-alignment → Матрица соответствия разделам`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py`, `models.py`\n"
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
