# OpenSpec Archaeologist

Агентская крю, которая **восстанавливает базовый набор OpenSpec-спек** (proposal, требования
`SHALL`/`WHEN-THEN`, `design.md`, `tasks.md`) из **brownfield-репозитория** без `openspec/`.

> Итоговый проект курса «Построение мультиагентной системы» (SberUniversity).
> Фьюжн идей: переиспользование `sdd-trainer` + crew-подход (`crew_template`) +
> гипотеза реверс-реконструкции спек.

## О проекте

Даём репозиторий — получаем каталог `openspec/`. Крю агентов (персон) проходит
цикл: **Explorer → Analyst → SpecAuthor → Validator → Curator**, а Router и Reflector
управляют ветвлением и ревизией. Каждое требование привязано к коду (RAG + оценка
верности), поэтому спеки не «выдуманы», а восстановлены.

**Проблема, которую решаем:** у команд есть рабочий код, но нет спецификаций (brownfield).
OpenSpec умеет *накапливать* спеки через changes, но не *восстанавливать* их из кода —
этот пробел закрывает проект.

## Скринкаст

🎬 **Скринкаст демонстрации (ScreenRec, ~2.5 мин):** https://screenrec.com/share/m2yuczTRj9

Показ полного цикла вживую в GUI-терминале (Control UI): заголовок конфига
(провайдер / модель / `spec_lang`), построение RAG-индекса, 5 узлов крю с прогрессом по
доменам, A2A-обмен SpecAuthor↔Validator, Reflector и Curator с записью `openspec/`.
Прогон: `examples/demo_live`, `SPEC_LANG=ru`, `--max-cycles 1` → **fidelity 0.91 / coverage 1.00**,
`openspec validate --all` 4/4.

## Видео презентации (полная защита)

📽️ **Видео защиты — 13:28, 1080p:** [`docs/presentation/video/defense-v1.mp4`](docs/presentation/video/defense-v1.mp4) (≈41 МБ)

Нарративная презентация по всем 21 слайдам с озвучкой; в середину (после блока
«Архитектура решения») встроен живой скринкаст демонстрации (~4 мин). Источник слайдов —
[`docs/presentation/deck/presentation.html`](docs/presentation/deck/presentation.html),
сценарий озвучки — [`docs/presentation/screencast/voiceover.json`](docs/presentation/screencast/voiceover.json),
история версий деки — [`docs/presentation/deck/pptx/VERSIONS.md`](docs/presentation/deck/pptx/VERSIONS.md).

## Как запустить

```bash
cp .env.example .env          # впишите OPENAI_API_KEY (LiteLLM-ключ, sk-…)
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
openspec-archaeologist /path/to/repo --out ./out --report report.json
# или по URL (сделает git clone):
openspec-archaeologist https://github.com/Rai220/astra_elite --out ./out

# валидация сгенерированного openspec/ (OpenSpec CLI, dev):
npm install && npm run validate:demo
```

## Язык спецификаций (SPEC_LANG)

По умолчанию (`SPEC_LANG=en`) на выходе — стандартный англоязычный OpenSpec-артефакт.
Для русской защиты/ревью включите `SPEC_LANG=ru`: проза (Purpose, требования, WHEN/THEN,
design, tasks) — на русском, при этом **структурные ключи** (`## Purpose`,
`### Requirement:`, `#### Scenario:`, `WHEN/THEN`, нормативный `SHALL`) и **идентификаторы
кода** остаются английскими — так `openspec validate` и метрики продолжают работать.
Терминологию (в т.ч. доменный «сленг») можно закрепить глоссарием:
`GLOSSARY_PATH=docs/glossary.md` (строки «термин — пояснение»), он добавляется в промпт
SpecAuthor. Важно: авто-метрика fidelity сравнивает с англоязычным эталоном, поэтому для
автоматической оценки держите `en`, а `ru` используйте для человекочитаемой презентации.

## Архитектура

```
START → explore → analyze →「Router」→ spec_author → validate →「Reflector」→ curator → END
                 explorer  analyst                 spec-author  validator            curator
```

- **State** (LangGraph): `code_map`, `domains`, `reconstruction`, `critique`, `cycles`, `a2a`, `log`.
- **Паттерны MAS:** Router (выбор ветки) + Reflector (цикл ревизии, ≤ `max_cycles`).
- **Агенты:** Explorer, Analyst, SpecAuthor, Validator, Curator. Протокол — **A2A**
  (task lifecycle `submitted → working → input-required → completed`).
- **LLM-инструменты (native function calling, критерий 5):** `search_code` (RAG по коду) и
  `read_file`. Модель **сама** выбирает инструменты через `bind_tools`/`tool_calls`
  (`llm.call_tools`) — это настоящий агентный цикл, а не пред-инъекция в промпт.
  Опционально (при заданном `TAVILY_API_KEY`) добавляется `search_docs` — единственный внешний HTTP API.
- **A2A (протокол межагентного взаимодействия):** SpecAuthor ↔ Validator, task lifecycle
  `submitted → working → input-required → completed`. Транспорт выбирается: по умолчанию
  `inproc`; при `A2A_TRANSPORT=mcp` Validator — **отдельный процесс** `mcp_validator_server`
  (`validate_critique`), с graceful-фолбэком на in-process судью и режимом `VALIDATOR_DETERMINISTIC=1`.
- **MCP-слой (сервер + клиент-рантайм, appendix):**
  - *сервер* (`python -m openspec_archaeologist.mcp_server`) отдаёт файловые инструменты
    `analyze_repo`, `read_file`, `list_tree`, `detect_languages` **и фасад**: `run_analysis`
    (полный прогон), `search_code` (RAG), `read_report`, MCP-ресурс `openspec://last-report`;
  - *клиент-рантайм*: `mcp_tool_to_openai_chat_tool` + `MCPToolRuntime` (tool-loop) +
    `MultiServerClient` (агрегация серверов), CLI `--extra-mcp`/`--run`;
  - *память как сервис*: `mcp_memory_server` (`mem_save/mem_load/mem_list`); `remember/recall`
    идут через MCP при `MEMORY_MCP_CMD`, иначе Postgres/файл.
- Домен-модель и решения: [`docs/CONTEXT.md`](docs/CONTEXT.md), [`docs/adr/ADR.md`](docs/adr/ADR.md).

## Примеры с метриками

Прогон на `astra_elite` (NOVA DRIFT, NES, без `openspec/`) и eval на `sdd-trainer`
(ground truth: `openspec/` спрятан, спеки восстановлены из кода). Артефакты — в `examples/` и `eval/runs/`.

| Репозиторий | Роль | Доменов | Требований | fidelity | coverage | precision | recall | F1 | время |
|---|---|---|---|---|---|---|---|---|---|
| astra_elite | demo | 6 из 7 | 32 | 0.83 | 0.68 | — | — | — | 123 с |
| sdd-trainer | ground truth #1 (Python) | 6 | 29 | 0.78 | 0.55 | 0.345 | 0.435 | 0.385 | 519 с |
| Fission-AI/openspec | ground truth #2 (TS) | 6 | 31 | 0.88 | 0.78 | 0.613 | 0.06 | 0.109 | 266 с |

> Пояснение к recall: у #2 ground truth огромен (318 требований в 44 доменах,
> с архивами — 822), а крю покрывает 6 доменов — поэтому recall структурно низкий,
> зато **precision высокий (0.61)**: сгенерированные требования реально соответствуют настоящим.

- **Structural:** 100 % требований содержат `SHALL`; у каждого — сценарий WHEN/THEN.
- **Валидация `openspec validate --all`:** **7/7** items (6 specs + 1 change) валидны в каждом из трёх прогонов.
- **Reflector:** на sdd-trainer fidelity выросла 0.55 → 0.78 за 2 цикла ревизии.
- Метрики precision/recall — эмбеддинг-матчинг требований (порог 0.5), ground truth = все спеки
  проекта (stable + change-дельты). Детали: `eval/runs/*/metrics.json`, `eval/runs/*/report.json`.

## Технологии

Python 3.12 · LangGraph · langchain-openai · pydantic (structured output) ·
OpenAI-совместимый API (`litellm.standard-data.ru`) · RAG на `text-embedding-3-small` ·
A2A-протокол · git · OpenSpec CLI (валидация).

## Инструменты разработки

- **OpenSpec CLI** (`@fission-ai/openspec`, devDependency) — валидация сгенерированных спеков
  (`npm run validate`).
- **Agent skills** (`mattpocock/skills`, MIT) — вендорены в `.agents/skills/` (39 скиллов,
  commit зафиксирован в `skills-lock.json`); обновление — `npx skills@latest update`.

## Ограничения

- Глубина реконструкции — домены + требования + `design.md` + `tasks.md`; не полная
  формальная верификация.
- `search_docs` (Tavily) — **опциональный** внешний API: без `TAVILY_API_KEY` не подключается,
  и крю опирается только на локальный RAG. Список инструментов в этом файле совпадает с кодом —
  заглушек нет (см. change `add-reviewer-feedback-alignment`).
- Целевые стеки v1: Python / C / JS (по расширениям); прочие — по мере надобности.

## Соответствие материалам курса

Проект построен по материалам курса «Разработка мультиагентных систем» (19–20 ноября 2026):
каждый раздел ноутбуков учтён — отражён в матрице, обоснован и покрыт требованием; итоговые требования синхронизированы в [`openspec/specs/course-alignment/spec.md`](openspec/specs/course-alignment/spec.md) (change `add-course-alignment` завершён и лежит в [`changes/archive/`](openspec/changes/archive/2026-11-20-add-course-alignment/)).

- **Матрица «раздел → как у нас → обоснование → критерий»:** [`docs/course/alignment-matrix.md`](docs/course/alignment-matrix.md).
- **Статус прогона ноутбуков:** [`docs/course/notebook-runs.md`](docs/course/notebook-runs.md) — **13 из 13** ноутбуков прогнаны локально (0 ошибок); адаптер — [`notebooks/adapt_and_run.py`](notebooks/adapt_and_run.py).
- **Требования (OpenSpec):** [`openspec/specs/course-alignment/spec.md`](openspec/specs/course-alignment/spec.md) — 14 требований (проходит `openspec validate`).

Источники по занятиям: З1 — LLM/структурированная генерация; З2 — LangGraph + Router/Reflector;
З3 — память и состояние; З4 — протоколы (A2A) и роли; З5 — инструменты и RAG; З6 — MCP;
З7 — метрики эффективности/качества; З8 — практикум; Доп. — Мультимодальность /
Обработка ошибок / GigaChat.

## Лицензия и атрибуция

Проект распространяется под лицензией **MIT** — см. [`LICENSE`](LICENSE).
Атрибуция сторонних компонентов — в [`NOTICE`](NOTICE) (часть утилит адаптирована
из `Alex-Kul777/sdd-trainer`, MIT).
