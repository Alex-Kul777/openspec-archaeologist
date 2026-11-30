# mcp-runtime (delta) — extend-mcp-runtime

## ADDED Requirements

### Requirement: MCP-сервер экспонирует полный цикл и RAG
MCP-сервер SHALL предоставлять не только файловые инструменты, но и запуск полного
цикла анализа (`run_analysis`), RAG-поиск по коду (`search_code`), чтение отчёта
(`read_report`) и MCP-ресурс с последним отчётом.

#### Scenario: Полный цикл через MCP
- **WHEN** внешний MCP-клиент вызывает `run_analysis` для репозитория
- **THEN** сервер выполняет прогон крю и возвращает итог (fidelity, coverage, ok, tokens, cost)

#### Scenario: RAG-поиск через MCP
- **WHEN** MCP-клиент вызывает `search_code` с запросом
- **THEN** сервер возвращает top-k чанков кода по косинусной близости эмбеддингов

#### Scenario: Отчёт как MCP-ресурс
- **WHEN** MCP-клиент запрашивает ресурс `openspec://last-report`
- **THEN** сервер отдаёт последний JSON-отчёт из каталога отчётов

### Requirement: Динамический MCP-runtime (клиент)
Клиент SHALL уметь конвертировать MCP-инструменты в схему OpenAI function-calling и
крутить tool-loop, а также агрегировать несколько MCP-серверов.

#### Scenario: Конвертация схемы инструмента
- **WHEN** MCP-инструмент имеет `name`, `description` и `inputSchema`
- **THEN** клиент возвращает OpenAI-совместимый `{"type":"function","function":{…}}`

#### Scenario: Tool-loop с вызовом сервера
- **WHEN** LLM возвращает `tool_calls`
- **THEN** runtime вызывает соответствующий инструмент на MCP-сервере и передаёт результат обратно в диалог

#### Scenario: Несколько MCP-серверов
- **WHEN** клиент подключён к нескольким stdio-серверам
- **THEN** он агрегирует их инструменты (с префиксом при коллизии имён) и маршрутизирует вызовы

### Requirement: Долговременная память как MCP-сервис
Память SHALL быть доступна как отдельный MCP-сервер, а `remember`/`recall` SHALL
использовать его при заданном `MEMORY_MCP_CMD` и SHALL деградировать на прямое
хранилище (Postgres/файл) при его отсутствии или ошибке.

#### Scenario: Сервер памяти сохраняет и читает
- **WHEN** MCP-клиент вызывает `mem_save`, затем `mem_load` для одного репозитория
- **THEN** наблюдение сохраняется и возвращается из хранилища (Postgres при DSN, иначе файл)

#### Scenario: Диспетчер remember/recall через MCP
- **WHEN** задан `MEMORY_MCP_CMD`
- **THEN** `remember`/`recall` обращаются к серверу памяти по MCP, а при его недоступности — к прямому хранилищу без ошибки
