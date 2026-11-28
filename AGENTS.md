# AGENTS.md — openspec-archaeologist

Правила работы с репозиторием (для агентов и людей).

## 🔴 Правило процесса: изменения — через OpenSpec

Любое изменение **поведения/продукта** (фича, фикс, UX, формат логов, документация
поведения) **SHALL** быть оформлено как **OpenSpec-change ДО реализации**:

1. **Change-пакет** — `openspec/changes/<id>/`:
   - `proposal.md` — `## Why` / `## What Changes` / `## Impact`;
   - `tasks.md` — чек-лист работ;
   - `design.md` — по необходимости (решения/альтернативы).
2. **Delta-спека** — `openspec/changes/<id>/specs/<capability>/spec.md` под заголовком
   `## ADDED Requirements` (каждое требование содержит `SHALL` + `#### Scenario` с
   `**WHEN** …` / `**THEN** …`).
3. **Валидация** — `openspec validate --all` → 0 ошибок.
4. **Реализация** кода + тесты (`pytest -q`).
5. **Sync + archive** — требования переносятся в `openspec/specs/<capability>/spec.md`,
   а change → `openspec/changes/archive/<YYYY-MM-DD>-<id>/`.

**Исключение:** чисто механические правки без изменения поведения (форматирование,
опечатки, перевод). Их допустимо коммитить напрямую.

## Структура

| Путь | Что |
|---|---|
| `src/openspec_archaeologist/` | код: `crew/` (агенты), `graph.py`, `llm.py`, `tools.py`, `trace.py`, `eval/` |
| `openspec/` | спецификации продукта (spec-driven): `specs/` + `changes/` |
| `examples/<repo>/<date>/` | примеры прогонов с `run.log`, `report.json`, `openspec/`, визуалами |
| `docs/course/` | материалы курса: `alignment-matrix.md`, отчёты, `STATUS.md` |
| `tests/` | pytest |
| `memory/` | долгосрочная память персон (файловый стор) |

## Команды

```bash
.venv/bin/python -m pytest -q                 # тесты
openspec validate --all                       # проверка спек
openspec-archaeologist <repo|url> --out ./out --report ./out/report.json
```
