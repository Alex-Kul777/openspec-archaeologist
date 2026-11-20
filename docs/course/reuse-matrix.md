# Матрица переиспользования: ноутбук → раздел → блок → код продукта

Авто-генерация: `notebooks/build_reuse_matrix.py` (источник — блоки `_adopted`). Всего блоков: **200**; ноутбуков: **13**.

Столбцы: **№** (ноутбук.раздел) · раздел (блок) · требование OpenSpec · **что делает оригинал** (суть кода в ноутбуке) · **что делает в продукте** (docstring символа) · символ продукта (строка) · файл есть ✅ · демо импортирует пакет.

## 1. З1 Базовые механизмы.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 1.1 | Введение | Матрица соответствия разделам | Вводный раздел занятия: что такое LLM-приложение и из чего оно состоит. | Задаёт рамку `openspec-archaeologist` — агентская крю на LangGraph, восстанавливающая базовый набор OpenSpec-… | — | ✅ | ✅ |
| 1.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей ноутбука (в Colab — командой `pip`). | Весь стек ставится одной командой `pip install -e .` из `pyproject.toml` — версионированный пакет вместо ручн… | — | ✅ | — |
| 1.3 | Инструктивная LLM | Структурированный вывод LLM | Инструктивная LLM — управление поведением через `system`-сообщение. | Return a validated ``schema`` instance (structured/controlled generation). | `src/openspec_archaeologist/llm.py::structured:145` | ✅ | ✅ |
| 1.4 | API Open AI | Второй провайдер LLM | Подключение к API модели: клиент, ключ, выбор модели. | Immutable snapshot of the runtime configuration. | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env`, `src/openspec_archaeologist/llm.py::available_providers:34` | ✅ | ✅ |
| 1.5 | Диалоговый режим | Состояние и краткосрочная память | Диалоговый режим — передача истории сообщений между вызовами. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 1.6 | Как работают LLM | Структурированный вывод LLM | Базовый инструктивный вызов чат-модели. | Plain text completion. | `src/openspec_archaeologist/llm.py::ask:135`, `src/openspec_archaeologist/llm.py::structured:145` | ✅ | ✅ |
| 1.7 | Контролируемая генерация | Структурированный вывод LLM | Контролируемая генерация — получение сразу валидированного объекта (без парсинга текста). | Return a validated ``schema`` instance (structured/controlled generation). | `src/openspec_archaeologist/llm.py::structured:145` | ✅ | ✅ |
| 1.8 | Структурированная генерация LLM | Структурированный вывод LLM | Структурированная генерация — ответ модели по заданной JSON-схеме. | Return a validated ``schema`` instance (structured/controlled generation). | `src/openspec_archaeologist/llm.py::structured:145`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| 1.9 | Итоги | Структурированный вывод LLM | Итоги занятия 1. | Замыкает трассировку «раздел → код → требование» для критерия курса **1**. | — | ✅ | ✅ |

## 2. З2 Архитектурные паттерны.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 2.1 | Введение | Оркестрация на LangGraph с паттернами MAS | Вводная о паттернах мультиагентных систем. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 2.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей ноутбука. | Зависимости — пакетом из `pyproject.toml` (`langgraph`, `langchain-*`, ...). | — | ✅ | — |
| 2.3 | Ключевые понятия | Оркестрация на LangGraph с паттернами MAS | State / Nodes / Edges — базовые понятия графа. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 2.4 | State | Состояние и краткосрочная память | State — общее состояние графа (TypedDict с каналами). | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 2.5 | Узлы (Nodes) | Оркестрация на LangGraph с паттернами MAS | Узлы — функции-шаги графа. | Каждая персона — узел: `explore/analyze/spec_author/validate/curator`. | — | ✅ | ✅ |
| 2.6 | LangGraph | Оркестрация на LangGraph с паттернами MAS | LangGraph — фреймворк для агентов как графа (State/Nodes/Edges). | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 2.7 | Специальные узлы | Оркестрация на LangGraph с паттернами MAS | Специальные узлы `START`/`END`. | Задают вход (`START → explore`) и выход (`curator → END`). | — | ✅ | — |
| 2.8 | Ребра (Edges) | Оркестрация на LangGraph с паттернами MAS | Ребра — переходы между узлами; условные — ветвление. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 2.9 | Генератор запроса (Query generator) | Структурированный вывод LLM | Паттерн «генератор запроса» — превращение сырья в структурированный план. | Output of the Analyst persona: the domain decomposition of the repo. | `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| 2.10 | Роутер (Router) | Оркестрация на LangGraph с паттернами MAS | Router — выбор ветки по состоянию. | Router: go to spec_author, or short-circuit to curator when empty. | `src/openspec_archaeologist/crew/router.py::route:13`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| 2.11 | Chain-of-thought-запрос (CoT quering) | Структурированный вывод LLM | CoT — пошаговые инструкции модели. | Return a validated ``schema`` instance (structured/controlled generation). | `src/openspec_archaeologist/llm.py::structured:145` | ✅ | ✅ |
| 2.12 | Рефлектор (Reflector) | Оркестрация на LangGraph с паттернами MAS | Reflector — цикл «критика → ревизия» до `ok` или лимита. | Reflector: 'revise' (loop) or 'curate' (done). | `src/openspec_archaeologist/crew/router.py::reflect:21`, `src/openspec_archaeologist/models.py::Critique:124` | ✅ | ✅ |
| 2.13 | Human-in-the-loop (HITL) | — | HITL — подтверждение шага человеком. | Пока **не реализовано** (опционально; в design отмечено как возможное расширение). | концепт | — | ✅ |
| 2.14 | Cамосогласованность (Self-consistency) | — | Self-consistency — N прогонов + мажоритарный выбор. | Кандидат на улучшение стабильности разложения доменов; **пока не реализовано**. | концепт | — | ✅ |
| 2.15 | Фильтр (Guardrails) | Обработка ошибок и трассировка | Guardrails — фильтр невалидного/выдуманного. | Validator verdict over the reconstructed specs (Reflector loop input). | `src/openspec_archaeologist/models.py::Critique:124`, `src/openspec_archaeologist/models.py::CritiqueIssue:113` | ✅ | ✅ |
| 2.16 | Итоги | Оркестрация на LangGraph с паттернами MAS | Итоги занятия 2. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 2.17 | Заключение | Матрица соответствия разделам | Заключение занятия 2. | Замыкает трассировку «раздел → код → требование» для занятия 2. | — | ✅ | — |

## 3. З3 Память и состояние.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 3.1 | Введение | Матрица соответствия разделам | Вводная о памяти и состоянии в мультиагентных системах. | Задаёт два контура памяти крю: краткосрочный (каналы `messages`/`scratch` в состоянии графа) и долгосрочный (… | — | ✅ | ✅ |
| 3.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей ноутбука. | Модуль памяти — часть пакета; ставится тем же `pip install -e .`. | — | ✅ | — |
| 3.3 | Для чего нужна память в MAS | Долгосрочная память персон | Координация, планирование, персонализация, экономия контекста. | Append a long-term observation about repo to memory/<repo>.md. | `src/openspec_archaeologist/memory.py::save_observation:81`, `src/openspec_archaeologist/memory.py::load_observations:99` | ✅ | ✅ |
| 3.4 | Какой должна быть память в мультиагентных системах | Состояние и краткосрочная память | Требования к памяти: контекст, ограниченность, переносимость. | Fold note into the rolling summary with oldest-first truncation. | `src/openspec_archaeologist/memory.py::rolling_summary:55`, `src/openspec_archaeologist/memory.py::approx_tokens:42` | ✅ | ✅ |
| 3.5 | Понятия памяти и состояния в мультиагентных системах | Состояние и краткосрочная память | Память — накопление информации о взаимодействиях; состояние — текущий снимок графа. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 3.6 | Trimming messages | Состояние и краткосрочная память | Обрезка истории диалога до последних N сообщений. | Return the most recent keep_last messages (dialog short-term memory). | `src/openspec_archaeologist/memory.py::trim_messages:37` | ✅ | ✅ |
| 3.7 | Trimming by tokens | Состояние и краткосрочная память | Обрезка истории по бюджету токенов. | Keep the tail of text within an approximate token budget. | `src/openspec_archaeologist/memory.py::trim_by_tokens:47`, `src/openspec_archaeologist/memory.py::approx_tokens:42` | ✅ | ✅ |
| 3.8 | Messages summarization | Состояние и краткосрочная память | Свёртка истории в краткое резюме. | Fold note into the rolling summary with oldest-first truncation. | `src/openspec_archaeologist/memory.py::rolling_summary:55` | ✅ | ✅ |
| 3.9 | Управление краткосрочной памятью | Состояние и краткосрочная память | Обрезка/суммаризация истории сообщений. | Return the most recent keep_last log lines (short-term trimming). | `src/openspec_archaeologist/memory.py::trim_log:32` | ✅ | ✅ |
| 3.10 | Управление долгосрочной памятью | Долгосрочная память персон | Хранение опыта между сессиями (файл/БД). | Append a long-term observation about repo to memory/<repo>.md. | `src/openspec_archaeologist/memory.py::save_observation:81`, `src/openspec_archaeologist/memory.py::load_observations:99` | ✅ | ✅ |
| 3.11 | Основные виды памяти | Состояние и краткосрочная память | Краткосрочная (в пределах сессии/конtext) и долгосрочная (между сессиями). | MEMORY_DIR = Path('memory') | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27`, `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 3.12 | Особенности управления состоянием | Состояние и краткосрочная память | Узлы возвращают частичные обновления, рантайм мержит каналы. | Node: produce ``code_map`` and record the analysis summary. | `src/openspec_archaeologist/crew/explorer.py::explore:30` | ✅ | ✅ |
| 3.13 | Виды состояний | Состояние и краткосрочная память | Общее/приватное, краткосрочное/долгосрочное состояние. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 3.14 | Практическая реализация состояния через LangGraph | Состояние и краткосрочная память | TypedDict-состояние + StateGraph. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 3.15 | Состояние в мультиагентных системах | Состояние и краткосрочная память | Общее состояние, разделяемое агентами. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 3.16 | Итоги | Состояние и краткосрочная память | Итоги занятия 3. | Оба контура памяти реализованы: обрезка/суммаризация + файловый стор. | — | ✅ | ✅ |
| 3.17 | Дополнительные материалы | Матрица соответствия разделам | Ссылки на дополнительные материалы занятия. | MEMORY_DIR = Path('memory') | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27`, `src/openspec_archaeologist/memory.py::MEMORY_DIR.resolve` | ✅ | ✅ |

## 4. З4доп Протоколы (доп).ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 4.1 | Введение | Матрица соответствия разделам | Доп. материал к занятию о протоколах. | Соответствие доп. материалам фиксируется матрицей; протокол в продукте — A2A (ADR-006). | — | ✅ | ✅ |
| 4.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей. | Один пакет, один `pip install -e .`. | — | ✅ | — |
| 4.3 | KQML (Knowledge Query and Manipulation Language) | Протокол межагентного взаимодействия | Классический язык речевых актов KQML. | performative: str | `src/openspec_archaeologist/a2a.py::A2AMessage.performative`, `src/openspec_archaeologist/a2a.py::A2AMessage:22`, `src/openspec_archaeologist/a2a.py::A2AMessage.__dataclass_fields__`, `src/openspec_archaeologist/a2a.py::A2AMessage.__doc__` | ✅ | ✅ |
| 4.4 | Agent Network Protocol (ANP) | Матрица соответствия разделам | Децентрализованный протокол для веб-агентов. | Не порождается: продукт работает in-process, внешняя сеть агентов вне критериев курса. | — | ✅ | ✅ |
| 4.5 | Протоколы взаимодействия агентов | Протокол межагентного взаимодействия | Обзор протоколов: KQML, ANP. | A task that flows between two agents, tracking its lifecycle history. | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| 4.6 | Способы определения ролей | Матрица соответствия разделам | Промпт / дообучение / инструменты. | Роли заданы промптами; инструменты общие в `tools.py`. | — | ✅ | ✅ |
| 4.7 | 1. Системные инструкции (промпты) | Оркестрация на LangGraph с паттернами MAS | Роль через системный промпт. | SYSTEM = 'Ты — SpecAuthor в агентской крю OpenSpec Archaeologist.\nТы восстанавливаешь спе | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | ✅ | ✅ |
| 4.8 | 2. Дообучение LLM-агента для конкретной роли | Матрица соответствия разделам | Роль через fine-tuning. | Не порождается: дообучение не требуется — роли полностью задаются промптами и схемами выхода. | — | ✅ | ✅ |
| 4.9 | 3. Доступ к определенным инструментам | Инструменты и RAG в одном вызове | Роль через набор инструментов. | Критерий 5 курса: LLM + ≥2 инструмента — `analyze_repo`, `search_code` (RAG), `read_file`, `list_tree`. | — | ✅ | ✅ |
| 4.10 | Методы создания ролей | Матрица соответствия разделам | Как физически создаётся роль. | В крю — SYSTEM-промпты (см. ниже) + типизированный выход; без файнтюна. | — | ✅ | ✅ |
| 4.11 | Риски и потенциальные проблемы | Обработка ошибок и трассировка | Риски MAS: галлюцинации, конфликты, утечки. | A task that flows between two agents, tracking its lifecycle history. | `src/openspec_archaeologist/a2a.py::A2ATask:45`, `src/openspec_archaeologist/crew/validator.py::SYSTEM:18` | ✅ | ✅ |
| 4.12 | Роли агентов в мультиагентной системе | Матрица соответствия разделам | Роли и их назначение. | 6 персон `src/openspec_archaeologist/crew/` с однострочными контрактами в docstring. | — | ✅ | ✅ |

## 5. З4 Протоколы и координация.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 5.1 | Введение | Матрица соответствия разделам | Вводная о протоколах и координации агентов. | Занятие 4 закрывает критерий 4 курса (≥2 агента + протокол): в крю 6 агентов и A2A-обмен SpecAuthor↔Validator. | — | ✅ | ✅ |
| 5.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей ноутбука. | Протокол и крю — один пакет; ставится тем же `pip install -e .`. | — | ✅ | — |
| 5.3 | Чем важна координация ИИ-агентов | Оркестрация на LangGraph с паттернами MAS | Без координации агенты дублируют и конфликтуют. | Router: go to spec_author, or short-circuit to curator when empty. | `src/openspec_archaeologist/crew/router.py::route:13` | ✅ | ✅ |
| 5.4 | 1. Централизованная координация | Оркестрация на LangGraph с паттернами MAS | Супервайзор раздаёт задачи. | Router: go to spec_author, or short-circuit to curator when empty. | `src/openspec_archaeologist/crew/router.py::route:13`, `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 5.5 | 2. Децентрализованная координация | Протокол межагентного взаимодействия | Агенты договариваются напрямую, без центра. | A task that flows between two agents, tracking its lifecycle history. | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| 5.6 | 3. Иерархическая координация | Оркестрация на LangGraph с паттернами MAS | Супервайзор + подагенты-специалисты. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 5.7 | Виды координации | Оркестрация на LangGraph с паттернами MAS | Централизованная / децентрализованная / иерархическая. | Reflector: 'revise' (loop) or 'curate' (done). | `src/openspec_archaeologist/crew/router.py::reflect:21` | ✅ | ✅ |
| 5.8 | Координация агентов | Оркестрация на LangGraph с паттернами MAS | Кто и как направляет работу агентов. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 5.9 | Преимущества определения ролей | Оркестрация на LangGraph с паттернами MAS | Узкая роль = меньше галлюцинаций, проще отладка. | SYSTEM = 'Ты — SpecAuthor в агентской крю OpenSpec Archaeologist.\nТы восстанавливаешь спе | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | ✅ | ✅ |
| 5.10 | Способы определения ролей | Матрица соответствия разделам | Промпты, дообучение, инструменты. | В крю роль задаётся промптом + доступными инструментами; дообучение не используется. | — | ✅ | ✅ |
| 5.11 | 1. Сотрудничество | Оркестрация на LangGraph с паттернами MAS | Агенты делят общий конвейер/состояние. | Node: produce ``code_map`` and record the analysis summary. | `src/openspec_archaeologist/crew/explorer.py::explore:30` | ✅ | ✅ |
| 5.12 | 2. Конкуренция | Матрица соответствия разделам | Несколько кандидатов, побеждает лучший. | Не порождается данным продуктом: реконструкция одна, а качество обеспечивает конкурентная проверка Validator'… | концепт | — | ✅ |
| 5.13 | 3. Кооперация | Оркестрация на LangGraph с паттернами MAS | Агенты итеративно улучшают общий результат. | Reflector: 'revise' (loop) or 'curate' (done). | `src/openspec_archaeologist/crew/router.py::reflect:21` | ✅ | ✅ |
| 5.14 | Типы коллаборации | Оркестрация на LangGraph с паттернами MAS | Сотрудничество / конкуренция / кооперация. | Используются сотрудничество (конвейер) и кооперация (цикл правок); конкуренция кандидатов в крю не порождаетс… | — | ✅ | ✅ |
| 5.15 | Роли агентов в мультиагентной системе | Матрица соответствия разделам | Роль = зона ответственности агента. | 6 персон с узкими ролями: Explorer, Analyst, Router, SpecAuthor, Validator, Curator — каждый живёт в своём мо… | — | ✅ | ✅ |
| 5.16 | Преимущества протоколов при создании мультиагентных систем | Протокол межагентного взаимодействия | Наблюдаемость, воспроизводимость, замена транспорта. | A task that flows between two agents, tracking its lifecycle history. | `src/openspec_archaeologist/a2a.py::A2ATask.transcript`, `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| 5.17 | FIPA-ACL | Протокол межагентного взаимодействия | Классика речевых актов (request/inform/...). | performative: str | `src/openspec_archaeologist/a2a.py::A2AMessage.performative` | ✅ | ✅ |
| 5.18 | Agent-to-Agent Protocol (A2A) | Протокол межагентного взаимодействия | Протокол задач между автономными агентами. | A task that flows between two agents, tracking its lifecycle history. | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| 5.19 | Agent Connect Protocol (ACP) | Матрица соответствия разделам | Протокол агент-платформенного чат-обмена. | Не порождается данным продуктом: выбран A2A (ADR-006); ACP-совместимость не требуется критериями курса. | — | ✅ | ✅ |
| 5.20 | Современные протоколы | Протокол межагентного взаимодействия | FIPA-ACL, A2A, ACP, KQML, ANP. | Выбран A2A (ADR-006): минимальный жизненный цикл задачи + структурные конверты, без сетевого сервера. | — | ✅ | ✅ |
| 5.21 | Протоколы взаимодействия агентов | Протокол межагентного взаимодействия | Формальный язык обмена между агентами. | A task that flows between two agents, tracking its lifecycle history. | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| 5.22 | Итоги | Протокол межагентного взаимодействия | Итоги занятия 4. | Координация и протокол реализованы: Router/Reflector + A2A-обмен с transcript. | — | ✅ | ✅ |

## 6. З5доп RAG (доп).ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 6.1 | Введение | Матрица соответствия разделам | Доп. материал к занятию 5. | Соответствие фиксируется матрицей; RL-обучение и внешние vector DB в продукте не порождаются. | — | ✅ | ✅ |
| 6.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей. | Один пакет; numpy уже в зависимостях для векторного поиска. | — | ✅ | — |
| 6.3 | LLM как RL-агент | Матрица соответствия разделам | Обучение с подкреплением для агентов. | Reflector: 'revise' (loop) or 'curate' (done). | `src/openspec_archaeologist/crew/router.py::reflect:21` | ✅ | ✅ |
| 6.4 | Пример работы ChromaDB | Матрица соответствия разделам | Демо векторной БД ChromaDB. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |

## 7. З5 Инструменты и RAG.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 7.1 | Введение | Матрица соответствия разделам | Вводная об инструментах и RAG. | Занятие 5 закрывает критерий 5 курса: LLM + ≥2 инструмента, включая RAG-поиск по коду. | — | ✅ | ✅ |
| 7.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей. | Инструменты — часть пакета; один `pip install -e .`. | — | ✅ | — |
| 7.3 | Общая схема работы инструментов | Инструменты и RAG в одном вызове | LLM решает, какой инструмент вызвать, получает результат в контекст. | Passive scan: OpenSpec presence + spec/changes evidence (no network, no LLM). | `src/openspec_archaeologist/tools.py::analyze_repo:43` | ✅ | ✅ |
| 7.4 | Инструменты Open AI в Python | Структурированный вывод LLM | SDK-инструменты: function calling, схемы. | Providers that are configured *right now* (have a usable token). | `src/openspec_archaeologist/llm.py::available_providers:34`, `src/openspec_archaeologist/llm.py::active_provider:29`, `src/openspec_archaeologist/llm.py::structured:145` | ✅ | ✅ |
| 7.5 | Вызов LLM с инструментом | Инструменты и RAG в одном вызове | Один вызов LLM + один инструмент. | SpecAuthor в каждом шаге получает RAG-чанки через `CodeIndex.search` — инструмент внутри LLM-узла. | — | ✅ | ✅ |
| 7.6 | Вызов LLM с несколькими инструментами (multi-tool call) | Инструменты и RAG в одном вызове | Несколько инструментов за один шаг. | Node: produce ``code_map`` and record the analysis summary. | `src/openspec_archaeologist/crew/explorer.py::explore:30` | ✅ | ✅ |
| 7.7 | Паттерн Tool executor (multi-turn call) | Инструменты и RAG в одном вызове | Цикл LLM↔инструменты до финального ответа. | Автономный ReAct-цикл не порождается: инструменты вызывает детерминированный узел графа — воспроизводимее и д… | — | ✅ | ✅ |
| 7.8 | Сколько инструментов передавать? | Инструменты и RAG в одном вызове | Баланс: больше инструментов — шире возможности, но шумнее выбор. | В крю 5 компактных инструментов с узкими контрактами — по одному на тип вопроса. | — | ✅ | ✅ |
| 7.9 | Представление инструментов в LLM | Структурированный вывод LLM | Схема инструмента для модели (имя, описание, параметры). | Passive filesystem scan of the target repository (adapted from sdd-trainer). | `src/openspec_archaeologist/models.py::RepoAnalysis:18`, `src/openspec_archaeologist/models.py::RepoAnalysis.model_fields` | ✅ | ✅ |
| 7.10 | Инструменты для LLM | Инструменты и RAG в одном вызове | Функции, которые LLM-шаг может вызвать. | 5 инструментов: `analyze_repo`, `read_file`, `list_tree`, `clone_repo`, `search_code` (RAG) + `search_docs`. | — | ✅ | ✅ |
| 7.11 | Tools | Инструменты и RAG в одном вызове | Практика: набор инструментов пакета. | `tools.py` — единая точка: скан, чтение, дерево, клон, RAG-индекс, докпоиск, языки. | — | ✅ | ✅ |
| 7.12 | Общая идея Augmented Generation | Инструменты и RAG в одном вызове | Генерация, обогащённая найденным контекстом. | SYSTEM = 'Ты — SpecAuthor в агентской крю OpenSpec Archaeologist.\nТы восстанавливаешь спе | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | ✅ | ✅ |
| 7.13 | Общая идея Retrieval | Инструменты и RAG в одном вызове | Поиск релевантного по векторному сходству. | Top-k chunks by cosine similarity. | `src/openspec_archaeologist/tools.py::CodeIndex.search` | ✅ | — |
| 7.14 | Реализация простейшего RAG | Инструменты и RAG в одном вызове | Минимальный RAG: чанк → вектор → top-k. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| 7.15 | Векторные базы данных | Матрица соответствия разделам | Chroma/Qdrant/FAISS — хранение векторов. | Внешняя vector DB не порождается: in-memory numpy достаточно для корпуса одного репозитория (ADR-010). | — | ✅ | — |
| 7.16 | RAG как инструмент | Инструменты и RAG в одном вызове | Поиск — равноправный инструмент агента. | `search_code` вызывается узлами SpecAuthor/Validator из общего `_index` в состоянии графа. | — | ✅ | ✅ |
| 7.17 | RAG | Инструменты и RAG в одном вызове | Retrieval-Augmented Generation. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| 7.18 | Итоги | Инструменты и RAG в одном вызове | Итоги занятия 5. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex:122`, `src/openspec_archaeologist/tools.py::CodeIndex.__name__` | ✅ | ✅ |
| 7.19 | Заключение | Воспроизводимость ноутбуков курса | Заключение блока. | Все ноутбуки курса прогоняются локально до рабочих выводов — этот включён. | — | ✅ | — |

## 8. З6 MCP.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 8.1 | Введение | Матрица соответствия разделам | Вводная о MCP и внешних интеграциях. | Занятие 6 закрывает требование «Экспозиция инструментов через MCP»: у крю есть рабочий MCP-сервер. | — | ✅ | ✅ |
| 8.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей. | MCP-сервер — часть пакета; SDK `mcp` уже в зависимостях. | — | ✅ | — |
| 8.3 | Что такое MCP | Экспозиция инструментов через MCP | Открытый протокол Model Context Protocol для инструментов агента. | mcp = FastMCP('openspec-archaeologist') | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools`, `src/openspec_archaeologist/mcp_server.py::mcp.name` | ✅ | ✅ |
| 8.4 | Устанавливаем зависимости | Воспроизводимость ноутбуков курса | Установка зависимостей демо. | Зависимости фиксируются в `pyproject.toml`; отдельной установки не нужно. | — | ✅ | — |
| 8.5 | Создаем тестовую базу данных | Матрица соответствия разделам | Тестовая БД для демо. | Passive scan: OpenSpec presence + spec/changes evidence (no network, no LLM). | `src/openspec_archaeologist/tools.py::analyze_repo:43` | ✅ | ✅ |
| 8.6 | Загружаем таблицу | Матрица соответствия разделам | Загрузка данных в таблицу. | Relative paths of all files under the repo (bounded). | `src/openspec_archaeologist/tools.py::list_tree:106` | ✅ | ✅ |
| 8.7 | Postgre БД сервер | Матрица соответствия разделам | Курсовой пример: БД как MCP-ресурс. | Postgres-демо не порождается: наш сервер экспонирует инструменты археолога, а не БД. | — | ✅ | — |
| 8.8 | Проверяем работоспособность клиента БД | Экспозиция инструментов через MCP | Проверка связки клиент-сервер. | Связка проверена автотестом `tests/test_mcp_server.py` (list_tools + call_tool). | — | ✅ | — |
| 8.9 | Мини-клиент БД | Экспозиция инструментов через MCP | Клиент к источнику данных. | mcp = FastMCP('openspec-archaeologist') | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` | ✅ | ✅ |
| 8.10 | MCP-сервер | Экспозиция инструментов через MCP | Собственно сервер протокола. | `mcp_server.py`: FastMCP + 4 инструмента; запуск `python -m openspec_archaeologist.mcp_server`. | — | ✅ | ✅ |
| 8.11 | Код клиента | Матрица соответствия разделам | Разбор клиентского кода курса. | mcp = FastMCP('openspec-archaeologist') | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` | ✅ | ✅ |
| 8.12 | MCP tool в Open AI tool | Структурированный вывод LLM | Конвертация MCP-инструмента в OpenAI tool schema. | mcp = FastMCP('openspec-archaeologist') | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` | ✅ | ✅ |
| 8.13 | MCP Tool Caller | Экспозиция инструментов через MCP | Агент, вызывающий MCP-инструменты. | Любой внешний агент может вызвать крю-инструменты; RAG остаётся in-process (нужен ключ эмбеддингов хоста). | — | ✅ | ✅ |
| 8.14 | MCP-клиент (ручной) | Экспозиция инструментов через MCP | Ручной клиент протокола. | mcp = FastMCP('openspec-archaeologist') | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` | ✅ | ✅ |

## 9. З7 Метрики.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 9.1 | Введение | Матрица соответствия разделам | Вводная о метриках эффективности и качества MAS. | Занятие 7 закрывает два требования: «Метрика эффективности» (токены и стоимость) и «Метрика качества» (reward… | — | ✅ | ✅ |
| 9.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей для подсчёта токенов. | `tiktoken` уже в зависимостях пакета — метрики воспроизводимы из коробки. | — | ✅ | — |
| 9.3 | Библиотека tiktoken | Метрика эффективности | Точный токенайзер OpenAI-моделей. | Token count via tiktoken; falls back to ~4 chars/token offline. | `src/openspec_archaeologist/metrics.py::count_tokens:56`, `src/openspec_archaeologist/memory.py::approx_tokens:42` | ✅ | ✅ |
| 9.4 | Токены в reasoning-моделях | Метрика эффективности | Reasoning-токены: модель думает перед ответом, это тоже оплаченные output-токены. | Feed a LangChain AIMessage: reads usage_metadata if present. | `src/openspec_archaeologist/metrics.py::TokenMeter.record`, `src/openspec_archaeologist/metrics.py::TokenMeter:87` | ✅ | ✅ |
| 9.5 | Количество токенов и стоимость вызова LLM | Метрика эффективности | Цена = prompt-токены × прайс_in + completion-токены × прайс_out (за 1M). | (input, output) USD per 1M tokens; env overrides win. | `src/openspec_archaeologist/metrics.py::price_for:44`, `src/openspec_archaeologist/metrics.py::PRICES:27` | ✅ | ✅ |
| 9.6 | Подсчет токенов и цены работы LLM-агента | Метрика эффективности | Живой вызов агента и подсчёт реальной цены. | Plain text completion. | `src/openspec_archaeologist/llm.py::ask:135`, `src/openspec_archaeologist/metrics.py::METER:150` | ✅ | ✅ |
| 9.7 | Метрики эффективности | Метрика эффективности | Учёт расхода токенов и стоимости вызовов LLM. | Accumulates LLM usage per model and prices the run (course 7: efficiency). | `src/openspec_archaeologist/metrics.py::TokenMeter:87` | ✅ | ✅ |
| 9.8 | Проведение экспериментов | Метрика эффективности | Серия вызовов — мини-эксперимент на эффективность. | Flat JSON-friendly dict for reports (eval/ writes these). | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`, `src/openspec_archaeologist/llm.py::ask:135`, `src/openspec_archaeologist/metrics.py::METER:150` | ✅ | ✅ |
| 9.9 | Основные метрики качества работы MAS | Метрика качества | Обзор семейства метрик качества. | Каждая курсовая метрика имеет реализацию или честное «не порождается» (Elo); precision/recall/F1 против groun… | — | ✅ | ✅ |
| 9.10 | Пример: автоматическая награда (симуляция) | Метрика качества | Награда без LLM — по совпадению токенов с эталоном. | Automatic reward: Jaccard overlap of content tokens, 0..1 (no LLM). | `src/openspec_archaeologist/metrics.py::reward_simulation:169` | ✅ | ✅ |
| 9.11 | Пример: награда через LLM-as-a-judge | Метрика качества | Живой вызов LLM-судьи со structured output. | Reward via LLM-as-a-judge (structured output; course 7). | `src/openspec_archaeologist/metrics.py::llm_judge_reward:189` | ✅ | ✅ |
| 9.12 | Reward (score) | Метрика качества | Скалярная награда 0..1 за ответ агента. | Automatic reward: Jaccard overlap of content tokens, 0..1 (no LLM). | `src/openspec_archaeologist/metrics.py::reward_simulation/llm_judge_reward`, `src/openspec_archaeologist/metrics.py::reward_simulation:169`, `src/openspec_archaeologist/metrics.py::llm_judge_reward:189` | ✅ | ✅ |
| 9.13 | Пример: автоматический Error Rate (ER) | Метрика качества | Живая серия вызовов с try/except — ER по факту. | Share of failed runs (course 7: Error Rate, ER). | `src/openspec_archaeologist/metrics.py::error_rate:160`, `src/openspec_archaeologist/llm.py::ask:135` | ✅ | ✅ |
| 9.14 | Success/Error rate | Метрика качества | Доля успешных и упавших запусков серии. | Share of successful runs (course 7: Success Rate). | `src/openspec_archaeologist/metrics.py::success_rate/error_rate`, `src/openspec_archaeologist/metrics.py::success_rate:155`, `src/openspec_archaeologist/metrics.py::error_rate:160` | ✅ | ✅ |
| 9.15 | Пример: SbS-оценка через LLM-as-a-judge | Метрика качества | Живое парное сравнение двух ответов. | Side-by-side comparison via LLM-as-a-judge: A, B or TIE. | `src/openspec_archaeologist/metrics.py::sbs_judge:201` | ✅ | ✅ |
| 9.16 | Агент для SbS-оценки | Метрика качества | Курсовой агент-судья для серии пар. | Side-by-side comparison via LLM-as-a-judge: A, B or TIE. | `src/openspec_archaeologist/metrics.py::sbs_judge:201` | ✅ | ✅ |
| 9.17 | Win Rate-оценка | Метрика качества | Доля побед одной из сторон по серии SbS-вердиктов. | Share of judged pairs won by `winner` ('A'|'B'|'TIE' counted separately). | `src/openspec_archaeologist/metrics.py::win_rate:213` | ✅ | ✅ |
| 9.18 | Side-by-side-оценка | Метрика качества | Итоговая сводка SbS-эксперимента. | Share of judged pairs won by `winner` ('A'|'B'|'TIE' counted separately). | `src/openspec_archaeologist/metrics.py::win_rate:213` | ✅ | ✅ |
| 9.19 | Elo-рейтинг | Матрица соответствия разделам | Рейтинг игроков по итогам многих матчей. | Elo не порождается: нужна лига из нескольких систем и много матчей; у нас одна система против ground truth (e… | концепт | — | — |
| 9.20 | Оценка SbS/WR | Метрика качества | Парное сравнение двух ответов (side-by-side) и доля побед (win rate). | Side-by-side comparison via LLM-as-a-judge: A, B or TIE. | `src/openspec_archaeologist/metrics.py::sbs_judge/win_rate`, `src/openspec_archaeologist/metrics.py::sbs_judge:201`, `src/openspec_archaeologist/metrics.py::win_rate:213` | ✅ | ✅ |
| 9.21 | Прочие метрики качества | Метрика качества | Точностные метрики против эталона. | eval-harness (ADR-012) считает precision/recall/F1 реконструкции против скрытых спек — главная метрика продук… | — | ✅ | — |
| 9.22 | Метрики качества | Метрика качества | Вводная о метриках качества работы MAS. | В `metrics.py` реализованы: reward (симуляция + LLM-as-a-judge), Success/Error Rate, SbS-сравнение и Win Rate. | — | ✅ | ✅ |
| 9.23 | Проведение экспериментов (2) | Метрика эффективности | Финальный эксперимент: сводка метрик серии. | Flat JSON-friendly dict for reports (eval/ writes these). | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`, `src/openspec_archaeologist/metrics.py::METER:150`, `src/openspec_archaeologist/metrics.py::json` | ✅ | ✅ |
| 9.24 | Заключение | Матрица соответствия разделам | Выводы занятия. | Обе половины З7 закрыты кодом: эффективность (TokenMeter/PRICES) и качество (reward/ER/SbS/WR). | — | ✅ | — |
| 9.25 | Итоги | Матрица соответствия разделам | Итоговая матрица занятия. | Требования «Метрика эффективности» и «Метрика качества» закрыты этим занятием; матрица соответствия ведётся в… | — | ✅ | — |

## 10. З8 Практикум.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 10.1 | Введение | Матрица соответствия разделам | Практикум: инкрементальная разработка мультиагентной e-commerce системы. | Продукт и есть выполненный практикум: LangGraph-граф из шести агентов, RAG, инструменты, память, протоколы и… | — | ✅ | ✅ |
| 10.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Установка зависимостей практикума. | Пакет ставится одной командой из pyproject; все зависимости зафиксированы версиями. | — | ✅ | — |
| 10.3 | Архитектура мультиагентной системы | Оркестрация на LangGraph с паттернами MAS | Схема MAS практикума: основной граф + подграфы RAG и tools. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 10.4 | Гиперпараметры | Воспроизводимость ноутбуков курса | Настройки моделей и поведения MAS. | Immutable snapshot of the runtime configuration. | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env` | ✅ | ✅ |
| 10.5 | Вспомогательные функции для метрик | Метрика эффективности | Метрики практикума: токены, цена, время. | METER = TokenMeter() | `src/openspec_archaeologist/metrics.py::METER:150` | ✅ | ✅ |
| 10.6 | Обертки над LLM и embeddings | Структурированный вывод LLM | Единые обертки: llm_call и embeddings. | PROVIDERS = ('litellm', 'gigachat') | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29` | ✅ | ✅ |
| 10.7 | ACL-сообщения между графами | Протокол межагентного взаимодействия | FIPA-ACL перформативы для обмена между агентами/подграфами. | `src/openspec_archaeologist/a2a.py` — A2AMessage/A2ATask с перформативами (З4): запрос/ответ/делегирование ка… | — | ✅ | ✅ |
| 10.8 | Подготовка Markdown-документов для RAG | Инструменты и RAG в одном вызове | Корпус документов для индексации. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| 10.9 | Разбиение документов на чанки | Инструменты и RAG в одном вызове | Чанкинг документов для эмбеддингов. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex.build`, `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| 10.10 | Построение in-memory vector store | Инструменты и RAG в одном вызове | In-memory хранилище векторов чанков. | Tiny local vector index: chunk → embed → cosine search. | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | — |
| 10.11 | Поиск по векторному индексу | Инструменты и RAG в одном вызове | Семантический top-k поиск по корпусу. | Top-k chunks by cosine similarity. | `src/openspec_archaeologist/tools.py::CodeIndex.search` | ✅ | — |
| 10.12 | Создание таблиц | Матрица соответствия разделам | SQLite-таблицы e-commerce демо. | SQLite-стор не порождается: состояние графа — TypedDict in-memory, долгосрочная память — файлы наблюдений (me… | концепт | — | — |
| 10.13 | Инструменты для agentic-подграфа | Инструменты и RAG в одном вызове | Python-функции-инструменты для tool-calling агента. | `tools.py`: analyze_repo, read_file, list_tree, detect_languages + CodeIndex — те же инструменты экспонирован… | — | ✅ | ✅ |
| 10.14 | Cхемы инструментов | Структурированный вывод LLM | Pydantic-схемы аргументов инструментов. | `src/openspec_archaeologist/models.py` — схемы структурированного вывода агентов (RepoAnalysis, DomainMap, Cr… | — | ✅ | ✅ |
| 10.15 | Состояния графов | Состояние и краткосрочная память | TypedDict-состояния графов агентов. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 10.16 | Ноды графа | Оркестрация на LangGraph с паттернами MAS | Функции-ноды LangGraph подграфов. | Ноды — агенты crew: explorer, analyst, curator, router, spec_author, validator; каждая нода = один LLM-шаг со… | — | ✅ | ✅ |
| 10.17 | Компиляция RAG-подграфа | Оркестрация на LangGraph с паттернами MAS | Компиляция подграфа RAG-агента. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 10.18 | Примеры работы RAG-агента | Инструменты и RAG в одном вызове | Живой пример RAG-поиска. | Top-k chunks by cosine similarity. | `src/openspec_archaeologist/tools.py::CodeIndex.search` | ✅ | — |
| 10.19 | RAG-агент | Инструменты и RAG в одном вызове | Подграф ответов с поиском по корпусу. | Роль RAG-агента выполняет Explorer: CodeIndex.search заземляет его наблюдения в код репозитория. | — | ✅ | ✅ |
| 10.20 | Ноды графа | Оркестрация на LangGraph с паттернами MAS | Функции-ноды LangGraph подграфов. | Ноды — агенты crew: explorer, analyst, curator, router, spec_author, validator; каждая нода = один LLM-шаг со… | — | ✅ | ✅ |
| 10.21 | Компиляция agentic-подграфа | Оркестрация на LangGraph с паттернами MAS | Компиляция tool-calling подграфа. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 10.22 | Примеры работы agentic-подграфа | Воспроизводимость ноутбуков курса | Следы работы tool-calling агента. | Полные прогоны с инструментами зафиксированы в eval-артефактах: report.json содержит результаты analyze_repo. | — | ✅ | — |
| 10.23 | Tool-calling агент | Инструменты и RAG в одном вызове | Агент с вызовом Python-инструментов. | Passive scan: OpenSpec presence + spec/changes evidence (no network, no LLM). | `src/openspec_archaeologist/tools.py::analyze_repo:43` | ✅ | ✅ |
| 10.24 | Роутер основного графа | Оркестрация на LangGraph с паттернами MAS | Условное ветвление по意图 запроса. | `src/openspec_archaeologist/crew/router.py` — классификация запроса (structured output) и выбор следующего уз… | — | ✅ | ✅ |
| 10.25 | Ноды  графа | Оркестрация на LangGraph с паттернами MAS | Ноды основного графа. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 10.26 | Финальный guardrail | Метрика качества | Контроль качества финального ответа. | Validator — наш guardrail: критика реконструкции, цикл исправлений max_cycles, только валидный результат выхо… | — | ✅ | ✅ |
| 10.27 | Компиляция основного графа | Оркестрация на LangGraph с паттернами MAS | Сборка и компиляция основного графа. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 10.28 | Основной агент | Оркестрация на LangGraph с паттернами MAS | Главный граф-оркестратор практикума. | Compile and return the archaeologist graph. | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 10.29 | Функция запуска полного ассистента | Оркестрация на LangGraph с паттернами MAS | Запуск полного MAS одним вызовом. | `cli.run(repo_path)` — полный прогон: клон/анализ → граф → спеки → отчёт; та же функция за MCP-инструментом a… | `src/openspec_archaeologist/cli.py::run` | ✅ | ✅ |
| 10.30 | Примеры работы полного графа | Воспроизводимость ноутбуков курса | Полные прогоны ассистента. | Прогоны зафиксированы артефактами eval: реконструированные спеки и отчёты лежат в eval/runs/ — воспроизводимо… | — | ✅ | — |
| 10.31 | Отдельный отчет по метрикам | Метрика эффективности | Итоговый отчёт метрик запусков. | METER = TokenMeter() | `src/openspec_archaeologist/metrics.py::METER:150` | ✅ | ✅ |
| 10.32 | Итоги | Матрица соответствия разделам | Итоги практикума. | Все компоненты практикума имеют соответствие в продукте: граф, RAG, инструменты, состояние, протоколы, метрик… | — | ✅ | ✅ |
| 10.33 | Заключение | Матрица соответствия разделам | Финал курса. | Продукт закрывает все 6 обязательных критериев проекта: LangGraph+structured output, ≥2 паттерна MAS, состоян… | — | ✅ | — |

## 11. Доп Мультимодальность.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 11.1 | Введение | Мультимодальный артефакт | Доп. материал о мультимодальности LLM (vision/audio/video). | Закрывает требование «Мультимодальный артефакт»: по восстановленным спекам строится SVG-диаграмма архитектуры… | — | ✅ | ✅ |
| 11.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Зависимости для мультимодальных демо. | Наш артефакт — чистый SVG без внешних рендереров: генерируется офлайн, детерминированно, воспроизводимо. | — | ✅ | — |
| 11.3 | Зачем нужна мультимодальность | Мультимодальный артефакт | Зачем MAS обрабатывать не только текст. | Write an SVG diagram of domains/relations; returns the written path. | `src/openspec_archaeologist/diagram.py::render_domain_svg:47` | ✅ | ✅ |
| 11.4 | Coordinated Representation | Мультимодальный артефакт | Схема, где модальности имеют свои кодировки и координируются на уровне выхода. | Mermaid ``graph LR`` source for the domain map. | `src/openspec_archaeologist/diagram.py::mermaid:37`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| 11.5 | Концепции fusion: этапы интеграции | Мультимодальный артефакт | Раннее/позднее слияние модальностей. | Output of the Analyst persona: the domain decomposition of the repo. | `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainMap.model_fields` | ✅ | ✅ |
| 11.6 | Примеры мультимодальных LLM | Матрица соответствия разделам | Обзор VLM/SpeechLM-моделей. | PROVIDERS = ('litellm', 'gigachat') | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29` | ✅ | ✅ |
| 11.7 | Мультимодальность в LLM | Мультимодальный артефакт | Вводная секция про несколько модальностей в одной модели. | Write an SVG diagram of domains/relations; returns the written path. | `src/openspec_archaeologist/diagram.py::render_domain_svg:47`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| 11.8 | Какие задачи решают VLM | Матрица соответствия разделам | Классы vision-задач: описание, QA, локализация. | Наша «VLM-задача» — автоматическая: описать архитектуру по доменам; курсовой live-пример с фото кошки — ниже… | — | ✅ | ✅ |
| 11.9 | Vision-модальность в мультиагентных системах | Мультимодальный артефакт | Где vision помогает агентам. | Наш агент-«глаз»: CLI после реконструкции рисует `architecture.svg` — артефакт для человека; сценарий SHALL и… | — | ✅ | ✅ |
| 11.10 | Преимущества и особенности SpeechLM | Матрица соответствия разделам | Speech-модальности: транскрипция, TTS. | Не порождается: домен продукта — код и спеки; аудио-входа нет. Трассировка и отчёты — текстовые артефакты. | концепт | — | — |
| 11.11 | Задачи, связанные с audio-модальностью | Матрица соответствия разделам | ASR/TTS/диалог со звуком. | Не порождается: тот же аргумент, что для SpeechLM выше. | концепт | — | — |
| 11.12 | Применение аудио-модальности и SpeechLM в мультиагентных системах | Матрица соответствия разделам | Голосовые интерфейсы MAS. | Не порождается: голосовой интерфейс вне скоупа археолога; интерфейсы — CLI/MCP. | концепт | — | — |
| 11.13 | Реализация video-модальности в LLM | Мультимодальный артефакт | Видео как последовательность кадров. | Не порождается: видео-вход не нужен для реконструкции спек из кода. | концепт | — | — |

## 12. Доп GigaChat.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 12.1 | Получение списка доступных моделей | Второй провайдер LLM | Список моделей провайдера. | Immutable snapshot of the runtime configuration. | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env` | ✅ | ✅ |
| 12.2 | Простое обращение к GigaChat | Второй провайдер LLM | Живой вызов GigaChat. | Plain text completion. | `src/openspec_archaeologist/llm.py::ask:135` | ✅ | ✅ |
| 12.3 | Диалоговый формат | Состояние и краткосрочная память | Мультиходовый диалог с провайдером. | Shared state threaded through the agent crew. | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| 12.4 | Tool calling в GigaChat | Структурированный вывод LLM | Вызов инструментов через GigaChat. | Return a validated ``schema`` instance (structured/controlled generation). | `src/openspec_archaeologist/llm.py::structured:145` | ✅ | ✅ |
| 12.5 | MCP-агент на GigaChat | Экспозиция инструментов через MCP | MCP-стек поверх GigaChat. | mcp = FastMCP('openspec-archaeologist') | `src/openspec_archaeologist/mcp_server.py::mcp:19` | ✅ | ✅ |
| 12.6 | Доп. материал: Работа с GigaChat | Второй провайдер LLM | Работа со вторым провайдером LLM. | PROVIDERS = ('litellm', 'gigachat') | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29`, `src/openspec_archaeologist/llm.py::available_providers:34` | ✅ | ✅ |

## 13. Доп Обработка ошибок.ipynb

| № | Раздел (блок) | Требование OpenSpec | Что делает оригинал | Что делает в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|---|---|
| 13.1 | Введение | Обработка ошибок и трассировка | Доп. материал об ошибках MAS: галлюцинации, конфликты, память, уязвимости, трассировка. | Run ``fn`` with bounded exponential-backoff retries (course: error handling). | `src/openspec_archaeologist/llm.py::with_retry:92` | ✅ | ✅ |
| 13.2 | Установка зависимостей | Воспроизводимость ноутбуков курса | Библиотеки демо: guardrails, langmem, langfuse. | Курсовые библиотеки стоят в venv для воспроизведения ноутбука; в продукте их роли закрывают собственные механ… | — | ✅ | — |
| 13.3 | Галлюцинации LLM | Обработка ошибок и трассировка | Выдумывание фактов моделью и борьба с ними. | Наш анти-галлюцинационный барьер: каждое требование обязано иметь evidence из кода, Validator помечает неподт… | — | ✅ | ✅ |
| 13.4 | Коллаборационные конфликты между агентами | Обработка ошибок и трассировка | Агенты противоречат друг другу. | Конфликт разруливается координацией: Router выбирает следующий шаг, Reflector ограничивает циклы (max_cycles)… | — | ✅ | ✅ |
| 13.5 | Сложность модели несопоставима со сложностью задачи | Обработка ошибок и трассировка | Weak/strong модели и fallback. | Run ``fn`` with bounded exponential-backoff retries (course: error handling). | `src/openspec_archaeologist/llm.py::with_retry:92` | ✅ | ✅ |
| 13.6 | Некорректная работа с памятью и состоянием системы | Состояние и краткосрочная память | Порча состояния/памяти в длинных диалогах. | KEEP_LAST = 8 | `src/openspec_archaeologist/memory.py::KEEP_LAST:21`, `src/openspec_archaeologist/memory.py::SCRATCH_BUDGET:24` | ✅ | ✅ |
| 13.7 | Легкая уязвимость и доступность взлома системы | Обработка ошибок и трассировка | Prompt injection и защита. | Вход агента — код репозитория; structured output (pydantic-контракты) не даёт свободному тексту менять логику… | — | ✅ | ✅ |
| 13.8 | Инструменты для трассировки и мониторинга | Обработка ошибок и трассировка | LangFuse и аналоги. | Собственная трассировка без внешней платформы: лог узлов в финальном state, A2A-транскрипт, JSON-отчёт с метр… | — | ✅ | — |
| 13.9 | Итоги | Обработка ошибок и трассировка | Выводы доп. материала. | Все типы ошибок имеют продуктовый ответ: retry для transient, fidelity-gate для галлюцинаций, координация для… | — | ✅ | — |

