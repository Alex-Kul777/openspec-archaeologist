# OpenSpec Archaeologist — Domain Model (CONTEXT.md)

> Глоссарий проекта. Поддерживается во время грилл-сессий (skill `grill-with-docs`).

## Brownfield repository
Репозиторий с существующим кодом и **без** каталога `openspec/` (нет спецификаций). Целевой вход системы: команды с рабочим кодом, но без Spec-Driven Development.

## OpenSpec
Фреймворк Spec-Driven Development (`Fission-AI/openspec`). Структура `openspec/`:
- `specs/` — источник истины (source of truth), по домену;
- `changes/` — контейнеры изменений: `proposal.md`, `specs/`, `design.md`, `tasks.md`.

## Requirement / Scenario
Единица спецификации. Requirement формулируется через **SHALL**; Scenario — через **WHEN/THEN**.
Пример: `The trainer SHALL expose its session flow over MCP.` / `WHEN a client calls ... THEN ...`.

## Domain
Логически обособленная область функциональности репозитория (модуль/подсистема), которой соответствует один `specs/<domain>/spec.md`.

## Code map
Структурированное представление репозитория (языки, точки входа, модули, зависимости, тесты), которое строит Explorer. Вход для Analyst.

## Reconstruction
Процесс восстановления спецификаций из кода/док, когда их не было. Три уровня: домены → требования (SHALL) → `design.md` + `tasks.md`.

## Ground truth
Эталон для оценки качества реконструкции. Здесь — реальные `openspec/specs/*` из репозитория `Alex-Kul777/sdd-trainer`.

## Fidelity (верность коду)
Степень, в которой сгенерированное требование подтверждается реальным кодом (не выдумано). Оценивается LLM-judge + эвристиками.

## Agent crew / Persona
Набор специализированных агентов-персон (в духе `Rai220/crew_template`), у каждого роль, границы и **файловая память** (`memory/`, «горькие уроки», `journal/`).
Роли: **Explorer**, **Analyst**, **SpecAuthor**, **Validator**, **Curator**.

## Router / Reflector
Архитектурные паттерны LangGraph. Router выбирает ветку/агента; Reflector — цикл «критик ↔ автор» до устранения замечаний.

## A2A (Agent-to-Agent)
Протокол межагентного взаимодействия. Здесь связывает SpecAuthor и Validator (задачи: `working → input-required → completed`). Транспорт: по умолчанию `inproc`; при `A2A_TRANSPORT=mcp` Validator — отдельный MCP-сервис (межпроцессная координация).

## MCP runtime (клиент-рантайм)
Динамический слой поверх MCP: конвертация дескрипторов инструментов в схему OpenAI function-calling (`mcp_tool_to_openai_chat_tool`), агентный цикл `MCPToolRuntime` (LLM → tool_calls → вызов на сервере) и `MultiServerClient` (агрегация нескольких MCP-серверов).

## Memory as a service
Долговременная память может быть вынесена в отдельный MCP-сервер (`mcp_memory_server`): `remember`/`recall` обращаются к нему при `MEMORY_MCP_CMD`, иначе работают напрямую (Postgres при DSN, иначе файл).

## RAG (over code)
Поиск по локальной векторной БД исходников; даёт агенту релевантные фрагменты кода для формулировки требований.

## Memory
- **Краткосрочная**: история исследования в состоянии графа (+ trimming/summarization).
- **Долгосрочная**: файловая память персон между сессиями (или PostgreSQL, `long_term_memory`); может быть вынесена в MCP-сервис (`mcp_memory_server`).

## Metric
- **Эффективность**: токены/вызовы LLM/время/стоимость на репозиторий.
- **Качество**: покрытие (coverage), структурная валидность (`openspec validate`), fidelity, recall относительно ground truth.

## Relationships
- Brownfield repository → (Explorer) → Code map → (Analyst) → Domains + draft Requirements.
- Domains + draft Requirements → (SpecAuthor) → draft Specs → (Validator) → critique.
- critique → (Reflector loop) → SpecAuthor … → (Curator) → final `openspec/`.
- Reconstruction depth = Domains + Requirements + design.md + tasks.md.
- Ground truth (sdd-trainer) используется для метрики качества; astra_elite — для demo.
