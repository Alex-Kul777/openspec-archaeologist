# Tasks — mcp-a2a-transport (D)

## Сервис валидатора
- [x] `mcp_validator_server.py`: `validate_critique(specs, contexts)`, `whoami()`
- [x] `VALIDATOR_DETERMINISTIC=1` → `heuristic_critique` (офлайн/деградация)
- [x] console-script `openspec-archaeologist-validator-mcp`

## Транспорт A2A в крю
- [x] `crew/validator.py`: выделить `judge` / `heuristic_critique` / `_contexts` / `_user_prompt`
- [x] `a2a_transport()` + `validator_cmd()`; в `validate` — ветка `mcp` через `call_server_tool_argv`
- [x] graceful-фолбэк на in-process judge; A2A-payload помечается `via=inproc|mcp`
- [x] лог: строка «Critique via MCP» в mcp-режиме

## Конфиг/доки
- [x] `pyproject`: script validator-mcp; `.env.example`: `A2A_TRANSPORT`, `VALIDATOR_MCP_CMD`, `VALIDATOR_DETERMINISTIC`

## Проверки
- [x] `tests/test_a2a_mcp.py`: heuristic, inproc default, mcp dispatch (stub), фолбэк, реальный stdio-сервис
- [x] `pytest -q` зелёный; `openspec validate --all` = valid
- [x] Sync `specs/mcp-a2a-transport`; archive change
- [x] commit + push ветки (origin + gitlab), CI на PR зелёный
