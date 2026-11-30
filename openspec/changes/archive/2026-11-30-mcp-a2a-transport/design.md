# Design — mcp-a2a-transport (D)

## Идея

A2A сейчас внутрипроцессный (`a2a.py`): SpecAuthor и Validator — это узлы одного
LangGraph-графа, обмен «эмулируется». D делает **судью** (Validator) отдельным
MCP-сервисом, а координацию — межпроцессной, переиспользуя клиентский рантайм из
change `extend-mcp-runtime` (`call_server_tool_argv` / `MCPToolRuntime`).

## Границы

- **Сервис** (`mcp_validator_server.py`) отвечает только за *judging*:
  `validate_critique(specs, contexts) → Critique`. Туда же — `whoami()` для
  доказательства, что вызов дошёл до внешнего процесса.
- **Граф** (`crew/validator.validate`) остаётся владельцем A2A-конверта
  (`A2ATask`), цикла Reflector и логирования — независимо от транспорта.
- **Контексты** (RAG top-2 пути) считаются в клиенте (там живёт `CodeIndex`) и
  передаются сервису строкой — сервис не нуждается в индексе.

## Выбор транспорта

```
A2A_TRANSPORT=inproc  →  critique = validator.judge(recon, index)         (как раньше)
A2A_TRANSPORT=mcp     →  critique = call_server_tool_argv(cmd,"validate_critique",…)
                         при ошибке → fallback на judge(), via="inproc"
```

`critique` помечается в A2A-payload полем `via`, чтобы транскрипт был честным.

## Деградация

Два независимых механизма:
1. **Транспортная**: если MCP-сервис недоступен — in-process судья (без падения).
2. **Модельная**: `VALIDATOR_DETERMINISTIC=1` → `heuristic_critique` (без LLM):
   fidelity = доля требований с `evidence`; coverage = домены/5; malformed =
   требование без `SHALL`. Детерминирован, годится для офлайн-тестов и как
   страховка при недоступном провайдере.

## Совместимость

По умолчанию `A2A_TRANSPORT=inproc` — поведение графа и логи (в т.ч.
`trace.a2a`-строки) не меняются. MCP-путь добавляет строку «Critique via MCP».

## Дальше (возможные расширения)

- Спекулятивное масштабирование: несколько Validator-сервисов за `MultiServerClient`
  (голосование критиков).
- Перенос всего узла `validate` (включая формирование A2A-конверта) в сервис —
  тогда граф общается с сервисом только по состоянию; сейчас намеренно оставлено
  на стороне графа ради обратной совместимости.
