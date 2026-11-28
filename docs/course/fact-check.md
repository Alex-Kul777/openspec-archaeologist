# Fact-check: продукт ↔ учебные ноутбуки

**Итог:** ✅ всё сходится

## 1. Ноутбуки → продукт (`path::symbol`)
- проверено ссылок: **58**, провалов: **0**


## 2. Заявленные пути «Код в продукте»
- проверено блоков: **200**, провалов: **0**


## 3. Заявленное в продукте ↔ код

- ✅ **MCP-сервер (FastMCP)** — `src/openspec_archaeologist/mcp_server.py`
- ✅ **MCP-клиент (stdio round-trip)** — `src/openspec_archaeologist/mcp_client.py`
- ✅ **MCP-клиент console-script** — `pyproject.toml [project.scripts]`
- ✅ **Native function calling (bind_tools/tool_calls)** — `src/openspec_archaeologist/llm.py::call_tools`
- ✅ **Инструменты узла (search_code + read_file)** — `src/openspec_archaeologist/crew/spec_author.py::_evidence_tools`
- ✅ **Инструмент search_docs (опц., Tavily)** — `tools.search_docs + spec_author._evidence_tools`
- ✅ **Долговременная память в PostgreSQL** — `src/openspec_archaeologist/memory.py`
- ✅ **Кратковременная память (rolling-summary)** — `src/openspec_archaeologist/memory.py`
- ✅ **A2A-протокол (lifecycle)** — `src/openspec_archaeologist/a2a.py`
- ✅ **README: инструменты задокументированы** — `README.md → Инструменты`
