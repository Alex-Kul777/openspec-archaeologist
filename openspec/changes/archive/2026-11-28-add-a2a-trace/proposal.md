# Add A2A trace lines (протокол виден в логе)

## Why

Пользователю (и проверяющему) неочевидно «где и как используется A2A»: обмен живёт
только в `report.json → a2a`, а в логе видны лишь `[Validator]/[Reflector]`. Чтобы
протокол был виден прямо в скринкасте, каждый хоп A2A нужно логировать.

## What Changes

- `trace.a2a(sender, receiver, performative, state, task)` — строка
  `· a2a <from>→<to> <performative> (<state>) task=…` (kind `a2a`, ярко-голубой).
- `crew/spec_author.py` и `crew/validator.py` эмитят строку на каждый хоп A2A.

## Impact

- Capability `cli-observability` (+1 требование).
- Файлы: `src/openspec_archaeologist/trace.py`, `crew/spec_author.py`, `crew/validator.py`.
- Тесты: `tests/test_a2a_trace.py` (3).
