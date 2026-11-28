# Add log progress/ETA + CI gate

## Why

Два пункта роадмапа для скринкаста/инженерной зрелости:

1. **Прогресс и ETA** — цикл по доменам в `SpecAuthor` длинный; без строки прогресса
   запись «висит» на этапе, и зритель не понимает, сколько ещё ждать.
2. **CI-гейт** — сейчас проверки (`pytest`, `openspec validate --all`) запускаются
   только вручную; нужен автоматический гейт на push/PR.

## What Changes

- `SpecAuthor`: строка прогресса `⟨i/N домен⟩ ██░░░… %  ETA ~…` перед каждым доменом
  (оценка — по среднему времени обработки завершённых доменов) и финальная строка 100%.
- `trace.progress(done, total, eta, unit)` + `trace.hms()` + `trace._bar()`; новый
  `kind="progress"` (ярко-зелёный), не ломая машинные форматы (JSONL/report — plain).
- **GitHub Actions** (`.github/workflows/ci.yml`): на push в `main` и PR — быстрый
  `pytest -q` (офлайн, без LLM) + `npm ci && npm run validate` (OpenSpec CLI).
  Статус публикуется на странице коммита/PR.

## Impact

- Capabilities: `cli-observability` (+1 требование), новый `ci-pipeline` (+2).
- Файлы: `src/openspec_archaeologist/trace.py`,
  `src/openspec_archaeologist/crew/spec_author.py`, `.github/workflows/ci.yml`.
- Тесты: `tests/test_run_progress.py` (5).
