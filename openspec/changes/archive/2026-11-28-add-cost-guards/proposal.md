# Add cost guards (защита LLM-бюджета)

## Why

Один «убежавший» вызов (`completion_tokens=128000`) израсходовал ~31% бюджета ключа
($3.07 из $10). Причина — вызов без потолка `max_tokens`. Нужны предохранители стоимости,
чтобы прогон не мог незаметно сжечь бюджет.

## What Changes

- **Потолок вывода:** каждый LLM-вызов получает `max_tokens` (по умолчанию достаточно для
  JSON-спек), предотвращая гигантские ответы.
- **Опциональный бюджет:** `LLM_BUDGET_USD` — при превышении система останавливается
  (исключение `BudgetExceeded`), а не продолжает тратить.
- **`reasoning_effort` opt-in:** по умолчанию **выключен** (шлюз может отвергать параметр
  для части моделей), включается явно.
- **Ретраи не повторяют** `BudgetExceeded` (нет смысла повторять превышение бюджета).

## Impact

- Код: `config.py` (`max_tokens`, `request_timeout`, `max_retries`, `reasoning_effort`,
  `budget_usd`), `llm.py` (`_client` kwargs, `_PERMANENT_HINTS`), `metrics.py`
  (`BudgetExceeded`, `_check_budget`), `.env.example`.
- Спецификация: новый домен `cost-guards`.

## Out of scope

- Квоты на уровне пользователя/команды; алерты о spend; серверный rate-limit.
