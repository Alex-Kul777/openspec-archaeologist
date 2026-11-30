# Extend MCP runtime: full-cycle tools, dynamic client, memory-as-a-service

## Why

Сейчас MCP в продукте закрывает appendix-критерий «клиент + сервер» **минимально**:
сервер экспонирует только 4 файловых инструмента (`analyze_repo`, `read_file`,
`list_tree`, `detect_languages`), клиент умеет `list_tools`/`call` и не годится
для реальной работы; память — `psycopg`/файл in-process, а не сервис.

В курсе (`notebooks/adapted/З6 MCP.ipynb`) отработан более сильный паттерн, который
в продукт **не перенесён**:
- MCP **tool loop**: `mcp_tools_to_openai_chat_tools` + `mcp_tool_executor` — агент
  динамически тянет инструменты с сервера и крутит function-calling;
- **БД как MCP-ресурс** (Postgres-сервер с `db_*` инструментами).

## What Changes

Три улучшения (A + B + C), по отдельной ветке `feat/extend-mcp-runtime`:

**A. Полноценный MCP-сервер (фасад продукта).**
- `mcp_server.py`: новые инструменты
  - `run_analysis(repo, out, report, max_cycles, rag)` — полный прогон крю
    (long-running, тонкая обёртка над `graph.run`);
  - `search_code(repo_path, query, k)` — RAG по коду (`CodeIndex`, эмбеддинги хоста);
  - `read_report(path)` — прочитать JSON-отчёт прогона (bounded, safe);
  - MCP **resource** `openspec://last-report` — последний отчёт из `OA_REPORTS_DIR`.

**B. Динамический MCP-runtime (клиент).**
- `mcp_client.py`: `mcp_tool_to_openai_chat_tool` / `mcp_tools_to_openai_chat_tools`
  (чистые функции), `MCPToolRuntime` (async tool-loop с инъекцией `llm_call`),
  `MultiServerClient` (агрегирует несколько MCP-серверов, маршрутизирует вызовы),
  CLI-флаги `--extra-mcp CMD` (повторяемый) и `--run "<задача>"`.

**C. Память как MCP-сервис.**
- новый `mcp_memory_server.py` (FastMCP): `mem_save`, `mem_load`, `mem_list` над
  текущим хранилищем (Postgres при DSN, иначе файл);
- `memory.py`: `store_save`/`store_load` (прямое хранилище без рекурсии) и
  MCP-диспетчер в `remember`/`recall` при `MEMORY_MCP_CMD` (иначе — прежний путь);
- `pyproject.toml`: console-script `openspec-archaeologist-memory-mcp`;
- `.env.example`: `MEMORY_MCP_CMD`, `OA_REPORTS_DIR`.

**D (эскиз, не в этом change).** MCP как транспорт меж-агентной композиции:
SpecAuthor вызывает Validator-крю как отдельный MCP-сервис (межпроцессная A2A).
См. `design.md` § «Дальше: D».

## Impact

- Capabilities: новый `mcp-runtime` (+3 требования).
- Файлы: `mcp_server.py`, `mcp_client.py`, `mcp_memory_server.py` (new), `memory.py`,
  `pyproject.toml`, `.env.example`.
- Тесты: `tests/test_mcp_runtime.py` (конвертер+loop на фейках), `tests/test_mcp_memory_server.py`
  (stdio round-trip офлайн), расширение `tests/test_mcp_server.py` (новые инструменты).
- Совместимость: старые API (`MCPClient`, `remember/recall`) сохранены; MCP-память
  включается только при заданном `MEMORY_MCP_CMD`.
