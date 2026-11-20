# STATUS — где остановились (для продолжения)

**Обновлено:** 2026-11-20 23:35 MSK · **Репозиторий:** `openspec-archaeologist`
**HEAD:** `83852cb` (main, чисто, запушено в `github.com/Alex-Kul777/openspec-archaeologist`)

## ✅ Сделано (всё в main)
- **Ноутбуки 13/13** с `_adopted`-блоками, прогон 0 ошибок; ре-прогон против фикс-кода: З7/З8 + 3 доп.
- **Ревью adopted-кода 3 субагентами** (ядро SHIP-WITH-FIXES; ноутбуки PASS 13/13; spec-alignment PASS с условиями).
- **Фиксы по ревью** (`ee34db2`): B1 curator-guard, M1 `structured()` метрит токены, M2 reasoning не задваивается, M3 `scratch` в промпт, M4 tool-calling `search_code`+`read_file`, N1 retry только transient. + housekeeping путей.
- **OpenSpec**: `tasks.md` чек-марки; change `add-course-alignment` **заархивирован** → `openspec/specs/course-alignment/spec.md` (14 требований, `openspec validate` ✓) (`06f5263`).
- **Матрицы переиспользования** (`docs/course/reuse-matrix*.{md,json}` + генератор `notebooks/build_reuse_matrix.py` + страж `tests/test_reuse_matrix.py`):
  - аудит (200 блоков, вклад: уникальный/частично/дубль/концепт/инфра);
  - **product-facing** = **64 уникальных символа** (`reuse-matrix-product.md`) — «что несём в продукт».
- **Cost control** (`0321baf`): `max_tokens=2048`, `request_timeout=120`, `max_retries=1`, `reasoning_effort=low` в `llm._client`; `metrics.BudgetExceeded` стоп; `docs/course/cost-control.md` (разбор: один вызов 128k output = $3.07).
- **Тесты: 38/38** (вкл. `test_review_fixes.py`, `test_reuse_matrix.py`, `test_cost_guards.py`).

## ⛔ Блокер
LLM-ключ курса (`litellm.standard-data.ru`) — бюджет `$10` исчерпан (`422 budget_exceeded`).
Из-за него **не выполнены**: `eval-refresh` (задача **4.2** — токены/стоимость в `eval/runs/*`) и **ре-прогон З2/З4/З4доп/З5**. Нужно поднять/сбросить бюджет у организаторов курса.

## 🔧 Среда (уже настроено, обратимо)
`.env`: `MODEL_STRONG=gpt-5-mini`, `MODEL_FAST=gpt-5-mini`, `LLM_MAX_TOKENS=2048`, `LLM_TIMEOUT_S=120`,
`LLM_MAX_RETRIES=1`, `LLM_REASONING_EFFORT=low`. Бэкап прежнего: `/tmp/.env.bak.*`.

## ▶️ Как продолжить (когда бюджет вернётся)
1. `set -a; . ./.env; set +a` · `. .venv/bin/activate`
2. **Ре-прогон**: З2, З4, З4доп, З5 —
   `python notebooks/adopt_sections.py <src.ipynb> /tmp/n.ipynb <key> && python notebooks/adapt_and_run.py /tmp/n.ipynb "notebooks/adapted/<имя>.ipynb" --timeout 1200`
   (для З8/З6 с SQLite — сперва удалить генерируемые БД: `rm -rf ecommerce_support_lesson`)
3. **eval-refresh (4.2)**: прогон `openspec_archaeologist.cli` по `openspec-fw` и `sdd-trainer` → отчёты с `usage`/токенами/стоимостью.
4. `python notebooks/build_reuse_matrix.py` (перегенерировать номера строк) · `pytest -q` · commit+push.
5. Опционально: разнести композитные символы `A/B`; свернуть 64 символа → **14 требований**.

## 📌 Где что лежит
- Отчёт-статус: этот файл · разбор расхода: `docs/course/cost-control.md` · QA: `docs/course/review-fixes-2026-11-20.md`
- Трекер ноутбуков: `TASKS-PERMANENT/2026-11-19-nastroyka-course-multiagent/notes/09_трекер_ноутбуков.md`
- Дневник: `memory/2026-11-20.md`
