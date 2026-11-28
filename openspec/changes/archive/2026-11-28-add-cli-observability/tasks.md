# Tasks — add-cli-observability

## 1. Модуль трассировки
- [x] `trace.py`: `stamp()`, `where()`, `start/end/call/note`, `set_sink/emit`
- [x] метка времени `ЧЧ:ММ:СС` в каждом маркере
- [x] имя модуля/метода (`module.method`) в маркерах

## 2. Инструментация графа
- [x] `graph._instrumented(name, fn)` — `▶ START`/`■ END` + Δ токенов + wall-time
- [x] метаданные узлов: критерий (alignment-matrix) + краткий факт
- [x] под-вызовы в `crew/*` (`llm.structured`, `llm.call_tools`)

## 3. CLI
- [x] `trace.set_sink(...)` — живой стрим (`flush`)
- [x] убран финальный дамп лога; добавлена итоговая строка `Итого: …`
- [x] убран агрегированный блок «✓» (заменён доказательными маркерами)

## 4. Проверка
- [x] смоук-тест sink + `pytest -q` (39/39)
- [x] живой прогон `examples/astra_elite/2026-11-27/run.log`
