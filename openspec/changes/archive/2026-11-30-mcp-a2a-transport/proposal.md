# A2A over MCP transport (D)

## Why

Сейчас A2A (`a2a.py`, ADR-006) — **внутрипроцессная**: SpecAuthor и Validator
обмениваются сообщениями в одном процессе, «сеть» эмулируется. Курсовой задел
(З6 MCP, «два независимых сервиса») и appendix-идея — сделать координацию
**межпроцессной**: Validator работает как отдельный MCP-сервис, SpecAuthor зовёт
его по протоколу. Это даёт настоящую композицию агентов (рестарт/масштабирование
по отдельности) и переиспользование в чужих оркестраторах.

## What Changes

- **`mcp_validator_server.py`** (новый): FastMCP-сервис с `validate_critique(specs,
  contexts) → Critique` (тот же судья, что `crew.validator.judge`) и `whoami()`
  (доказывает, что вызов дошёл до внешнего процесса). `VALIDATOR_DETERMINISTIC=1`
  → детерминированный no-LLM судья (офлайн/деградация).
- **`crew/validator.py`**: выделены `judge` / `heuristic_critique`; в `validate`
  добавлен транспорт A2A — `A2A_TRANSPORT=inproc|mcp`. В `mcp`-режиме критик
  запрашивается у внешнего сервиса через `mcp_client.call_server_tool_argv`
  (на базе `MCPToolRuntime`/`MCPClient` из change `extend-mcp-runtime`), с
  graceful-фолбэком на in-process judge. A2A-конверт помечается `via=inproc|mcp`.
- `pyproject.toml`: console-script `openspec-archaeologist-validator-mcp`.
- `.env.example`: `A2A_TRANSPORT`, `VALIDATOR_MCP_CMD`, `VALIDATOR_DETERMINISTIC`.

Обратная совместимость: по умолчанию `A2A_TRANSPORT=inproc` — поведение прежнее.

## Impact

- Capabilities: новый `mcp-a2a-transport` (+1 требование).
- Файлы: `mcp_validator_server.py` (new), `crew/validator.py`, `pyproject.toml`,
  `.env.example`.
- Тесты: `tests/test_a2a_mcp.py` (5; детерминированный судья, inproc/mcp dispatch,
  фолбэк, реальный stdio-сервис) — офлайн.
