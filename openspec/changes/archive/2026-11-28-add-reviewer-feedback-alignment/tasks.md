# Tasks — add-reviewer-feedback-alignment

- [x] `search_docs` (Tavily) → опциональный LLM-инструмент при `TAVILY_API_KEY` (+`_tavily_enabled`)
- [x] README: разделить «LLM-инструменты (native tool-calling)» и «внутренние/MCP»
- [x] README: явно задокументировать механизм `bind_tools`/`tool_calls`
- [x] `.env.example`: `TAVILY_API_KEY` (опционально)
- [x] Тесты `tests/test_evidence_tools.py`
- [x] `pytest` + `openspec validate --all` зелёные
- [x] Требование «живая запись экрана» добавлено в `add-defense-materials`
- [x] Sync в `specs/reviewer-alignment`; archive change
