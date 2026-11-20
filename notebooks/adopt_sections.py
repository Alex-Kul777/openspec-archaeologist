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
    "З2": {
        "Введение": [
            ("md", "### Введение_adopted\n\n"
                   "**Что это.** Вводная о паттернах мультиагентных систем.\n\n"
                   "**Зачем в продукте.** Наш граф реализует минимум два паттерна — Router и Reflector — "
                   "как условные ребра `graph.py`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS` — "
                   "_«Система SHALL быть графом LangGraph и SHALL реализовывать не менее двух паттернов MAS, включая Router и Reflector»._\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "from openspec_archaeologist import graph as G\n"
                     "print(G.__doc__.split('Flow::')[1].split('Conditional')[0].strip())"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "**Что это.** Установка зависимостей ноутбука.\n\n"
                   "**Зачем в продукте.** Зависимости — пакетом из `pyproject.toml` (`langgraph`, `langchain-*`, ...).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`.\n\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "for pkg in ('langgraph', 'langchain-core', 'openspec-archaeologist'):\n"
                     "    try: print(pkg, md.version(pkg))\n"
                     "    except Exception as e: print(pkg, ':', e)"),
        ],
        "LangGraph": [
            ("md", "### LangGraph_adopted\n\n"
                   "**Что это.** LangGraph — фреймворк для агентов как графа (State/Nodes/Edges).\n\n"
                   "**Зачем в продукте.** Это скелет крю: `build_graph()` собирает и компилирует граф персон.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py::build_graph`"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph()\n"
                     "try:\n"
                     "    print('nodes:', list(g.get_graph().nodes))\n"
                     "except Exception as e:\n"
                     "    print('graph built:', type(g).__name__, '|', e)"),
        ],
        "Ключевые понятия": [
            ("md", "### Ключевые понятия_adopted\n\n"
                   "**Что это.** State / Nodes / Edges — базовые понятия графа.\n\n"
                   "**Зачем в продукте.** Узлы — персоны (explore, analyze, spec_author, validate, curator), "
                   "ребра — порядок и ветвления.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `graph.py` (add_node/add_edge/add_conditional_edges)"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "gg = build_graph().get_graph()\n"
                     "print('nodes :', list(gg.nodes))\n"
                     "print('edges :', [(e.source, e.target) for e in gg.edges][:8])"),
        ],
        "State": [
            ("md", "### State_adopted\n\n"
                   "**Что это.** State — общее состояние графа (TypedDict с каналами).\n\n"
                   "**Зачем в продукте.** `ArchaeologistState` — единый источник правды по ходу графа "
                   "(repo, domains, reconstruction, critique, log, a2a, metrics).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print('channels:', list(ArchaeologistState.__annotations__))\n"),
        ],
        "Узлы (Nodes)": [
            ("md", "### Узлы (Nodes)_adopted\n\n"
                   "**Что это.** Узлы — функции-шаги графа.\n\n"
                   "**Зачем в продукте.** Каждая персона — узел: `explore/analyze/spec_author/validate/curator`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/*.py`"),
            ("code", "from openspec_archaeologist.crew import analyst, curator, explorer, spec_author, validator\n"
                     "print('personas:', [m.__name__.split('.')[-1] for m in (explorer, analyst, spec_author, validator, curator)])"),
        ],
        "Специальные узлы": [
            ("md", "### Специальные узлы_adopted\n\n"
                   "**Что это.** Специальные узлы `START`/`END`.\n\n"
                   "**Зачем в продукте.** Задают вход (`START → explore`) и выход (`curator → END`).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `graph.py` (`add_edge(START, ...)`, `add_edge(..., END)`)"),
            ("code", "from langgraph.graph import START, END\nprint('special nodes:', START, END)"),
        ],
        "Ребра (Edges)": [
            ("md", "### Ребра (Edges)_adopted\n\n"
                   "**Что это.** Ребра — переходы между узлами; условные — ветвление.\n\n"
                   "**Зачем в продукте.** Именно условные ребра дают паттерны: `analyze →(Router)→ …` "
                   "и `validate →(Reflector)→ spec_author|curator`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `graph.py` (`add_conditional_edges`), `crew/router.py`"),
            ("code", "from openspec_archaeologist.crew import router\n"
                     "print('route ->', router.route.__doc__.splitlines()[0])\n"
                     "print('reflect ->', router.reflect.__doc__.splitlines()[0])"),
        ],
        "Генератор запроса (Query generator)": [
            ("md", "### Генератор запроса (Query generator)_adopted\n\n"
                   "**Что это.** Паттерн «генератор запроса» — превращение сырья в структурированный план.\n\n"
                   "**Зачем в продукте.** Analyst превращает карту кода в плановое разложение на домены (DomainMap).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n\n"
                   "- **Код в продукте:** `crew/analyst.py` (structured → `DomainMap`)"),
            ("code", "from openspec_archaeologist.models import DomainMap, DomainCandidate\n"
                     "dm = DomainMap(domains=[DomainCandidate(name='trade-market', description='order matching')])\n"
                     "print(dm.model_dump())"),
        ],
        "Роутер (Router)": [
            ("md", "### Роутер (Router)_adopted\n\n"
                   "**Что это.** Router — выбор ветки по состоянию.\n\n"
                   "**Зачем в продукте.** Если домены найдены — идём в `spec_author`, иначе сразу в `curator`. "
                   "Это **паттерн №1** из критерия курса 2.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n"
                   "> **WHEN** граф доходит до узла анализа → **THEN** условное ребро маршрутизирует к генерации или к сборке.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/router.py::route`"),
            ("code", "from openspec_archaeologist.crew import router\n"
                     "from openspec_archaeologist.models import DomainMap, DomainCandidate\n"
                     "empty = DomainMap(domains=[])\n"
                     "full  = DomainMap(domains=[DomainCandidate(name='trade-market', description='matching')])\n"
                     "print('no domains ->', router.route({'domains': empty}))\n"
                     "print('has domains ->', router.route({'domains': full}))"),
        ],
        "Chain-of-thought-запрос (CoT quering)": [
            ("md", "### Chain-of-thought-запрос (CoT quering)_adopted\n\n"
                   "**Что это.** CoT — пошаговые инструкции модели.\n\n"
                   "**Зачем в продукте.** Промпты Analyst/SpecAuthor задают пошаговый разбор (сначала сигналы, потом вывод).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n\n"
                   "- **Код в продукте:** `crew/analyst.py`, `crew/spec_author.py` (промпты)"),
            ("code", "from openspec_archaeologist.llm import ask\n"
                     "print(ask('Think step by step, then answer briefly.',\n"
                     "          'Is a repo with only tests and no docs specced? Reason then answer.'))\n"),
        ],
        "Рефлектор (Reflector)": [
            ("md", "### Рефлектор (Reflector)_adopted\n\n"
                   "**Что это.** Reflector — цикл «критика → ревизия» до `ok` или лимита.\n\n"
                   "**Зачем в продукте.** Если Validator вернул `ok=false` и бюджет циклов не исчерпан — "
                   "возврат к SpecAuthor. Это **паттерн №2** критерия 2.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/router.py::reflect`"),
            ("code", "from openspec_archaeologist.crew import router\n"
                     "from openspec_archaeologist.models import Critique\n"
                     "print('ok        ->', router.reflect({'critique': Critique(ok=True), 'cycles': 0, 'max_cycles': 2}))\n"
                     "print('bad,0/2  ->', router.reflect({'critique': Critique(ok=False), 'cycles': 0, 'max_cycles': 2}))\n"
                     "print('bad,2/2  ->', router.reflect({'critique': Critique(ok=False), 'cycles': 2, 'max_cycles': 2}))"),
        ],
        "Human-in-the-loop (HITL)": [
            ("md", "### Human-in-the-loop (HITL)_adopted\n\n"
                   "**Что это.** HITL — подтверждение шага человеком.\n\n"
                   "**Зачем в продукте.** Пока **не реализовано** (опционально; в design отмечено как возможное расширение).\n\n"
                   "**→ Что идёт в OpenSpec.** Требование **не порождается** — помечается в матрице как «вне скоупа v1».\n\n"
                   "- **Код в продукте:** — (нет)"),
        ],
        "Cамосогласованность (Self-consistency)": [
            ("md", "### Cамосогласованность (Self-consistency)_adopted\n\n"
                   "**Что это.** Self-consistency — N прогонов + мажоритарный выбор.\n\n"
                   "**Зачем в продукте.** Кандидат на улучшение стабильности разложения доменов; **пока не реализовано**.\n\n"
                   "**→ Что идёт в OpenSpec.** Требование **не порождается** (adv, вне скоупа v1).\n\n"
                   "- **Код в продукте:** — (нет)"),
        ],
        "Фильтр (Guardrails)": [
            ("md", "### Фильтр (Guardrails)_adopted\n\n"
                   "**Что это.** Guardrails — фильтр невалидного/выдуманного.\n\n"
                   "**Зачем в продукте.** Validator считает fidelity/coverage и помечает `fabricated`/`contradiction`; "
                   "плюс машинная проверка формы — `openspec validate`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`.\n"
                   "> **WHEN** требование не подтверждается кодом → **THEN** Validator помечает его `fabricated`, а `ok` не выставляется.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/validator.py`"),
            ("code", "from openspec_archaeologist.crew import validator\n"
                     "print('validator API:', [f for f in dir(validator) if not f.startswith('_')])\n"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n"
                   "**Что это.** Итоги занятия 2.\n\n"
                   "**Зачем в продукте.** Фиксирует реализацию критерия курса **2** (Router + Reflector).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `graph.py`, `crew/router.py`, `crew/validator.py`"),
        ],
        "Заключение": [
            ("md", "### Заключение_adopted\n\n"
                   "**Что это.** Заключение занятия 2.\n\n"
                   "**Зачем в продукте.** Замыкает трассировку «раздел → код → требование» для занятия 2.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`.\n\n"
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


def split_multi_heading_cells(nb):
    """Split markdown cells that pack several headings into one cell."""
    out: list = []
    for c in nb.cells:
        if c.cell_type != "markdown":
            out.append(c)
            continue
        lines = "".join(c.source).splitlines()
        segs: list[list[str]] = []
        cur: list[str] = []
        for ln in lines:
            if HEAD_RE.match(ln.strip()) and any(x.strip() for x in cur):
                segs.append(cur)
                cur = [ln]
            else:
                cur.append(ln)
        if cur:
            segs.append(cur)
        if len(segs) <= 1:
            out.append(c)
        else:
            for seg in segs:
                text = "\n".join(seg)
                if text.strip():
                    out.append(nbf.v4.new_markdown_cell(text))
    nb.cells = out
    return nb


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
    split_multi_heading_cells(nb)
    inject(nb, mapping)
    nbf.write(nb, out)
    print(f"[adopt] {key}: {n_before} -> {len(nb.cells)} cells (+{len(nb.cells) - n_before})")


if __name__ == "__main__":
    main()
