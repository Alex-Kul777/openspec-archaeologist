# Что несём в продукт — по уникальным символам

По одной строке на **уникальный** символ продукта (первый блок-источник). Всего: **70** (из 200 блоков курса). Дубли, «инфра» и чистые концепты исключены — это аудит, а не продукт.

| № источника | Раздел (блок) | Что делает в продукте | Символ продукта (строка) | Ещё ссылок |
|---|---|---|---|---|
| 1.3 | Инструктивная LLM | Каждая персона (Analyst/SpecAuthor/…) задаёт строгую роль, чтобы извлекать структуру, а не рассуждать свободно. | `src/openspec_archaeologist/llm.py::structured:145` | 3 |
| 1.4 | API Open AI | Один OpenAI-совместимый интерфейс с парами моделей (`strong`/`fast`); провайдер выбирается переменной `LLM_PROVIDER` —… | `src/openspec_archaeologist/config.py::Settings:29` | — |
| 1.4 | API Open AI | Один OpenAI-совместимый интерфейс с парами моделей (`strong`/`fast`); провайдер выбирается переменной `LLM_PROVIDER` —… | `src/openspec_archaeologist/config.py::Settings.from_env` | — |
| 1.4 | API Open AI | Один OpenAI-совместимый интерфейс с парами моделей (`strong`/`fast`); провайдер выбирается переменной `LLM_PROVIDER` —… | `src/openspec_archaeologist/llm.py::available_providers:34` | 1 |
| 1.5 | Диалоговый режим | История живёт в состоянии графа — канал `messages` (`Annotated[list, add_messages]`), а не в списке внутри ячейки; это… | `src/openspec_archaeologist/state.py::ArchaeologistState:17` | 1 |
| 1.5 | Диалоговый режим | История живёт в состоянии графа — канал `messages` (`Annotated[list, add_messages]`), а не в списке внутри ячейки; это… | `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | 1 |
| 1.6 | Как работают LLM | Минимальный текстовый вызов спрятан за `llm.ask(system, user)`; рабочий путь крю — `llm.structured(...)` с pydantic-схе… | `src/openspec_archaeologist/llm.py::ask:135` | 3 |
| 1.8 | Структурированная генерация LLM | Это фундамент: все схемы собраны в `src/openspec_archaeologist/models.py` и валидируются pydantic, поэтому брак LLM отс… | `src/openspec_archaeologist/models.py::DomainCandidate:46` | 3 |
| 10.29 | Функция запуска полного ассистента | `cli.run(repo_path)` — полный прогон: клон/анализ → граф → спеки → отчёт; та же функция за MCP-инструментом analyze_rep… | `src/openspec_archaeologist/cli.py::run` | — |
| 10.6 | Обертки над LLM и embeddings | `src/openspec_archaeologist/llm.py` — один клиент на два провайдера (litellm/gigachat) с structured output; embeddings… | `src/openspec_archaeologist/llm.py::PROVIDERS:26` | — |
| 10.9 | Разбиение документов на чанки | CodeIndex режет файлы на чанки по ~60 строк с путями и номерами строк — чанк атомарен для поиска. | `src/openspec_archaeologist/tools.py::CodeIndex.build` | — |
| 11.3 | Зачем нужна мультимодальность | Один канал (текст) + один артефакт-изображение: SVG-диаграмма доменов — то, что человек читает глазами, а модель пишет… | `src/openspec_archaeologist/diagram.py::render_domain_svg:47` | — |
| 11.4 | Coordinated Representation | Текст (спеки) и изображение (диаграмма) — координированные представления одного домена: `mermaid`-текст и SVG рисуют од… | `src/openspec_archaeologist/diagram.py::mermaid:37` | — |
| 11.5 | Концепции fusion: этапы интеграции | Поздний fusion: домены и связи (текст) собираются в модели `DomainMap`, рендер SVG — отдельный детерминированный шаг по… | `src/openspec_archaeologist/models.py::DomainMap.model_fields` | — |
| 13.1 | Введение | Требование «Обработка ошибок и трассировка»: evidence-grounding + fidelity-gate Validator'а, `with_retry` на LLM-вызова… | `src/openspec_archaeologist/llm.py::with_retry:92` | — |
| 13.6 | Некорректная работа с памятью и состоянием системы | Защита: тримминг лога (KEEP_LAST=8), бюджеты токенов, rolling summary (З3) — состояние не переполняется. | `src/openspec_archaeologist/memory.py::KEEP_LAST:21` | — |
| 13.6 | Некорректная работа с памятью и состоянием системы | Защита: тримминг лога (KEEP_LAST=8), бюджеты токенов, rolling summary (З3) — состояние не переполняется. | `src/openspec_archaeologist/memory.py::SCRATCH_BUDGET:24` | — |
| 2.1 | Введение | Наш граф реализует минимум два паттерна — Router и Reflector — как условные ребра `src/openspec_archaeologist/graph.py`. | `src/openspec_archaeologist/graph.py::build_graph:19` | — |
| 2.10 | Роутер (Router) | Если домены найдены — идём в `spec_author`, иначе сразу в `curator`. Это **паттерн №1** из критерия курса 2. | `src/openspec_archaeologist/crew/router.py::route:13` | — |
| 2.12 | Рефлектор (Reflector) | Если Validator вернул `ok=false` и бюджет циклов не исчерпан — возврат к SpecAuthor. Это **паттерн №2** критерия 2. | `src/openspec_archaeologist/crew/router.py::reflect:21` | — |
| 2.12 | Рефлектор (Reflector) | Если Validator вернул `ok=false` и бюджет циклов не исчерпан — возврат к SpecAuthor. Это **паттерн №2** критерия 2. | `src/openspec_archaeologist/models.py::Critique:124` | 1 |
| 2.15 | Фильтр (Guardrails) | Validator считает fidelity/coverage и помечает `fabricated`/`contradiction`; плюс машинная проверка формы — `openspec v… | `src/openspec_archaeologist/models.py::CritiqueIssue:113` | — |
| 2.9 | Генератор запроса (Query generator) | Analyst превращает карту кода в плановое разложение на домены (DomainMap). | `src/openspec_archaeologist/models.py::DomainMap:56` | 3 |
| 3.11 | Основные виды памяти | Краткосрочная — `messages` c редьюсером `add_messages`; долгосрочная — файлы `memory/*.md`. | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27` | 1 |
| 3.12 | Особенности управления состоянием | Каждый узел (например Explorer) возвращает только свои каналы — LangGraph сливает их в состояние. | `src/openspec_archaeologist/crew/explorer.py::explore:30` | — |
| 3.17 | Дополнительные материалы | Соответствие доп. материалам фиксируется отдельными требованиями change (GigaChat, ошибки, мультимодальность). | `src/openspec_archaeologist/memory.py::MEMORY_DIR.resolve` | — |
| 3.3 | Для чего нужна память в MAS | Долгосрочная память: наблюдения о разобранных репозиториях переживают сессию — следующий разбор того же репо начинается… | `src/openspec_archaeologist/memory.py::save_observation:81` | — |
| 3.3 | Для чего нужна память в MAS | Долгосрочная память: наблюдения о разобранных репозиториях переживают сессию — следующий разбор того же репо начинается… | `src/openspec_archaeologist/memory.py::load_observations:99` | — |
| 3.4 | Какой должна быть память в мультиагентных системах | `scratch` ограничен бюджетом токенов — память не растёт бесконтрольно. | `src/openspec_archaeologist/memory.py::rolling_summary:55` | — |
| 3.4 | Какой должна быть память в мультиагентных системах | `scratch` ограничен бюджетом токенов — память не растёт бесконтрольно. | `src/openspec_archaeologist/memory.py::approx_tokens:42` | 2 |
| 3.6 | Trimming messages | `trim_messages` — тот же приём для канала `messages` графа. | `src/openspec_archaeologist/memory.py::trim_messages:37` | — |
| 3.7 | Trimming by tokens | `trim_by_tokens` + дешёвая оценка `approx_tokens` (~4 символа/токен, без токенизатора) — тот же принцип держит `scratch… | `src/openspec_archaeologist/memory.py::trim_by_tokens:47` | — |
| 3.9 | Управление краткосрочной памятью | Узел Validator держит `log` ограниченным (`trim_log`), а в промпты идёт `scratch`, не весь лог. | `src/openspec_archaeologist/memory.py::trim_log:32` | — |
| 4.11 | Риски и потенциальные проблемы | Митигируется строгим Validator'ом (ok только при fidelity≥0.8 без fabricated), бюджетом циклов и A2A-состоянием failed. | `src/openspec_archaeologist/crew/validator.py::SYSTEM:18` | — |
| 4.3 | KQML (Knowledge Query and Manipulation Language) | KQML как таковой не порождается: взят его принцип — перформативы сообщений (request/inform/critique/revise/done). | `src/openspec_archaeologist/a2a.py::A2AMessage.performative` | — |
| 4.3 | KQML (Knowledge Query and Manipulation Language) | KQML как таковой не порождается: взят его принцип — перформативы сообщений (request/inform/critique/revise/done). | `src/openspec_archaeologist/a2a.py::A2AMessage:22` | — |
| 4.3 | KQML (Knowledge Query and Manipulation Language) | KQML как таковой не порождается: взят его принцип — перформативы сообщений (request/inform/critique/revise/done). | `src/openspec_archaeologist/a2a.py::A2AMessage.__dataclass_fields__` | — |
| 4.3 | KQML (Knowledge Query and Manipulation Language) | KQML как таковой не порождается: взят его принцип — перформативы сообщений (request/inform/critique/revise/done). | `src/openspec_archaeologist/a2a.py::A2AMessage.__doc__` | — |
| 4.5 | Протоколы взаимодействия агентов | В продукте реализован A2A-подмножество: конверты + жизненный цикл задачи. | `src/openspec_archaeologist/a2a.py::A2ATask:45` | 2 |
| 4.7 | 1. Системные инструкции (промпты) | Каждая LLM-персона имеет строгий SYSTEM с форматом выхода (structured output). | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | — |
| 5.16 | Преимущества протоколов при создании мультиагентных систем | Весь обмен — transcript задач: можно аудитить каждый шаг; транспорт in-process заменяется HTTP без изменения агентов. | `src/openspec_archaeologist/a2a.py::A2ATask.transcript` | — |
| 6.4 | Пример работы ChromaDB | ChromaDB не порождается: тот же паттерн chunk→embed→top-k реализован in-memory в `CodeIndex` (ADR-010). | `src/openspec_archaeologist/tools.py::CodeIndex:122` | 2 |
| 7.13 | Общая идея Retrieval | Косинусная близость эмбеддингов запроса и чанков кода (`text-embedding-3-small`). | `src/openspec_archaeologist/tools.py::CodeIndex.search` | — |
| 7.18 | Итоги | Критерий 5 закрыт: LLM-узлы используют ≥2 инструмента, включая RAG-поиск по коду. | `src/openspec_archaeologist/tools.py::CodeIndex.__name__` | — |
| 7.3 | Общая схема работы инструментов | Узлы крю вызывают инструменты и вкладывают результаты в промпт LLM (grounding). | `src/openspec_archaeologist/tools.py::analyze_repo:43` | — |
| 7.4 | Инструменты Open AI в Python | Вместо свободного function-calling — pydantic-схемы: каждый LLM-шаг возвращает валидированный объект. | `src/openspec_archaeologist/llm.py::active_provider:29` | 1 |
| 7.9 | Представление инструментов в LLM | Контракты заданы docstrings + pydantic-моделями (`RepoAnalysis`, `DomainMap`, `Critique`) — LLM получает типизированный… | `src/openspec_archaeologist/models.py::RepoAnalysis:18` | — |
| 7.9 | Представление инструментов в LLM | Контракты заданы docstrings + pydantic-моделями (`RepoAnalysis`, `DomainMap`, `Critique`) — LLM получает типизированный… | `src/openspec_archaeologist/models.py::RepoAnalysis.model_fields` | — |
| 8.3 | Что такое MCP | Инструменты крю экспонированы внешним хостам через FastMCP-сервер (stdio-транспорт). | `src/openspec_archaeologist/mcp_server.py::mcp:19` | 1 |
| 8.3 | Что такое MCP | Инструменты крю экспонированы внешним хостам через FastMCP-сервер (stdio-транспорт). | `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` | — |
| 8.3 | Что такое MCP | Инструменты крю экспонированы внешним хостам через FastMCP-сервер (stdio-транспорт). | `src/openspec_archaeologist/mcp_server.py::mcp.name` | — |
| 8.6 | Загружаем таблицу | Таблицы не порождаются; аналог «данных» — дерево файлов репозитория. | `src/openspec_archaeologist/tools.py::list_tree:106` | — |
| 8.9 | Мини-клиент БД | Клиент — любой MCP-хост; в процессе тоже можно вызывать инструменты сервера. | `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` | — |
| 9.10 | Пример: автоматическая награда (симуляция) | Дешёвая метрика для регрессионных прогонов: детерминированная, работает офлайн. | `src/openspec_archaeologist/metrics.py::reward_simulation:169` | 1 |
| 9.11 | Пример: награда через LLM-as-a-judge | `JudgeVerdict` (pydantic): score 0..1 + rationale — контролируемая генерация для оценки. | `src/openspec_archaeologist/metrics.py::llm_judge_reward:189` | 1 |
| 9.12 | Reward (score) | Два способа: `reward_simulation` (Jaccard-пересечение токенов, без LLM) и `llm_judge_reward` (LLM-as-a-judge со structu… | `src/openspec_archaeologist/metrics.py::reward_simulation/llm_judge_reward` | — |
| 9.13 | Пример: автоматический Error Rate (ER) | try/except вокруг каждого вызова — паттерн устойчивости; упавший вызов = False в серии. | `src/openspec_archaeologist/metrics.py::error_rate:160` | 1 |
| 9.14 | Success/Error rate | `success_rate`/`error_rate` считают долю по списку исходов — базовая health-метрика пайплайна. | `src/openspec_archaeologist/metrics.py::success_rate/error_rate` | — |
| 9.14 | Success/Error rate | `success_rate`/`error_rate` считают долю по списку исходов — базовая health-метрика пайплайна. | `src/openspec_archaeologist/metrics.py::success_rate:155` | — |
| 9.15 | Пример: SbS-оценка через LLM-as-a-judge | `SbSVerdict`: winner A|B|TIE + rationale — та же схема structured output, что у агентов. | `src/openspec_archaeologist/metrics.py::sbs_judge:201` | 1 |
| 9.17 | Win Rate-оценка | `win_rate(judgments, winner)` — терминальная агрегация серии парных сравнений. | `src/openspec_archaeologist/metrics.py::win_rate:213` | 1 |
| 9.20 | Оценка SbS/WR | `sbs_judge` возвращает вердикт A/B/TIE со structured output; `win_rate` агрегирует серию вердиктов. | `src/openspec_archaeologist/metrics.py::sbs_judge/win_rate` | — |
| 9.23 | Проведение экспериментов (2) | Snapshot METER пишется в `eval/runs/z7-demo/metrics.json` — воспроизводимый артефакт эксперимента. | `src/openspec_archaeologist/metrics.py::json` | — |
| 9.3 | Библиотека tiktoken | `count_tokens()` использует tiktoken, а при его отсутствии деградирует до эвристики ~4 символа/токен (та же, что в `mem… | `src/openspec_archaeologist/metrics.py::count_tokens:56` | — |
| 9.4 | Токены в reasoning-моделях | `TokenMeter.record()` читает `usage_metadata.output_tokens_details.reasoning_tokens` из ответа шлюза и учитывает их отд… | `src/openspec_archaeologist/metrics.py::TokenMeter.record` | — |
| 9.4 | Токены в reasoning-моделях | `TokenMeter.record()` читает `usage_metadata.output_tokens_details.reasoning_tokens` из ответа шлюза и учитывает их отд… | `src/openspec_archaeologist/metrics.py::TokenMeter:87` | — |
| 9.5 | Количество токенов и стоимость вызова LLM | `PRICES` — таблица прайсов наших моделей; `price_for()` ищет по имени модели с env-оверрайдом. | `src/openspec_archaeologist/metrics.py::price_for:44` | — |
| 9.5 | Количество токенов и стоимость вызова LLM | `PRICES` — таблица прайсов наших моделей; `price_for()` ищет по имени модели с env-оверрайдом. | `src/openspec_archaeologist/metrics.py::PRICES:27` | — |
| 9.6 | Подсчет токенов и цены работы LLM-агента | `llm.ask()` автоматически пишет usage в модульный `METER` — каждый вызов агента учтён без ручного кода. | `src/openspec_archaeologist/metrics.py::METER:150` | 2 |
| 9.8 | Проведение экспериментов | METER агрегирует серию: calls/total_tokens/cost_usd в одном snapshot — это и есть отчёт эксперимента. | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot` | 1 |
