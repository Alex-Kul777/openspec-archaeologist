# Tasks — extend-mcp-runtime

## A. Сервер (mcp_server.py)
- [x] `search_code(repo_path, query, k=5)` — RAG через `CodeIndex.search`
- [x] `run_analysis(repo, out="", report="", max_cycles=2, rag=True)` — обёртка `graph.run`, краткий итог + метрики
- [x] `read_report(path)` — bounded чтение JSON-отчёта
- [x] resource `openspec://last-report` — последний отчёт из `OA_REPORTS_DIR`
- [x] хелпер `_latest_report(_dir)` — отдельно тестируемый

## B. Клиент-рантайм (mcp_client.py)
- [x] `mcp_tool_to_openai_chat_tool` / `mcp_tools_to_openai_chat_tools` (dict + объект MCP `Tool`)
- [x] `MCPToolRuntime` — async tool-loop с инъекцией `llm_call` (тестируется фейками)
- [x] `MultiServerClient` — агрегатор нескольких stdio-серверов, префикс при коллизии имён
- [x] CLI: `--extra-mcp` (повторяемый) и `--run "<задача>"` (через `Settings`→OpenAI-совместимый клиент)

## C. Память как MCP-сервис
- [x] `memory.py`: `store_save` / `store_load` / `store_list` (прямое хранилище), `memory_mcp_cmd()`
- [x] `remember`/`recall`: при `MEMORY_MCP_CMD` → MCP-вызов `mem_save`/`mem_load`, иначе `store_*`
- [x] `mcp_memory_server.py`: FastMCP `mem_save`/`mem_load`/`mem_list`
- [x] `pyproject`: script `openspec-archaeologist-memory-mcp`; `.env.example`: `MEMORY_MCP_CMD`, `MEMORY_DIR`, `OA_REPORTS_DIR`

## Проверки
- [x] `tests/test_mcp_runtime.py` — конвертер схем + tool-loop на фейках + мульти-сервер (офлайн)
- [x] `tests/test_mcp_memory_server.py` — stdio round-trip памяти + диспетчер/фолбэк (офлайн)
- [x] `tests/test_mcp_server.py` — новые инструменты + resource + read_report
- [x] `pytest -q` зелёный (82 passed, 3 skipped)
- [x] `openspec validate --all` = valid
- [x] Sync `specs/mcp-runtime`; archive change
- [x] commit + push ветки (origin + gitlab), CI на ветке зелёный
