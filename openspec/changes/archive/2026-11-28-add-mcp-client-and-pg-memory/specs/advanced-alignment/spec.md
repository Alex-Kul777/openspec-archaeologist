# advanced-alignment (delta) — add-mcp-client-and-pg-memory

## ADDED Requirements

### Requirement: MCP-клиент и сервер (round-trip)
Проект SHALL предоставлять MCP-сервер и MCP-клиент, проверяемые полным round-trip по протоколу.

#### Scenario: Список инструментов по протоколу
- **WHEN** MCP-клиент подключается к серверу по stdio
- **THEN** он получает список инструментов сервера

#### Scenario: Вызов инструмента по протоколу
- **WHEN** MCP-клиент вызывает инструмент сервера
- **THEN** сервер возвращает результат вызова

### Requirement: Долговременная память в PostgreSQL
Проект SHALL хранить долговременную память в PostgreSQL при заданном `DATABASE_URL`/`POSTGRES_DSN` и SHALL деградировать на файловый стор при его отсутствии.

#### Scenario: Хранение между сессиями в БД
- **WHEN** задан `DATABASE_URL`
- **THEN** наблюдения о репозитории сохраняются и читаются из таблицы `long_term_memory` между запусками

#### Scenario: Откат на файл без БД
- **WHEN** DSN не задан
- **THEN** используется файловый стор `memory/<repo>.md` без ошибки
