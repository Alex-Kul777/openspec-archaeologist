# Tasks — add-detailed-run-log

## 1. Заголовок и уровни
- [x] `trace.rule/kv` — снимок конфигурации запуска
- [x] флаги CLI `--verbose` / `--quiet`; `trace.set_verbose`
- [x] capture-буфер `trace.begin()/lines()`; `report.json.log` — полный

## 2. LLM и инструменты
- [x] `metrics.cost_for` — стоимость одного вызова
- [x] `llm._log_call` — модель, токены, `$`, латентность, `finish`
- [x] `trace.tool_call` — имя, аргументы, размер результата, время
- [x] `trace.retry` — повтор транзиентной ошибки

## 3. RAG и граф
- [x] `CodeIndex.search` → `trace.rag` (запрос → хиты с оценками)
- [x] `graph._instrumented`: счётчик шагов `[#N]`, накопительные итоги `Σ`
- [x] Validator END: разбивка issues по kind

## 4. Прогресс и артефакты
- [x] `spec_author`: `• домен k/N: <name>`
- [x] `curator`: артефакты с размерами

## 5. Проверка
- [x] смоук детального лога; `pytest -q` (39/39)
- [ ] живой прогон примера с обновлённым логом (обновить `examples/astra_elite/2026-11-27/`)
