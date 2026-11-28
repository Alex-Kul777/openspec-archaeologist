# Add MCP client + Postgres long-term memory

## Why

Курсовое приложение к критериям требует:
1. **MCP: «клиент + публичный MCP-сервер»** — у нас был только сервер (`mcp_server.py`),
   клиента не было (appendix-критерий 5 закрыт наполовину).
2. **Долговременная память «вектор/БД/KV», между сессиями** — у нас был только файловый
   стор (`memory/<repo>.md`); БД не было (appendix-критерий 1).

«Заготовка» курса найдена в `notebooks/adapted/З6 MCP.ipynb` (MCP-клиент через
`ClientSession` + SQL-БД как MCP-ресурс на Postgres). Локально уже поднят PostgreSQL.

## What Changes

- **MCP-клиент** — `src/openspec_archaeologist/mcp_client.py`: реальный клиент stdio
  (JSON-RPC round-trip: `list_tools` + `call_tool`), плюс CLI-скрипт
  `openspec-archaeologist-mcp-client`. Закрывает «клиент + сервер».
- **Долговременная память в PostgreSQL** — `memory.py`: таблица `long_term_memory`
  (psycopg3), `pg_save_observation`/`pg_load_observations` и диспетчер
  `remember`/`recall` (БД при `DATABASE_URL`/`POSTGRES_DSN`, иначе файловый стор).
  `curator` пишет/читает через диспетчер.
- `pyproject.toml`: extra `postgres` (`psycopg[binary]`), новый console-script.
- `.env.example`: `DATABASE_URL` (опционально).

## Impact

- Capabilities: новый `advanced-alignment` (+2 требования).
- Файлы: `mcp_client.py`, `memory.py`, `crew/curator.py`, `pyproject.toml`, `.env.example`.
- Тесты: `tests/test_mcp_client.py` (3) + `tests/test_pg_memory.py` (5; PG-тесты
  скипаются без `TEST_DATABASE_URL`).
