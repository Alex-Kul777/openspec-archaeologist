# Tasks — add-cost-guards

## 1. Конфиг
- [x] `config.Settings`: `max_tokens`, `request_timeout`, `max_retries`, `reasoning_effort`, `budget_usd` (из env)
- [x] `.env.example` — новые переменные; `reasoning_effort` off по умолчанию

## 2. LLM-клиент
- [x] `llm._client()` передаёт `max_tokens`/таймаут/ретраи; `reasoning_effort` только для reasoning-моделей и только opt-in
- [x] `_PERMANENT_HINTS`: `budget exceeded` (без ретраев)

## 3. Метрика/бюджет
- [x] `metrics.TokenMeter`: `BudgetExceeded` + `_check_budget()`
- [x] `with_retry` не ретраит `BudgetExceeded`
- [x] `max_tokens` поднят до 16384 (потолок, не цель) — JSON-спеки не обрезаются

## 4. Проверка
- [x] `tests/test_cost_guards.py` (6 тестов); полный набор 39/39
- [x] разбор расхода: `docs/course/cost-control.md`
