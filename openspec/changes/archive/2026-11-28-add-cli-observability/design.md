# Design — add-cli-observability

## Решение

Ввести модуль `trace.py` с чистыми функциями форматирования маркеров и **глобальным
sink** (`set_sink`/`emit`):

- `start(name, obj, note)` → `[ЧЧ:ММ:СС] ▶ START <name>  ⇐ module.method  (note)`
- `end(name, evidence, tok, dt)` → `[ЧЧ:ММ:СС] ■ END   <name>  (evidence)  +N tok  T s`
- `call(obj, note)` → `[ЧЧ:ММ:СС] · module.method  (note)`
- `note(text)` → `[ЧЧ:ММ:СС] • text`
- `emit(line)` — печатает через sink (если задан) и возвращает строку для лога.

Узлы графа оборачиваются `_instrumented(name, fn)` в `graph.py`: добавляет `▶ START`,
меряет Δ токенов (`metrics.METER`) и wall-time, добавляет `■ END`.

CLI ставит `trace.set_sink(lambda s: print(s, flush=True))` — живой вывод; строки больше
не дампятся в конце. `emit` используется и в `crew/*` для под-вызовов
(`llm.structured`, `llm.call_tools`, `tools.clone_repo`, `tools.CodeIndex.build`).

## Альтернативы

- **logging-модуль**: отклонено — нужен читаемый «человеческий» след, а не уровни.
- **Печать из узлов напрямую**: отклонено — sink сохраняет чистоту функций и тестируемость.

## Тестируемость

При пустом sink (`set_sink(None)`) `trace.*` — чистые функции; `emit` просто возвращает
строку, поэтому юнит-тесты и пайплайн не печатают «в никуда».
