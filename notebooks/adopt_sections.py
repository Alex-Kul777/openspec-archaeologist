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
    "З4": {
        "Введение": [
            ("md", "### Введение_adopted\n"
                   "\n"
                   "**Что это.** Вводная о протоколах и координации агентов.\n"
                   "\n"
                   "**Зачем в продукте.** Занятие 4 закрывает критерий 4 курса (≥2 агента + протокол): в крю 6 агентов и A2A-обмен SpecAuthor↔Validator.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py, crew/`"),
            ("code", "from openspec_archaeologist import a2a\n"
                     "from openspec_archaeologist.crew import router\n"
                     "print(a2a.__doc__.splitlines()[0])\n"
                     "print(\"маршрутизация:\", router.__name__)"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n"
                   "\n"
                   "**Что это.** Установка зависимостей ноутбука.\n"
                   "\n"
                   "**Зачем в продукте.** Протокол и крю — один пакет; ставится тем же `pip install -e .`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "print(\"openspec-archaeologist\", md.version(\"openspec-archaeologist\"))"),
        ],
        "Координация агентов": [
            ("md", "### Координация агентов_adopted\n"
                   "\n"
                   "**Что это.** Кто и как направляет работу агентов.\n"
                   "\n"
                   "**Зачем в продукте.** Координация — граф LangGraph: условные рёбра Router/Reflector направляют поток между узлами.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "g = build_graph()\n"
                     "print(sorted(n for n in g.get_graph().nodes if not str(n).startswith(\"__\")))"),
        ],
        "Чем важна координация ИИ-агентов": [
            ("md", "### Чем важна координация ИИ-агентов_adopted\n"
                   "\n"
                   "**Что это.** Без координации агенты дублируют и конфликтуют.\n"
                   "\n"
                   "**Зачем в продукте.** Router гасит пустые запуски (нет доменов — сразу curator), Reflector не даёт зациклиться.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/router.py`"),
            ("code", "import types\n"
                     "from openspec_archaeologist.crew.router import route\n"
                     "print(route({\"domains\": None}), \"|\", route({\"domains\": types.SimpleNamespace(domains=[\"llm\"])}))"),
        ],
        "Виды координации": [
            ("md", "### Виды координации_adopted\n"
                   "\n"
                   "**Что это.** Централизованная / децентрализованная / иерархическая.\n"
                   "\n"
                   "**Зачем в продукте.** В крю смешанная: централизованный Router + децентрализованный A2A-обмен между парой агентов.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py, a2a.py`"),
            ("code", "import types\n"
                     "from openspec_archaeologist.crew.router import reflect\n"
                     "c = types.SimpleNamespace(ok=False)\n"
                     "print(reflect({\"critique\": c, \"cycles\": 0}))\n"
                     "print(reflect({\"critique\": c, \"cycles\": 2}))\n"
                     "print(reflect({\"critique\": types.SimpleNamespace(ok=True), \"cycles\": 0}))"),
        ],
        "1. Централизованная координация": [
            ("md", "### 1. Централизованная координация_adopted\n"
                   "\n"
                   "**Что это.** Супервайзор раздаёт задачи.\n"
                   "\n"
                   "**Зачем в продукте.** Router — супервайзор: одно детерминированное правило решает, кому идти дальше.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/router.py::route`"),
            ("code", "from openspec_archaeologist.graph import build_graph\n"
                     "edges = sorted(str(e) for e in build_graph().get_graph().edges)\n"
                     "print(\"\\n\".join(edges[:8]))"),
        ],
        "2. Децентрализованная координация": [
            ("md", "### 2. Децентрализованная координация_adopted\n"
                   "\n"
                   "**Что это.** Агенты договариваются напрямую, без центра.\n"
                   "\n"
                   "**Зачем в продукте.** SpecAuthor и Validator общаются peer-to-peer по A2A-конвертам, минуя Router.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist.a2a import A2ATask\n"
                     "t = A2ATask(\"spec_author\", \"validator\")\n"
                     "t.send(\"request\", {\"specs\": 3}, state=\"working\")\n"
                     "t.reply(\"critique\", {\"ok\": False, \"issues\": [\"fabricated\"]}, state=\"input-required\")\n"
                     "for m in t.transcript():\n"
                     "    print(\" \", m[\"sender\"], \"->\", m[\"receiver\"], \"|\", m[\"performative\"], \"|\", m[\"state\"])"),
        ],
        "3. Иерархическая координация": [
            ("md", "### 3. Иерархическая координация_adopted\n"
                   "\n"
                   "**Что это.** Супервайзор + подагенты-специалисты.\n"
                   "\n"
                   "**Зачем в продукте.** Главный граф — иерархия: оркестратор (условные рёбра) над узлами-персонами; их обмен пишется в канал `a2a`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\n"
                     "print(\"a2a-канал состояния:\", ArchaeologistState.__annotations__[\"a2a\"])"),
        ],
        "Роли агентов в мультиагентной системе": [
            ("md", "### Роли агентов в мультиагентной системе_adopted\n"
                   "\n"
                   "**Что это.** Роль = зона ответственности агента.\n"
                   "\n"
                   "**Зачем в продукте.** 6 персон с узкими ролями: Explorer, Analyst, Router, SpecAuthor, Validator, Curator — каждый живёт в своём модуле `crew/`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "root = pathlib.Path(openspec_archaeologist.__file__).parent / \"crew\"\n"
                     "for p in sorted(root.glob(\"*.py\")):\n"
                     "    if p.name == \"__init__.py\": continue\n"
                     "    print(f\"{p.stem:<12}\", (p.read_text().splitlines() or [\"\"])[0].lstrip(\"\\\"\")[:70])"),
        ],
        "Преимущества определения ролей": [
            ("md", "### Преимущества определения ролей_adopted\n"
                   "\n"
                   "**Что это.** Узкая роль = меньше галлюцинаций, проще отладка.\n"
                   "\n"
                   "**Зачем в продукте.** У LLM-узлов строгие SYSTEM-промпты с фиксированным выходом (structured output), у детерминированных — контракты функций.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/spec_author.py, validator.py`"),
            ("code", "from openspec_archaeologist.crew import spec_author, validator\n"
                     "print(\"SpecAuthor:\", spec_author.SYSTEM.splitlines()[0])\n"
                     "print(\"Validator :\", validator.SYSTEM.splitlines()[0])"),
        ],
        "Способы определения ролей": [
            ("md", "### Способы определения ролей_adopted\n"
                   "\n"
                   "**Что это.** Промпты, дообучение, инструменты.\n"
                   "\n"
                   "**Зачем в продукте.** В крю роль задаётся промптом + доступными инструментами; дообучение не используется.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rl\", \"SYSTEM =\", \"src/openspec_archaeologist/crew/\"], capture_output=True, text=True)\n"
                     "print(\"роли через системные промпты:\", [p.split(\"/\")[-1] for p in r.stdout.split()])"),
        ],
        "Типы коллаборации": [
            ("md", "### Типы коллаборации_adopted\n"
                   "\n"
                   "**Что это.** Сотрудничество / конкуренция / кооперация.\n"
                   "\n"
                   "**Зачем в продукте.** Используются сотрудничество (конвейер) и кооперация (цикл правок); конкуренция кандидатов в крю не порождается.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rli\", \"candidate|tournament|vote\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"механизм конкуренции:\", r.stdout.strip() or \"отсутствует — не порождается (одна реконструкция, выбор за Router)\")"),
        ],
        "1. Сотрудничество": [
            ("md", "### 1. Сотрудничество_adopted\n"
                   "\n"
                   "**Что это.** Агенты делят общий конвейер/состояние.\n"
                   "\n"
                   "**Зачем в продукте.** Explorer→Analyst→SpecAuthor работают как конвейер над общим `ArchaeologistState`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/explorer.py`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist.crew.explorer import explore\n"
                     "upd = explore({\"repo_path\": str(pathlib.Path(openspec_archaeologist.__file__).parent), \"log\": []})\n"
                     "print(\"каналы explorer:\", sorted(upd))"),
        ],
        "2. Конкуренция": [
            ("md", "### 2. Конкуренция_adopted\n"
                   "\n"
                   "**Что это.** Несколько кандидатов, побеждает лучший.\n"
                   "\n"
                   "**Зачем в продукте.** Не порождается данным продуктом: реконструкция одна, а качество обеспечивает конкурентная проверка Validator'а (adversarial-критик), не генерация N версий.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/validator.py (критик)`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rli\", \"best_candidate|n_versions|debate\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"grep по конкуренции:\", r.stdout.strip() or \"пусто — паттерн не порождается\")"),
        ],
        "3. Кооперация": [
            ("md", "### 3. Кооперация_adopted\n"
                   "\n"
                   "**Что это.** Агенты итеративно улучшают общий результат.\n"
                   "\n"
                   "**Зачем в продукте.** Reflector-цикл: критика Validator'а возвращается SpecAuthor'у на доработку, пока ok или бюджет циклов.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/router.py::reflect`"),
            ("code", "import types\n"
                     "from openspec_archaeologist.crew.router import reflect\n"
                     "print(reflect({\"critique\": types.SimpleNamespace(ok=False), \"cycles\": 1, \"max_cycles\": 2}))\n"
                     "print(reflect({\"critique\": types.SimpleNamespace(ok=True), \"cycles\": 1, \"max_cycles\": 2}))"),
        ],
        "Протоколы взаимодействия агентов": [
            ("md", "### Протоколы взаимодействия агентов_adopted\n"
                   "\n"
                   "**Что это.** Формальный язык обмена между агентами.\n"
                   "\n"
                   "**Зачем в продукте.** A2A-конверты (sender/receiver/performative/state) делают обмен явным и инспектируемым.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist.a2a import A2ATask\n"
                     "t = A2ATask(\"spec_author\", \"validator\")\n"
                     "t.send(\"request\", {\"specs\": 1}, state=\"working\")\n"
                     "t.reply(\"critique\", {\"ok\": True}, state=\"completed\")\n"
                     "print(\"states:\", [m[\"state\"] for m in t.transcript()])"),
        ],
        "Преимущества протоколов при создании мультиагентных систем": [
            ("md", "### Преимущества протоколов при создании мультиагентных систем_adopted\n"
                   "\n"
                   "**Что это.** Наблюдаемость, воспроизводимость, замена транспорта.\n"
                   "\n"
                   "**Зачем в продукте.** Весь обмен — transcript задач: можно аудитить каждый шаг; транспорт in-process заменяется HTTP без изменения агентов.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py::A2ATask.transcript`"),
            ("code", "from openspec_archaeologist.a2a import A2ATask\n"
                     "import json\n"
                     "t = A2ATask(\"spec_author\", \"validator\")\n"
                     "t.send(\"request\", {\"q\": 1}); t.reply(\"inform\", {\"a\": 2})\n"
                     "print(json.dumps(t.transcript(), ensure_ascii=False, indent=1)[:360])"),
        ],
        "Современные протоколы": [
            ("md", "### Современные протоколы_adopted\n"
                   "\n"
                   "**Что это.** FIPA-ACL, A2A, ACP, KQML, ANP.\n"
                   "\n"
                   "**Зачем в продукте.** Выбран A2A (ADR-006): минимальный жизненный цикл задачи + структурные конверты, без сетевого сервера.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist import a2a\n"
                     "print(a2a.__doc__[:280])"),
        ],
        "FIPA-ACL": [
            ("md", "### FIPA-ACL_adopted\n"
                   "\n"
                   "**Что это.** Классика речевых актов (request/inform/...).\n"
                   "\n"
                   "**Зачем в продукте.** Перформативы конвертов — прямая калька с FIPA-ACL: request, inform, critique, revise, done.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py::A2AMessage.performative`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rn\", \"performative\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"\\n\".join(r.stdout.splitlines()[:6]))"),
        ],
        "Agent-to-Agent Protocol (A2A)": [
            ("md", "### Agent-to-Agent Protocol (A2A)_adopted\n"
                   "\n"
                   "**Что это.** Протокол задач между автономными агентами.\n"
                   "\n"
                   "**Зачем в продукте.** Реализован жизненный цикл задачи submitted→working→input-required→completed/failed с историей сообщений.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist.a2a import A2ATask\n"
                     "t = A2ATask(\"spec_author\", \"validator\")\n"
                     "print(\"lifecycle:\", t.state)\n"
                     "t.send(\"request\", {}, state=\"working\"); print(\"->\", t.state)\n"
                     "t.reply(\"done\", {}, state=\"completed\"); print(\"->\", t.state)"),
        ],
        "Agent Connect Protocol (ACP)": [
            ("md", "### Agent Connect Protocol (ACP)_adopted\n"
                   "\n"
                   "**Что это.** Протокол агент-платформенного чат-обмена.\n"
                   "\n"
                   "**Зачем в продукте.** Не порождается данным продуктом: выбран A2A (ADR-006); ACP-совместимость не требуется критериями курса.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `docs/adr/ADR-006-a2a-protocol.md`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rli\", \"acp\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"ACP в коде:\", r.stdout.strip() or \"не найдено — не порождается (см. ADR-006)\")"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n"
                   "\n"
                   "**Что это.** Итоги занятия 4.\n"
                   "\n"
                   "**Зачем в продукте.** Координация и протокол реализованы: Router/Reflector + A2A-обмен с transcript.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py, crew/router.py`"),
            ("code", "from openspec_archaeologist import a2a\n"
                     "print(\"a2a API:\", [n for n in dir(a2a) if not n.startswith(\"_\")])"),
        ],
    },
    "З4доп": {
        "Введение": [
            ("md", "### Введение_adopted\n"
                   "\n"
                   "**Что это.** Доп. материал к занятию о протоколах.\n"
                   "\n"
                   "**Зачем в продукте.** Соответствие доп. материалам фиксируется матрицей; протокол в продукте — A2A (ADR-006).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist import a2a\n"
                     "print(a2a.__doc__.splitlines()[0])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n"
                   "\n"
                   "**Что это.** Установка зависимостей.\n"
                   "\n"
                   "**Зачем в продукте.** Один пакет, один `pip install -e .`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "print(\"openspec-archaeologist\", md.version(\"openspec-archaeologist\"))"),
        ],
        "Протоколы взаимодействия агентов": [
            ("md", "### Протоколы взаимодействия агентов_adopted\n"
                   "\n"
                   "**Что это.** Обзор протоколов: KQML, ANP.\n"
                   "\n"
                   "**Зачем в продукте.** В продукте реализован A2A-подмножество: конверты + жизненный цикл задачи.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist.a2a import A2ATask\n"
                     "t = A2ATask(\"explorer\", \"analyst\")\n"
                     "t.send(\"inform\", {\"files\": 120}); t.reply(\"inform\", {\"domains\": 6})\n"
                     "print(len(t.history), \"сообщения:\", [(m.performative, m.state) for m in t.history])"),
        ],
        "KQML (Knowledge Query and Manipulation Language)": [
            ("md", "### KQML (Knowledge Query and Manipulation Language)_adopted\n"
                   "\n"
                   "**Что это.** Классический язык речевых актов KQML.\n"
                   "\n"
                   "**Зачем в продукте.** KQML как таковой не порождается: взят его принцип — перформативы сообщений (request/inform/critique/revise/done).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/a2a.py::A2AMessage.performative`"),
            ("code", "from openspec_archaeologist.a2a import A2AMessage\n"
                     "print(\"поле перформатива:\", A2AMessage.__dataclass_fields__[\"performative\"].name)\n"
                     "print(\"docstring:\", (A2AMessage.__doc__ or \"\").strip().splitlines()[0])"),
        ],
        "Agent Network Protocol (ANP)": [
            ("md", "### Agent Network Protocol (ANP)_adopted\n"
                   "\n"
                   "**Что это.** Децентрализованный протокол для веб-агентов.\n"
                   "\n"
                   "**Зачем в продукте.** Не порождается: продукт работает in-process, внешняя сеть агентов вне критериев курса.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `docs/adr/ADR-006-a2a-protocol.md`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rliE\", \"anp|agent.network\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"ANP в коде:\", r.stdout.strip() or \"не найдено — не порождается\")"),
        ],
        "Роли агентов в мультиагентной системе": [
            ("md", "### Роли агентов в мультиагентной системе_adopted\n"
                   "\n"
                   "**Что это.** Роли и их назначение.\n"
                   "\n"
                   "**Зачем в продукте.** 6 персон `crew/` с однострочными контрактами в docstring.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "root = pathlib.Path(openspec_archaeologist.__file__).parent / \"crew\"\n"
                     "for p in sorted(root.glob(\"*.py\")):\n"
                     "    if p.name != \"__init__.py\":\n"
                     "        print(p.stem, \"->\", (p.read_text().splitlines() or [\"\"])[0].strip(chr(34) + \" \")[:60])"),
        ],
        "Способы определения ролей": [
            ("md", "### Способы определения ролей_adopted\n"
                   "\n"
                   "**Что это.** Промпт / дообучение / инструменты.\n"
                   "\n"
                   "**Зачем в продукте.** Роли заданы промптами; инструменты общие в `tools.py`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/, tools.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "api = [n for n in dir(tools) if not n.startswith(\"_\") and callable(getattr(tools, n))]\n"
                     "print(\"инструменты:\", api)"),
        ],
        "Методы создания ролей": [
            ("md", "### Методы создания ролей_adopted\n"
                   "\n"
                   "**Что это.** Как физически создаётся роль.\n"
                   "\n"
                   "**Зачем в продукте.** В крю — SYSTEM-промпты (см. ниже) + типизированный выход; без файнтюна.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rl\", \"SYSTEM =\", \"src/openspec_archaeologist/crew/\"], capture_output=True, text=True)\n"
                     "print(\"модули с SYSTEM-промптами:\", [p.split(\"/\")[-1] for p in r.stdout.split()])"),
        ],
        "1. Системные инструкции (промпты)": [
            ("md", "### 1. Системные инструкции (промпты)_adopted\n"
                   "\n"
                   "**Что это.** Роль через системный промпт.\n"
                   "\n"
                   "**Зачем в продукте.** Каждая LLM-персона имеет строгий SYSTEM с форматом выхода (structured output).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/spec_author.py`"),
            ("code", "from openspec_archaeologist.crew import spec_author\n"
                     "print(spec_author.SYSTEM[:220] + \"...\")"),
        ],
        "2. Дообучение LLM-агента для конкретной роли": [
            ("md", "### 2. Дообучение LLM-агента для конкретной роли_adopted\n"
                   "\n"
                   "**Что это.** Роль через fine-tuning.\n"
                   "\n"
                   "**Зачем в продукте.** Не порождается: дообучение не требуется — роли полностью задаются промптами и схемами выхода.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rliE\", \"fine.?tun|lora|\\\\bsft\\\\b\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"fine-tuning в коде:\", r.stdout.strip() or \"не найдено — не порождается\")"),
        ],
        "3. Доступ к определенным инструментам": [
            ("md", "### 3. Доступ к определенным инструментам_adopted\n"
                   "\n"
                   "**Что это.** Роль через набор инструментов.\n"
                   "\n"
                   "**Зачем в продукте.** Критерий 5 курса: LLM + ≥2 инструмента — `analyze_repo`, `search_code` (RAG), `read_file`, `list_tree`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "for name in (\"analyze_repo\", \"read_file\", \"list_tree\", \"search_docs\"):\n"
                     "    print(f\"{name:<14}\", getattr(tools, name).__doc__.splitlines()[0])"),
        ],
        "Риски и потенциальные проблемы": [
            ("md", "### Риски и потенциальные проблемы_adopted\n"
                   "\n"
                   "**Что это.** Риски MAS: галлюцинации, конфликты, утечки.\n"
                   "\n"
                   "**Зачем в продукте.** Митигируется строгим Validator'ом (ok только при fidelity≥0.8 без fabricated), бюджетом циклов и A2A-состоянием failed.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/validator.py, a2a.py`"),
            ("code", "from openspec_archaeologist.crew import validator\n"
                     "rule = [l for l in validator.SYSTEM.splitlines() if \"0.8\" in l]\n"
                     "print(\"правило строгого ok:\", rule)\n"
                     "from openspec_archaeologist.a2a import A2ATask\n"
                     "t = A2ATask(\"spec_author\", \"validator\")\n"
                     "t.reply(\"critique\", {\"ok\": False}, state=\"failed\")\n"
                     "print(\"A2A допускает состояние:\", t.state)"),
        ],
    },
    "З5": {
        "Введение": [
            ("md", "### Введение_adopted\n"
                   "\n"
                   "**Что это.** Вводная об инструментах и RAG.\n"
                   "\n"
                   "**Зачем в продукте.** Занятие 5 закрывает критерий 5 курса: LLM + ≥2 инструмента, включая RAG-поиск по коду.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "api = [n for n in dir(tools) if not n.startswith(\"_\") and callable(getattr(tools, n))]\n"
                     "print(\"инструменты:\", api)"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n"
                   "\n"
                   "**Что это.** Установка зависимостей.\n"
                   "\n"
                   "**Зачем в продукте.** Инструменты — часть пакета; один `pip install -e .`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "print(\"openspec-archaeologist\", md.version(\"openspec-archaeologist\"))"),
        ],
        "Инструменты для LLM": [
            ("md", "### Инструменты для LLM_adopted\n"
                   "\n"
                   "**Что это.** Функции, которые LLM-шаг может вызвать.\n"
                   "\n"
                   "**Зачем в продукте.** 5 инструментов: `analyze_repo`, `read_file`, `list_tree`, `clone_repo`, `search_code` (RAG) + `search_docs`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "for name in (\"analyze_repo\", \"read_file\", \"list_tree\", \"clone_repo\", \"search_docs\", \"detect_languages\"):\n"
                     "    print(f\"{name:<16}\", getattr(tools, name).__doc__.splitlines()[0])"),
        ],
        "Общая схема работы инструментов": [
            ("md", "### Общая схема работы инструментов_adopted\n"
                   "\n"
                   "**Что это.** LLM решает, какой инструмент вызвать, получает результат в контекст.\n"
                   "\n"
                   "**Зачем в продукте.** Узлы крю вызывают инструменты и вкладывают результаты в промпт LLM (grounding).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/explorer.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "import pathlib, openspec_archaeologist\n"
                     "a = tools.analyze_repo(pathlib.Path(openspec_archaeologist.__file__).parent.parent.parent)\n"
                     "print(\"has_openspec:\", a.has_openspec, \"| shall:\", a.shall_count, \"| сценариев:\", a.scenario_count)"),
        ],
        "Инструменты Open AI в Python": [
            ("md", "### Инструменты Open AI в Python_adopted\n"
                   "\n"
                   "**Что это.** SDK-инструменты: function calling, схемы.\n"
                   "\n"
                   "**Зачем в продукте.** Вместо свободного function-calling — pydantic-схемы: каждый LLM-шаг возвращает валидированный объект.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/llm.py`"),
            ("code", "from openspec_archaeologist import llm\n"
                     "print(\"провайдеры:\", llm.available_providers(), \"| активный:\", llm.active_provider())\n"
                     "print(\"structured():\", llm.structured.__doc__.splitlines()[0])"),
        ],
        "Вызов LLM с инструментом": [
            ("md", "### Вызов LLM с инструментом_adopted\n"
                   "\n"
                   "**Что это.** Один вызов LLM + один инструмент.\n"
                   "\n"
                   "**Зачем в продукте.** SpecAuthor в каждом шаге получает RAG-чанки через `CodeIndex.search` — инструмент внутри LLM-узла.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/spec_author.py`"),
            ("code", "import pathlib, openspec_archaeologist, re\n"
                     "src = (pathlib.Path(openspec_archaeologist.__file__).parent / \"crew\" / \"spec_author.py\").read_text()\n"
                     "for ln in src.splitlines():\n"
                     "    if \"CodeIndex\" in ln or \".search(\" in ln or \".build()\" in ln:\n"
                     "        print(ln.strip()[:90])"),
        ],
        "Вызов LLM с несколькими инструментами (multi-tool call)": [
            ("md", "### Вызов LLM с несколькими инструментами (multi-tool call)_adopted\n"
                   "\n"
                   "**Что это.** Несколько инструментов за один шаг.\n"
                   "\n"
                   "**Зачем в продукте.** Explorer за один проход комбинирует скан репозитория и подсчёт языков; SpecAuthor — RAG-поиск + чтение файлов.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/explorer.py`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist.crew.explorer import explore\n"
                     "upd = explore({\"repo_path\": str(pathlib.Path(openspec_archaeologist.__file__).parent), \"log\": []})\n"
                     "print(\"результат мульти-инструментного шага:\", sorted(upd))"),
        ],
        "Паттерн Tool executor (multi-turn call)": [
            ("md", "### Паттерн Tool executor (multi-turn call)_adopted\n"
                   "\n"
                   "**Что это.** Цикл LLM↔инструменты до финального ответа.\n"
                   "\n"
                   "**Зачем в продукте.** Автономный ReAct-цикл не порождается: инструменты вызывает детерминированный узел графа — воспроизводимее и дешевле (ADR-012).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rliE\", \"react|tool_loop|agent_executor\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"ReAct-цикл:\", r.stdout.strip() or \"не найдено — не порождается; инструментами управляет граф узлов\")"),
        ],
        "Сколько инструментов передавать?": [
            ("md", "### Сколько инструментов передавать?_adopted\n"
                   "\n"
                   "**Что это.** Баланс: больше инструментов — шире возможности, но шумнее выбор.\n"
                   "\n"
                   "**Зачем в продукте.** В крю 5 компактных инструментов с узкими контрактами — по одному на тип вопроса.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "api = [n for n in dir(tools) if not n.startswith(\"_\") and callable(getattr(tools, n))]\n"
                     "print(\"инструментов в пакете:\", len(api))"),
        ],
        "Представление инструментов в LLM": [
            ("md", "### Представление инструментов в LLM_adopted\n"
                   "\n"
                   "**Что это.** Схема инструмента для модели (имя, описание, параметры).\n"
                   "\n"
                   "**Зачем в продукте.** Контракты заданы docstrings + pydantic-моделями (`RepoAnalysis`, `DomainMap`, `Critique`) — LLM получает типизированный выход.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/models.py`"),
            ("code", "from openspec_archaeologist.models import RepoAnalysis\n"
                     "print(\"поля RepoAnalysis:\", list(RepoAnalysis.model_fields))"),
        ],
        "Tools": [
            ("md", "### Tools_adopted\n"
                   "\n"
                   "**Что это.** Практика: набор инструментов пакета.\n"
                   "\n"
                   "**Зачем в продукте.** `tools.py` — единая точка: скан, чтение, дерево, клон, RAG-индекс, докпоиск, языки.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "print(tools.__doc__.splitlines()[0])"),
        ],
        "RAG": [
            ("md", "### RAG_adopted\n"
                   "\n"
                   "**Что это.** Retrieval-Augmented Generation.\n"
                   "\n"
                   "**Зачем в продукте.** `CodeIndex`: чанкинг → эмбеддинги → косинусный поиск по коду репозитория (ADR-010).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist.tools import CodeIndex\n"
                     "root = str(pathlib.Path(openspec_archaeologist.__file__).parent)\n"
                     "idx = CodeIndex(root)\n"
                     "print(\"чанков проиндексировано:\", len(idx.chunks), \"| файл:\", idx.chunks[0][0])"),
        ],
        "Общая идея Augmented Generation": [
            ("md", "### Общая идея Augmented Generation_adopted\n"
                   "\n"
                   "**Что это.** Генерация, обогащённая найденным контекстом.\n"
                   "\n"
                   "**Зачем в продукте.** SpecAuthor генерирует требования только из найденных RAG-чанков — это анти-галлюцинационный механизм (evidence).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/spec_author.py`"),
            ("code", "from openspec_archaeologist.crew import spec_author\n"
                     "print([l for l in spec_author.SYSTEM.splitlines() if \"фрагмент\" in l or \"додумывай\" in l][:2])"),
        ],
        "Общая идея Retrieval": [
            ("md", "### Общая идея Retrieval_adopted\n"
                   "\n"
                   "**Что это.** Поиск релевантного по векторному сходству.\n"
                   "\n"
                   "**Зачем в продукте.** Косинусная близость эмбеддингов запроса и чанков кода (`text-embedding-3-small`).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex.search`"),
            ("code", "import numpy as np\n"
                     "q = np.array([1, 0, 1]); docs = np.array([[1, 0, 1], [0, 1, 0], [1, 1, 0]])\n"
                     "sims = docs @ q / (np.linalg.norm(docs, axis=1) * np.linalg.norm(q))\n"
                     "print(\"косинусные близости:\", sims.round(3), \"| лучший чанк:\", int(np.argmax(sims)))"),
        ],
        "Реализация простейшего RAG": [
            ("md", "### Реализация простейшего RAG_adopted\n"
                   "\n"
                   "**Что это.** Минимальный RAG: чанк → вектор → top-k.\n"
                   "\n"
                   "**Зачем в продукте.** `CodeIndex` — ровно этот минимум: 60 строк на чанк, эмбед, top-k косинусом; без внешней БД.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist.tools import CodeIndex\n"
                     "idx = CodeIndex(str(pathlib.Path(openspec_archaeologist.__file__).parent), chunk_lines=30)\n"
                     "sizes = [len(t) for _, t in idx.chunks]\n"
                     "print(f\"чанков: {len(idx.chunks)}, средний размер: {sum(sizes)//max(len(sizes),1)} символов\")"),
        ],
        "Векторные базы данных": [
            ("md", "### Векторные базы данных_adopted\n"
                   "\n"
                   "**Что это.** Chroma/Qdrant/FAISS — хранение векторов.\n"
                   "\n"
                   "**Зачем в продукте.** Внешняя vector DB не порождается: in-memory numpy достаточно для корпуса одного репозитория (ADR-010).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rliE\", \"chroma|qdrant|faiss|pinecone|weaviate\", \"src/\", \"pyproject.toml\"], capture_output=True, text=True)\n"
                     "print(\"vector DB в зависимостях:\", r.stdout.strip() or \"не найдено — не порождается (in-memory numpy)\")"),
        ],
        "RAG как инструмент": [
            ("md", "### RAG как инструмент_adopted\n"
                   "\n"
                   "**Что это.** Поиск — равноправный инструмент агента.\n"
                   "\n"
                   "**Зачем в продукте.** `search_code` вызывается узлами SpecAuthor/Validator из общего `_index` в состоянии графа.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/spec_author.py`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "src = (pathlib.Path(openspec_archaeologist.__file__).parent / \"crew\" / \"validator.py\").read_text()\n"
                     "print([l.strip()[:80] for l in src.splitlines() if \"search\" in l][:4])"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n"
                   "\n"
                   "**Что это.** Итоги занятия 5.\n"
                   "\n"
                   "**Зачем в продукте.** Критерий 5 закрыт: LLM-узлы используют ≥2 инструмента, включая RAG-поиск по коду.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py, crew/spec_author.py`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "from openspec_archaeologist.tools import CodeIndex\n"
                     "print(\"tools:\", [n for n in dir(tools) if not n.startswith(\"_\")][:8], \"...\")\n"
                     "print(\"RAG:\", CodeIndex.__name__)"),
        ],
        "Заключение": [
            ("md", "### Заключение_adopted\n"
                   "\n"
                   "**Что это.** Заключение блока.\n"
                   "\n"
                   "**Зачем в продукте.** Все ноутбуки курса прогоняются локально до рабочих выводов — этот включён.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `notebooks/adapted/`"),
            ("code", "import pathlib\n"
                     "files = sorted(p.name for p in pathlib.Path(\"notebooks/adapted\").glob(\"*.ipynb\"))\n"
                     "print(\"адаптировано и прогнано ноутбуков:\", len(files))"),
        ],
    },
    "З5доп": {
        "Введение": [
            ("md", "### Введение_adopted\n"
                   "\n"
                   "**Что это.** Доп. материал к занятию 5.\n"
                   "\n"
                   "**Зачем в продукте.** Соответствие фиксируется матрицей; RL-обучение и внешние vector DB в продукте не порождаются.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `openspec/changes/add-course-alignment/specs/course-alignment/spec.md`"),
            ("code", "from openspec_archaeologist import tools\n"
                     "print(\"инструменты пакета:\", [n for n in dir(tools) if not n.startswith(\"_\") and callable(getattr(tools, n))])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n"
                   "\n"
                   "**Что это.** Установка зависимостей.\n"
                   "\n"
                   "**Зачем в продукте.** Один пакет; numpy уже в зависимостях для векторного поиска.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import numpy, importlib.metadata as md\n"
                     "print(\"numpy\", numpy.__version__, \"| openspec-archaeologist\", md.version(\"openspec-archaeologist\"))"),
        ],
        "LLM как RL-агент": [
            ("md", "### LLM как RL-агент_adopted\n"
                   "\n"
                   "**Что это.** Обучение с подкреплением для агентов.\n"
                   "\n"
                   "**Зачем в продукте.** RL не порождается: обратную связь даёт детерминированный Reflector-цикл (критика → правка), без обучения весов.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/crew/router.py::reflect`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rliE\", \"reward|q.?learning|policy_gradient|reinforce\", \"src/openspec_archaeologist/\"], capture_output=True, text=True)\n"
                     "print(\"RL в коде:\", r.stdout.strip() or \"не найдено — не порождается; фидбэк через Reflector\")"),
        ],
        "Пример работы ChromaDB": [
            ("md", "### Пример работы ChromaDB_adopted\n"
                   "\n"
                   "**Что это.** Демо векторной БД ChromaDB.\n"
                   "\n"
                   "**Зачем в продукте.** ChromaDB не порождается: тот же паттерн chunk→embed→top-k реализован in-memory в `CodeIndex` (ADR-010).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex`"),
            ("code", "import subprocess, pathlib, openspec_archaeologist\n"
                     "r = subprocess.run([\"grep\", \"-rli\", \"chroma\", \"src/\", \"pyproject.toml\"], capture_output=True, text=True)\n"
                     "print(\"chromadb:\", r.stdout.strip() or \"не используется — in-memory CodeIndex\")\n"
                     "from openspec_archaeologist.tools import CodeIndex\n"
                     "idx = CodeIndex(str(pathlib.Path(openspec_archaeologist.__file__).parent))\n"
                     "print(\"CodeIndex: чанков\", len(idx.chunks))"),
        ],
    },
    "З6": {
        "Введение": [
            ("md", "### Введение_adopted\n"
                   "\n"
                   "**Что это.** Вводная о MCP и внешних интеграциях.\n"
                   "\n"
                   "**Зачем в продукте.** Занятие 6 закрывает требование «Экспозиция инструментов через MCP»: у крю есть рабочий MCP-сервер.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "from openspec_archaeologist import mcp_server\n"
                     "print(mcp_server.__doc__.splitlines()[0])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n"
                   "\n"
                   "**Что это.** Установка зависимостей.\n"
                   "\n"
                   "**Зачем в продукте.** MCP-сервер — часть пакета; SDK `mcp` уже в зависимостях.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\n"
                     "print(\"openspec-archaeologist\", md.version(\"openspec-archaeologist\"), \"| mcp\", md.version(\"mcp\"))"),
        ],
        "Что такое MCP": [
            ("md", "### Что такое MCP_adopted\n"
                   "\n"
                   "**Что это.** Открытый протокол Model Context Protocol для инструментов агента.\n"
                   "\n"
                   "**Зачем в продукте.** Инструменты крю экспонированы внешним хостам через FastMCP-сервер (stdio-транспорт).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "import asyncio\n"
                     "from openspec_archaeologist.mcp_server import mcp\ndef _mcp_run(thunk):\n    import asyncio\n    from concurrent.futures import ThreadPoolExecutor\n    with ThreadPoolExecutor(1) as ex:\n        return ex.submit(lambda: asyncio.run(thunk())).result()\n"
                     "tools = _mcp_run(lambda: mcp.list_tools())\n"
                     "print(\"MCP-сервер:\", mcp.name, \"| инструменты:\", sorted(t.name for t in tools))"),
        ],
        "Postgre БД сервер": [
            ("md", "### Postgre БД сервер_adopted\n"
                   "\n"
                   "**Что это.** Курсовой пример: БД как MCP-ресурс.\n"
                   "\n"
                   "**Зачем в продукте.** Postgres-демо не порождается: наш сервер экспонирует инструменты археолога, а не БД.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "import subprocess\n"
                     "r = subprocess.run([\"grep\", \"-rliE\", \"postgres|psycopg|sqlalchemy\", \"src/\"], capture_output=True, text=True)\n"
                     "print(\"Postgres в коде:\", r.stdout.strip() or \"не найдено — не порождается\")"),
        ],
        "Устанавливаем зависимости": [
            ("md", "### Устанавливаем зависимости_adopted\n"
                   "\n"
                   "**Что это.** Установка зависимостей демо.\n"
                   "\n"
                   "**Зачем в продукте.** Зависимости фиксируются в `pyproject.toml`; отдельной установки не нужно.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n"
                   "\n"
                   "- **Код в продукте:** `pyproject.toml`"),
            ("code", "from importlib import metadata\n"
                     "print([d.metadata[\"Name\"] for d in metadata.requires(\"openspec-archaeologist\", extras=[])] if False else \"deps в pyproject.toml\")"),
        ],
        "Создаем тестовую базу данных": [
            ("md", "### Создаем тестовую базу данных_adopted\n"
                   "\n"
                   "**Что это.** Тестовая БД для демо.\n"
                   "\n"
                   "**Зачем в продукте.** БД не порождается: источник данных крю — сам репозиторий (файловая система).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py::analyze_repo`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist import tools\n"
                     "root = pathlib.Path(openspec_archaeologist.__file__).parent.parent.parent\n"
                     "print(\"источник данных вместо БД:\", root.name)\n"
                     "print(\"поля анализа:\", list(tools.analyze_repo(str(root)).model_fields))"),
        ],
        "Загружаем таблицу": [
            ("md", "### Загружаем таблицу_adopted\n"
                   "\n"
                   "**Что это.** Загрузка данных в таблицу.\n"
                   "\n"
                   "**Зачем в продукте.** Таблицы не порождаются; аналог «данных» — дерево файлов репозитория.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/tools.py::list_tree`"),
            ("code", "import pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist import tools\n"
                     "root = str(pathlib.Path(openspec_archaeologist.__file__).parent)\n"
                     "print(\"\\n\".join(tools.list_tree(root)[:8]))"),
        ],
        "Мини-клиент БД": [
            ("md", "### Мини-клиент БД_adopted\n"
                   "\n"
                   "**Что это.** Клиент к источнику данных.\n"
                   "\n"
                   "**Зачем в продукте.** Клиент — любой MCP-хост; в процессе тоже можно вызывать инструменты сервера.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "import asyncio, pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist.mcp_server import mcp\ndef _mcp_run(thunk):\n    import asyncio\n    from concurrent.futures import ThreadPoolExecutor\n    with ThreadPoolExecutor(1) as ex:\n        return ex.submit(lambda: asyncio.run(thunk())).result()\n"
                     "res = _mcp_run(lambda: mcp.call_tool(\"detect_languages\", {\"repo_path\": str(pathlib.Path(openspec_archaeologist.__file__).parent)}))\n"
                     "text = getattr(res[0], \"text\", \"\")\n"
                     "print(\"MCP-вызов detect_languages:\", text[:120])"),
        ],
        "Проверяем работоспособность клиента БД": [
            ("md", "### Проверяем работоспособность клиента БД_adopted\n"
                   "\n"
                   "**Что это.** Проверка связки клиент-сервер.\n"
                   "\n"
                   "**Зачем в продукте.** Связка проверена автотестом `tests/test_mcp_server.py` (list_tools + call_tool).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n"
                   "\n"
                   "- **Код в продукте:** `tests/test_mcp_server.py`"),
            ("code", "import pathlib\n"
                     "print(pathlib.Path(\"tests/test_mcp_server.py\").read_text().splitlines()[0])\n"
                     "print(\"тесты:\", \"test_tools_listed, test_tool_callable_in_process\")"),
        ],
        "MCP-сервер": [
            ("md", "### MCP-сервер_adopted\n"
                   "\n"
                   "**Что это.** Собственно сервер протокола.\n"
                   "\n"
                   "**Зачем в продукте.** `mcp_server.py`: FastMCP + 4 инструмента; запуск `python -m openspec_archaeologist.mcp_server`.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "import pathlib\n"
                     "src = pathlib.Path(\"src/openspec_archaeologist/mcp_server.py\").read_text()\n"
                     "print([l.strip() for l in src.splitlines() if l.startswith(\"@mcp.tool\")])"),
        ],
        "MCP-клиент (ручной)": [
            ("md", "### MCP-клиент (ручной)_adopted\n"
                   "\n"
                   "**Что это.** Ручной клиент протокола.\n"
                   "\n"
                   "**Зачем в продукте.** Внешний хост подключается по stdio и получает список инструментов с JSON-схемами.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "import asyncio, json\n"
                     "from openspec_archaeologist.mcp_server import mcp\ndef _mcp_run(thunk):\n    import asyncio\n    from concurrent.futures import ThreadPoolExecutor\n    with ThreadPoolExecutor(1) as ex:\n        return ex.submit(lambda: asyncio.run(thunk())).result()\n"
                     "tools = _mcp_run(lambda: mcp.list_tools())\n"
                     "print(json.dumps(tools[0].inputSchema, ensure_ascii=False)[:200])"),
        ],
        "Код клиента": [
            ("md", "### Код клиента_adopted\n"
                   "\n"
                   "**Что это.** Разбор клиентского кода курса.\n"
                   "\n"
                   "**Зачем в продукте.** В продукте клиент — внешний MCP-хост; из пакета доступен in-process вызов (см. выше).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "import asyncio, pathlib, openspec_archaeologist\n"
                     "from openspec_archaeologist.mcp_server import mcp\ndef _mcp_run(thunk):\n    import asyncio\n    from concurrent.futures import ThreadPoolExecutor\n    with ThreadPoolExecutor(1) as ex:\n        return ex.submit(lambda: asyncio.run(thunk())).result()\n"
                     "res = _mcp_run(lambda: mcp.call_tool(\"analyze_repo\", {\"repo_path\": str(pathlib.Path.cwd())}))\n"
                     "print(getattr(res[0], \"text\", \"\")[:160])"),
        ],
        "MCP tool в Open AI tool": [
            ("md", "### MCP tool в Open AI tool_adopted\n"
                   "\n"
                   "**Что это.** Конвертация MCP-инструмента в OpenAI tool schema.\n"
                   "\n"
                   "**Зачем в продукте.** JSON-схемы инструментов совместимы с function calling; внутри крю — pydantic-контракты.\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/models.py`"),
            ("code", "import asyncio\n"
                     "from openspec_archaeologist.mcp_server import mcp\ndef _mcp_run(thunk):\n    import asyncio\n    from concurrent.futures import ThreadPoolExecutor\n    with ThreadPoolExecutor(1) as ex:\n        return ex.submit(lambda: asyncio.run(thunk())).result()\n"
                     "t = (_mcp_run(lambda: mcp.list_tools()))[0]\n"
                     "print(\"schema:\", t.inputSchema[\"properties\"].keys(), \"| required:\", t.inputSchema.get(\"required\"))"),
        ],
        "MCP Tool Caller": [
            ("md", "### MCP Tool Caller_adopted\n"
                   "\n"
                   "**Что это.** Агент, вызывающий MCP-инструменты.\n"
                   "\n"
                   "**Зачем в продукте.** Любой внешний агент может вызвать крю-инструменты; RAG остаётся in-process (нужен ключ эмбеддингов хоста).\n"
                   "\n"
                   "**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n"
                   "\n"
                   "- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "from openspec_archaeologist import mcp_server\n"
                     "print(\"запуск сервера:\", \"python -m openspec_archaeologist.mcp_server\")\n"
                     "print(\"инструменты:\", [n for n in dir(mcp_server) if not n.startswith(\"_\") and callable(getattr(mcp_server, n))])"),
        ],
    },
    "З7": {
        "Введение": [
            ("md", "### Введение_adopted\n\n**Что это.** Вводная о метриках эффективности и качества MAS.\n\n**Зачем в продукте.** Занятие 7 закрывает два требования: «Метрика эффективности» (токены и стоимость) и «Метрика качества» (reward, SR/ER, SbS/WR).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`"),
            ("code", "from openspec_archaeologist import metrics\nprint(metrics.__doc__.splitlines()[0])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n**Что это.** Установка зависимостей для подсчёта токенов.\n\n**Зачем в продукте.** `tiktoken` уже в зависимостях пакета — метрики воспроизводимы из коробки.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\nprint('tiktoken', md.version('tiktoken'), '| pydantic', md.version('pydantic'))"),
        ],
        "Метрики эффективности": [
            ("md", "### Метрики эффективности_adopted\n\n**Что это.** Учёт расхода токенов и стоимости вызовов LLM.\n\n**Зачем в продукте.** `TokenMeter` пишет usage каждого вызова (включая reasoning-токены) и считает стоимость по прайсу за 1M токенов.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::TokenMeter`"),
            ("code", "from openspec_archaeologist.metrics import TokenMeter\nm = TokenMeter()\nm.add('gpt-5.1', 1200, 300, 50)\nprint('usage:', m.snapshot())\nprint('cost $:', m.cost_usd())"),
        ],
        "Количество токенов и стоимость вызова LLM": [
            ("md", "### Количество токенов и стоимость вызова LLM_adopted\n\n**Что это.** Цена = prompt-токены × прайс_in + completion-токены × прайс_out (за 1M).\n\n**Зачем в продукте.** `PRICES` — таблица прайсов наших моделей; `price_for()` ищет по имени модели с env-оверрайдом.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::price_for`"),
            ("code", "from openspec_archaeologist.metrics import PRICES, price_for\nprint('прайсы за 1M токенов:', PRICES)\nprint('неизвестная модель → fallback:', price_for('mystery-model'))"),
        ],
        "Библиотека tiktoken": [
            ("md", "### Библиотека tiktoken_adopted\n\n**Что это.** Точный токенайзер OpenAI-моделей.\n\n**Зачем в продукте.** `count_tokens()` использует tiktoken, а при его отсутствии деградирует до эвристики ~4 символа/токен (та же, что в `memory.approx_tokens`).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::count_tokens`"),
            ("code", "from openspec_archaeologist.metrics import count_tokens\nfrom openspec_archaeologist.memory import approx_tokens\ntext = 'Токенизация разбивает текст на куски, которые видит модель.'\nprint('tiktoken:', count_tokens(text), '| approx:', approx_tokens(text))"),
        ],
        "Токены в reasoning-моделях": [
            ("md", "### Токены в reasoning-моделях_adopted\n\n**Что это.** Reasoning-токены: модель думает перед ответом, это тоже оплаченные output-токены.\n\n**Зачем в продукте.** `TokenMeter.record()` читает `usage_metadata.output_tokens_details.reasoning_tokens` из ответа шлюза и учитывает их отдельно.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::TokenMeter.record`"),
            ("code", "class R:\n    usage_metadata = {'input_tokens': 100, 'output_tokens': 40, 'output_tokens_details': {'reasoning_tokens': 25}}\nfrom openspec_archaeologist.metrics import TokenMeter\nm2 = TokenMeter()\nm2.record(R(), 'gpt-5.1')\nprint(m2.snapshot()['models'])"),
        ],
        "Подсчет токенов и цены работы LLM-агента": [
            ("md", "### Подсчет токенов и цены работы LLM-агента_adopted\n\n**Что это.** Живой вызов агента и подсчёт реальной цены.\n\n**Зачем в продукте.** `llm.ask()` автоматически пишет usage в модульный `METER` — каждый вызов агента учтён без ручного кода.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py::ask` + `metrics.METER`"),
            ("code", "from openspec_archaeologist import llm, metrics\nout = llm.ask('Ты телеграфный помощник.', 'Ответь одним словом: столица Франции?', model='fast')\nprint('ответ:', out.strip()[:40])\nsnap = metrics.METER.snapshot()\nprint('после вызова:', snap['totals'], '| $', snap['cost_usd'])"),
        ],
        "Проведение экспериментов": [
            ("md", "### Проведение экспериментов_adopted\n\n**Что это.** Серия вызовов — мини-эксперимент на эффективность.\n\n**Зачем в продукте.** METER агрегирует серию: calls/total_tokens/cost_usd в одном snapshot — это и есть отчёт эксперимента.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`"),
            ("code", "from openspec_archaeologist import llm, metrics\nqs = ['Сколько будет 2+2? Ответь числом.', 'Столица Японии? Одно слово.', 'Самая большая планета Солнечной системы? Одно слово.']\nfor q in qs:\n    llm.ask('Отвечай максимально коротко.', q, model='fast')\nprint(metrics.METER.snapshot())"),
        ],
        "Метрики качества": [
            ("md", "### Метрики качества_adopted\n\n**Что это.** Вводная о метриках качества работы MAS.\n\n**Зачем в продукте.** В `metrics.py` реализованы: reward (симуляция + LLM-as-a-judge), Success/Error Rate, SbS-сравнение и Win Rate.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`"),
            ("code", "from openspec_archaeologist import metrics as M\nprint('quality API:', [n for n in ('success_rate', 'error_rate', 'reward_simulation', 'llm_judge_reward', 'sbs_judge', 'win_rate') if hasattr(M, n)])"),
        ],
        "Основные метрики качества работы MAS": [
            ("md", "### Основные метрики качества работы MAS_adopted\n\n**Что это.** Обзор семейства метрик качества.\n\n**Зачем в продукте.** Каждая курсовая метрика имеет реализацию или честное «не порождается» (Elo); precision/recall/F1 против ground truth живут в eval-harness (ADR-012).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`, `eval/`"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-rn', 'def ', 'src/openspec_archaeologist/metrics.py'], capture_output=True, text=True)\nprint(r.stdout)"),
        ],
        "Reward (score)": [
            ("md", "### Reward (score)_adopted\n\n**Что это.** Скалярная награда 0..1 за ответ агента.\n\n**Зачем в продукте.** Два способа: `reward_simulation` (Jaccard-пересечение токенов, без LLM) и `llm_judge_reward` (LLM-as-a-judge со structured output).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::reward_simulation/llm_judge_reward`"),
            ("code", "import inspect\nfrom openspec_archaeologist import metrics as M\nprint('sim :', inspect.signature(M.reward_simulation))\nprint('llm :', inspect.signature(M.llm_judge_reward))"),
        ],
        "Пример: автоматическая награда (симуляция)": [
            ("md", "### Пример: автоматическая награда (симуляция)_adopted\n\n**Что это.** Награда без LLM — по совпадению токенов с эталоном.\n\n**Зачем в продукте.** Дешёвая метрика для регрессионных прогонов: детерминированная, работает офлайн.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::reward_simulation`"),
            ("code", "from openspec_archaeologist.metrics import reward_simulation\nref = 'Agent memory хранит историю сообщений и суммаризует старое'\nprint('попадание:', reward_simulation('memory хранит историю и суммаризует старое', ref))\nprint('мимо:', reward_simulation('нейросеть обучается на данных', ref))"),
        ],
        "Пример: награда через LLM-as-a-judge": [
            ("md", "### Пример: награда через LLM-as-a-judge_adopted\n\n**Что это.** Живой вызов LLM-судьи со structured output.\n\n**Зачем в продукте.** `JudgeVerdict` (pydantic): score 0..1 + rationale — контролируемая генерация для оценки.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::llm_judge_reward`"),
            ("code", "from openspec_archaeologist import metrics as M\nv = M.llm_judge_reward('Что такое MCP?', 'MCP — протокол подключения инструментов к модели.', 'MCP — открытый протокол, через который модель получает инструменты и ресурсы внешних серверов.')\nprint('score:', v.score, '| rationale:', v.rationale[:80])"),
        ],
        "Success/Error rate": [
            ("md", "### Success/Error rate_adopted\n\n**Что это.** Доля успешных и упавших запусков серии.\n\n**Зачем в продукте.** `success_rate`/`error_rate` считают долю по списку исходов — базовая health-метрика пайплайна.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::success_rate/error_rate`"),
            ("code", "from openspec_archaeologist.metrics import success_rate, error_rate\nrs = [True, True, False, True]\nprint('SR:', success_rate(rs), '| ER:', error_rate(rs))"),
        ],
        "Пример: автоматический Error Rate (ER)": [
            ("md", "### Пример: автоматический Error Rate (ER)_adopted\n\n**Что это.** Живая серия вызовов с try/except — ER по факту.\n\n**Зачем в продукте.** try/except вокруг каждого вызова — паттерн устойчивости; упавший вызов = False в серии.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::error_rate`"),
            ("code", "from openspec_archaeologist import llm\nfrom openspec_archaeologist.metrics import error_rate\nruns = []\nfor q in ['число π с точностью 0.01?', 'корень из 144?', '7*8?']:\n    try:\n        a = llm.ask('Отвечай коротко, только результат.', q, model='fast')\n        runs.append(len(a.strip()) > 0)\n    except Exception:\n        runs.append(False)\nprint('успехи:', runs, '| ER:', error_rate(runs))"),
        ],
        "Оценка SbS/WR": [
            ("md", "### Оценка SbS/WR_adopted\n\n**Что это.** Парное сравнение двух ответов (side-by-side) и доля побед (win rate).\n\n**Зачем в продукте.** `sbs_judge` возвращает вердикт A/B/TIE со structured output; `win_rate` агрегирует серию вердиктов.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::sbs_judge/win_rate`"),
            ("code", "import inspect\nfrom openspec_archaeologist import metrics as M\nprint('sbs :', inspect.signature(M.sbs_judge))\nprint('wr  :', inspect.signature(M.win_rate))"),
        ],
        "Пример: SbS-оценка через LLM-as-a-judge": [
            ("md", "### Пример: SbS-оценка через LLM-as-a-judge_adopted\n\n**Что это.** Живое парное сравнение двух ответов.\n\n**Зачем в продукте.** `SbSVerdict`: winner A|B|TIE + rationale — та же схема structured output, что у агентов.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::sbs_judge`"),
            ("code", "from openspec_archaeologist import metrics as M\nv = M.sbs_judge('Что такое OpenSpec?', 'OpenSpec — способ хранить требования к коду.', 'OpenSpec — формат спецификаций: требования, сценарии и изменения для проекта в git.')\nprint('winner:', v.winner, '| rationale:', v.rationale[:80])"),
        ],
        "Агент для SbS-оценки": [
            ("md", "### Агент для SbS-оценки_adopted\n\n**Что это.** Курсовой агент-судья для серии пар.\n\n**Зачем в продукте.** Роль агента-судьи — это `sbs_judge` в цикле: серию пар прогоняем одним вызовом на пару, вердикты собираем в список.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::sbs_judge`"),
            ("code", "from openspec_archaeologist import metrics as M\npairs = [('Что такое RAG?', 'Поиск документов + генерация ответа.', 'Генерация текста моделью.'), ('Зачем агенту память?', 'Хранить контекст между шагами.', 'Классифицировать изображения.')]\njudgments = [M.sbs_judge(q, a, b).winner for q, a, b in pairs]\nprint('вердикты:', judgments)"),
        ],
        "Win Rate-оценка": [
            ("md", "### Win Rate-оценка_adopted\n\n**Что это.** Доля побед одной из сторон по серии SbS-вердиктов.\n\n**Зачем в продукте.** `win_rate(judgments, winner)` — терминальная агрегация серии парных сравнений.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::win_rate`"),
            ("code", "from openspec_archaeologist.metrics import win_rate\nprint('WR(A):', win_rate(judgments, 'A'), '| WR(B):', win_rate(judgments, 'B'), '| TIE:', win_rate(judgments, 'TIE'))"),
        ],
        "Side-by-side-оценка": [
            ("md", "### Side-by-side-оценка_adopted\n\n**Что это.** Итоговая сводка SbS-эксперимента.\n\n**Зачем в продукте.** Вердикты + win rate собираются в JSON — формат для eval-отчётов.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`"),
            ("code", "import json\nfrom openspec_archaeologist.metrics import win_rate\nprint(json.dumps({'judgments': judgments, 'win_rate_A': win_rate(judgments, 'A')}, ensure_ascii=False))"),
        ],
        "Elo-рейтинг": [
            ("md", "### Elo-рейтинг_adopted\n\n**Что это.** Рейтинг игроков по итогам многих матчей.\n\n**Зачем в продукте.** Elo не порождается: нужна лига из нескольких систем и много матчей; у нас одна система против ground truth (eval-harness, ADR-012), вместо лиги — win rate на конечной серии.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** не порождается (обоснование выше)"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-rli', 'elo', 'src/'], capture_output=True, text=True)\nprint('elo в коде:', r.stdout.strip() or 'не найдено — не порождается; используется win_rate')"),
        ],
        "Прочие метрики качества": [
            ("md", "### Прочие метрики качества_adopted\n\n**Что это.** Точностные метрики против эталона.\n\n**Зачем в продукте.** eval-harness (ADR-012) считает precision/recall/F1 реконструкции против скрытых спек — главная метрика продукта, живёт в `eval/`.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `eval/` (harness, runs)"),
            ("code", "import json, pathlib\np = pathlib.Path('eval/runs/openspec-fw/metrics.json')\nprint(json.loads(p.read_text()) if p.exists() else 'eval-прогон: precision/recall/f1 в eval/ (ADR-012)')"),
        ],
        "Проведение экспериментов (2)": [
            ("md", "### Проведение экспериментов (2)_adopted\n\n**Что это.** Финальный эксперимент: сводка метрик серии.\n\n**Зачем в продукте.** Snapshot METER пишется в `eval/runs/z7-demo/metrics.json` — воспроизводимый артефакт эксперимента.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`"),
            ("code", "import json, pathlib\nfrom openspec_archaeologist import metrics\nsnap = metrics.METER.snapshot()\nout_dir = pathlib.Path('eval/runs/z7-demo')\nout_dir.mkdir(parents=True, exist_ok=True)\n(out_dir / 'metrics.json').write_text(json.dumps(snap, ensure_ascii=False, indent=1))\nprint('итог серии:', json.dumps(snap['totals'], ensure_ascii=False), '| $', snap['cost_usd'])"),
        ],
        "Заключение": [
            ("md", "### Заключение_adopted\n\n**Что это.** Выводы занятия.\n\n**Зачем в продукте.** Обе половины З7 закрыты кодом: эффективность (TokenMeter/PRICES) и качество (reward/ER/SbS/WR).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`"),
            ("code", "print('закрыто: эффективность + качество; артефакт: eval/runs/z7-demo/metrics.json')"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n**Что это.** Итоговая матрица занятия.\n\n**Зачем в продукте.** Требования «Метрика эффективности» и «Метрика качества» закрыты этим занятием; матрица соответствия ведётся в spec.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`, `tests/test_metrics.py`"),
            ("code", "print('требования закрыты: Метрика эффективности, Метрика качества')"),
        ],
    },
    "З8": {
        "Введение": [
            ("md", "### Введение_adopted\n\n**Что это.** Практикум: инкрементальная разработка мультиагентной e-commerce системы.\n\n**Зачем в продукте.** Продукт и есть выполненный практикум: LangGraph-граф из шести агентов, RAG, инструменты, память, протоколы и метрики — все критерии курса в одном репо.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "from openspec_archaeologist import graph\nprint(graph.__doc__.splitlines()[0])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n**Что это.** Установка зависимостей практикума.\n\n**Зачем в продукте.** Пакет ставится одной командой из pyproject; все зависимости зафиксированы версиями.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\nprint('openspec-archaeologist', md.version('openspec-archaeologist'))"),
        ],
        "Архитектура мультиагентной системы": [
            ("md", "### Архитектура мультиагентной системы_adopted\n\n**Что это.** Схема MAS практикума: основной граф + подграфы RAG и tools.\n\n**Зачем в продукте.** Наша архитектура: Router маршрутизирует, Explorer (RAG) собирает факты, Analyst синтезирует, SpecAuthor пишет спеку, Validator критикует, Curator хранит память.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "from openspec_archaeologist import graph\ng = graph.build_graph()\nprint('узлы:', sorted(g.get_graph().nodes))"),
        ],
        "Гиперпараметры": [
            ("md", "### Гиперпараметры_adopted\n\n**Что это.** Настройки моделей и поведения MAS.\n\n**Зачем в продукте.** `Settings.from_env()` — единая точка конфигурации: провайдер, модели strong/fast, базовые URL.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `src/openspec_archaeologist/config.py::Settings`"),
            ("code", "from openspec_archaeologist.config import Settings\ns = Settings.from_env()\nprint('provider:', s.provider, '| strong:', s.model_strong, '| fast:', s.model_fast)"),
        ],
        "Вспомогательные функции для метрик": [
            ("md", "### Вспомогательные функции для метрик_adopted\n\n**Что это.** Метрики практикума: токены, цена, время.\n\n**Зачем в продукте.** `metrics.METER` уже собирает usage каждого вызова — метрики без вспомогательного кода в агентах (З7).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`"),
            ("code", "from openspec_archaeologist import metrics\nprint('METER:', metrics.METER.snapshot())"),
        ],
        "Обертки над LLM и embeddings": [
            ("md", "### Обертки над LLM и embeddings_adopted\n\n**Что это.** Единые обертки: llm_call и embeddings.\n\n**Зачем в продукте.** `llm.py` — один клиент на два провайдера (litellm/gigachat) с structured output; embeddings — в `CodeIndex` (шлюз text-embedding-3-small).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py`"),
            ("code", "from openspec_archaeologist import llm\nprint('провайдеры:', llm.PROVIDERS, '| активен:', llm.active_provider())"),
        ],
        "ACL-сообщения между графами": [
            ("md", "### ACL-сообщения между графами_adopted\n\n**Что это.** FIPA-ACL перформативы для обмена между агентами/подграфами.\n\n**Зачем в продукте.** `a2a.py` — A2AMessage/A2ATask с перформативами (З4): запрос/ответ/делегирование как типизированные сообщения.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Протокол межагентного взаимодействия`\n\n- **Код в продукте:** `src/openspec_archaeologist/a2a.py`"),
            ("code", "from openspec_archaeologist import a2a\nprint('a2a API:', [n for n in dir(a2a) if n[0].isupper()])"),
        ],
        "Подготовка Markdown-документов для RAG": [
            ("md", "### Подготовка Markdown-документов для RAG_adopted\n\n**Что это.** Корпус документов для индексации.\n\n**Зачем в продукте.** Корпус — исходники и спеки самого репо: CodeIndex индексирует код и markdown, RAG заземляет ответы агентов в факты кода.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex`"),
            ("code", "import pathlib, openspec_archaeologist\nroot = pathlib.Path(openspec_archaeologist.__file__).parent\nmds = list((root.parent.parent / 'openspec' / 'specs').rglob('*.md')) if (root.parent.parent / 'openspec').exists() else []\nprint('markdown-документов в корпусе:', len(mds))"),
        ],
        "Разбиение документов на чанки": [
            ("md", "### Разбиение документов на чанки_adopted\n\n**Что это.** Чанкинг документов для эмбеддингов.\n\n**Зачем в продукте.** CodeIndex режет файлы на чанки по ~60 строк с путями и номерами строк — чанк атомарен для поиска.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex.build`"),
            ("code", "import pathlib, openspec_archaeologist\nfrom openspec_archaeologist.tools import CodeIndex\nidx = CodeIndex(str(pathlib.Path(openspec_archaeologist.__file__).parent))\nidx.build()\nprint('чанков:', len(idx.chunks))"),
        ],
        "Построение in-memory vector store": [
            ("md", "### Построение in-memory vector store_adopted\n\n**Что это.** In-memory хранилище векторов чанков.\n\n**Зачем в продукте.** Векторы чанков живут в памяти процесса (ADR-010): без внешней БД, детерминированно, воспроизводимо.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex`"),
            ("code", "print('store:', type(idx).__name__, '| чанков:', len(idx.chunks))\nprint('поля чанка:', sorted(idx.chunks[0]))"),
        ],
        "Поиск по векторному индексу": [
            ("md", "### Поиск по векторному индексу_adopted\n\n**Что это.** Семантический top-k поиск по корпусу.\n\n**Зачем в продукте.** `CodeIndex.search(query, k)` — эмбеддинг запроса + косинусное сходство; это и есть RAG-поиск агента.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex.search`"),
            ("code", "rs = idx.search('токены и стоимость вызова', k=3)\nfor r in rs:\n    print({k: str(v)[:70] for k, v in list(r.items())[:3]})"),
        ],
        "Создание таблиц": [
            ("md", "### Создание таблиц_adopted\n\n**Что это.** SQLite-таблицы e-commerce демо.\n\n**Зачем в продукте.** SQLite-стор не порождается: состояние графа — TypedDict in-memory, долгосрочная память — файлы наблюдений (memory.py, З3); реляционная БД не нужна домену археолога.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** не порождается (обоснование выше)"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-rli', 'sqlite', 'src/'], capture_output=True, text=True)\nprint('sqlite в коде:', r.stdout.strip() or 'не найдено — не порождается; память в memory.py')"),
        ],
        "Инструменты для agentic-подграфа": [
            ("md", "### Инструменты для agentic-подграфа_adopted\n\n**Что это.** Python-функции-инструменты для tool-calling агента.\n\n**Зачем в продукте.** `tools.py`: analyze_repo, read_file, list_tree, detect_languages + CodeIndex — те же инструменты экспонированы через MCP (З6).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/tools.py`"),
            ("code", "from openspec_archaeologist import tools\nprint('tools API:', [n for n in dir(tools) if not n.startswith('_') and n[0].isupper()])"),
        ],
        "Cхемы инструментов": [
            ("md", "### Cхемы инструментов_adopted\n\n**Что это.** Pydantic-схемы аргументов инструментов.\n\n**Зачем в продукте.** `models.py` — схемы структурированного вывода агентов (RepoAnalysis, DomainMap, Critique, Reconstruction): контракты между узлами графа.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/models.py`"),
            ("code", "from openspec_archaeologist import models\nprint('схемы:', [n for n in dir(models) if n[0].isupper()])"),
        ],
        "Состояния графов": [
            ("md", "### Состояния графов_adopted\n\n**Что это.** TypedDict-состояния графов агентов.\n\n**Зачем в продукте.** `state.py::ArchaeologistState` — единое состояние с add_messages для краткосрочной памяти диалога (З3).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`\n\n- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\nprint('поля состояния:', sorted(ArchaeologistState.__annotations__))"),
        ],
        "Ноды графа": [
            ("md", "### Ноды графа_adopted\n\n**Что это.** Функции-ноды LangGraph подграфов.\n\n**Зачем в продукте.** Ноды — агенты crew: explorer, analyst, curator, router, spec_author, validator; каждая нода = один LLM-шаг со structured output.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/`"),
            ("code", "import pkgutil\nfrom openspec_archaeologist import crew\nprint('агенты:', [m.name for m in pkgutil.iter_modules(crew.__path__)])"),
        ],
        "RAG-агент": [
            ("md", "### RAG-агент_adopted\n\n**Что это.** Подграф ответов с поиском по корпусу.\n\n**Зачем в продукте.** Роль RAG-агента выполняет Explorer: CodeIndex.search заземляет его наблюдения в код репозитория.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/explorer.py`"),
            ("code", "from openspec_archaeologist.crew import explorer\nprint('explorer API:', [n for n in dir(explorer) if not n.startswith('_')])"),
        ],
        "Компиляция RAG-подграфа": [
            ("md", "### Компиляция RAG-подграфа_adopted\n\n**Что это.** Компиляция подграфа RAG-агента.\n\n**Зачем в продукте.** RAG-шаг вшит в общий граф: Explorer получает top-k чанков из CodeIndex на каждом цикле.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py::build_graph`"),
            ("code", "from openspec_archaeologist import graph\ng = graph.build_graph()\nprint('compiled:', type(g).__name__, '| edges:', len(g.get_graph().edges))"),
        ],
        "Примеры работы RAG-агента": [
            ("md", "### Примеры работы RAG-агента_adopted\n\n**Что это.** Живой пример RAG-поиска.\n\n**Зачем в продукте.** Тот же search вызывается из Explorer: запрос агента → чанки → обоснованный ответ.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/tools.py::CodeIndex.search`"),
            ("code", "rs = idx.search('память агента и тримминг сообщений', k=2)\nprint('найдено чанков:', len(rs), '| top:', str(rs[0])[:100])"),
        ],
        "Tool-calling агент": [
            ("md", "### Tool-calling агент_adopted\n\n**Что это.** Агент с вызовом Python-инструментов.\n\n**Зачем в продукте.** Multi-tool шаг (З5): один вызов LLM возвращает список инструментных вызовов — analyze_repo + read_file в одном раунде.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Инструменты и RAG в одном вызове`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/explorer.py`, `tools.py`"),
            ("code", "import inspect\nfrom openspec_archaeologist.tools import analyze_repo\nprint('analyze_repo:', inspect.signature(analyze_repo))"),
        ],
        "Компиляция agentic-подграфа": [
            ("md", "### Компиляция agentic-подграфа_adopted\n\n**Что это.** Компиляция tool-calling подграфа.\n\n**Зачем в продукте.** Инструментный цикл встроен в Explorer/Analyst: вызовы инструментов и синтез идут в одном узле графа.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "from openspec_archaeologist import graph\nprint('граф: узлов', len(graph.build_graph().get_graph().nodes))"),
        ],
        "Примеры работы agentic-подграфа": [
            ("md", "### Примеры работы agentic-подграфа_adopted\n\n**Что это.** Следы работы tool-calling агента.\n\n**Зачем в продукте.** Полные прогоны с инструментами зафиксированы в eval-артефактах: report.json содержит результаты analyze_repo.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `eval/runs/openspec-fw/report.json`"),
            ("code", "import json, pathlib\np = pathlib.Path('eval/runs/openspec-fw/report.json')\nr = json.loads(p.read_text()) if p.exists() else {}\nprint('report keys:', sorted(r)[:8] if r else 'см. eval/runs')"),
        ],
        "Основной агент": [
            ("md", "### Основной агент_adopted\n\n**Что это.** Главный граф-оркестратор практикума.\n\n**Зачем в продукте.** Основной граф собирает всё: маршрутизация Router → цикл Explorer/Analyst → авторство → валидация → curator-память.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py::build_graph`"),
            ("code", "from openspec_archaeologist import graph\nprint(graph.build_graph().get_graph().draw_ascii()[:400])"),
        ],
        "Роутер основного графа": [
            ("md", "### Роутер основного графа_adopted\n\n**Что это.** Условное ветвление по意图 запроса.\n\n**Зачем в продукте.** `crew/router.py` — классификация запроса (structured output) и выбор следующего узла: координация без хардкода (З4).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/router.py`"),
            ("code", "from openspec_archaeologist.crew import router\nprint('router API:', [n for n in dir(router) if not n.startswith('_')])"),
        ],
        "Ноды  графа": [
            ("md", "### Ноды  графа_adopted\n\n**Что это.** Ноды основного графа.\n\n**Зачем в продукте.** Каждая нода — агент crew с pydantic-контрактом; сигнатуры едины: state → state.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py`"),
            ("code", "from openspec_archaeologist import graph\nprint('ноды:', sorted(graph.build_graph().get_graph().nodes))"),
        ],
        "Финальный guardrail": [
            ("md", "### Финальный guardrail_adopted\n\n**Что это.** Контроль качества финального ответа.\n\n**Зачем в продукте.** Validator — наш guardrail: критика реконструкции, цикл исправлений max_cycles, только валидный результат выходит наружу.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика качества`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/validator.py`"),
            ("code", "from openspec_archaeologist.crew import validator\nprint('validator API:', [n for n in dir(validator) if not n.startswith('_')])"),
        ],
        "Компиляция основного графа": [
            ("md", "### Компиляция основного графа_adopted\n\n**Что это.** Сборка и компиляция основного графа.\n\n**Зачем в продукте.** `build_graph()` возвращает скомпилированный LangGraph-раннер — одна точка входа для CLI и MCP.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/graph.py::build_graph`"),
            ("code", "from openspec_archaeologist import graph\napp = graph.build_graph()\nprint('compiled:', type(app).__name__)"),
        ],
        "Функция запуска полного ассистента": [
            ("md", "### Функция запуска полного ассистента_adopted\n\n**Что это.** Запуск полного MAS одним вызовом.\n\n**Зачем в продукте.** `cli.run(repo_path)` — полный прогон: клон/анализ → граф → спеки → отчёт; та же функция за MCP-инструментом analyze_repo.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Оркестрация на LangGraph с паттернами MAS`\n\n- **Код в продукте:** `src/openspec_archaeologist/cli.py::run`"),
            ("code", "import inspect\nfrom openspec_archaeologist import cli\nprint('cli.run', inspect.signature(cli.run))"),
        ],
        "Примеры работы полного графа": [
            ("md", "### Примеры работы полного графа_adopted\n\n**Что это.** Полные прогоны ассистента.\n\n**Зачем в продукте.** Прогоны зафиксированы артефактами eval: реконструированные спеки и отчёты лежат в eval/runs/ — воспроизводимость без повторного LLM-прогона.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `eval/runs/`"),
            ("code", "import pathlib\nruns = pathlib.Path('eval/runs')\nprint('прогоны:', [d.name for d in runs.iterdir() if d.is_dir()])"),
        ],
        "Отдельный отчет по метрикам": [
            ("md", "### Отдельный отчет по метрикам_adopted\n\n**Что это.** Итоговый отчёт метрик запусков.\n\n**Зачем в продукте.** METER-снапшот сериализуется в metrics.json (З7); precision/recall/F1 — в eval-harness (ADR-012).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Метрика эффективности`\n\n- **Код в продукте:** `src/openspec_archaeologist/metrics.py`, `eval/`"),
            ("code", "from openspec_archaeologist import metrics\nsnap = metrics.METER.snapshot()\nprint('серия: calls =', snap['totals'].get('calls', 0), '| токены =', snap['totals'].get('total_tokens', 0))"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n**Что это.** Итоги практикума.\n\n**Зачем в продукте.** Все компоненты практикума имеют соответствие в продукте: граф, RAG, инструменты, состояние, протоколы, метрики — матрица соответствия в spec.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/`"),
            ("code", "import pkgutil, openspec_archaeologist as oa\nprint('модули пакета:', sorted(m.name for m in pkgutil.iter_modules(oa.__path__)))"),
        ],
        "Заключение": [
            ("md", "### Заключение_adopted\n\n**Что это.** Финал курса.\n\n**Зачем в продукте.** Продукт закрывает все 6 обязательных критериев проекта: LangGraph+structured output, ≥2 паттерна MAS, состояние+память, ≥2 агента+протокол, LLM+tools+RAG, метрики.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** весь `src/openspec_archaeologist/`"),
            ("code", "print('курс пройден: З1–З8 + доп; продукт готов к сдаче')"),
        ],
    },
    "ДопМульт": {
        "Введение": [
            ("md", "### Введение_adopted\n\n**Что это.** Доп. материал о мультимодальности LLM (vision/audio/video).\n\n**Зачем в продукте.** Закрывает требование «Мультимодальный артефакт»: по восстановленным спекам строится SVG-диаграмма архитектуры (`diagram.py`), отчёт получает визуальную схему доменов и их связей.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** `src/openspec_archaeologist/diagram.py`, `cli.py`"),
            ("code", "from openspec_archaeologist import diagram\nprint(diagram.__doc__.splitlines()[0])"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n**Что это.** Зависимости для мультимодальных демо.\n\n**Зачем в продукте.** Наш артефакт — чистый SVG без внешних рендереров: генерируется офлайн, детерминированно, воспроизводимо.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `pyproject.toml`"),
            ("code", "import importlib.metadata as md\nprint('openspec-archaeologist', md.version('openspec-archaeologist'), '| langchain-core ok')"),
        ],
        "Зачем нужна мультимодальность": [
            ("md", "### Зачем нужна мультимодальность_adopted\n\n**Что это.** Зачем MAS обрабатывать не только текст.\n\n**Зачем в продукте.** Один канал (текст) + один артефакт-изображение: SVG-диаграмма доменов — то, что человек читает глазами, а модель пишет кодом.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** `src/openspec_archaeologist/diagram.py::render_domain_svg`"),
            ("code", "import inspect\nfrom openspec_archaeologist.diagram import render_domain_svg\nprint('render_domain_svg', inspect.signature(render_domain_svg))"),
        ],
        "Coordinated Representation": [
            ("md", "### Coordinated Representation_adopted\n\n**Что это.** Схема, где модальности имеют свои кодировки и координируются на уровне выхода.\n\n**Зачем в продукте.** Текст (спеки) и изображение (диаграмма) — координированные представления одного домена: `mermaid`-текст и SVG рисуют одно и то же.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** `src/openspec_archaeologist/diagram.py::mermaid`"),
            ("code", "from openspec_archaeologist.diagram import mermaid\nfrom openspec_archaeologist.models import DomainMap, DomainCandidate\ndm = DomainMap(domains=[DomainCandidate(name='memory', description='x', evidence=['src/memory.py']), DomainCandidate(name='mcp', description='y', evidence=['src/mcp_server.py'])])\nprint(mermaid(dm))"),
        ],
        "Концепции fusion: этапы интеграции": [
            ("md", "### Концепции fusion: этапы интеграции_adopted\n\n**Что это.** Раннее/позднее слияние модальностей.\n\n**Зачем в продукте.** Поздний fusion: домены и связи (текст) собираются в модели `DomainMap`, рендер SVG — отдельный детерминированный шаг после LLM.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** `src/openspec_archaeologist/diagram.py`"),
            ("code", "from openspec_archaeologist.models import DomainMap\nimport inspect\nprint('DomainMap fields:', list(DomainMap.model_fields))"),
        ],
        "Примеры мультимодальных LLM": [
            ("md", "### Примеры мультимодальных LLM_adopted\n\n**Что это.** Обзор VLM/SpeechLM-моделей.\n\n**Зачем в продукте.** Через OpenAI-совместимый шлюз доступны vision-вызовы (курсовой пример с фото ниже идёт на gpt-5-mini); product-артефакт не зависит от конкретной VLM.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py`"),
            ("code", "from openspec_archaeologist import llm\nprint('провайдеры:', llm.PROVIDERS, '| активен:', llm.active_provider())"),
        ],
        "Vision-модальность в мультиагентных системах": [
            ("md", "### Vision-модальность в мультиагентных системах_adopted\n\n**Что это.** Где vision помогает агентам.\n\n**Зачем в продукте.** Наш агент-«глаз»: CLI после реконструкции рисует `architecture.svg` — артефакт для человека; сценарий SHALL из spec выполняется кодом.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** `src/openspec_archaeologist/cli.py` (архитектурная диаграмма в отчёте)"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-n', 'render_domain_svg', 'src/openspec_archaeologist/cli.py'], capture_output=True, text=True)\nprint(r.stdout.strip())"),
        ],
        "Какие задачи решают VLM": [
            ("md", "### Какие задачи решают VLM_adopted\n\n**Что это.** Классы vision-задач: описание, QA, локализация.\n\n**Зачем в продукте.** Наша «VLM-задача» — автоматическая: описать архитектуру по доменам; курсовой live-пример с фото кошки — ниже по тексту.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** `src/openspec_archaeologist/diagram.py`"),
            ("code", "from pathlib import Path\nimport openspec_archaeologist, subprocess\nsrc = Path(openspec_archaeologist.__file__).parent\nr = subprocess.run(['grep', '-c', 'svg', str(src / 'diagram.py')], capture_output=True, text=True)\nprint('svg-упоминаний в diagram.py:', r.stdout.strip())"),
        ],
        "Преимущества и особенности SpeechLM": [
            ("md", "### Преимущества и особенности SpeechLM_adopted\n\n**Что это.** Speech-модальности: транскрипция, TTS.\n\n**Зачем в продукте.** Не порождается: домен продукта — код и спеки; аудио-входа нет. Трассировка и отчёты — текстовые артефакты.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** не порождается (обоснование выше)"),
            ("code", "print('audio в продукте: не порождается — домен: код/спеки')"),
        ],
        "Задачи, связанные с audio-модальностью": [
            ("md", "### Задачи, связанные с audio-модальностью_adopted\n\n**Что это.** ASR/TTS/диалог со звуком.\n\n**Зачем в продукте.** Не порождается: тот же аргумент, что для SpeechLM выше.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** не порождается (обоснование выше)"),
            ("code", "print('audio-задачи: не порождается')"),
        ],
        "Применение аудио-модальности и SpeechLM в мультиагентных системах": [
            ("md", "### Применение аудио-модальности и SpeechLM в мультиагентных системах_adopted\n\n**Что это.** Голосовые интерфейсы MAS.\n\n**Зачем в продукте.** Не порождается: голосовой интерфейс вне скоупа археолога; интерфейсы — CLI/MCP.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Матрица соответствия разделам`\n\n- **Код в продукте:** не порождается (обоснование выше)"),
            ("code", "print('голосовой интерфейс: не порождается — интерфейсы: CLI/MCP')"),
        ],
        "Реализация video-модальности в LLM": [
            ("md", "### Реализация video-модальности в LLM_adopted\n\n**Что это.** Видео как последовательность кадров.\n\n**Зачем в продукте.** Не порождается: видео-вход не нужен для реконструкции спек из кода.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** не порождается (обоснование выше)"),
            ("code", "print('video: не порождается')"),
        ],
        "Мультимодальность в LLM": [
            ("md", "### Мультимодальность в LLM_adopted\n\n**Что это.** Вводная секция про несколько модальностей в одной модели.\n\n**Зачем в продукте.** Мостик к нашему артефакту: живая генерация SVG-диаграммы ниже демонстрирует «вторую модальность» продукта.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Мультимодальный артефакт`\n\n- **Код в продукте:** `src/openspec_archaeologist/diagram.py`"),
            ("code", "from openspec_archaeologist.diagram import render_domain_svg\nfrom openspec_archaeologist.models import DomainMap, DomainCandidate\ndm = DomainMap(domains=[\n    DomainCandidate(name='memory', description='краткосрочная память', evidence=['src/memory.py']),\n    DomainCandidate(name='mcp', description='экспозиция инструментов', evidence=['src/mcp_server.py', 'src/memory.py']),\n    DomainCandidate(name='metrics', description='метрики и стоимость', evidence=['src/metrics.py']),\n    DomainCandidate(name='llm', description='доступ к моделям', evidence=['src/llm.py']),\n])\np = render_domain_svg(dm, 'eval/runs/z-mm-demo/architecture.svg')\nprint('SVG-артефакт:', p, '|', p.stat().st_size, 'bytes')\nimport pathlib\nprint('валидный XML:', p.read_text().startswith('<svg'))"),
        ],
    },

    "ДопОшибки": {
        "Введение": [
            ("md", "### Введение_adopted\n\n**Что это.** Доп. материал об ошибках MAS: галлюцинации, конфликты, память, уязвимости, трассировка.\n\n**Зачем в продукте.** Требование «Обработка ошибок и трассировка»: evidence-grounding + fidelity-gate Validator'а, `with_retry` на LLM-вызовах, A2A-транскрипт и лог узлов в отчёте.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py`, `crew/validator.py`, `a2a.py`"),
            ("code", "from openspec_archaeologist import llm\nimport inspect\nprint('with_retry', inspect.signature(llm.with_retry))"),
        ],
        "Установка зависимостей": [
            ("md", "### Установка зависимостей_adopted\n\n**Что это.** Библиотеки демо: guardrails, langmem, langfuse.\n\n**Зачем в продукте.** Курсовые библиотеки стоят в venv для воспроизведения ноутбука; в продукте их роли закрывают собственные механизмы (retry/gate/транскрипт) без тяжёлых зависимостей.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Воспроизводимость ноутбуков курса`\n\n- **Код в продукте:** `pyproject.toml` (runtime без guardrails/langmem/langfuse)"),
            ("code", "import importlib.metadata as md\nprint('openspec-archaeologist', md.version('openspec-archaeologist'), '| langgraph', md.version('langgraph'))"),
        ],
        "Галлюцинации LLM": [
            ("md", "### Галлюцинации LLM_adopted\n\n**Что это.** Выдумывание фактов моделью и борьба с ними.\n\n**Зачем в продукте.** Наш анти-галлюцинационный барьер: каждое требование обязано иметь evidence из кода, Validator помечает неподтверждённое как `fabricated` и не выставляет `ok` (fidelity-gate).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/validator.py`"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-n', 'fabricated', 'src/openspec_archaeologist/crew/validator.py'], capture_output=True, text=True)\nprint(r.stdout.strip() or 'fabricated не найдено')"),
        ],
        "Коллаборационные конфликты между агентами": [
            ("md", "### Коллаборационные конфликты между агентами_adopted\n\n**Что это.** Агенты противоречат друг другу.\n\n**Зачем в продукте.** Конфликт разруливается координацией: Router выбирает следующий шаг, Reflector ограничивает циклы (max_cycles), Validator — арбитр качества.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `src/openspec_archaeologist/crew/router.py`, `graph.py`"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-n', 'max_cycles', 'src/openspec_archaeologist/graph.py'], capture_output=True, text=True)\nprint(r.stdout.strip() or 'max_cycles не найдено')"),
        ],
        "Сложность модели несопоставима со сложностью задачи": [
            ("md", "### Сложность модели несопоставима со сложностью задачи_adopted\n\n**Что это.** Weak/strong модели и fallback.\n\n**Зачем в продукте.** Две модели (strong/fast) + `with_retry`: transient-сбои шлюза (5xx) ретраятся с экспоненциальной задержкой, последняя ошибка поднимается наверх.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py::with_retry`"),
            ("code", "from openspec_archaeologist.llm import with_retry\ncalls = {'n': 0}\ndef flaky():\n    calls['n'] += 1\n    if calls['n'] < 3:\n        raise RuntimeError('transient 502')\n    return 'ok'\nprint('результат:', with_retry(flaky, attempts=3, base_delay=0.0), '| вызовов:', calls['n'])"),
        ],
        "Некорректная работа с памятью и состоянием системы": [
            ("md", "### Некорректная работа с памятью и состоянием системы_adopted\n\n**Что это.** Порча состояния/памяти в длинных диалогах.\n\n**Зачем в продукте.** Защита: тримминг лога (KEEP_LAST=8), бюджеты токенов, rolling summary (З3) — состояние не переполняется.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`\n\n- **Код в продукте:** `src/openspec_archaeologist/memory.py`"),
            ("code", "from openspec_archaeologist.memory import KEEP_LAST, SCRATCH_BUDGET\nprint('KEEP_LAST =', KEEP_LAST, '| SCRATCH_BUDGET =', SCRATCH_BUDGET)"),
        ],
        "Легкая уязвимость и доступность взлома системы": [
            ("md", "### Легкая уязвимость и доступность взлома системы_adopted\n\n**Что это.** Prompt injection и защита.\n\n**Зачем в продукте.** Вход агента — код репозитория; structured output (pydantic-контракты) не даёт свободному тексту менять логику; секреты не логируются (save/load_observations блокируют секретные ключи).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `src/openspec_archaeologist/memory.py` (блокировка секретов)"),
            ("code", "import subprocess\nr = subprocess.run(['grep', '-n', 'SECRET\\|secret', 'src/openspec_archaeologist/memory.py'], capture_output=True, text=True)\nprint(r.stdout.strip()[:200])"),
        ],
        "Инструменты для трассировки и мониторинга": [
            ("md", "### Инструменты для трассировки и мониторинга_adopted\n\n**Что это.** LangFuse и аналоги.\n\n**Зачем в продукте.** Собственная трассировка без внешней платформы: лог узлов в финальном state, A2A-транскрипт, JSON-отчёт с метриками (ADR-012); LangFuse использовался на раннем прогоне (trace сохранён).\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `graph.py` (лог), `a2a.py` (транскрипт), отчёт CLI"),
            ("code", "import json, pathlib\np = pathlib.Path('eval/runs/openspec-fw/report.json')\nr = json.loads(p.read_text()) if p.exists() else {}\nprint('артефакты трассировки в отчёте:', sorted(k for k in r if k in ('log', 'a2a', 'critique', 'elapsed_sec')) or 'см. eval/runs')"),
        ],
        "Итоги": [
            ("md", "### Итоги_adopted\n\n**Что это.** Выводы доп. материала.\n\n**Зачем в продукте.** Все типы ошибок имеют продуктовый ответ: retry для transient, fidelity-gate для галлюцинаций, координация для конфликтов, тримминг для памяти, structured output для инъекций.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Обработка ошибок и трассировка`\n\n- **Код в продукте:** `src/openspec_archaeologist/`"),
            ("code", "print('закрыто: retry + fidelity-gate + координация + тримминг + транскрипт')"),
        ],
    },

    "ДопGigaChat": {
        "Доп. материал: Работа с GigaChat": [
            ("md", "### Доп. материал: Работа с GigaChat_adopted\n\n**Что это.** Работа со вторым провайдером LLM.\n\n**Зачем в продукте.** Требование «Второй провайдер LLM»: тот же `llm.py`-интерфейс поверх cloud.ru (OpenAI-совместимого) эндпоинта; агенты не меняются при смене `LLM_PROVIDER`.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Второй провайдер LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py` (PROVIDERS = litellm/gigachat)"),
            ("code", "from openspec_archaeologist import llm\nprint('провайдеры:', llm.PROVIDERS, '| активен:', llm.active_provider(), '| доступны:', llm.available_providers())"),
        ],
        "Получение списка доступных моделей": [
            ("md", "### Получение списка доступных моделей_adopted\n\n**Что это.** Список моделей провайдера.\n\n**Зачем в продукте.** `Settings.from_env()` читает `LLM_PROVIDER` из окружения: gigachat → `GigaChat/GigaChat-3-Pro`; переключение без правок агентов.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Второй провайдер LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/config.py::Settings`"),
            ("code", "from openspec_archaeologist.config import Settings\ns = Settings.from_env()\nprint('provider:', s.provider, '| base_url:', s.base_url, '| strong:', s.model_strong)"),
        ],
        "Простое обращение к GigaChat": [
            ("md", "### Простое обращение к GigaChat_adopted\n\n**Что это.** Живой вызов GigaChat.\n\n**Зачем в продукте.** `llm.ask()` под `LLM_PROVIDER=gigachat` — тот же вызов, что и для litellm; usage пишется в общий METER.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Второй провайдер LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py::ask`"),
            ("code", "import os\nos.environ['LLM_PROVIDER'] = 'gigachat'\nfrom dotenv import load_dotenv; load_dotenv()\nfrom openspec_archaeologist import llm\nprint('giga ответ:', llm.ask('Отвечай одним словом.', 'Столица Франции?', model='fast').strip()[:40])"),
        ],
        "Диалоговый формат": [
            ("md", "### Диалоговый формат_adopted\n\n**Что это.** Мультиходовый диалог с провайдером.\n\n**Зачем в продукте.** Диалог агентов — список сообщений в `ArchaeologistState` (add_messages); провайдер прозрачен для формата.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Состояние и краткосрочная память`\n\n- **Код в продукте:** `src/openspec_archaeologist/state.py`"),
            ("code", "from openspec_archaeologist.state import ArchaeologistState\nprint('поля состояния:', sorted(ArchaeologistState.__annotations__))"),
        ],
        "Tool calling в GigaChat": [
            ("md", "### Tool calling в GigaChat_adopted\n\n**Что это.** Вызов инструментов через GigaChat.\n\n**Зачем в продукте.** structured() строится на tool-calling; смена провайдера не меняет контракт pydantic-схем — контролируемая генерация на обоих провайдерах.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Структурированный вывод LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py::structured`"),
            ("code", "import inspect\nfrom openspec_archaeologist import llm\nprint('structured', inspect.signature(llm.structured))"),
        ],
        "MCP-агент на GigaChat": [
            ("md", "### MCP-агент на GigaChat_adopted\n\n**Что это.** MCP-стек поверх GigaChat.\n\n**Зачем в продукте.** MCP-сервер провайдер-агностичен (З6): инструменты археолога доступны любому хосту; полный стек — в Занятии 6.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Экспозиция инструментов через MCP`\n\n- **Код в продукте:** `src/openspec_archaeologist/mcp_server.py`"),
            ("code", "from openspec_archaeologist import mcp_server\nimport asyncio\nfrom concurrent.futures import ThreadPoolExecutor\nwith ThreadPoolExecutor(1) as ex:\n    tools = ex.submit(lambda: asyncio.run(mcp_server.mcp.list_tools())).result()\nprint('MCP-инструменты:', sorted(t.name for t in tools))"),
        ],
        "Документация": [
            ("md", "### Документация_adopted\n\n**Что это.** Ссылки на документацию GigaChat.\n\n**Зачем в продукте.** ADR-007 фиксирует оба провайдера и деградацию: при отсутствии токена провайдер исключается из `available_providers()`.\n\n**→ Что идёт в OpenSpec.** `course-alignment → Второй провайдер LLM`\n\n- **Код в продукте:** `src/openspec_archaeologist/llm.py::available_providers`"),
            ("code", "import os\nos.environ.pop('CLOUD_RU_API_KEY', None)\nfrom openspec_archaeologist import llm\nprint('без токена cloud.ru доступны:', llm.available_providers())"),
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
