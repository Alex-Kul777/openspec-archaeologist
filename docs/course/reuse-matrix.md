# Матрица переиспользования: ноутбук → раздел → блок → код продукта

Авто-генерация: `notebooks/build_reuse_matrix.py` (источник — блоки `_adopted`). Всего блоков: **200**; ноутбуков: **13**.

Столбцы: раздел · требование OpenSpec · файл(ы) продукта · **символ продукта (строка)** · файл есть ✅ · демо импортирует пакет.

## Доп GigaChat.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Получение списка доступных моделей | Второй провайдер LLM | `src/openspec_archaeologist/config.py::Settings` | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env` | ✅ | ✅ |
| Простое обращение к GigaChat | Второй провайдер LLM | `src/openspec_archaeologist/llm.py::ask` | `src/openspec_archaeologist/llm.py::ask:113` | ✅ | ✅ |
| Диалоговый формат | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Tool calling в GigaChat | Структурированный вывод LLM | `src/openspec_archaeologist/llm.py::structured` | `src/openspec_archaeologist/llm.py::structured:123` | ✅ | ✅ |
| MCP-агент на GigaChat | Экспозиция инструментов через MCP | `src/openspec_archaeologist/mcp_server.py` | `src/openspec_archaeologist/mcp_server.py::mcp:19` | ✅ | ✅ |
| Доп. материал: Работа с GigaChat | Второй провайдер LLM | `src/openspec_archaeologist/llm.py` | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29`, `src/openspec_archaeologist/llm.py::available_providers:34` | ✅ | ✅ |

## Доп Мультимодальность.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Мультимодальный артефакт | `src/openspec_archaeologist/diagram.py`, `cli.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Зачем нужна мультимодальность | Мультимодальный артефакт | `src/openspec_archaeologist/diagram.py::render_domain_svg` | `src/openspec_archaeologist/diagram.py::render_domain_svg:47` | ✅ | ✅ |
| Coordinated Representation | Мультимодальный артефакт | `src/openspec_archaeologist/diagram.py::mermaid` | `src/openspec_archaeologist/diagram.py::mermaid:37`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| Концепции fusion: этапы интеграции | Мультимодальный артефакт | `src/openspec_archaeologist/diagram.py` | `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainMap.model_fields` | ✅ | ✅ |
| Примеры мультимодальных LLM | Матрица соответствия разделам | `src/openspec_archaeologist/llm.py` | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29` | ✅ | ✅ |
| Мультимодальность в LLM | Мультимодальный артефакт | `src/openspec_archaeologist/diagram.py` | `src/openspec_archaeologist/diagram.py::render_domain_svg:47`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| Какие задачи решают VLM | Матрица соответствия разделам | `src/openspec_archaeologist/diagram.py` | — | ✅ | ✅ |
| Vision-модальность в мультиагентных системах | Мультимодальный артефакт | `src/openspec_archaeologist/cli.py` | — | ✅ | ✅ |
| Преимущества и особенности SpeechLM | Матрица соответствия разделам | концепт (без прямого кода) | — | — | — |
| Задачи, связанные с audio-модальностью | Матрица соответствия разделам | концепт (без прямого кода) | — | — | — |
| Применение аудио-модальности и SpeechLM в мультиагентных системах | Матрица соответствия разделам | концепт (без прямого кода) | — | — | — |
| Реализация video-модальности в LLM | Мультимодальный артефакт | концепт (без прямого кода) | — | — | — |

## Доп Обработка ошибок.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Обработка ошибок и трассировка | `src/openspec_archaeologist/llm.py`, `src/openspec_archaeologist/crew/validator.py`, `src/openspec_archaeologist/a2a.py` | `src/openspec_archaeologist/llm.py::with_retry:72` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Галлюцинации LLM | Обработка ошибок и трассировка | `src/openspec_archaeologist/crew/validator.py` | — | ✅ | ✅ |
| Коллаборационные конфликты между агентами | Обработка ошибок и трассировка | `src/openspec_archaeologist/crew/router.py`, `src/openspec_archaeologist/graph.py` | — | ✅ | ✅ |
| Сложность модели несопоставима со сложностью задачи | Обработка ошибок и трассировка | `src/openspec_archaeologist/llm.py::with_retry` | `src/openspec_archaeologist/llm.py::with_retry:72` | ✅ | ✅ |
| Некорректная работа с памятью и состоянием системы | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py` | `src/openspec_archaeologist/memory.py::KEEP_LAST:21`, `src/openspec_archaeologist/memory.py::SCRATCH_BUDGET:24` | ✅ | ✅ |
| Легкая уязвимость и доступность взлома системы | Обработка ошибок и трассировка | `src/openspec_archaeologist/memory.py` | — | ✅ | ✅ |
| Инструменты для трассировки и мониторинга | Обработка ошибок и трассировка | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/a2a.py` | — | ✅ | — |
| Итоги | Обработка ошибок и трассировка | `src/openspec_archaeologist/` | — | ✅ | — |

## З1 Базовые механизмы.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/__init__.py`, `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/llm.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Инструктивная LLM | Структурированный вывод LLM | `src/openspec_archaeologist/crew/analyst.py`, `src/openspec_archaeologist/crew/spec_author.py` | `src/openspec_archaeologist/llm.py::structured:123` | ✅ | ✅ |
| API Open AI | Второй провайдер LLM | `src/openspec_archaeologist/config.py`, `src/openspec_archaeologist/llm.py` | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env`, `src/openspec_archaeologist/llm.py::available_providers:34` | ✅ | ✅ |
| Диалоговый режим | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Как работают LLM | Структурированный вывод LLM | `src/openspec_archaeologist/llm.py::ask` | `src/openspec_archaeologist/llm.py::ask:113`, `src/openspec_archaeologist/llm.py::structured:123` | ✅ | ✅ |
| Контролируемая генерация | Структурированный вывод LLM | `src/openspec_archaeologist/llm.py::structured` | `src/openspec_archaeologist/llm.py::structured:123` | ✅ | ✅ |
| Структурированная генерация LLM | Структурированный вывод LLM | `src/openspec_archaeologist/models.py`, `src/openspec_archaeologist/llm.py::structured` | `src/openspec_archaeologist/llm.py::structured:123`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| Итоги | Структурированный вывод LLM | `src/openspec_archaeologist/llm.py`, `src/openspec_archaeologist/models.py` | — | ✅ | ✅ |

## З2 Архитектурные паттерны.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Ключевые понятия | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| State | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Узлы (Nodes) | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/*.py` | — | ✅ | ✅ |
| LangGraph | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py::build_graph` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Специальные узлы | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | — | ✅ | — |
| Ребра (Edges) | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/crew/router.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Генератор запроса (Query generator) | Структурированный вывод LLM | `src/openspec_archaeologist/crew/analyst.py` | `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| Роутер (Router) | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/router.py::route` | `src/openspec_archaeologist/crew/router.py::route:13`, `src/openspec_archaeologist/models.py::DomainMap:56`, `src/openspec_archaeologist/models.py::DomainCandidate:46` | ✅ | ✅ |
| Chain-of-thought-запрос (CoT quering) | Структурированный вывод LLM | `src/openspec_archaeologist/crew/analyst.py`, `src/openspec_archaeologist/crew/spec_author.py` | `src/openspec_archaeologist/llm.py::structured:123` | ✅ | ✅ |
| Рефлектор (Reflector) | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/router.py::reflect` | `src/openspec_archaeologist/crew/router.py::reflect:21`, `src/openspec_archaeologist/models.py::Critique:124` | ✅ | ✅ |
| Human-in-the-loop (HITL) | — | концепт (без прямого кода) | — | — | ✅ |
| Cамосогласованность (Self-consistency) | — | концепт (без прямого кода) | — | — | ✅ |
| Фильтр (Guardrails) | Обработка ошибок и трассировка | `src/openspec_archaeologist/crew/validator.py` | `src/openspec_archaeologist/models.py::Critique:124`, `src/openspec_archaeologist/models.py::CritiqueIssue:113` | ✅ | ✅ |
| Итоги | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/crew/router.py`, `src/openspec_archaeologist/crew/validator.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Заключение | Матрица соответствия разделам | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/crew/router.py`, `src/openspec_archaeologist/crew/validator.py` | — | ✅ | — |

## З3 Память и состояние.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/memory.py`, `src/openspec_archaeologist/state.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Для чего нужна память в MAS | Долгосрочная память персон | `src/openspec_archaeologist/memory.py::save_observation` | `src/openspec_archaeologist/memory.py::save_observation:81`, `src/openspec_archaeologist/memory.py::load_observations:99` | ✅ | ✅ |
| Какой должна быть память в мультиагентных системах | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py::rolling_summary` | `src/openspec_archaeologist/memory.py::rolling_summary:55`, `src/openspec_archaeologist/memory.py::approx_tokens:42` | ✅ | ✅ |
| Понятия памяти и состояния в мультиагентных системах | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py`, `memory.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Trimming messages | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py::trim_messages` | `src/openspec_archaeologist/memory.py::trim_messages:37` | ✅ | ✅ |
| Trimming by tokens | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py::trim_by_tokens` | `src/openspec_archaeologist/memory.py::trim_by_tokens:47`, `src/openspec_archaeologist/memory.py::approx_tokens:42` | ✅ | ✅ |
| Messages summarization | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py::rolling_summary` | `src/openspec_archaeologist/memory.py::rolling_summary:55` | ✅ | ✅ |
| Управление краткосрочной памятью | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py::trim_log` | `src/openspec_archaeologist/memory.py::trim_log:32` | ✅ | ✅ |
| Управление долгосрочной памятью | Долгосрочная память персон | `src/openspec_archaeologist/memory.py::save_observation` | `src/openspec_archaeologist/memory.py::save_observation:81`, `src/openspec_archaeologist/memory.py::load_observations:99` | ✅ | ✅ |
| Основные виды памяти | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py`, `memory.py` | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27`, `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Особенности управления состоянием | Состояние и краткосрочная память | `src/openspec_archaeologist/crew/explorer.py` | `src/openspec_archaeologist/crew/explorer.py::explore:30` | ✅ | ✅ |
| Виды состояний | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Практическая реализация состояния через LangGraph | Состояние и краткосрочная память | `src/openspec_archaeologist/graph.py::build_graph` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Состояние в мультиагентных системах | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Итоги | Состояние и краткосрочная память | `src/openspec_archaeologist/memory.py`, `src/openspec_archaeologist/state.py` | — | ✅ | ✅ |
| Дополнительные материалы | Матрица соответствия разделам | `openspec/specs/course-alignment/spec.md` | `src/openspec_archaeologist/memory.py::MEMORY_DIR:27`, `src/openspec_archaeologist/memory.py::MEMORY_DIR.resolve` | ✅ | ✅ |

## З4 Протоколы и координация.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/a2a.py`, `crew/` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Чем важна координация ИИ-агентов | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/router.py` | `src/openspec_archaeologist/crew/router.py::route:13` | ✅ | ✅ |
| 1. Централизованная координация | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/router.py::route` | `src/openspec_archaeologist/crew/router.py::route:13`, `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| 2. Децентрализованная координация | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py` | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| 3. Иерархическая координация | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Виды координации | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py`, `a2a.py` | `src/openspec_archaeologist/crew/router.py::reflect:21` | ✅ | ✅ |
| Координация агентов | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Преимущества определения ролей | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/spec_author.py`, `validator.py` | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | ✅ | ✅ |
| Способы определения ролей | Матрица соответствия разделам | `src/openspec_archaeologist/crew/` | — | ✅ | ✅ |
| 1. Сотрудничество | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/explorer.py` | `src/openspec_archaeologist/crew/explorer.py::explore:30` | ✅ | ✅ |
| 2. Конкуренция | Матрица соответствия разделам | концепт (без прямого кода) | — | — | ✅ |
| 3. Кооперация | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/router.py::reflect` | `src/openspec_archaeologist/crew/router.py::reflect:21` | ✅ | ✅ |
| Типы коллаборации | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | — | ✅ | ✅ |
| Роли агентов в мультиагентной системе | Матрица соответствия разделам | `src/openspec_archaeologist/crew/` | — | ✅ | ✅ |
| Преимущества протоколов при создании мультиагентных систем | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py::A2ATask.transcript` | `src/openspec_archaeologist/a2a.py::A2ATask.transcript`, `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| FIPA-ACL | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py::A2AMessage.performative` | `src/openspec_archaeologist/a2a.py::A2AMessage.performative` | ✅ | ✅ |
| Agent-to-Agent Protocol (A2A) | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py` | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| Agent Connect Protocol (ACP) | Матрица соответствия разделам | `docs/adr/ADR.md` | — | ✅ | ✅ |
| Современные протоколы | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py` | — | ✅ | ✅ |
| Протоколы взаимодействия агентов | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py` | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| Итоги | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py`, `crew/router.py` | — | ✅ | ✅ |

## З4доп Протоколы (доп).ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/a2a.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| KQML (Knowledge Query and Manipulation Language) | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py::A2AMessage.performative` | `src/openspec_archaeologist/a2a.py::A2AMessage.performative`, `src/openspec_archaeologist/a2a.py::A2AMessage:22`, `src/openspec_archaeologist/a2a.py::A2AMessage.__dataclass_fields__`, `src/openspec_archaeologist/a2a.py::A2AMessage.__doc__` | ✅ | ✅ |
| Agent Network Protocol (ANP) | Матрица соответствия разделам | `docs/adr/ADR.md` | — | ✅ | ✅ |
| Протоколы взаимодействия агентов | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py` | `src/openspec_archaeologist/a2a.py::A2ATask:45` | ✅ | ✅ |
| Способы определения ролей | Матрица соответствия разделам | `src/openspec_archaeologist/crew/`, `tools.py` | — | ✅ | ✅ |
| 1. Системные инструкции (промпты) | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/spec_author.py` | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | ✅ | ✅ |
| 2. Дообучение LLM-агента для конкретной роли | Матрица соответствия разделам | `src/openspec_archaeologist/llm.py` | — | ✅ | ✅ |
| 3. Доступ к определенным инструментам | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py` | — | ✅ | ✅ |
| Методы создания ролей | Матрица соответствия разделам | `src/openspec_archaeologist/crew/` | — | ✅ | ✅ |
| Риски и потенциальные проблемы | Обработка ошибок и трассировка | `src/openspec_archaeologist/crew/validator.py`, `a2a.py` | `src/openspec_archaeologist/a2a.py::A2ATask:45`, `src/openspec_archaeologist/crew/validator.py::SYSTEM:18` | ✅ | ✅ |
| Роли агентов в мультиагентной системе | Матрица соответствия разделам | `src/openspec_archaeologist/crew/` | — | ✅ | ✅ |

## З5 Инструменты и RAG.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/tools.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Общая схема работы инструментов | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/explorer.py` | `src/openspec_archaeologist/tools.py::analyze_repo:43` | ✅ | ✅ |
| Инструменты Open AI в Python | Структурированный вывод LLM | `src/openspec_archaeologist/llm.py` | `src/openspec_archaeologist/llm.py::available_providers:34`, `src/openspec_archaeologist/llm.py::active_provider:29`, `src/openspec_archaeologist/llm.py::structured:123` | ✅ | ✅ |
| Вызов LLM с инструментом | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/spec_author.py` | — | ✅ | ✅ |
| Вызов LLM с несколькими инструментами (multi-tool call) | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/explorer.py` | `src/openspec_archaeologist/crew/explorer.py::explore:30` | ✅ | ✅ |
| Паттерн Tool executor (multi-turn call) | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/graph.py` | — | ✅ | ✅ |
| Сколько инструментов передавать? | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py` | — | ✅ | ✅ |
| Представление инструментов в LLM | Структурированный вывод LLM | `src/openspec_archaeologist/models.py` | `src/openspec_archaeologist/models.py::RepoAnalysis:18`, `src/openspec_archaeologist/models.py::RepoAnalysis.model_fields` | ✅ | ✅ |
| Инструменты для LLM | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py` | — | ✅ | ✅ |
| Tools | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py` | — | ✅ | ✅ |
| Общая идея Augmented Generation | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/spec_author.py` | `src/openspec_archaeologist/crew/spec_author.py::SYSTEM:16` | ✅ | ✅ |
| Общая идея Retrieval | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex.search` | `src/openspec_archaeologist/tools.py::CodeIndex.search` | ✅ | — |
| Реализация простейшего RAG | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex` | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| Векторные базы данных | Матрица соответствия разделам | `src/openspec_archaeologist/tools.py` | — | ✅ | — |
| RAG как инструмент | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/spec_author.py` | — | ✅ | ✅ |
| RAG | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex` | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| Итоги | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py`, `crew/spec_author.py` | `src/openspec_archaeologist/tools.py::CodeIndex:122`, `src/openspec_archaeologist/tools.py::CodeIndex.__name__` | ✅ | ✅ |
| Заключение | Воспроизводимость ноутбуков курса | `notebooks/adapted/` | — | ✅ | — |

## З5доп RAG (доп).ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `openspec/specs/course-alignment/spec.md` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| LLM как RL-агент | Матрица соответствия разделам | `src/openspec_archaeologist/crew/router.py::reflect` | `src/openspec_archaeologist/crew/router.py::reflect:21` | ✅ | ✅ |
| Пример работы ChromaDB | Матрица соответствия разделам | `src/openspec_archaeologist/tools.py::CodeIndex` | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |

## З6 MCP.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/mcp_server.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Что такое MCP | Экспозиция инструментов через MCP | `src/openspec_archaeologist/mcp_server.py` | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools`, `src/openspec_archaeologist/mcp_server.py::mcp.name` | ✅ | ✅ |
| Устанавливаем зависимости | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Создаем тестовую базу данных | Матрица соответствия разделам | `src/openspec_archaeologist/tools.py::analyze_repo` | `src/openspec_archaeologist/tools.py::analyze_repo:43` | ✅ | ✅ |
| Загружаем таблицу | Матрица соответствия разделам | `src/openspec_archaeologist/tools.py::list_tree` | `src/openspec_archaeologist/tools.py::list_tree:106` | ✅ | ✅ |
| Postgre БД сервер | Матрица соответствия разделам | `src/openspec_archaeologist/mcp_server.py` | — | ✅ | — |
| Проверяем работоспособность клиента БД | Экспозиция инструментов через MCP | `tests/test_mcp_server.py` | — | ✅ | — |
| Мини-клиент БД | Экспозиция инструментов через MCP | `src/openspec_archaeologist/mcp_server.py` | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` | ✅ | ✅ |
| MCP-сервер | Экспозиция инструментов через MCP | `src/openspec_archaeologist/mcp_server.py` | — | ✅ | ✅ |
| Код клиента | Матрица соответствия разделам | `src/openspec_archaeologist/mcp_server.py` | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.call_tool` | ✅ | ✅ |
| MCP tool в Open AI tool | Структурированный вывод LLM | `src/openspec_archaeologist/models.py` | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` | ✅ | ✅ |
| MCP Tool Caller | Экспозиция инструментов через MCP | `src/openspec_archaeologist/mcp_server.py` | — | ✅ | ✅ |
| MCP-клиент (ручной) | Экспозиция инструментов через MCP | `src/openspec_archaeologist/mcp_server.py` | `src/openspec_archaeologist/mcp_server.py::mcp:19`, `src/openspec_archaeologist/mcp_server.py::mcp.list_tools` | ✅ | ✅ |

## З7 Метрики.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/metrics.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Библиотека tiktoken | Метрика эффективности | `src/openspec_archaeologist/metrics.py::count_tokens` | `src/openspec_archaeologist/metrics.py::count_tokens:48`, `src/openspec_archaeologist/memory.py::approx_tokens:42` | ✅ | ✅ |
| Токены в reasoning-моделях | Метрика эффективности | `src/openspec_archaeologist/metrics.py::TokenMeter.record` | `src/openspec_archaeologist/metrics.py::TokenMeter.record`, `src/openspec_archaeologist/metrics.py::TokenMeter:79` | ✅ | ✅ |
| Количество токенов и стоимость вызова LLM | Метрика эффективности | `src/openspec_archaeologist/metrics.py::price_for` | `src/openspec_archaeologist/metrics.py::price_for:36`, `src/openspec_archaeologist/metrics.py::PRICES:27` | ✅ | ✅ |
| Подсчет токенов и цены работы LLM-агента | Метрика эффективности | `src/openspec_archaeologist/llm.py::ask` | `src/openspec_archaeologist/llm.py::ask:113`, `src/openspec_archaeologist/metrics.py::METER:129` | ✅ | ✅ |
| Метрики эффективности | Метрика эффективности | `src/openspec_archaeologist/metrics.py::TokenMeter` | `src/openspec_archaeologist/metrics.py::TokenMeter:79` | ✅ | ✅ |
| Проведение экспериментов | Метрика эффективности | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot` | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`, `src/openspec_archaeologist/llm.py::ask:113`, `src/openspec_archaeologist/metrics.py::METER:129` | ✅ | ✅ |
| Основные метрики качества работы MAS | Метрика качества | `src/openspec_archaeologist/metrics.py`, `eval/` | — | ✅ | ✅ |
| Пример: автоматическая награда (симуляция) | Метрика качества | `src/openspec_archaeologist/metrics.py::reward_simulation` | `src/openspec_archaeologist/metrics.py::reward_simulation:148` | ✅ | ✅ |
| Пример: награда через LLM-as-a-judge | Метрика качества | `src/openspec_archaeologist/metrics.py::llm_judge_reward` | `src/openspec_archaeologist/metrics.py::llm_judge_reward:168` | ✅ | ✅ |
| Reward (score) | Метрика качества | `src/openspec_archaeologist/metrics.py::reward_simulation/llm_judge_reward` | `src/openspec_archaeologist/metrics.py::reward_simulation/llm_judge_reward`, `src/openspec_archaeologist/metrics.py::reward_simulation:148`, `src/openspec_archaeologist/metrics.py::llm_judge_reward:168` | ✅ | ✅ |
| Пример: автоматический Error Rate (ER) | Метрика качества | `src/openspec_archaeologist/metrics.py::error_rate` | `src/openspec_archaeologist/metrics.py::error_rate:139`, `src/openspec_archaeologist/llm.py::ask:113` | ✅ | ✅ |
| Success/Error rate | Метрика качества | `src/openspec_archaeologist/metrics.py::success_rate/error_rate` | `src/openspec_archaeologist/metrics.py::success_rate/error_rate`, `src/openspec_archaeologist/metrics.py::success_rate:134`, `src/openspec_archaeologist/metrics.py::error_rate:139` | ✅ | ✅ |
| Пример: SbS-оценка через LLM-as-a-judge | Метрика качества | `src/openspec_archaeologist/metrics.py::sbs_judge` | `src/openspec_archaeologist/metrics.py::sbs_judge:180` | ✅ | ✅ |
| Агент для SbS-оценки | Метрика качества | `src/openspec_archaeologist/metrics.py::sbs_judge` | `src/openspec_archaeologist/metrics.py::sbs_judge:180` | ✅ | ✅ |
| Win Rate-оценка | Метрика качества | `src/openspec_archaeologist/metrics.py::win_rate` | `src/openspec_archaeologist/metrics.py::win_rate:192` | ✅ | ✅ |
| Side-by-side-оценка | Метрика качества | `src/openspec_archaeologist/metrics.py` | `src/openspec_archaeologist/metrics.py::win_rate:192` | ✅ | ✅ |
| Elo-рейтинг | Матрица соответствия разделам | концепт (без прямого кода) | — | — | — |
| Оценка SbS/WR | Метрика качества | `src/openspec_archaeologist/metrics.py::sbs_judge/win_rate` | `src/openspec_archaeologist/metrics.py::sbs_judge/win_rate`, `src/openspec_archaeologist/metrics.py::sbs_judge:180`, `src/openspec_archaeologist/metrics.py::win_rate:192` | ✅ | ✅ |
| Прочие метрики качества | Метрика качества | `eval/` | — | ✅ | — |
| Метрики качества | Метрика качества | `src/openspec_archaeologist/metrics.py` | — | ✅ | ✅ |
| Проведение экспериментов (2) | Метрика эффективности | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot` | `src/openspec_archaeologist/metrics.py::TokenMeter.snapshot`, `src/openspec_archaeologist/metrics.py::METER:129`, `src/openspec_archaeologist/metrics.py::json` | ✅ | ✅ |
| Заключение | Матрица соответствия разделам | `src/openspec_archaeologist/metrics.py` | — | ✅ | — |
| Итоги | Матрица соответствия разделам | `src/openspec_archaeologist/metrics.py`, `tests/test_metrics.py` | — | ✅ | — |

## З8 Практикум.ipynb

| Раздел (блок) | Требование OpenSpec | Код в продукте | Символ продукта (строка) | Файл есть | Демо |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | `src/openspec_archaeologist/graph.py` | — | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | `pyproject.toml` | — | ✅ | — |
| Архитектура мультиагентной системы | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Гиперпараметры | Воспроизводимость ноутбуков курса | `src/openspec_archaeologist/config.py::Settings` | `src/openspec_archaeologist/config.py::Settings:29`, `src/openspec_archaeologist/config.py::Settings.from_env` | ✅ | ✅ |
| Вспомогательные функции для метрик | Метрика эффективности | `src/openspec_archaeologist/metrics.py` | `src/openspec_archaeologist/metrics.py::METER:129` | ✅ | ✅ |
| Обертки над LLM и embeddings | Структурированный вывод LLM | `src/openspec_archaeologist/llm.py` | `src/openspec_archaeologist/llm.py::PROVIDERS:26`, `src/openspec_archaeologist/llm.py::active_provider:29` | ✅ | ✅ |
| ACL-сообщения между графами | Протокол межагентного взаимодействия | `src/openspec_archaeologist/a2a.py` | — | ✅ | ✅ |
| Подготовка Markdown-документов для RAG | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex` | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| Разбиение документов на чанки | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex.build` | `src/openspec_archaeologist/tools.py::CodeIndex.build`, `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | ✅ |
| Построение in-memory vector store | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex` | `src/openspec_archaeologist/tools.py::CodeIndex:122` | ✅ | — |
| Поиск по векторному индексу | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex.search` | `src/openspec_archaeologist/tools.py::CodeIndex.search` | ✅ | — |
| Создание таблиц | Матрица соответствия разделам | концепт (без прямого кода) | — | — | — |
| Инструменты для agentic-подграфа | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py` | — | ✅ | ✅ |
| Cхемы инструментов | Структурированный вывод LLM | `src/openspec_archaeologist/models.py` | — | ✅ | ✅ |
| Состояния графов | Состояние и краткосрочная память | `src/openspec_archaeologist/state.py` | `src/openspec_archaeologist/state.py::ArchaeologistState:17`, `src/openspec_archaeologist/state.py::ArchaeologistState.__annotations__` | ✅ | ✅ |
| Ноды графа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/` | — | ✅ | ✅ |
| Компиляция RAG-подграфа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py::build_graph` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Примеры работы RAG-агента | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/tools.py::CodeIndex.search` | `src/openspec_archaeologist/tools.py::CodeIndex.search` | ✅ | — |
| RAG-агент | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/explorer.py` | — | ✅ | ✅ |
| Ноды графа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/` | — | ✅ | ✅ |
| Компиляция agentic-подграфа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Примеры работы agentic-подграфа | Воспроизводимость ноутбуков курса | `eval/runs/openspec-fw/report.json` | — | ✅ | — |
| Tool-calling агент | Инструменты и RAG в одном вызове | `src/openspec_archaeologist/crew/explorer.py`, `tools.py` | `src/openspec_archaeologist/tools.py::analyze_repo:43` | ✅ | ✅ |
| Роутер основного графа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/crew/router.py` | — | ✅ | ✅ |
| Ноды  графа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Финальный guardrail | Метрика качества | `src/openspec_archaeologist/crew/validator.py` | — | ✅ | ✅ |
| Компиляция основного графа | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py::build_graph` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Основной агент | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/graph.py::build_graph` | `src/openspec_archaeologist/graph.py::build_graph:19` | ✅ | ✅ |
| Функция запуска полного ассистента | Оркестрация на LangGraph с паттернами MAS | `src/openspec_archaeologist/cli.py::run` | `src/openspec_archaeologist/cli.py::run` | ✅ | ✅ |
| Примеры работы полного графа | Воспроизводимость ноутбуков курса | `eval/runs/` | — | ✅ | — |
| Отдельный отчет по метрикам | Метрика эффективности | `src/openspec_archaeologist/metrics.py`, `eval/` | `src/openspec_archaeologist/metrics.py::METER:129` | ✅ | ✅ |
| Итоги | Матрица соответствия разделам | `src/openspec_archaeologist/` | — | ✅ | ✅ |
| Заключение | Матрица соответствия разделам | `src/openspec_archaeologist/` | — | ✅ | — |

