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
    **→ Что идёт в OpenSpec.** `course-alignment → <Requirement>` — _<точный SHALL из spec.md>_
    > **WHEN** … → **THEN** ….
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
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/__init__.py`, `graph.py`, `llm.py`"),
            ("code", "import openspec_archaeologist as oa\n"
                     "print('Продукт:', oa.__file__)\n"
                     "import openspec_archaeologist.llm as _llm\n"
                     "print('llm API:', [f for f in ('ask', 'structured', 'strong', 'fast') if hasattr(_llm, f)])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "**Что это.** Установка зависимостей ноутбука (в Colab — командой `pip`).\n\n"
                   "**Зачем в продукте.** Весь стек ставится одной командой `pip install -e .` из `pyproject.toml` — "
                   "версионированный пакет вместо ручного `pip install` внутри ноутбука.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса` — "
                   "_«Ноутбуки SHALL быть адаптированы и прогнаны до рабочих выводов (без `google.colab`-зависимостей)»._\n\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "# В продукте:  pip install -e .   (весь стек зафиксирован в pyproject.toml)\n"
                     "import importlib.metadata as md\n"
                     "print('openspec-archaeologist', md.version('openspec-archaeologist'))"),
        ],
        "Как работают LLM": [
            ("md", "### Как работают LLM_adopted\n\n"
                   "**Что это.** Базовый инструктивный вызов чат-модели.\n\n"
                   "**Зачем в продукте.** Минимальный текстовый вызов спрятан за `llm.ask(system, user)`; "
                   "рабочий путь крю — `llm.structured(...)` с pydantic-схемой (агенты не зависят от SDK).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py::ask`"),
            ("code", "from pydantic import BaseModel, Field\n"
                     "from openspec_archaeologist.llm import structured\n\n"
                     "class LlmFact(BaseModel):\n"
                     "    summary: str = Field(description='одно предложение: что такое LLM')\n\n"
                     "f = structured('You are a concise assistant.',\n"
                     "               'What is a large language model?', LlmFact, model='fast')\n"
                     "print(type(f).__name__, '->', f.summary)"),
        ],
        "Инструктивная LLM": [
            ("md", "### Инструктивная LLM_adopted\n\n"
                   "**Что это.** Инструктивная LLM — управление поведением через `system`-сообщение.\n\n"
                   "**Зачем в продукте.** Каждая персона (Analyst/SpecAuthor/…) задаёт строгую роль, "
                   "чтобы извлекать структуру, а не рассуждать свободно.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`.\n\n"
                   "- **Код в продукте:** `crew/analyst.py`, `crew/spec_author.py` (system-промпты)"),
            ("code", "from pydantic import BaseModel, Field\n"
                     "from openspec_archaeologist.llm import structured\n\n"
                     "class Signals(BaseModel):\n"
                     "    signals: list[str] = Field(description='ровно 3 сигнала')\n\n"
                     "s = structured('You are a strict software architect. Answer with exactly 3 items.',\n"
                     "               'Signals that a repository lacks formal specifications.',\n"
                     "               Signals, model='fast')\n"
                     "print(type(s).__name__, '->', s.signals)"),
        ],
        "API Open AI": [
            ("md", "### API Open AI_adopted\n\n"
                   "**Что это.** Подключение к API модели: клиент, ключ, выбор модели.\n\n"
                   "**Зачем в продукте.** Один OpenAI-совместимый интерфейс с парами моделей (`strong`/`fast`); "
                   "провайдер выбирается переменной `LLM_PROVIDER` — GigaChat (Cloud.ru) работает за тем же API без правок агентов.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Второй провайдер LLM`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/config.py`, `llm.py`"),
            ("code", "from openspec_archaeologist.config import Settings\n"
                     "from openspec_archaeologist import llm\n"
                     "s = Settings.from_env()\n"
                     "print('provider   :', s.provider)\n"
                     "print('base_url   :', s.base_url)\n"
                     "print('strong     :', s.model_strong)\n"
                     "print('fast       :', s.model_fast)\n"
                     "print('available  :', llm.available_providers())"),
        ],
        "Диалоговый режим": [
            ("md", "### Диалоговый режим_adopted\n\n"
                   "**Что это.** Диалоговый режим — передача истории сообщений между вызовами.\n\n"
                   "**Зачем в продукте.** История живёт в состоянии графа — канал `messages` "
                   "(`Annotated[list, add_messages]`), а не в списке внутри ячейки; это основа рефлексии и памяти.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память` — "
                   "_«Система SHALL хранить состояние в графе и управлять краткосрочной памятью через обрезку/суммаризацию»._\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from langchain_core.messages import HumanMessage, AIMessage\n"
                     "from langgraph.graph.message import add_messages\n"
                     "from openspec_archaeologist.state import ArchaeologistState\n"
                     "hist = add_messages([HumanMessage('разобрал структуру репо')],\n"
                     "                    [AIMessage('домены: trade, api')])\n"
                     "print('слитая история:', [(type(m).__name__, m.content) for m in hist])\n"
                     "print('канал состояния:', ArchaeologistState.__annotations__['messages'])"),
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
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py`, `models.py`"),
            ("code", "from openspec_archaeologist import llm, models\n"
                     "print('llm API :', [f for f in ('ask', 'structured', 'strong', 'fast') if hasattr(llm, f)])\n"
                     "print('schemas :', [c for c in dir(models) if c[:1].isupper()][:6], '…')"),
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
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph().get_graph()\n"
                     "print('паттерны MAS: Router + Reflector')\n"
                     "print('узлы:', sorted(n for n in g.nodes if not str(n).startswith('__')))"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "**Что это.** Установка зависимостей ноутбука.\n\n"
                   "**Зачем в продукте.** Зависимости — пакетом из `pyproject.toml` (`langgraph`, `langchain-*`, ...).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`.\n\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "for pkg in ('langgraph', 'langchain-core', 'langchain-openai', 'openspec-archaeologist'):\n"
                     "    print(pkg, md.version(pkg))"),
        ],
        "LangGraph": [
            ("md", "### LangGraph_adopted\n\n"
                   "**Что это.** LangGraph — фреймворк для агентов как графа (State/Nodes/Edges).\n\n"
                   "**Зачем в продукте.** Это скелет крю: `build_graph()` собирает и компилирует граф персон.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py::build_graph`"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph()\n"
                     "print('compiled:', type(g).__name__)\n"
                     "print('nodes:', sorted(n for n in g.get_graph().nodes if not str(n).startswith('__')))"),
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
            ("code", "from langchain_core.messages import HumanMessage, AIMessage\n"
                     "from langgraph.graph.message import add_messages\n"
                     "from openspec_archaeologist.state import ArchaeologistState\n"
                     "merged = add_messages([HumanMessage('нашёл сигналы')],\n"
                     "                      [AIMessage('домены: trade, api')])\n"
                     "print('краткосрочная память:', [(type(m).__name__, m.content) for m in merged])\n"
                     "a = ArchaeologistState.__annotations__\n"
                     "print('каналы:', list(a))\n"
                     "print('scratch:', a['scratch'])"),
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
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph().get_graph()\n"
                     "print('edges:', sorted((e.source, '→', e.target) for e in g.edges))"),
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
            ("code", "from pydantic import BaseModel, Field\n"
                     "from openspec_archaeologist.llm import structured\n\n"
                     "class Verdict(BaseModel):\n"
                     "    reasoning: str = Field(description='пошаговый разбор')\n"
                     "    specced: bool\n\n"
                     "v = structured('Think step by step, then decide.',\n"
                     "               'Is a repo with only tests and no docs specced?',\n"
                     "               Verdict, model='fast')\n"
                     "print(type(v).__name__, '->', v.specced, '|', v.reasoning[:120])"),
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
            ("code", "import pathlib, openspec_archaeologist as oa\n"
                     "src = pathlib.Path(oa.__file__).parent\n"
                     "hits = sorted(p.name for p in src.rglob('*.py')\n"
                     "              if 'interrupt' in p.read_text(encoding='utf-8').lower())\n"
                     "print('HITL (interrupt) в коде продукта:', hits or 'не реализовано (вне скоупа v1)')"),
        ],
        "Cамосогласованность (Self-consistency)": [
            ("md", "### Cамосогласованность (Self-consistency)_adopted\n\n"
                   "**Что это.** Self-consistency — N прогонов + мажоритарный выбор.\n\n"
                   "**Зачем в продукте.** Кандидат на улучшение стабильности разложения доменов; **пока не реализовано**.\n\n"
                   "**→ Что идёт в OpenSpec.** Требование **не порождается** (adv, вне скоупа v1).\n\n"
                   "- **Код в продукте:** — (нет)"),
            ("code", "import pathlib, openspec_archaeologist as oa\n"
                     "src = pathlib.Path(oa.__file__).parent\n"
                     "hits = sorted(p.name for p in src.rglob('*.py')\n"
                     "              if 'self_consistency' in p.read_text(encoding='utf-8').lower())\n"
                     "print('Self-consistency в коде продукта:', hits or 'не реализовано (вне скоупа v1)')"),
        ],
        "Фильтр (Guardrails)": [
            ("md", "### Фильтр (Guardrails)_adopted\n\n"
                   "**Что это.** Guardrails — фильтр невалидного/выдуманного.\n\n"
                   "**Зачем в продукте.** Validator считает fidelity/coverage и помечает `fabricated`/`contradiction`; "
                   "плюс машинная проверка формы — `openspec validate`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`.\n"
                   "> **WHEN** требование не подтверждается кодом → **THEN** Validator помечает его `fabricated`, а `ok` не выставляется.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/validator.py`"),
            ("code", "from openspec_archaeologist.models import Critique, CritiqueIssue\n"
                     "c = Critique(ok=False, fidelity_score=0.4,\n"
                     "             issues=[CritiqueIssue(domain='trade', kind='fabricated',\n"
                     "                                    detail='требование без ссылок на код')])\n"
                     "print('ok:', c.ok, '| fidelity:', c.fidelity_score,\n"
                     "      '| issues:', [i.kind for i in c.issues])"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n"
                   "**Что это.** Итоги занятия 2.\n\n"
                   "**Зачем в продукте.** Фиксирует реализацию критерия курса **2** (Router + Reflector).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `graph.py`, `crew/router.py`, `crew/validator.py`"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph().get_graph()\n"
                     "print('паттерны MAS в продукте: Router + Reflector')\n"
                     "print('узлы:', sorted(n for n in g.nodes if not str(n).startswith('__')))"),
        ],
        "Заключение": [
            ("md", "### Заключение_adopted\n\n"
                   "**Что это.** Заключение занятия 2.\n\n"
                   "**Зачем в продукте.** Замыкает трассировку «раздел → код → требование» для занятия 2.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py`, `crew/router.py`, `crew/validator.py`"),
            ("code", "covered = ['Структурированный вывод LLM',\n"
                     "           'Оркестрация на LangGraph с паттернами MAS',\n"
                     "           'Состояние и краткосрочная память', 'Второй провайдер LLM',\n"
                     "           'Обработка ошибок и трассировка', 'Воспроизводимость ноутбуков курса',\n"
                     "           'Матрица соответствия разделам']\n"
                     "print('Требования, закрытые занятиями 1–2:')\n"
                     "for r in covered: print(' -', r)"),
        ],
    },
    "З3": {
        "Введение": [
            ("md", "### Введение_adopted\n\n"
                   "**Что это.** Вводная о памяти и состоянии в мультиагентных системах.\n\n"
                   "**Зачем в продукте.** Задаёт два контура памяти крю: краткосрочный (каналы `messages`/`scratch` в состоянии графа) "
                   "и долгосрочный (файловый стор `memory/`).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py`, `state.py`"),
            ("code", "import openspec_archaeologist as oa\n"
                     "from openspec_archaeologist import memory as M\n"
                     "print('память крю:', [f for f in ('trim_log', 'trim_messages', 'rolling_summary',\n"
                     "                              'save_observation') if hasattr(M, f)])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n"
                   "**Что это.** Установка зависимостей ноутбука.\n\n"
                   "**Зачем в продукте.** Модуль памяти — часть пакета; ставится тем же `pip install -e .`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`.\n\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "print('openspec-archaeologist', md.version('openspec-archaeologist'))"),
        ],
        "Понятия памяти и состояния в мультиагентных системах": [
            ("md", "### Понятия памяти и состояния в мультиагентных системах_adopted\n\n"
                   "**Что это.** Память — накопление информации о взаимодействиях; состояние — текущий снимок графа.\n\n"
                   "**Зачем в продукте.** Разделены физически: память — каналы `messages`/`scratch`/`log`, состояние — `ArchaeologistState`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`, `memory.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "a = ArchaeologistState.__annotations__\n"
                     "print('messages :', a['messages'])\n"
                     "print('scratch  :', a['scratch'])\n"
                     "print('log      :', a['log'])"),
        ],
        "Для чего нужна память в MAS": [
            ("md", "### Для чего нужна память в MAS_adopted\n\n"
                   "**Что это.** Координация, планирование, персонализация, экономия контекста.\n\n"
                   "**Зачем в продукте.** Долгосрочная память: наблюдения о разобранных репозиториях переживают сессию — "
                   "следующий разбор того же репо начинается с накопленного опыта.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Долгосрочная память персон`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::save_observation` (узел Curator)"),
            ("code", "import tempfile\n"
                     "from openspec_archaeologist.memory import load_observations, save_observation\n"
                     "with tempfile.TemporaryDirectory() as td:\n"
                     "    save_observation('astra_elite', 'demo: 6 доменов, fidelity 0.83', memory_dir=td)\n"
                     "    print('прочитано обратно:', load_observations('astra_elite', memory_dir=td))"),
        ],
        "Какой должна быть память в мультиагентных системах": [
            ("md", "### Какой должна быть память в мультиагентных системах_adopted\n\n"
                   "**Что это.** Требования к памяти: контекст, ограниченность, переносимость.\n\n"
                   "**Зачем в продукте.** `scratch` ограничен бюджетом токенов — память не растёт бесконтрольно.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::rolling_summary`"),
            ("code", "from openspec_archaeologist.memory import approx_tokens, rolling_summary\n"
                     "s = ''\n"
                     "for i in range(15):\n"
                     "    s = rolling_summary(s, f'шаг {i}: ' + 'длинное наблюдение о репозитории ' * 8)\n"
                     "print('строк в scratch:', len(s.splitlines()),\n"
                     "      '| ~токенов:', approx_tokens(s), '(бюджет 600)')"),
        ],
        "Основные виды памяти": [
            ("md", "### Основные виды памяти_adopted\n\n"
                   "**Что это.** Краткосрочная (в пределах сессии/конtext) и долгосрочная (между сессиями).\n\n"
                   "**Зачем в продукте.** Краткосрочная — `messages` c редьюсером `add_messages`; долгосрочная — файлы `memory/*.md`.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`, `course-alignment → Долгосрочная память персон`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`, `memory.py`"),
            ("code", "from openspec_archaeologist.memory import MEMORY_DIR\n"
                     "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print('краткосрочная: messages =', ArchaeologistState.__annotations__['messages'])\n"
                     "print('долгосрочная : стор    =', MEMORY_DIR)"),
        ],
        "Управление краткосрочной памятью": [
            ("md", "### Управление краткосрочной памятью_adopted\n\n"
                   "**Что это.** Обрезка/суммаризация истории сообщений.\n\n"
                   "**Зачем в продукте.** Узел Validator держит `log` ограниченным (`trim_log`), а в промпты идёт `scratch`, не весь лог.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::trim_log` (узел Validator)"),
            ("code", "from openspec_archaeologist.memory import trim_log\n"
                     "log = [f'[шаг {i}] наблюдение' for i in range(30)]\n"
                     "print('до:', len(log), '| после trim_log:', len(trim_log(log)))"),
        ],
        "Trimming messages": [
            ("md", "### Trimming messages_adopted\n\n"
                   "**Что это.** Обрезка истории диалога до последних N сообщений.\n\n"
                   "**Зачем в продукте.** `trim_messages` — тот же приём для канала `messages` графа.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::trim_messages`"),
            ("code", "from langchain_core.messages import HumanMessage\n"
                     "from openspec_archaeologist.memory import trim_messages\n"
                     "msgs = [HumanMessage(f'запрос {i}') for i in range(20)]\n"
                     "kept = trim_messages(msgs, keep_last=5)\n"
                     "print('до:', len(msgs), '| после:', len(kept), '| последнее:', kept[-1].content)"),
        ],
        "Trimming by tokens": [
            ("md", "### Trimming by tokens_adopted\n\n"
                   "**Что это.** Обрезка истории по бюджету токенов.\n\n"
                   "**Зачем в продукте.** `trim_by_tokens` + дешёвая оценка `approx_tokens` (~4 символа/токен, без токенизатора) — "
                   "тот же принцип держит `scratch` в бюджете.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::trim_by_tokens`"),
            ("code", "from openspec_archaeologist.memory import approx_tokens, trim_by_tokens\n"
                     "text = 'сигнал кода. ' * 500\n"
                     "print('полный    ~', approx_tokens(text), 'токенов')\n"
                     "print('обрезанный~', approx_tokens(trim_by_tokens(text, budget=50)), 'токенов')"),
        ],
        "Messages summarization": [
            ("md", "### Messages summarization_adopted\n\n"
                   "**Что это.** Свёртка истории в краткое резюме.\n\n"
                   "**Зачем в продукте.** `rolling_summary` — детерминированная свёртка заметок узлов в `scratch` "
                   "(без LLM — воспроизводимость, ADR-012).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::rolling_summary` (узлы Explorer/Validator)"),
            ("code", "from openspec_archaeologist.memory import rolling_summary\n"
                     "scratch = rolling_summary('', 'Explorer: 120 файлов, языки: python, ts')\n"
                     "scratch = rolling_summary(scratch, 'Validator: ok=True fidelity=0.83')\n"
                     "print(scratch)"),
        ],
        "Управление долгосрочной памятью": [
            ("md", "### Управление долгосрочной памятью_adopted\n\n"
                   "**Что это.** Хранение опыта между сессиями (файл/БД).\n\n"
                   "**Зачем в продукте.** Curator дописывает наблюдение в `memory/<repo>.md`; секретоподобные заметки отвергаются.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Долгосрочная память персон`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py::save_observation` (узел Curator)"),
            ("code", "import tempfile\n"
                     "from openspec_archaeologist.memory import load_observations, save_observation\n"
                     "with tempfile.TemporaryDirectory() as td:\n"
                     "    save_observation('sdd-trainer', 'ground truth: 44 домена', memory_dir=td)\n"
                     "    try:\n"
                     "        save_observation('sdd-trainer', 'api_key = sk-...', memory_dir=td)\n"
                     "    except ValueError as e:\n"
                     "        print('отказ:', e)\n"
                     "    print('в сторе:', load_observations('sdd-trainer', memory_dir=td))"),
        ],
        "Состояние в мультиагентных системах": [
            ("md", "### Состояние в мультиагентных системах_adopted\n\n"
                   "**Что это.** Общее состояние, разделяемое агентами.\n\n"
                   "**Зачем в продукте.** `ArchaeologistState` — единственный источник правды для всей крю.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print('каналы:', list(ArchaeologistState.__annotations__))"),
        ],
        "Особенности управления состоянием": [
            ("md", "### Особенности управления состоянием_adopted\n\n"
                   "**Что это.** Узлы возвращают частичные обновления, рантайм мержит каналы.\n\n"
                   "**Зачем в продукте.** Каждый узел (например Explorer) возвращает только свои каналы — LangGraph сливает их в состояние.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/explorer.py`"),
            ("code", "import pathlib\n"
                     "import openspec_archaeologist as oa\n"
                     "from openspec_archaeologist.crew.explorer import explore\n"
                     "upd = explore({'repo_path': str(pathlib.Path(oa.__file__).parent), 'log': []})\n"
                     "print('частичный апдейт узла:', sorted(upd))\n"
                     "print('scratch:', upd['scratch'][:120])"),
        ],
        "Виды состояний": [
            ("md", "### Виды состояний_adopted\n\n"
                   "**Что это.** Общее/приватное, краткосрочное/долгосрочное состояние.\n\n"
                   "**Зачем в продукте.** Каналы состояния разделены по роли: рабочие данные, память, трассировка.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "a = ArchaeologistState.__annotations__\n"
                     "print('рабочие :', [k for k in a if k in ('analysis', 'domains', 'reconstruction', 'critique')])\n"
                     "print('память  :', [k for k in a if k in ('messages', 'scratch', 'log')])\n"
                     "print('трассировка:', a['a2a'])"),
        ],
        "Практическая реализация состояния через LangGraph": [
            ("md", "### Практическая реализация состояния через LangGraph_adopted\n\n"
                   "**Что это.** TypedDict-состояние + StateGraph.\n\n"
                   "**Зачем в продукте.** `build_graph()` собирает граф поверх `ArchaeologistState`; память — часть того же состояния.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`, `course-alignment → Оркестрация на LangGraph с паттернами MAS`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py::build_graph`"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph()\n"
                     "print('compiled:', type(g).__name__)\n"
                     "print('nodes:', sorted(n for n in g.get_graph().nodes if not str(n).startswith('__')))"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n"
                   "**Что это.** Итоги занятия 3.\n\n"
                   "**Зачем в продукте.** Оба контура памяти реализованы: обрезка/суммаризация + файловый стор.\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`, `course-alignment → Долгосрочная память персон`.\n\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/memory.py`, `state.py`, узлы Explorer/Validator/Curator"),
            ("code", "from openspec_archaeologist import memory as M\n"
                     "api = [f for f in dir(M) if not f.startswith('_') and callable(getattr(M, f))]\n"
                     "print('memory API:', api)"),
        ],
        "Дополнительные материалы": [
            ("md", "### Дополнительные материалы_adopted\n\n"
                   "**Что это.** Ссылки на дополнительные материалы занятия.\n\n"
                   "**Зачем в продукте.** Соответствие доп. материалам фиксируется отдельными требованиями change (GigaChat, ошибки, мультимодальность).\n\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`.\n\n"
                   "- **Код в продукте:** `openspec/changes/add-course-alignment/specs/course-alignment/spec.md`"),
            ("code", "from openspec_archaeologist.memory import MEMORY_DIR\n"
                     "print('долгосрочная память крю живёт в', MEMORY_DIR.resolve())"),
        ],
    },
}

HEAD_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
REQ_REF_RE = re.compile(r"`course-alignment → ([^`]+)`")

#: spec.md is the single source of truth for SHALL / WHEN-THEN texts.
SPEC_PATH = "openspec/changes/add-course-alignment/specs/course-alignment/spec.md"

#: bare module mentions -> canonical repo paths (unified path style).
PATH_FIXES = (
    ("`crew/", "`src/openspec_archaeologist/crew/"),
    ("`graph.py", "`src/openspec_archaeologist/graph.py"),
    ("`llm.py", "`src/openspec_archaeologist/llm.py"),
    ("`models.py", "`src/openspec_archaeologist/models.py"),
    ("`state.py", "`src/openspec_archaeologist/state.py"),
    ("`config.py", "`src/openspec_archaeologist/config.py"),
    ("`a2a.py", "`src/openspec_archaeologist/a2a.py"),
)


def load_requirements() -> dict:
    """Parse spec.md: name -> (SHALL sentence, [(when, then), ...])."""
    import pathlib

    text = pathlib.Path(SPEC_PATH).read_text(encoding="utf-8")
    reqs: dict = {}
    name = shall = when = None
    scen: list = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("### Requirement: "):
            if name:
                reqs[name] = (shall, scen)
            name, shall, scen, when = s[17:].strip(), None, [], None
        elif s.startswith("#### Scenario:"):
            when = None
        elif name and shall is None and s and not s.startswith("#"):
            shall = s
        elif s.startswith("- **WHEN** "):
            when = s[11:].strip()
        elif s.startswith("- **THEN** ") and when is not None:
            scen.append((when, s[11:].strip()))
            when = None
    if name:
        reqs[name] = (shall, scen)
    return reqs


def finalize(md: str, reqs: dict) -> str:
    """Post-process one adopted markdown cell to the D2a standard.

    * drops the non-standard «Файл требований» line;
    * normalizes code paths to `src/openspec_archaeologist/…`;
    * appends the exact SHALL (and WHEN/THEN scenarios) from spec.md
      unless the block already spells them out inline.
    """
    md = "\n".join(l for l in md.splitlines() if "Файл требований" not in l)
    for a, b in PATH_FIXES:
        md = md.replace(a, b)
    m = REQ_REF_RE.search(md)
    if not m or m.group(1) not in reqs:
        return md
    shall, scen = reqs[m.group(1)]
    lines = md.splitlines()
    out: list[str] = []
    for ln in lines:
        if REQ_REF_RE.search(ln):
            if "SHALL" not in md:
                ln = ln.replace(m.group(0), m.group(0) + f" — _«{shall}»_", 1)
            out.append(ln)
            if scen and "WHEN" not in md:
                out.append("")
                for w, t in scen:
                    out.append(f"> **WHEN** {w} → **THEN** {t}.")
        else:
            out.append(ln)
    return "\n".join(out)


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
    reqs = load_requirements()
    mapping = {
        title: [
            (kind, finalize(text, reqs) if kind == "md" else text)
            for kind, text in cells
        ]
        for title, cells in mapping.items()
    }
    n_before = len(nb.cells)
    split_multi_heading_cells(nb)
    inject(nb, mapping)
    nbf.write(nb, out)
    print(f"[adopt] {key}: {n_before} -> {len(nb.cells)} cells (+{len(nb.cells) - n_before})")


if __name__ == "__main__":
    main()
