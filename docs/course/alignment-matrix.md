# Матрица: ноутбуки курса → итоговый проект (openspec-archaeologist)

**Дата:** 2026-11-20 · **Статус:** рабочий документ (основа для OpenSpec-change)

> **Переиспользование кода:** подробная построчная матрица «ноутбук → раздел → блок `_adopted` → файл продукта» — в [`reuse-matrix.md`](reuse-matrix.md) (авто-генерация `notebooks/build_reuse_matrix.py`, страж — `tests/test_reuse_matrix.py`).
**Проект:** `/home/kap/.openclaw/workspace/projects/openspec-archaeologist/`
**Материалы:** все 13 ноутбуков скачаны (`results/day2/`, `results/materials/`), разделы извлечены (`notes/notebooks_dump/`, `notes/notebooks_dump2/`).

Обозначения: **З** — занятие, **Доп** — дополнительный материал.
Колонка «Критерий» — какой из 6 обязательных критериев курса закрывает раздел.

---

## Занятие 1. Базовые механизмы агентной архитектуры

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Как работают LLM / API OpenAI | `llm.py` — обёртка `ChatOpenAI` (OpenAI-совместимый `litellm.standard-data.ru`) | Стандартный chat.completions; даёт стриминг/usage «бесплатно» | 1 |
| Диалоговый режим | `state.py::messages` (`Annotated[list, add_messages]`) | История реплик в состоянии графа — требование для рефлексии | 3 |
| Структурированная генерация | `llm.structured(schema=…)` + все схемы в `models.py` | `with_structured_output` (tool_choice) — вместо парсинга JSON | 1 |
| Контролируемая генерация | `RepoAnalysis/DomainMap/SpecDraft/Critique` (pydantic) | Валидация формы ответа LLM; брак отсекается сразу | 1 |

**Код:** `src/openspec_archaeologist/llm.py`, `models.py`, `config.py`.
**Требование:** `The pipeline SHALL obtain every agent output as a validated pydantic object (no free-text parsing).`

## Занятие 2. Архитектурные паттерны MAS

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| LangGraph: State/Nodes/Edges | `state.py::ArchaeologistState`, `graph.py` | Граф — «скелет» крю; каналы состояния = связь узлов | 1 |
| Генератор запроса (Query generator) | `crew/analyst.py` (извлечение доменов из карты кода) | Преобразование «сырья» (CodeMap) в структурированный запрос-план | 1 |
| **Router** | `crew/router.py::route` | Выбор ветки: к генерации или сразу к сборке | **2** |
| **Reflector** | `crew/router.py::reflect` + `crew/validator.py` | Цикл «критика→ревизия» до `ok` или лимита | **2** |
| Chain-of-thought-запрос | промпты Analyst/SpecAuthor (пошаговые инструкции) | CoT повышает качество доменов/требований | 1 |
| HITL | опц. узел подтверждения доменов человеком (план) | Может пригодиться при защите; не обязателен | 2 |
| Self-consistency | опц.: N прогонов Analyst + мажоритарный выбор доменов | Повышает стабильность разложения | adv |
| Guardrails (фильтр) | `crew/validator.py` (fidelity/coverage, kinds=malformed/contradiction) | Отсекает невалидные/выдуманные спеки | adv |

**Код:** `graph.py`, `crew/router.py`, `crew/analyst.py`, `crew/validator.py`.
**Требование:** `The graph SHALL implement at least two MAS patterns; Router and Reflector SHALL be explicit conditional edges.`

## Занятие 3. Память и управление состоянием

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Для чего нужна память в MAS | обоснование: сохранять контекст репозитория между узлами/сессиями | Мотивация памяти — в design.md | 3 |
| Trimming messages | `state.py::scratch` + обрезка истории перед вызовом LLM | Экономия токенов на больших репо | **3** |
| Trimming by tokens | то же, лимит в токенах (`tiktoken`, см. З7) | Точнее, чем по числу сообщений | 3 |
| Messages summarization | сводка исследования в `scratch` (rolling summary) | Дешёвая долговременная память без внешней БД | 3 |
| Управление долгосрочной памятью | `memory/` персон (файлы: projects/lesson/bitter_lessons) | Переносимость между сессиями (идея crew_template) | 3 |
| State через LangGraph | `ArchaeologistState` (TypedDict, каналы) | Единый источник правды по ходу графа | 3 |

**Код:** `state.py`, `tools.py` (обрезка), `memory/`.
**Требование:** `The project SHALL manage short-term memory via trimming/summarization AND long-term memory via a file store.`

## Занятие 4. Протоколы взаимодействия. Координация агентов

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| KQML / ANP / ACP | идеи протоколов → `a2a.py` (конверт: sender/receiver/performative/state) | Модель сообщений и жизненного цикла задачи | **4** |
| **A2A Protocol** | `a2a.py::A2ATask` (submitted→working→input-required→completed) | SpecAuthor ↔ Validator по протоколу | **4** |
| FIPA-ACL | альтернативная нотация конверта (ACL-сообщения между графами) | Есть в З8; выберем A2A как основной, ACL — как представление | 4 |
| Роли агентов | `agents/*.md` + `crew/*` (5 персон) | Разделение ответственности | 4 |
| Способы определения ролей | системные промпты (`SYSTEM` в каждом `crew/*.py`) | Роль = промпт + инструменты | 4 |
| Доступ к инструментам по роли | роли получают свой набор tools | Изоляция возможностей | 5 |
| Централизованная координация | Router (центр решает ветку) | Простая и предсказуемая | 4 |
| Децентрализованная координация | A2A (агенты обмениваются напрямую) | Смешанная модель — сильнее | 4 |
| Риски и проблемы | раздел «Ограничения» в README | Честное описание рисков | — |

**Код:** `a2a.py`, `agents/`.
**Требование:** `Agents SHALL exchange typed messages over a protocol (A2A) with an explicit task lifecycle.`

## Занятие 5. Управление инструментами и RAG

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Инструменты для LLM / общая схема | `tools.py` (analyze_repo, read_file, list_tree, search_code, search_docs) | Tool-calling для доступа к фактам репо | **5** |
| Вызов LLM с инструментом | `llm.py` (bind tools / structured) | Один tool в вызове | 5 |
| **Multi-tool call** | `crew/spec_author.py` использует RAG+схемы в одном шаге | ≥2 tools в вызове — явное требование | **5** |
| Паттерн Tool executor (multi-turn) | цикл Reflector + RAG-запросы | Многошаговый вызов инструментов | 5 |
| Представление инструментов в LLM | JSON-схемы функций в промптах | Как описывать tools модели | 5 |
| Общая идея Retrieval / RAG | `tools.py::CodeIndex` (эмбеддинги + cosine) | RAG по исходникам репо | **5, adv** |
| Векторные базы данных | простейший локальный индекс (numpy); опц. ChromaDB | Достаточно и без тяжёлой БД; Chroma как опция | adv |
| RAG как инструмент | `search_code(query)` как tool | Retrieval вызывается моделью | 5 |
| LLM как RL-агент (доп) | концепция: агент выбирает действия; у нас — router/tool выбор | Обоснование выбора действий | adv |
| Пример ChromaDB (доп) | опц. реализация `search_code` на Chroma | Альтернатива индексу | adv |

**Код:** `tools.py`, `crew/spec_author.py`.
**Требование:** `At least one LLM step SHALL call ≥2 tools in a single turn (RAG + filesystem).`

## Занятие 6. Реализация агента на MCP

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Что такое MCP | `mcp_server.py` + `mcp_client.py` (stdio, JSON-RPC) | Отдать инструменты крю любому MCP-хосту | adv |
| MCP-сервер | FastMCP: файловые инструменты + `run_analysis`/`search_code`/`read_report` + ресурс `openspec://last-report` (ADR-016) | Стандартный протокол + фасад продукта | adv |
| MCP-клиент (ручной/OpenAI/локальный) | CLI `--call`/`--run`; `MCPToolRuntime` tool-loop | Показать «stepwise» и агентный цикл | adv |
| MCP tool → OpenAI tool | `mcp_tool_to_openai_chat_tool(s)` | Совместимость схем | adv |
| Несколько MCP-серверов | `MultiServerClient` (агрегация, префикс при коллизии), `--extra-mcp` | Плагинность источников | adv |
| Postgre как MCP-ресурс (пример) | `mcp_memory_server` (память как сервис) + `long_term_memory` | Перенос идеи «внешний сервис» | adv |

**Код:** `mcp_server.py`, `mcp_client.py`, `mcp_memory_server.py`, `memory.py`, `cli.py`.
**Требования:** `The tools SHALL be exposed over an MCP server so external hosts can drive the crew.` + `mcp-runtime` (полный цикл/RAG/ресурс, динамический рантайм, память-сервис).

## Занятие 6 (D). A2A поверх MCP — агент как отдельный сервис

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Межпроцессная координация | `mcp_validator_server.py` (`validate_critique`); `A2A_TRANSPORT=inproc|mcp` (ADR-017) | Настоящая A2A-композиция | adv |
| Надёжность | graceful-фолбэк на in-process судью; `VALIDATOR_DETERMINISTIC=1` (no-LLM) | Деградация без падения | adv |

**Код:** `mcp_validator_server.py`, `crew/validator.py` (`judge`/`heuristic_critique`, транспорт).
**Требование:** `mcp-a2a-transport` — `A2A_TRANSPORT=inproc|mcp` с фолбэком.

## Занятие 7. Метрики эффективности и оценка системы

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Количество токенов и стоимость | `eval/` — учёт токенов через `tiktoken` + цена | Эффективность в деньгах | **6** |
| Токены в reasoning-моделях | учитываем thinking-токены | Честная стоимость | 6 |
| Подсчёт токенов и цены агента | отчёт `report.json.metrics` | Воспроизводимость | 6 |
| Проведение экспериментов | `eval/runs/*` (3 прогона) | Сравнение конфигураций | 6 |
| Reward (score) | fidelity/coverage из Validator | Автоматическая награда | 6 |
| LLM-as-a-judge | `eval/harness.py` (эмбеддинг-матчинг + judge) | Оценка качества без эталона | **6** |
| Success/Error rate | структурная валидность (`openspec validate`) + `ok` | Метрика ошибок | 6 |
| SbS / WR / Elo | опц.: сравнить 2 конфигурации промптов | Сравнительная оценка | adv |
| Прочие метрики (обучение/SRE/безопасность/продукт) | раздел в design.md, применимость | Полнота картины | — |
| Метрики качества MAS | свод в `eval/README.md` | Итоговая оценка | 6 |

**Код:** `eval/harness.py`, `eval/runs/*`.
**Требование:** `The project SHALL report ≥1 efficiency metric (tokens/cost/time) and ≥1 quality metric (fidelity/precision/recall).`

## Занятие 8. Практикум по разработке MAS

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Архитектура MAS | общая схема крю (5 персон + Router/Reflector) | Эталон сборки | 1–6 |
| Гиперпараметры | `config.py` (модели, temperature, лимиты) | Единая точка настроек | — |
| Вспомогательные функции для метрик | `eval/` | Переиспользуем | 6 |
| Обёртки над LLM и embeddings | `llm.py` + `tools.CodeIndex` | Унификация провайдера | 1 |
| **ACL-сообщения между графами** | `a2a.py` (ACL-конверт) | Межграфовое взаимодействие | **4** |
| RAG-подграф | RAG-узел (`tools` + spec_author) | Подграф поиска | 5 |
| Tool-calling подграф | подграфы инструментов | Agentic-подграф | 5 |
| SQLite/инструменты для подграфа | заменено файловыми инструментами | Обоснование: артефакты — файлы | — |
| Роутер основного графа | `crew/router.py` | Основной роутер | 2 |
| Финальный guardrail | `crew/validator.py` + `openspec validate` | Контроль качества на выходе | adv |
| Запуск MAS / отчёт по метрикам | `cli.py` + `report.json` | Итоговый прогон | 6 |

**Код:** `cli.py`, `graph.py`, весь `crew/`.
**Требование:** `The system SHALL run end-to-end from a repo path to a validated openspec/ with a metrics report.`

## Доп. материал: Мультимодальность

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Зачем нужна мультимодальность | обоснование в design.md | Мотивация | — |
| Joint/Coordinated representation, fusion | концепция → способ объединения кода+README+диаграмм | Теория объединения модальностей | adv |
| Vision (VLM) | узел «диаграмма архитектуры»: по спекам генерируем схему (PNG/Mermaid) | Наглядный артефакт; VLM читает схемы из README | **adv (мультимодальность)** |
| Задачи VLM в MAS | описание в design.md | Применимость | adv |
| Audio (SpeechLM) | опц.: TTS-озвучка резюме отчёта (как «storytime») | Демонстрация audio-модальности | adv |
| Video (обзор) | не применяем (обосновать) | Out-of-scope | — |

**Код (новый):** `crew/multimodal.py` (генерация диаграммы) — план.
**Требование:** `The project SHALL include a multimodal artifact (architecture diagram from the reconstructed specs).`

## Доп. материал: Обработка ошибок в MAS

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Галлюцинации LLM | Validator (fidelity) + «evidence» в требованиях | Требование к опоре на код | **6, adv** |
| Коллаборационные конфликты | Reflector-цикл + лимит `max_cycles` | Разрешение несогласия автор↔критик | 2 |
| Сложность модели ≠ сложность задачи | `MODEL_STRONG`/`MODEL_FAST` (маршрутизация по шагам) | Экономия и качество | — |
| Некорректная работа с памятью/состоянием | trimming + валидация состояния | Защита от раздувания контекста | 3 |
| Уязвимость/взлом | `secrets` (ключ вне репо), `.gitignore`, валидация путей | Безопасность | — |
| Трассировка и мониторинг | `log[]` + A2A-транскрипт + `report.json` | Наблюдаемость | **adv** |

**Код:** `crew/validator.py`, `graph.py`, `a2a.py`, `cli.py`.
**Требование:** `The pipeline SHALL guard against hallucinated requirements (evidence + fidelity gate) and keep a traceable log/A2A transcript.`

## Доп. материал: Работа с GigaChat

| Раздел | Как у нас | Обоснование | Критерий |
|---|---|---|---|
| Получение токена / модели | отдельный адаптер провайдера | Демонстрация переносимости (не только OpenAI-совместимый) | adv |
| Простое обращение / диалог | `llm.py` — провайдер-опция `GigaChat` | Второй провайдер | adv |
| Tool calling в GigaChat | те же tools через адаптер | Совместимость инструментов | adv |
| MCP-агент на GigaChat | MCP-сервер + GigaChat-клиент | Полный стек на GigaChat | adv |

**Код (новый):** `llm.py` — ветка `provider="gigachat"`; план.
**Требование:** `The LLM layer SHALL support a second provider (GigaChat) behind the same interface.`

---

## Сводка соответствия критериям курса
| # | Критерий | Разделы-источники |
|---|---|---|
| 1 | LangGraph + контролируемая генерация | З1, З2, З8 |
| 2 | ≥2 паттерна MAS | З2 (Router/Reflector), З8 |
| 3 | Состояние + краткосрочная память | З3 |
| 4 | ≥2 агента + протокол | З4, З8 (ACL) |
| 5 | ≥1 LLM-вызов с ≥2 tools | З5 |
| 6 | ≥1 метрика эффективности + ≥1 качества | З7 |
| adv | RAG / MCP / мультимодальность / долгосрочная память / обработка ошибок | З5, З6, Доп×3 |

## Что нужно добавить в проект (по итогам матрицы)
1. Учёт токенов/стоимости (`tiktoken`) в `eval/` — из З7.
2. Мультимодальный узел (диаграмма архитектуры) — из Доп. Мультимодальность.
3. Второй провайдер GigaChat в `llm.py` — из Доп. GigaChat.
4. Явный блок «обработка ошибок/трассировка» (лог + A2A уже есть; добавить retry/валидацию) — из Доп. Обработка ошибок.
5. MCP-сервер (задел из sdd-trainer) — из З6. ✅ Реализовано: сервер-фасад + клиент-рантайм + память-сервис (ADR-016) и A2A поверх MCP (ADR-017).

## Далее
- Оформить эту матрицу как **OpenSpec-change** `openspec/changes/add-course-alignment/` (proposal + specs + design + tasks).
- Адаптировать и **прогнать ноутбуки** (фаза 3).
