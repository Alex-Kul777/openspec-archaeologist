# Матрица переиспользования — аудит (все блоки)

Авто: `notebooks/build_reuse_matrix.py`. Блоков: **200**; уникальных символов продукта: **70**.

Столбец **Вклад**: `уникальный` — блок первым вводит символ в продукт; `частично` — часть символов новая; `дубль` — символ уже был назван выше; `концепт` — объяснение без кода; `инфра` — установка/окружение.

## 1. З1 Базовые механизмы.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 1.1 | Введение | концепт | Вводный раздел занятия: что такое LLM-приложение и из чего оно состоит. | Задаёт рамку `openspec-archaeologist` — агентская крю на LangGraph, восстанавливающая базовый набор OpenSpec-спек из br… | — |
| 1.2 | Установка зависимостей | инфра | Установка зависимостей ноутбука (в Colab — командой `pip`). | Весь стек ставится одной командой `pip install -e .` из `pyproject.toml` — версионированный пакет вместо ручного `pip i… | — |
| 1.3 | Инструктивная LLM | уникальный | Инструктивная LLM — управление поведением через `system`-сообщение. | Каждая персона (Analyst/SpecAuthor/…) задаёт строгую роль, чтобы извлекать структуру, а не рассуждать свободно. | `src/openspec_archaeologist/llm.py::structured:145` |
| 1.4 | API Open AI | уникальный | Подключение к API модели: клиент, ключ, выбор модели. | Один OpenAI-совместимый интерфейс с парами моделей (`strong`/`fast`); провайдер выбирается переменной `LLM_PROVIDER` —… | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env`, `src/openspec_archaeologist/llm.py::available_providers:34` |
| 1.5 | Диалоговый режим | уникальный | Диалоговый режим — передача истории сообщений между вызовами. | История живёт в состоянии графа — канал `messages` (`Annotated[list, add_messages]`), а не в списке внутри ячейки; это… | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 1.6 | Как работают LLM | частично | Базовый инструктивный вызов чат-модели. | Минимальный текстовый вызов спрятан за `llm.ask(system, user)`; рабочий путь крю — `llm.structured(...)` с pydantic-схе… | `src/openspec_archaeologist/llm.py::ask:135`, `src/openspec_archaeologist/llm.py::structured:145` |
| 1.7 | Контролируемая генерация | дубль | Контролируемая генерация — получение сразу валидированного объекта (без парсинга текста). | Это критерий курса **1**: результат приходит как pydantic-объект, невалидный ответ отклоняется до попадания в пайплайн. | `src/openspec_archaeologist/llm.py::structured:145` |
| 1.8 | Структурированная генерация LLM | частично | Структурированная генерация — ответ модели по заданной JSON-схеме. | Это фундамент: все схемы собраны в `src/openspec_archaeologist/models.py` и валидируются pydantic, поэтому брак LLM отс… | `src/openspec_archaeologist/llm.py::structured:145`, `src/openspec_archaeologist/models.py::DomainCandidate:46` |
| 1.9 | Итоги | концепт | Итоги занятия 1. | Замыкает трассировку «раздел → код → требование» для критерия курса **1**. | — |

## 2. З2 Архитектурные паттерны.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 2.1 | Введение | уникальный | Вводная о паттернах мультиагентных систем. | Наш граф реализует минимум два паттерна — Router и Reflector — как условные ребра `src/openspec_archaeologist/graph.py`. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 2.2 | Установка зависимостей | инфра | Установка зависимостей ноутбука. | Зависимости — пакетом из `pyproject.toml` (`langgraph`, `langchain-*`, ...). | — |
| 2.3 | Ключевые понятия | дубль | State / Nodes / Edges — базовые понятия графа. | Узлы — персоны (explore, analyze, spec_author, validate, curator), ребра — порядок и ветвления. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 2.4 | State | дубль | State — общее состояние графа (TypedDict с каналами). | `ArchaeologistState` — единый источник правды по ходу графа (repo, domains, reconstruction, critique, log, a2a, metrics… | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 2.5 | Узлы (Nodes) | концепт | Узлы — функции-шаги графа. | Каждая персона — узел: `explore/analyze/spec_author/validate/curator`. | — |
| 2.6 | LangGraph | дубль | LangGraph — фреймворк для агентов как графа (State/Nodes/Edges). | Это скелет крю: `build_graph()` собирает и компилирует граф персон. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 2.7 | Специальные узлы | концепт | Специальные узлы `START`/`END`. | Задают вход (`START → explore`) и выход (`curator → END`). | — |
| 2.8 | Ребра (Edges) | дубль | Ребра — переходы между узлами; условные — ветвление. | Именно условные ребра дают паттерны: `analyze →(Router)→ …` и `validate →(Reflector)→ spec_author|curator`. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 2.9 | Генератор запроса (Query generator) | частично | Паттерн «генератор запроса» — превращение сырья в структурированный план. | Analyst превращает карту кода в плановое разложение на домены (DomainMap). | `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` |
| 2.10 | Роутер (Router) | частично | Router — выбор ветки по состоянию. | Если домены найдены — идём в `spec_author`, иначе сразу в `curator`. Это **паттерн №1** из критерия курса 2. | `src/openspec_archaeologist/crew/router.py::route:13`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` |
| 2.11 | Chain-of-thought-запрос (CoT quering) | дубль | CoT — пошаговые инструкции модели. | Промпты Analyst/SpecAuthor задают пошаговый разбор (сначала сигналы, потом вывод). | `src/openspec_archaeologist/llm.py::structured:145` |
| 2.12 | Рефлектор (Reflector) | уникальный | Reflector — цикл «критика → ревизия» до `ok` или лимита. | Если Validator вернул `ok=false` и бюджет циклов не исчерпан — возврат к SpecAuthor. Это **паттерн №2** критерия 2. | `src/openspec_archaeologist/crew/router.py::reflect:21`, `src/openspec_archaeologist/models.py::Critique:124` |
| 2.13 | Human-in-the-loop (HITL) | концепт | HITL — подтверждение шага человеком. | Пока **не реализовано** (опционально; в design отмечено как возможное расширение). | — |
| 2.14 | Cамосогласованность (Self-consistency) | концепт | Self-consistency — N прогонов + мажоритарный выбор. | Кандидат на улучшение стабильности разложения доменов; **пока не реализовано**. | — |
| 2.15 | Фильтр (Guardrails) | частично | Guardrails — фильтр невалидного/выдуманного. | Validator считает fidelity/coverage и помечает `fabricated`/`contradiction`; плюс машинная проверка формы — `openspec v… | `src/openspec_archaeologist/models.py::Critique:124`, `src/openspec_archaeologist/models.py::CritiqueIssue:113` |
| 2.16 | Итоги | дубль | Итоги занятия 2. | Фиксирует реализацию критерия курса **2** (Router + Reflector). | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 2.17 | Заключение | концепт | Заключение занятия 2. | Замыкает трассировку «раздел → код → требование» для занятия 2. | — |

## 3. З3 Память и состояние.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 3.1 | Введение | концепт | Вводная о памяти и состоянии в мультиагентных системах. | Задаёт два контура памяти крю: краткосрочный (каналы `messages`/`scratch` в состоянии графа) и долгосрочный (файловый с… | — |
| 3.2 | Установка зависимостей | инфра | Установка зависимостей ноутбука. | Модуль памяти — часть пакета; ставится тем же `pip install -e .`. | — |
| 3.3 | Для чего нужна память в MAS | уникальный | Координация, планирование, персонализация, экономия контекста. | Долгосрочная память: наблюдения о разобранных репозиториях переживают сессию — следующий разбор того же репо начинается… | `src/openspec_archaeologist/memory.py::save_observation:81`, `src/openspec_archaeologist/memory.py::load_observations:99` |
| 3.4 | Какой должна быть память в мультиагентных системах | уникальный | Требования к памяти: контекст, ограниченность, переносимость. | `scratch` ограничен бюджетом токенов — память не растёт бесконтрольно. | `src/openspec_archaeologist/memory.py::rolling_summary:55`, `src/openspec_archaeologist/memory.py::approx_tokens:42` |
| 3.5 | Понятия памяти и состояния в мультиагентных системах | дубль | Память — накопление информации о взаимодействиях; состояние — текущий снимок графа. | Разделены физически: память — каналы `messages`/`scratch`/`log`, состояние — `ArchaeologistState`. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 3.6 | Trimming messages | уникальный | Обрезка истории диалога до последних N сообщений. | `trim_messages` — тот же приём для канала `messages` графа. | `src/openspec_archaeologist/memory.py::trim_messages:37` |
| 3.7 | Trimming by tokens | частично | Обрезка истории по бюджету токенов. | `trim_by_tokens` + дешёвая оценка `approx_tokens` (~4 символа/токен, без токенизатора) — тот же принцип держит `scratch… | `src/openspec_archaeologist/memory.py::trim_by_tokens:47`, `src/openspec_archaeologist/memory.py::approx_tokens:42` |
| 3.8 | Messages summarization | дубль | Свёртка истории в краткое резюме. | `rolling_summary` — детерминированная свёртка заметок узлов в `scratch` (без LLM — воспроизводимость, ADR-012). | `src/openspec_archaeologist/memory.py::rolling_summary:55` |
| 3.9 | Управление краткосрочной памятью | уникальный | Обрезка/суммаризация истории сообщений. | Узел Validator держит `log` ограниченным (`trim_log`), а в промпты идёт `scratch`, не весь лог. | `src/openspec_archaeologist/memory.py::trim_log:32` |
| 3.10 | Управление долгосрочной памятью | дубль | Хранение опыта между сессиями (файл/БД). | Curator дописывает наблюдение в `memory/<repo>.md`; секретоподобные заметки отвергаются. | `src/openspec_archaeologist/memory.py::save_observation:81`, `src/openspec_archaeologist/memory.py::load_observations:99` |
| 3.11 | Основные виды памяти | частично | Краткосрочная (в пределах сессии/конtext) и долгосрочная (между сессиями). | Краткосрочная — `messages` c редьюсером `add_messages`; долгосрочная — файлы `memory/*.md`. | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27`, `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 3.12 | Особенности управления состоянием | уникальный | Узлы возвращают частичные обновления, рантайм мержит каналы. | Каждый узел (например Explorer) возвращает только свои каналы — LangGraph сливает их в состояние. | `src/openspec_archaeologist/crew/explorer.py::explore:30` |
| 3.13 | Виды состояний | дубль | Общее/приватное, краткосрочное/долгосрочное состояние. | Каналы состояния разделены по роли: рабочие данные, память, трассировка. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 3.14 | Практическая реализация состояния через LangGraph | дубль | TypedDict-состояние + StateGraph. | `build_graph()` собирает граф поверх `ArchaeologistState`; память — часть того же состояния. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 3.15 | Состояние в мультиагентных системах | дубль | Общее состояние, разделяемое агентами. | `ArchaeologistState` — единственный источник правды для всей крю. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 3.16 | Итоги | концепт | Итоги занятия 3. | Оба контура памяти реализованы: обрезка/суммаризация + файловый стор. | — |
| 3.17 | Дополнительные материалы | частично | Ссылки на дополнительные материалы занятия. | Соответствие доп. материалам фиксируется отдельными требованиями change (GigaChat, ошибки, мультимодальность). | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27`, `src/openspec_archaeologist/memory.py::MEMORY_DIR.resolve` |

## 4. З4доп Протоколы (доп).ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 4.1 | Введение | концепт | Доп. материал к занятию о протоколах. | Соответствие доп. материалам фиксируется матрицей; протокол в продукте — A2A (ADR-006). | — |
| 4.2 | Установка зависимостей | инфра | Установка зависимостей. | Один пакет, один `pip install -e .`. | — |
| 4.3 | KQML (Knowledge Query and Manipulation Language) | уникальный | Классический язык речевых актов KQML. | KQML как таковой не порождается: взят его принцип — перформативы сообщений (request/inform/critique/revise/done). | `src/openspec_archaeologist/a2a.py::A2AMessage.performative`, `src/openspec_archaeologist/a2a.py::A2AMessage:22`, `src/openspec_archaeologist/a2a.py::A2AMessage.__dataclass_fields__`, `src/openspec_archaeologist/a2a.py::A2AMessage.__doc__` |
| 4.4 | Agent Network Protocol (ANP) | концепт | Децентрализованный протокол для веб-агентов. | Не порождается: продукт работает in-process, внешняя сеть агентов вне критериев курса. | — |
| 4.5 | Протоколы взаимодействия агентов | уникальный | Обзор протоколов: KQML, ANP. | В продукте реализован A2A-подмножество: конверты + жизненный цикл задачи. | `src/openspec_archaeologist/a2a.py::A2ATask:45` |
| 4.6 | Способы определения ролей | концепт | Промпт / дообучение / инструменты. | Роли заданы промптами; инструменты общие в `tools.py`. | — |
| 4.7 | 1. Системные инструкции (промпты) | уникальный | Роль через системный промпт. | Каждая LLM-персона имеет строгий SYSTEM с форматом выхода (structured output). | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` |
| 4.8 | 2. Дообучение LLM-агента для конкретной роли | концепт | Роль через fine-tuning. | Не порождается: дообучение не требуется — роли полностью задаются промптами и схемами выхода. | — |
| 4.9 | 3. Доступ к определенным инструментам | концепт | Роль через набор инструментов. | Критерий 5 курса: LLM + ≥2 инструмента — `analyze_repo`, `search_code` (RAG), `read_file`, `list_tree`. | — |
| 4.10 | Методы создания ролей | концепт | Как физически создаётся роль. | В крю — SYSTEM-промпты (см. ниже) + типизированный выход; без файнтюна. | — |
| 4.11 | Риски и потенциальные проблемы | частично | Риски MAS: галлюцинации, конфликты, утечки. | Митигируется строгим Validator'ом (ok только при fidelity≥0.8 без fabricated), бюджетом циклов и A2A-состоянием failed. | `src/openspec_archaeologist/a2a.py::A2ATask:45`, `src/openspec_archaeologist/crew/validator.py::SYSTEM:18` |
| 4.12 | Роли агентов в мультиагентной системе | концепт | Роли и их назначение. | 6 персон `src/openspec_archaeologist/crew/` с однострочными контрактами в docstring. | — |

## 5. З4 Протоколы и координация.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 5.1 | Введение | концепт | Вводная о протоколах и координации агентов. | Занятие 4 закрывает критерий 4 курса (≥2 агента + протокол): в крю 6 агентов и A2A-обмен SpecAuthor↔Validator. | — |
| 5.2 | Установка зависимостей | инфра | Установка зависимостей ноутбука. | Протокол и крю — один пакет; ставится тем же `pip install -e .`. | — |
| 5.3 | Чем важна координация ИИ-агентов | дубль | Без координации агенты дублируют и конфликтуют. | Router гасит пустые запуски (нет доменов — сразу curator), Reflector не даёт зациклиться. | `src/openspec_archaeologist/crew/router.py::route:13` |
| 5.4 | 1. Централизованная координация | дубль | Супервайзор раздаёт задачи. | Router — супервайзор: одно детерминированное правило решает, кому идти дальше. | `src/openspec_archaeologist/crew/router.py::route:13`, `src/openspec_archaeologist/graph.py::build_graph:19` |
| 5.5 | 2. Децентрализованная координация | дубль | Агенты договариваются напрямую, без центра. | SpecAuthor и Validator общаются peer-to-peer по A2A-конвертам, минуя Router. | `src/openspec_archaeologist/a2a.py::A2ATask:45` |
| 5.6 | 3. Иерархическая координация | дубль | Супервайзор + подагенты-специалисты. | Главный граф — иерархия: оркестратор (условные рёбра) над узлами-персонами; их обмен пишется в канал `a2a`. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 5.7 | Виды координации | дубль | Централизованная / децентрализованная / иерархическая. | В крю смешанная: централизованный Router + децентрализованный A2A-обмен между парой агентов. | `src/openspec_archaeologist/crew/router.py::reflect:21` |
| 5.8 | Координация агентов | дубль | Кто и как направляет работу агентов. | Координация — граф LangGraph: условные рёбра Router/Reflector направляют поток между узлами. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 5.9 | Преимущества определения ролей | дубль | Узкая роль = меньше галлюцинаций, проще отладка. | У LLM-узлов строгие SYSTEM-промпты с фиксированным выходом (structured output), у детерминированных — контракты функций. | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` |
| 5.10 | Способы определения ролей | концепт | Промпты, дообучение, инструменты. | В крю роль задаётся промптом + доступными инструментами; дообучение не используется. | — |
| 5.11 | 1. Сотрудничество | дубль | Агенты делят общий конвейер/состояние. | Explorer→Analyst→SpecAuthor работают как конвейер над общим `ArchaeologistState`. | `src/openspec_archaeologist/crew/explorer.py::explore:30` |
| 5.12 | 2. Конкуренция | концепт | Несколько кандидатов, побеждает лучший. | Не порождается данным продуктом: реконструкция одна, а качество обеспечивает конкурентная проверка Validator'а (adversa… | — |
| 5.13 | 3. Кооперация | дубль | Агенты итеративно улучшают общий результат. | Reflector-цикл: критика Validator'а возвращается SpecAuthor'у на доработку, пока ok или бюджет циклов. | `src/openspec_archaeologist/crew/router.py::reflect:21` |
| 5.14 | Типы коллаборации | концепт | Сотрудничество / конкуренция / кооперация. | Используются сотрудничество (конвейер) и кооперация (цикл правок); конкуренция кандидатов в крю не порождается. | — |
| 5.15 | Роли агентов в мультиагентной системе | концепт | Роль = зона ответственности агента. | 6 персон с узкими ролями: Explorer, Analyst, Router, SpecAuthor, Validator, Curator — каждый живёт в своём модуле `src/… | — |
| 5.16 | Преимущества протоколов при создании мультиагентных систем | частично | Наблюдаемость, воспроизводимость, замена транспорта. | Весь обмен — transcript задач: можно аудитить каждый шаг; транспорт in-process заменяется HTTP без изменения агентов. | `src/openspec_archaeologist/a2a.py::A2ATask.transcript`, `src/openspec_archaeologist/a2a.py::A2ATask:45` |
| 5.17 | FIPA-ACL | дубль | Классика речевых актов (request/inform/...). | Перформативы конвертов — прямая калька с FIPA-ACL: request, inform, critique, revise, done. | `src/openspec_archaeologist/a2a.py::A2AMessage.performative` |
| 5.18 | Agent-to-Agent Protocol (A2A) | дубль | Протокол задач между автономными агентами. | Реализован жизненный цикл задачи submitted→working→input-required→completed/failed с историей сообщений. | `src/openspec_archaeologist/a2a.py::A2ATask:45` |
| 5.19 | Agent Connect Protocol (ACP) | концепт | Протокол агент-платформенного чат-обмена. | Не порождается данным продуктом: выбран A2A (ADR-006); ACP-совместимость не требуется критериями курса. | — |
| 5.20 | Современные протоколы | концепт | FIPA-ACL, A2A, ACP, KQML, ANP. | Выбран A2A (ADR-006): минимальный жизненный цикл задачи + структурные конверты, без сетевого сервера. | — |
| 5.21 | Протоколы взаимодействия агентов | дубль | Формальный язык обмена между агентами. | A2A-конверты (sender/receiver/performative/state) делают обмен явным и инспектируемым. | `src/openspec_archaeologist/a2a.py::A2ATask:45` |
| 5.22 | Итоги | концепт | Итоги занятия 4. | Координация и протокол реализованы: Router/Reflector + A2A-обмен с transcript. | — |

## 6. З5доп RAG (доп).ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 6.1 | Введение | концепт | Доп. материал к занятию 5. | Соответствие фиксируется матрицей; RL-обучение и внешние vector DB в продукте не порождаются. | — |
| 6.2 | Установка зависимостей | инфра | Установка зависимостей. | Один пакет; numpy уже в зависимостях для векторного поиска. | — |
| 6.3 | LLM как RL-агент | дубль | Обучение с подкреплением для агентов. | RL не порождается: обратную связь даёт детерминированный Reflector-цикл (критика → правка), без обучения весов. | `src/openspec_archaeologist/crew/router.py::reflect:21` |
| 6.4 | Пример работы ChromaDB | уникальный | Демо векторной БД ChromaDB. | ChromaDB не порождается: тот же паттерн chunk→embed→top-k реализован in-memory в `CodeIndex` (ADR-010). | `src/openspec_archaeologist/tools.py::CodeIndex:122` |

## 7. З5 Инструменты и RAG.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 7.1 | Введение | концепт | Вводная об инструментах и RAG. | Занятие 5 закрывает критерий 5 курса: LLM + ≥2 инструмента, включая RAG-поиск по коду. | — |
| 7.2 | Установка зависимостей | инфра | Установка зависимостей. | Инструменты — часть пакета; один `pip install -e .`. | — |
| 7.3 | Общая схема работы инструментов | уникальный | LLM решает, какой инструмент вызвать, получает результат в контекст. | Узлы крю вызывают инструменты и вкладывают результаты в промпт LLM (grounding). | `src/openspec_archaeologist/tools.py::analyze_repo:43` |
| 7.4 | Инструменты Open AI в Python | частично | SDK-инструменты: function calling, схемы. | Вместо свободного function-calling — pydantic-схемы: каждый LLM-шаг возвращает валидированный объект. | `src/openspec_archaeologist/llm.py::available_providers:34`, `src/openspec_archaeologist/llm.py::active_provider:29`, `src/openspec_archaeologist/llm.py::structured:145` |
| 7.5 | Вызов LLM с инструментом | концепт | Один вызов LLM + один инструмент. | SpecAuthor в каждом шаге получает RAG-чанки через `CodeIndex.search` — инструмент внутри LLM-узла. | — |
| 7.6 | Вызов LLM с несколькими инструментами (multi-tool call) | дубль | Несколько инструментов за один шаг. | Explorer за один проход комбинирует скан репозитория и подсчёт языков; SpecAuthor — RAG-поиск + чтение файлов. | `src/openspec_archaeologist/crew/explorer.py::explore:30` |
| 7.7 | Паттерн Tool executor (multi-turn call) | концепт | Цикл LLM↔инструменты до финального ответа. | Автономный ReAct-цикл не порождается: инструменты вызывает детерминированный узел графа — воспроизводимее и дешевле (AD… | — |
| 7.8 | Сколько инструментов передавать? | концепт | Баланс: больше инструментов — шире возможности, но шумнее выбор. | В крю 5 компактных инструментов с узкими контрактами — по одному на тип вопроса. | — |
| 7.9 | Представление инструментов в LLM | уникальный | Схема инструмента для модели (имя, описание, параметры). | Контракты заданы docstrings + pydantic-моделями (`RepoAnalysis`, `DomainMap`, `Critique`) — LLM получает типизированный… | `src/openspec_archaeologist/models.py::RepoAnalysis:18`, `src/openspec_archaeologist/models.py::RepoAnalysis.model_fields` |
| 7.10 | Инструменты для LLM | концепт | Функции, которые LLM-шаг может вызвать. | 5 инструментов: `analyze_repo`, `read_file`, `list_tree`, `clone_repo`, `search_code` (RAG) + `search_docs`. | — |
| 7.11 | Tools | концепт | Практика: набор инструментов пакета. | `tools.py` — единая точка: скан, чтение, дерево, клон, RAG-индекс, докпоиск, языки. | — |
| 7.12 | Общая идея Augmented Generation | дубль | Генерация, обогащённая найденным контекстом. | SpecAuthor генерирует требования только из найденных RAG-чанков — это анти-галлюцинационный механизм (evidence). | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` |
| 7.13 | Общая идея Retrieval | уникальный | Поиск релевантного по векторному сходству. | Косинусная близость эмбеддингов запроса и чанков кода (`text-embedding-3-small`). | `src/openspec_archaeologist/tools.py::CodeIndex.search` |
| 7.14 | Реализация простейшего RAG | дубль | Минимальный RAG: чанк → вектор → top-k. | `CodeIndex` — ровно этот минимум: 60 строк на чанк, эмбед, top-k косинусом; без внешней БД. | `src/openspec_archaeologist/tools.py::CodeIndex:122` |
| 7.15 | Векторные базы данных | концепт | Chroma/Qdrant/FAISS — хранение векторов. | Внешняя vector DB не порождается: in-memory numpy достаточно для корпуса одного репозитория (ADR-010). | — |
| 7.16 | RAG как инструмент | концепт | Поиск — равноправный инструмент агента. | `search_code` вызывается узлами SpecAuthor/Validator из общего `_index` в состоянии графа. | — |
| 7.17 | RAG | дубль | Retrieval-Augmented Generation. | `CodeIndex`: чанкинг → эмбеддинги → косинусный поиск по коду репозитория (ADR-010). | `src/openspec_archaeologist/tools.py::CodeIndex:122` |
| 7.18 | Итоги | частично | Итоги занятия 5. | Критерий 5 закрыт: LLM-узлы используют ≥2 инструмента, включая RAG-поиск по коду. | `src/openspec_archaeologist/tools.py::CodeIndex:122`, `src/openspec_archaeologist/tools.py::CodeIndex.__name__` |
| 7.19 | Заключение | концепт | Заключение блока. | Все ноутбуки курса прогоняются локально до рабочих выводов — этот включён. | — |

## 8. З6 MCP.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 8.1 | Введение | концепт | Вводная о MCP и внешних интеграциях. | Занятие 6 закрывает требование «Экспозиция инструментов через MCP»: у крю есть рабочий MCP-сервер. | — |
| 8.2 | Установка зависимостей | инфра | Установка зависимостей. | MCP-сервер — часть пакета; SDK `mcp` уже в зависимостях. | — |
| 8.3 | Что такое MCP | уникальный | Открытый протокол Model Context Protocol для инструментов агента. | Инструменты крю экспонированы внешним хостам через FastMCP-сервер (stdio-транспорт). | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools`, `src/openspec_archaeologist/mcp_server.py::mcp.name` |
| 8.4 | Устанавливаем зависимости | инфра | Установка зависимостей демо. | Зависимости фиксируются в `pyproject.toml`; отдельной установки не нужно. | — |
| 8.5 | Создаем тестовую базу данных | дубль | Тестовая БД для демо. | БД не порождается: источник данных крю — сам репозиторий (файловая система). | `src/openspec_archaeologist/tools.py::analyze_repo:43` |
| 8.6 | Загружаем таблицу | уникальный | Загрузка данных в таблицу. | Таблицы не порождаются; аналог «данных» — дерево файлов репозитория. | `src/openspec_archaeologist/tools.py::list_tree:106` |
| 8.7 | Postgre БД сервер | концепт | Курсовой пример: БД как MCP-ресурс. | Postgres-демо не порождается: наш сервер экспонирует инструменты археолога, а не БД. | — |
| 8.8 | Проверяем работоспособность клиента БД | концепт | Проверка связки клиент-сервер. | Связка проверена автотестом `tests/test_mcp_server.py` (list_tools + call_tool). | — |
| 8.9 | Мини-клиент БД | частично | Клиент к источнику данных. | Клиент — любой MCP-хост; в процессе тоже можно вызывать инструменты сервера. | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` |
| 8.10 | MCP-сервер | концепт | Собственно сервер протокола. | `mcp_server.py`: FastMCP + 4 инструмента; запуск `python -m openspec_archaeologist.mcp_server`. | — |
| 8.11 | Код клиента | дубль | Разбор клиентского кода курса. | В продукте клиент — внешний MCP-хост; из пакета доступен in-process вызов (см. выше). | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` |
| 8.12 | MCP tool в Open AI tool | дубль | Конвертация MCP-инструмента в OpenAI tool schema. | JSON-схемы инструментов совместимы с function calling; внутри крю — pydantic-контракты. | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` |
| 8.13 | MCP Tool Caller | концепт | Агент, вызывающий MCP-инструменты. | Любой внешний агент может вызвать крю-инструменты; RAG остаётся in-process (нужен ключ эмбеддингов хоста). | — |
| 8.14 | MCP-клиент (ручной) | дубль | Ручной клиент протокола. | Внешний хост подключается по stdio и получает список инструментов с JSON-схемами. | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` |

## 9. З7 Метрики.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 9.1 | Введение | концепт | Вводная о метриках эффективности и качества MAS. | Занятие 7 закрывает два требования: «Метрика эффективности» (токены и стоимость) и «Метрика качества» (reward, SR/ER, S… | — |
| 9.2 | Установка зависимостей | инфра | Установка зависимостей для подсчёта токенов. | `tiktoken` уже в зависимостях пакета — метрики воспроизводимы из коробки. | — |
| 9.3 | Библиотека tiktoken | частично | Точный токенайзер OpenAI-моделей. | `count_tokens()` использует tiktoken, а при его отсутствии деградирует до эвристики ~4 символа/токен (та же, что в `mem… | `src/openspec_archaeologist/metrics.py::count_tokens:56`, `src/openspec_archaeologist/memory.py::approx_tokens:42` |
| 9.4 | Токены в reasoning-моделях | уникальный | Reasoning-токены: модель думает перед ответом, это тоже оплаченные output-токены. | `TokenMeter.record()` читает `usage_metadata.output_tokens_details.reasoning_tokens` из ответа шлюза и учитывает их отд… | `src/openspec_archaeologist/metrics.py::TokenMeter.record`, `src/openspec_archaeologist/metrics.py::TokenMeter:87` |
| 9.5 | Количество токенов и стоимость вызова LLM | уникальный | Цена = prompt-токены × прайс_in + completion-токены × прайс_out (за 1M). | `PRICES` — таблица прайсов наших моделей; `price_for()` ищет по имени модели с env-оверрайдом. | `src/openspec_archaeologist/metrics.py::price_for:44`, `src/openspec_archaeologist/metrics.py::PRICES:27` |
| 9.6 | Подсчет токенов и цены работы LLM-агента | частично | Живой вызов агента и подсчёт реальной цены. | `llm.ask()` автоматически пишет usage в модульный `METER` — каждый вызов агента учтён без ручного кода. | `src/openspec_archaeologist/llm.py::ask:135`, `src/openspec_archaeologist/metrics.py::METER:150` |
| 9.7 | Метрики эффективности | дубль | Учёт расхода токенов и стоимости вызовов LLM. | `TokenMeter` пишет usage каждого вызова (включая reasoning-токены) и считает стоимость по прайсу за 1M токенов. | `src/openspec_archaeologist/metrics.py::TokenMeter:87` |
| 9.8 | Проведение экспериментов | частично | Серия вызовов — мини-эксперимент на эффективность. | METER агрегирует серию: calls/total_tokens/cost_usd в одном snapshot — это и есть отчёт эксперимента. | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`, `src/openspec_archaeologist/llm.py::ask:135`, `src/openspec_archaeologist/metrics.py::METER:150` |
| 9.9 | Основные метрики качества работы MAS | концепт | Обзор семейства метрик качества. | Каждая курсовая метрика имеет реализацию или честное «не порождается» (Elo); precision/recall/F1 против ground truth жи… | — |
| 9.10 | Пример: автоматическая награда (симуляция) | уникальный | Награда без LLM — по совпадению токенов с эталоном. | Дешёвая метрика для регрессионных прогонов: детерминированная, работает офлайн. | `src/openspec_archaeologist/metrics.py::reward_simulation:169` |
| 9.11 | Пример: награда через LLM-as-a-judge | уникальный | Живой вызов LLM-судьи со structured output. | `JudgeVerdict` (pydantic): score 0..1 + rationale — контролируемая генерация для оценки. | `src/openspec_archaeologist/metrics.py::llm_judge_reward:189` |
| 9.12 | Reward (score) | частично | Скалярная награда 0..1 за ответ агента. | Два способа: `reward_simulation` (Jaccard-пересечение токенов, без LLM) и `llm_judge_reward` (LLM-as-a-judge со structu… | `src/openspec_archaeologist/metrics.py::reward_simulation/llm_judge_reward`, `src/openspec_archaeologist/metrics.py::reward_simulation:169`, `src/openspec_archaeologist/metrics.py::llm_judge_reward:189` |
| 9.13 | Пример: автоматический Error Rate (ER) | частично | Живая серия вызовов с try/except — ER по факту. | try/except вокруг каждого вызова — паттерн устойчивости; упавший вызов = False в серии. | `src/openspec_archaeologist/metrics.py::error_rate:160`, `src/openspec_archaeologist/llm.py::ask:135` |
| 9.14 | Success/Error rate | частично | Доля успешных и упавших запусков серии. | `success_rate`/`error_rate` считают долю по списку исходов — базовая health-метрика пайплайна. | `src/openspec_archaeologist/metrics.py::success_rate/error_rate`, `src/openspec_archaeologist/metrics.py::success_rate:155`, `src/openspec_archaeologist/metrics.py::error_rate:160` |
| 9.15 | Пример: SbS-оценка через LLM-as-a-judge | уникальный | Живое парное сравнение двух ответов. | `SbSVerdict`: winner A|B|TIE + rationale — та же схема structured output, что у агентов. | `src/openspec_archaeologist/metrics.py::sbs_judge:201` |
| 9.16 | Агент для SbS-оценки | дубль | Курсовой агент-судья для серии пар. | Роль агента-судьи — это `sbs_judge` в цикле: серию пар прогоняем одним вызовом на пару, вердикты собираем в список. | `src/openspec_archaeologist/metrics.py::sbs_judge:201` |
| 9.17 | Win Rate-оценка | уникальный | Доля побед одной из сторон по серии SbS-вердиктов. | `win_rate(judgments, winner)` — терминальная агрегация серии парных сравнений. | `src/openspec_archaeologist/metrics.py::win_rate:213` |
| 9.18 | Side-by-side-оценка | дубль | Итоговая сводка SbS-эксперимента. | Вердикты + win rate собираются в JSON — формат для eval-отчётов. | `src/openspec_archaeologist/metrics.py::win_rate:213` |
| 9.19 | Elo-рейтинг | концепт | Рейтинг игроков по итогам многих матчей. | Elo не порождается: нужна лига из нескольких систем и много матчей; у нас одна система против ground truth (eval-harnes… | — |
| 9.20 | Оценка SbS/WR | частично | Парное сравнение двух ответов (side-by-side) и доля побед (win rate). | `sbs_judge` возвращает вердикт A/B/TIE со structured output; `win_rate` агрегирует серию вердиктов. | `src/openspec_archaeologist/metrics.py::sbs_judge/win_rate`, `src/openspec_archaeologist/metrics.py::sbs_judge:201`, `src/openspec_archaeologist/metrics.py::win_rate:213` |
| 9.21 | Прочие метрики качества | концепт | Точностные метрики против эталона. | eval-harness (ADR-012) считает precision/recall/F1 реконструкции против скрытых спек — главная метрика продукта, живёт… | — |
| 9.22 | Метрики качества | концепт | Вводная о метриках качества работы MAS. | В `metrics.py` реализованы: reward (симуляция + LLM-as-a-judge), Success/Error Rate, SbS-сравнение и Win Rate. | — |
| 9.23 | Проведение экспериментов (2) | частично | Финальный эксперимент: сводка метрик серии. | Snapshot METER пишется в `eval/runs/z7-demo/metrics.json` — воспроизводимый артефакт эксперимента. | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`, `src/openspec_archaeologist/metrics.py::METER:150`, `src/openspec_archaeologist/metrics.py::json` |
| 9.24 | Заключение | концепт | Выводы занятия. | Обе половины З7 закрыты кодом: эффективность (TokenMeter/PRICES) и качество (reward/ER/SbS/WR). | — |
| 9.25 | Итоги | концепт | Итоговая матрица занятия. | Требования «Метрика эффективности» и «Метрика качества» закрыты этим занятием; матрица соответствия ведётся в spec. | — |

## 10. З8 Практикум.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 10.1 | Введение | концепт | Практикум: инкрементальная разработка мультиагентной e-commerce системы. | Продукт и есть выполненный практикум: LangGraph-граф из шести агентов, RAG, инструменты, память, протоколы и метрики —… | — |
| 10.2 | Установка зависимостей | инфра | Установка зависимостей практикума. | Пакет ставится одной командой из pyproject; все зависимости зафиксированы версиями. | — |
| 10.3 | Архитектура мультиагентной системы | дубль | Схема MAS практикума: основной граф + подграфы RAG и tools. | Наша архитектура: Router маршрутизирует, Explorer (RAG) собирает факты, Analyst синтезирует, SpecAuthor пишет спеку, Va… | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 10.4 | Гиперпараметры | дубль | Настройки моделей и поведения MAS. | `Settings.from_env()` — единая точка конфигурации: провайдер, модели strong/fast, базовые URL. | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env` |
| 10.5 | Вспомогательные функции для метрик | дубль | Метрики практикума: токены, цена, время. | `metrics.METER` уже собирает usage каждого вызова — метрики без вспомогательного кода в агентах (З7). | `src/openspec_archaeologist/metrics.py::METER:150` |
| 10.6 | Обертки над LLM и embeddings | частично | Единые обертки: llm_call и embeddings. | `src/openspec_archaeologist/llm.py` — один клиент на два провайдера (litellm/gigachat) с structured output; embeddings… | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29` |
| 10.7 | ACL-сообщения между графами | концепт | FIPA-ACL перформативы для обмена между агентами/подграфами. | `src/openspec_archaeologist/a2a.py` — A2AMessage/A2ATask с перформативами (З4): запрос/ответ/делегирование как типизиро… | — |
| 10.8 | Подготовка Markdown-документов для RAG | дубль | Корпус документов для индексации. | Корпус — исходники и спеки самого репо: CodeIndex индексирует код и markdown, RAG заземляет ответы агентов в факты кода. | `src/openspec_archaeologist/tools.py::CodeIndex:122` |
| 10.9 | Разбиение документов на чанки | частично | Чанкинг документов для эмбеддингов. | CodeIndex режет файлы на чанки по ~60 строк с путями и номерами строк — чанк атомарен для поиска. | `src/openspec_archaeologist/tools.py::CodeIndex.build`, `src/openspec_archaeologist/tools.py::CodeIndex:122` |
| 10.10 | Построение in-memory vector store | дубль | In-memory хранилище векторов чанков. | Векторы чанков живут в памяти процесса (ADR-010): без внешней БД, детерминированно, воспроизводимо. | `src/openspec_archaeologist/tools.py::CodeIndex:122` |
| 10.11 | Поиск по векторному индексу | дубль | Семантический top-k поиск по корпусу. | `CodeIndex.search(query, k)` — эмбеддинг запроса + косинусное сходство; это и есть RAG-поиск агента. | `src/openspec_archaeologist/tools.py::CodeIndex.search` |
| 10.12 | Создание таблиц | концепт | SQLite-таблицы e-commerce демо. | SQLite-стор не порождается: состояние графа — TypedDict in-memory, долгосрочная память — файлы наблюдений (memory.py, З… | — |
| 10.13 | Инструменты для agentic-подграфа | концепт | Python-функции-инструменты для tool-calling агента. | `tools.py`: analyze_repo, read_file, list_tree, detect_languages + CodeIndex — те же инструменты экспонированы через MC… | — |
| 10.14 | Cхемы инструментов | концепт | Pydantic-схемы аргументов инструментов. | `src/openspec_archaeologist/models.py` — схемы структурированного вывода агентов (RepoAnalysis, DomainMap, Critique, Re… | — |
| 10.15 | Состояния графов | дубль | TypedDict-состояния графов агентов. | `src/openspec_archaeologist/state.py::ArchaeologistState` — единое состояние с add_messages для краткосрочной памяти ди… | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 10.16 | Ноды графа | концепт | Функции-ноды LangGraph подграфов. | Ноды — агенты crew: explorer, analyst, curator, router, spec_author, validator; каждая нода = один LLM-шаг со structure… | — |
| 10.17 | Компиляция RAG-подграфа | дубль | Компиляция подграфа RAG-агента. | RAG-шаг вшит в общий граф: Explorer получает top-k чанков из CodeIndex на каждом цикле. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 10.18 | Примеры работы RAG-агента | дубль | Живой пример RAG-поиска. | Тот же search вызывается из Explorer: запрос агента → чанки → обоснованный ответ. | `src/openspec_archaeologist/tools.py::CodeIndex.search` |
| 10.19 | RAG-агент | концепт | Подграф ответов с поиском по корпусу. | Роль RAG-агента выполняет Explorer: CodeIndex.search заземляет его наблюдения в код репозитория. | — |
| 10.20 | Ноды графа | концепт | Функции-ноды LangGraph подграфов. | Ноды — агенты crew: explorer, analyst, curator, router, spec_author, validator; каждая нода = один LLM-шаг со structure… | — |
| 10.21 | Компиляция agentic-подграфа | дубль | Компиляция tool-calling подграфа. | Инструментный цикл встроен в Explorer/Analyst: вызовы инструментов и синтез идут в одном узле графа. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 10.22 | Примеры работы agentic-подграфа | концепт | Следы работы tool-calling агента. | Полные прогоны с инструментами зафиксированы в eval-артефактах: report.json содержит результаты analyze_repo. | — |
| 10.23 | Tool-calling агент | дубль | Агент с вызовом Python-инструментов. | Multi-tool шаг (З5): один вызов LLM возвращает список инструментных вызовов — analyze_repo + read_file в одном раунде. | `src/openspec_archaeologist/tools.py::analyze_repo:43` |
| 10.24 | Роутер основного графа | концепт | Условное ветвление по意图 запроса. | `src/openspec_archaeologist/crew/router.py` — классификация запроса (structured output) и выбор следующего узла: коорди… | — |
| 10.25 | Ноды  графа | дубль | Ноды основного графа. | Каждая нода — агент crew с pydantic-контрактом; сигнатуры едины: state → state. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 10.26 | Финальный guardrail | концепт | Контроль качества финального ответа. | Validator — наш guardrail: критика реконструкции, цикл исправлений max_cycles, только валидный результат выходит наружу. | — |
| 10.27 | Компиляция основного графа | дубль | Сборка и компиляция основного графа. | `build_graph()` возвращает скомпилированный LangGraph-раннер — одна точка входа для CLI и MCP. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 10.28 | Основной агент | дубль | Главный граф-оркестратор практикума. | Основной граф собирает всё: маршрутизация Router → цикл Explorer/Analyst → авторство → валидация → curator-память. | `src/openspec_archaeologist/graph.py::build_graph:19` |
| 10.29 | Функция запуска полного ассистента | уникальный | Запуск полного MAS одним вызовом. | `cli.run(repo_path)` — полный прогон: клон/анализ → граф → спеки → отчёт; та же функция за MCP-инструментом analyze_rep… | `src/openspec_archaeologist/cli.py::run` |
| 10.30 | Примеры работы полного графа | концепт | Полные прогоны ассистента. | Прогоны зафиксированы артефактами eval: реконструированные спеки и отчёты лежат в eval/runs/ — воспроизводимость без по… | — |
| 10.31 | Отдельный отчет по метрикам | дубль | Итоговый отчёт метрик запусков. | METER-снапшот сериализуется в metrics.json (З7); precision/recall/F1 — в eval-harness (ADR-012). | `src/openspec_archaeologist/metrics.py::METER:150` |
| 10.32 | Итоги | концепт | Итоги практикума. | Все компоненты практикума имеют соответствие в продукте: граф, RAG, инструменты, состояние, протоколы, метрики — матриц… | — |
| 10.33 | Заключение | концепт | Финал курса. | Продукт закрывает все 6 обязательных критериев проекта: LangGraph+structured output, ≥2 паттерна MAS, состояние+память,… | — |

## 11. Доп Мультимодальность.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 11.1 | Введение | концепт | Доп. материал о мультимодальности LLM (vision/audio/video). | Закрывает требование «Мультимодальный артефакт»: по восстановленным спекам строится SVG-диаграмма архитектуры (`diagram… | — |
| 11.2 | Установка зависимостей | инфра | Зависимости для мультимодальных демо. | Наш артефакт — чистый SVG без внешних рендереров: генерируется офлайн, детерминированно, воспроизводимо. | — |
| 11.3 | Зачем нужна мультимодальность | уникальный | Зачем MAS обрабатывать не только текст. | Один канал (текст) + один артефакт-изображение: SVG-диаграмма доменов — то, что человек читает глазами, а модель пишет… | `src/openspec_archaeologist/diagram.py::render_domain_svg:47` |
| 11.4 | Coordinated Representation | частично | Схема, где модальности имеют свои кодировки и координируются на уровне выхода. | Текст (спеки) и изображение (диаграмма) — координированные представления одного домена: `mermaid`-текст и SVG рисуют од… | `src/openspec_archaeologist/diagram.py::mermaid:37`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` |
| 11.5 | Концепции fusion: этапы интеграции | частично | Раннее/позднее слияние модальностей. | Поздний fusion: домены и связи (текст) собираются в модели `DomainMap`, рендер SVG — отдельный детерминированный шаг по… | `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainMap.model_fields` |
| 11.6 | Примеры мультимодальных LLM | дубль | Обзор VLM/SpeechLM-моделей. | Через OpenAI-совместимый шлюз доступны vision-вызовы (курсовой пример с фото ниже идёт на gpt-5-mini); product-артефакт… | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29` |
| 11.7 | Мультимодальность в LLM | дубль | Вводная секция про несколько модальностей в одной модели. | Мостик к нашему артефакту: живая генерация SVG-диаграммы ниже демонстрирует «вторую модальность» продукта. | `src/openspec_archaeologist/diagram.py::render_domain_svg:47`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` |
| 11.8 | Какие задачи решают VLM | концепт | Классы vision-задач: описание, QA, локализация. | Наша «VLM-задача» — автоматическая: описать архитектуру по доменам; курсовой live-пример с фото кошки — ниже по тексту. | — |
| 11.9 | Vision-модальность в мультиагентных системах | концепт | Где vision помогает агентам. | Наш агент-«глаз»: CLI после реконструкции рисует `architecture.svg` — артефакт для человека; сценарий SHALL из spec вып… | — |
| 11.10 | Преимущества и особенности SpeechLM | концепт | Speech-модальности: транскрипция, TTS. | Не порождается: домен продукта — код и спеки; аудио-входа нет. Трассировка и отчёты — текстовые артефакты. | — |
| 11.11 | Задачи, связанные с audio-модальностью | концепт | ASR/TTS/диалог со звуком. | Не порождается: тот же аргумент, что для SpeechLM выше. | — |
| 11.12 | Применение аудио-модальности и SpeechLM в мультиагентных системах | концепт | Голосовые интерфейсы MAS. | Не порождается: голосовой интерфейс вне скоупа археолога; интерфейсы — CLI/MCP. | — |
| 11.13 | Реализация video-модальности в LLM | концепт | Видео как последовательность кадров. | Не порождается: видео-вход не нужен для реконструкции спек из кода. | — |

## 12. Доп GigaChat.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 12.1 | Получение списка доступных моделей | дубль | Список моделей провайдера. | `Settings.from_env()` читает `LLM_PROVIDER` из окружения: gigachat → `GigaChat/GigaChat-3-Pro`; переключение без правок… | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env` |
| 12.2 | Простое обращение к GigaChat | дубль | Живой вызов GigaChat. | `llm.ask()` под `LLM_PROVIDER=gigachat` — тот же вызов, что и для litellm; usage пишется в общий METER. | `src/openspec_archaeologist/llm.py::ask:135` |
| 12.3 | Диалоговый формат | дубль | Мультиходовый диалог с провайдером. | Диалог агентов — список сообщений в `ArchaeologistState` (add_messages); провайдер прозрачен для формата. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` |
| 12.4 | Tool calling в GigaChat | дубль | Вызов инструментов через GigaChat. | structured() строится на tool-calling; смена провайдера не меняет контракт pydantic-схем — контролируемая генерация на… | `src/openspec_archaeologist/llm.py::structured:145` |
| 12.5 | MCP-агент на GigaChat | дубль | MCP-стек поверх GigaChat. | MCP-сервер провайдер-агностичен (З6): инструменты археолога доступны любому хосту; полный стек — в Занятии 6. | `src/openspec_archaeologist/mcp_server.py::mcp:19` |
| 12.6 | Доп. материал: Работа с GigaChat | дубль | Работа со вторым провайдером LLM. | Требование «Второй провайдер LLM»: тот же `src/openspec_archaeologist/llm.py`-интерфейс поверх cloud.ru (OpenAI-совмест… | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29`, `src/openspec_archaeologist/llm.py::available_providers:34` |

## 13. Доп Обработка ошибок.ipynb

| № | Раздел (блок) | Вклад | Что делает оригинал | Что несёт в продукт | Символ продукта (строка) |
|---|---|---|---|---|---|
| 13.1 | Введение | уникальный | Доп. материал об ошибках MAS: галлюцинации, конфликты, память, уязвимости, трассировка. | Требование «Обработка ошибок и трассировка»: evidence-grounding + fidelity-gate Validator'а, `with_retry` на LLM-вызова… | `src/openspec_archaeologist/llm.py::with_retry:92` |
| 13.2 | Установка зависимостей | инфра | Библиотеки демо: guardrails, langmem, langfuse. | Курсовые библиотеки стоят в venv для воспроизведения ноутбука; в продукте их роли закрывают собственные механизмы (retr… | — |
| 13.3 | Галлюцинации LLM | концепт | Выдумывание фактов моделью и борьба с ними. | Наш анти-галлюцинационный барьер: каждое требование обязано иметь evidence из кода, Validator помечает неподтверждённое… | — |
| 13.4 | Коллаборационные конфликты между агентами | концепт | Агенты противоречат друг другу. | Конфликт разруливается координацией: Router выбирает следующий шаг, Reflector ограничивает циклы (max_cycles), Validato… | — |
| 13.5 | Сложность модели несопоставима со сложностью задачи | дубль | Weak/strong модели и fallback. | Две модели (strong/fast) + `with_retry`: transient-сбои шлюза (5xx) ретраятся с экспоненциальной задержкой, последняя о… | `src/openspec_archaeologist/llm.py::with_retry:92` |
| 13.6 | Некорректная работа с памятью и состоянием системы | уникальный | Порча состояния/памяти в длинных диалогах. | Защита: тримминг лога (KEEP_LAST=8), бюджеты токенов, rolling summary (З3) — состояние не переполняется. | `src/openspec_archaeologist/memory.py::KEEP_LAST:21`, `src/openspec_archaeologist/memory.py::SCRATCH_BUDGET:24` |
| 13.7 | Легкая уязвимость и доступность взлома системы | концепт | Prompt injection и защита. | Вход агента — код репозитория; structured output (pydantic-контракты) не даёт свободному тексту менять логику; секреты… | — |
| 13.8 | Инструменты для трассировки и мониторинга | концепт | LangFuse и аналоги. | Собственная трассировка без внешней платформы: лог узлов в финальном state, A2A-транскрипт, JSON-отчёт с метриками (ADR… | — |
| 13.9 | Итоги | концепт | Выводы доп. материала. | Все типы ошибок имеют продуктовый ответ: retry для transient, fidelity-gate для галлюцинаций, координация для конфликто… | — |

