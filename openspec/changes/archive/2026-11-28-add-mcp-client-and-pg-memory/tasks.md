# Tasks — add-mcp-client-and-pg-memory

- [x] `mcp_client.py`: stdio `MCPClient` (list/call) + sync-хелперы + CLI `--call`
- [x] console-script `openspec-archaeologist-mcp-client`
- [x] `memory.py`: `postgres_dsn`, `pg_save_observation`, `pg_load_observations`, `remember`/`recall`
- [x] `curator`: пишет/читает долговременную память через диспетчер
- [x] `pyproject`: extra `postgres`; `.env.example`: `DATABASE_URL`
- [x] Тесты `test_mcp_client.py`, `test_pg_memory.py` — зелёные (с PG)
- [x] `openspec validate --all` = valid
- [x] Sync в `specs/advanced-alignment`; archive change
