# Матрица переиспользования: ноутбук → раздел → блок → код продукта

Авто-генерация: `notebooks/build_reuse_matrix.py` (источник — блоки `_adopted`). Всего блоков: **200**; ноутбуков: **13**.

Столбцы: раздел (блок `_adopted`) · требование OpenSpec · файл(ы) продукта, которые переиспользуют код · ✅ — путь существует.

## Доп GigaChat.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Получение списка доступных моделей | Второй провайдер LLM | code | `src/openspec_archaeologist/config.py` | ✅ | ✅ |
| Простое обращение к GigaChat | Второй провайдер LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Диалоговый формат | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Tool calling в GigaChat | Структурированный вывод LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| MCP-агент на GigaChat | Экспозиция инструментов через MCP | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| Доп. материал: Работа с GigaChat | Второй провайдер LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |

## Доп Мультимодальность.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Мультимодальный артефакт | code | `src/openspec_archaeologist/diagram.py`, `cli.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Зачем нужна мультимодальность | Мультимодальный артефакт | code | `src/openspec_archaeologist/diagram.py` | ✅ | ✅ |
| Coordinated Representation | Мультимодальный артефакт | code | `src/openspec_archaeologist/diagram.py` | ✅ | ✅ |
| Концепции fusion: этапы интеграции | Мультимодальный артефакт | code | `src/openspec_archaeologist/diagram.py` | ✅ | ✅ |
| Примеры мультимодальных LLM | Матрица соответствия разделам | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Мультимодальность в LLM | Мультимодальный артефакт | code | `src/openspec_archaeologist/diagram.py` | ✅ | ✅ |
| Какие задачи решают VLM | Матрица соответствия разделам | code | `src/openspec_archaeologist/diagram.py` | ✅ | ✅ |
| Vision-модальность в мультиагентных системах | Мультимодальный артефакт | code | `src/openspec_archaeologist/cli.py` | ✅ | ✅ |
| Преимущества и особенности SpeechLM | Матрица соответствия разделам | concept | концепт (без прямого кода) | — | — |
| Задачи, связанные с audio-модальностью | Матрица соответствия разделам | concept | концепт (без прямого кода) | — | — |
| Применение аудио-модальности и SpeechLM в мультиагентных системах | Матрица соответствия разделам | concept | концепт (без прямого кода) | — | — |
| Реализация video-модальности в LLM | Мультимодальный артефакт | concept | концепт (без прямого кода) | — | — |

## Доп Обработка ошибок.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/llm.py`, `src/openspec_archaeologist/crew/validator.py`, `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Галлюцинации LLM | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/crew/validator.py` | ✅ | ✅ |
| Коллаборационные конфликты между агентами | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/crew/router.py`, `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Сложность модели несопоставима со сложностью задачи | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Некорректная работа с памятью и состоянием системы | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Легкая уязвимость и доступность взлома системы | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Инструменты для трассировки и мониторинга | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/a2a.py` | ✅ | — |
| Итоги | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/` | ✅ | — |

## З1 Базовые механизмы.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/__init__.py`, `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Инструктивная LLM | Структурированный вывод LLM | code | `src/openspec_archaeologist/crew/analyst.py`, `src/openspec_archaeologist/crew/spec_author.py` | ✅ | ✅ |
| API Open AI | Второй провайдер LLM | code | `src/openspec_archaeologist/config.py`, `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Диалоговый режим | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Как работают LLM | Структурированный вывод LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Контролируемая генерация | Структурированный вывод LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Структурированная генерация LLM | Структурированный вывод LLM | code | `src/openspec_archaeologist/models.py`, `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Итоги | Структурированный вывод LLM | code | `src/openspec_archaeologist/llm.py`, `src/openspec_archaeologist/models.py` | ✅ | ✅ |

## З2 Архитектурные паттерны.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Ключевые понятия | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| State | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Узлы (Nodes) | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/*.py` | ✅ | ✅ |
| LangGraph | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Специальные узлы | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | — |
| Ребра (Edges) | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| Генератор запроса (Query generator) | Структурированный вывод LLM | code | `src/openspec_archaeologist/crew/analyst.py` | ✅ | ✅ |
| Роутер (Router) | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| Chain-of-thought-запрос (CoT quering) | Структурированный вывод LLM | code | `src/openspec_archaeologist/crew/analyst.py`, `src/openspec_archaeologist/crew/spec_author.py` | ✅ | ✅ |
| Рефлектор (Reflector) | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| Human-in-the-loop (HITL) | — | concept | концепт (без прямого кода) | — | ✅ |
| Cамосогласованность (Self-consistency) | — | concept | концепт (без прямого кода) | — | ✅ |
| Фильтр (Guardrails) | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/crew/validator.py` | ✅ | ✅ |
| Итоги | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/crew/router.py`, `src/openspec_archaeologist/crew/validator.py` | ✅ | ✅ |
| Заключение | Матрица соответствия разделам | code | `src/openspec_archaeologist/graph.py`, `src/openspec_archaeologist/crew/router.py`, `src/openspec_archaeologist/crew/validator.py` | ✅ | — |

## З3 Память и состояние.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/memory.py`, `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Для чего нужна память в MAS | Долгосрочная память персон | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Какой должна быть память в мультиагентных системах | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Понятия памяти и состояния в мультиагентных системах | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py`, `memory.py` | ✅ | ✅ |
| Trimming messages | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Trimming by tokens | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Messages summarization | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Управление краткосрочной памятью | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Управление долгосрочной памятью | Долгосрочная память персон | code | `src/openspec_archaeologist/memory.py` | ✅ | ✅ |
| Основные виды памяти | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py`, `memory.py` | ✅ | ✅ |
| Особенности управления состоянием | Состояние и краткосрочная память | code | `src/openspec_archaeologist/crew/explorer.py` | ✅ | ✅ |
| Виды состояний | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Практическая реализация состояния через LangGraph | Состояние и краткосрочная память | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Состояние в мультиагентных системах | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Итоги | Состояние и краткосрочная память | code | `src/openspec_archaeologist/memory.py`, `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Дополнительные материалы | Матрица соответствия разделам | code | `openspec/specs/course-alignment/spec.md` | ✅ | ✅ |

## З4 Протоколы и координация.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/a2a.py`, `crew/` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Чем важна координация ИИ-агентов | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| 1. Централизованная координация | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| 2. Децентрализованная координация | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| 3. Иерархическая координация | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Виды координации | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py`, `a2a.py` | ✅ | ✅ |
| Координация агентов | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Преимущества определения ролей | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/spec_author.py`, `validator.py` | ✅ | ✅ |
| Способы определения ролей | Матрица соответствия разделам | code | `src/openspec_archaeologist/crew/` | ✅ | ✅ |
| 1. Сотрудничество | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/explorer.py` | ✅ | ✅ |
| 2. Конкуренция | Матрица соответствия разделам | concept | концепт (без прямого кода) | — | ✅ |
| 3. Кооперация | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| Типы коллаборации | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Роли агентов в мультиагентной системе | Матрица соответствия разделам | code | `src/openspec_archaeologist/crew/` | ✅ | ✅ |
| Преимущества протоколов при создании мультиагентных систем | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| FIPA-ACL | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Agent-to-Agent Protocol (A2A) | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Agent Connect Protocol (ACP) | Матрица соответствия разделам | code | `docs/adr/ADR.md` | ✅ | ✅ |
| Современные протоколы | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Протоколы взаимодействия агентов | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Итоги | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py`, `crew/router.py` | ✅ | ✅ |

## З4доп Протоколы (доп).ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| KQML (Knowledge Query and Manipulation Language) | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Agent Network Protocol (ANP) | Матрица соответствия разделам | code | `docs/adr/ADR.md` | ✅ | ✅ |
| Протоколы взаимодействия агентов | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Способы определения ролей | Матрица соответствия разделам | code | `src/openspec_archaeologist/crew/`, `tools.py` | ✅ | ✅ |
| 1. Системные инструкции (промпты) | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/spec_author.py` | ✅ | ✅ |
| 2. Дообучение LLM-агента для конкретной роли | Матрица соответствия разделам | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| 3. Доступ к определенным инструментам | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Методы создания ролей | Матрица соответствия разделам | code | `src/openspec_archaeologist/crew/` | ✅ | ✅ |
| Риски и потенциальные проблемы | Обработка ошибок и трассировка | code | `src/openspec_archaeologist/crew/validator.py`, `a2a.py` | ✅ | ✅ |
| Роли агентов в мультиагентной системе | Матрица соответствия разделам | code | `src/openspec_archaeologist/crew/` | ✅ | ✅ |

## З5 Инструменты и RAG.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Общая схема работы инструментов | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/explorer.py` | ✅ | ✅ |
| Инструменты Open AI в Python | Структурированный вывод LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Вызов LLM с инструментом | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/spec_author.py` | ✅ | ✅ |
| Вызов LLM с несколькими инструментами (multi-tool call) | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/explorer.py` | ✅ | ✅ |
| Паттерн Tool executor (multi-turn call) | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Сколько инструментов передавать? | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Представление инструментов в LLM | Структурированный вывод LLM | code | `src/openspec_archaeologist/models.py` | ✅ | ✅ |
| Инструменты для LLM | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Tools | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Общая идея Augmented Generation | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/spec_author.py` | ✅ | ✅ |
| Общая идея Retrieval | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | — |
| Реализация простейшего RAG | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Векторные базы данных | Матрица соответствия разделам | code | `src/openspec_archaeologist/tools.py` | ✅ | — |
| RAG как инструмент | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/spec_author.py` | ✅ | ✅ |
| RAG | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Итоги | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py`, `crew/spec_author.py` | ✅ | ✅ |
| Заключение | Воспроизводимость ноутбуков курса | code | `notebooks/adapted/` | ✅ | — |

## З5доп RAG (доп).ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `openspec/specs/course-alignment/spec.md` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| LLM как RL-агент | Матрица соответствия разделам | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| Пример работы ChromaDB | Матрица соответствия разделам | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |

## З6 MCP.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Что такое MCP | Экспозиция инструментов через MCP | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| Устанавливаем зависимости | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Создаем тестовую базу данных | Матрица соответствия разделам | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Загружаем таблицу | Матрица соответствия разделам | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Postgre БД сервер | Матрица соответствия разделам | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | — |
| Проверяем работоспособность клиента БД | Экспозиция инструментов через MCP | code | `tests/test_mcp_server.py` | ✅ | — |
| Мини-клиент БД | Экспозиция инструментов через MCP | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| MCP-сервер | Экспозиция инструментов через MCP | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| Код клиента | Матрица соответствия разделам | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| MCP tool в Open AI tool | Структурированный вывод LLM | code | `src/openspec_archaeologist/models.py` | ✅ | ✅ |
| MCP Tool Caller | Экспозиция инструментов через MCP | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |
| MCP-клиент (ручной) | Экспозиция инструментов через MCP | code | `src/openspec_archaeologist/mcp_server.py` | ✅ | ✅ |

## З7 Метрики.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Библиотека tiktoken | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Токены в reasoning-моделях | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Количество токенов и стоимость вызова LLM | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Подсчет токенов и цены работы LLM-агента | Метрика эффективности | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| Метрики эффективности | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Проведение экспериментов | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Основные метрики качества работы MAS | Метрика качества | code | `src/openspec_archaeologist/metrics.py`, `eval/` | ✅ | ✅ |
| Пример: автоматическая награда (симуляция) | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Пример: награда через LLM-as-a-judge | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Reward (score) | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Пример: автоматический Error Rate (ER) | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Success/Error rate | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Пример: SbS-оценка через LLM-as-a-judge | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Агент для SbS-оценки | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Win Rate-оценка | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Side-by-side-оценка | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Elo-рейтинг | Матрица соответствия разделам | concept | концепт (без прямого кода) | — | — |
| Оценка SbS/WR | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Прочие метрики качества | Метрика качества | code | `eval/` | ✅ | — |
| Метрики качества | Метрика качества | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Проведение экспериментов (2) | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Заключение | Матрица соответствия разделам | code | `src/openspec_archaeologist/metrics.py` | ✅ | — |
| Итоги | Матрица соответствия разделам | code | `src/openspec_archaeologist/metrics.py`, `tests/test_metrics.py` | ✅ | — |

## З8 Практикум.ipynb

| Раздел (блок) | Требование OpenSpec | Переиспользование | Код в продукте | Файл есть | Демо импортирует пакет |
|---|---|---|---|---|---|
| Введение | Матрица соответствия разделам | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Установка зависимостей | Воспроизводимость ноутбуков курса | code | `pyproject.toml` | ✅ | — |
| Архитектура мультиагентной системы | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Гиперпараметры | Воспроизводимость ноутбуков курса | code | `src/openspec_archaeologist/config.py` | ✅ | ✅ |
| Вспомогательные функции для метрик | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py` | ✅ | ✅ |
| Обертки над LLM и embeddings | Структурированный вывод LLM | code | `src/openspec_archaeologist/llm.py` | ✅ | ✅ |
| ACL-сообщения между графами | Протокол межагентного взаимодействия | code | `src/openspec_archaeologist/a2a.py` | ✅ | ✅ |
| Подготовка Markdown-документов для RAG | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Разбиение документов на чанки | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Построение in-memory vector store | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | — |
| Поиск по векторному индексу | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | — |
| Создание таблиц | Матрица соответствия разделам | concept | концепт (без прямого кода) | — | — |
| Инструменты для agentic-подграфа | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | ✅ |
| Cхемы инструментов | Структурированный вывод LLM | code | `src/openspec_archaeologist/models.py` | ✅ | ✅ |
| Состояния графов | Состояние и краткосрочная память | code | `src/openspec_archaeologist/state.py` | ✅ | ✅ |
| Ноды графа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/` | ✅ | ✅ |
| Компиляция RAG-подграфа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Примеры работы RAG-агента | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/tools.py` | ✅ | — |
| RAG-агент | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/explorer.py` | ✅ | ✅ |
| Ноды графа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/` | ✅ | ✅ |
| Компиляция agentic-подграфа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Примеры работы agentic-подграфа | Воспроизводимость ноутбуков курса | code | `eval/runs/openspec-fw/report.json` | ✅ | — |
| Tool-calling агент | Инструменты и RAG в одном вызове | code | `src/openspec_archaeologist/crew/explorer.py`, `tools.py` | ✅ | ✅ |
| Роутер основного графа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/crew/router.py` | ✅ | ✅ |
| Ноды  графа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Финальный guardrail | Метрика качества | code | `src/openspec_archaeologist/crew/validator.py` | ✅ | ✅ |
| Компиляция основного графа | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Основной агент | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/graph.py` | ✅ | ✅ |
| Функция запуска полного ассистента | Оркестрация на LangGraph с паттернами MAS | code | `src/openspec_archaeologist/cli.py` | ✅ | ✅ |
| Примеры работы полного графа | Воспроизводимость ноутбуков курса | code | `eval/runs/` | ✅ | — |
| Отдельный отчет по метрикам | Метрика эффективности | code | `src/openspec_archaeologist/metrics.py`, `eval/` | ✅ | ✅ |
| Итоги | Матрица соответствия разделам | code | `src/openspec_archaeologist/` | ✅ | ✅ |
| Заключение | Матрица соответствия разделам | code | `src/openspec_archaeologist/` | ✅ | — |

