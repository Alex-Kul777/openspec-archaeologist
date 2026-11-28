# Add fact-check (product ↔ course notebooks)

## Why

Пользователь/проверяющий хочет **факт-чекинг**: что реально в продукте ↔ что
планировалось по учебным ноутбукам (`notebooks/adapted`). Урок прошлого курса
(`read_openspec_examples` — заявлено, а в коде `pass`) требует машинной проверки,
а не доверия декларациям.

## What Changes

- **`notebooks/fact_check.py`** — три слоя проверки, отчёт
  `docs/course/fact-check.{md,json}`, ненулевой exit при расхождении:
  1. **ноутбуки → продукт:** каждая ссылка `path::symbol` из `_adopted`-блоков
     резолвится в реальный символ (методы/атрибуты/импорты/альтернативы);
  2. **пути «Код в продукте»:** все 200 блоков резолвятся;
  3. **заявленное в продукте ↔ код:** MCP клиент+сервер, PostgreSQL-память,
     native tool-calling, инструменты, A2A, README — есть в коде;
  4. **детектор стабов:** референс не должен быть `pass`/`…`/`NotImplementedError`.
- Тест `tests/test_fact_check.py` (запускает факт-чек + юнит-тесты детектора).

## Impact

- Capability: новый `fact-check` (+2 требования).
- Файлы: `notebooks/fact_check.py`, `tests/test_fact_check.py`,
  `docs/course/fact-check.{md,json}`.
