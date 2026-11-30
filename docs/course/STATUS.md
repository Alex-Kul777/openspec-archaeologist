# STATUS — где остановились (для продолжения)

**Обновлено:** 2026-11-26 17:20 MSK · **Репозиторий:** `openspec-archaeologist`
**HEAD:** `48ca7bc` (main, запушено)

## ✅ Главное: блокер снят, курс закрыт по всем обязательным пунктам
- **Бюджет LLM-ключа поднят $10 → $20** (spend был 10.01). Блокер 422 снят.
- **Все 13 ноутбуков прогнаны против финального кода, 0 ошибок.** Сегодня догнаны
  **З2 / З4 / З4доп / З5** (были отложены из-за бюджета): 116/119/61/153 cells, 0 error-outputs.
- **eval-refresh (4.2) сделан**: `report.json` + `metrics.json` теперь содержат `usage`
  (токены/стоимость): openspec-fw — 23 вызова / 65 277 ток / **$0.060**; sdd-trainer —
  48 / 176 679 / **$0.150**.

## 🔎 Вывод по качеству (РЕШЕНО: оставляем mini)

> **Решение Алекса 2026-11-26:** пока оставить `MODEL_STRONG=gpt-5-mini` (экономно).
> Осознанный размен: fidelity crew на глубоких Python-спеках ниже (0.78→0.27); для финальной
> сдачи — при желании вернуть `gpt-5.1`.
Переключение `MODEL_STRONG → gpt-5-mini` (для экономии) **снизило качество crew**:
на sdd-trainer fidelity упала **0.78 → 0.27**, `ok=False` (6 issues — «fabricated»).
> Рекомендация: для **финальных/оценочных** прогонов crew вернуть `MODEL_STRONG=gpt-5.1`;
> `gpt-5-mini` держать для дешёвых демо, ноутбуков и регрессий.
На openspec-fw mini дал fidelity 1.00 — то есть просадка проявляется на «глубоких» Python-спеках.

## 🛠️ Исправленные регрессии my cost-guards (внесены 2026-11-20, пойманы сегодня)
1. **`reasoning_effort`** — шлюз отвергает для `gpt-5-mini` (`400 UnsupportedParamsError`).
   → сделан **opt-in** (по умолчанию выкл.). Коммит `178017b`.
2. **`max_tokens=2048`** — мало для JSON-спек crew (все 2048 уходили в reasoning →
   `LengthFinishReasonError`). → поднят до **16384** (потолок, не цель). Коммит `59ad35e`.

## 🛠️ Cost control (итог)
`llm._client`: `max_tokens=16384`, `request_timeout=120`, `max_retries=1`,
`reasoning_effort` (opt-in, выкл.). `metrics.BudgetExceeded` — стоп прогона при
`LLM_BUDGET_USD`. Разбор: `docs/course/cost-control.md`. Тесты: **39/39**.

## Среда
`.env`: `MODEL_STRONG=gpt-5-mini`, `MODEL_FAST=gpt-5-mini`, `LLM_MAX_TOKENS=16384`,
`LLM_TIMEOUT_S=120`, `LLM_MAX_RETRIES=1`. Бэкапы: `/tmp/.env.bak.*`.

## ▶️ Следующие шаги (на выбор)
1. **Вернуть `MODEL_STRONG=gpt-5.1`** и перегнать eval (4.2) + критичные ноутбуки для финального качества.
2. Сдать пакет на ревью (ждёт пакетный апрув Алекса).
3. Косметика: разнести композитные символы `A/B` в reuse-матрице; свернуть 64 символа → 14 требований.
4. **Скринкаст/деck:** change `add-defense-materials` — деck+PDF+voiceover готовы; ✅ ссылка на скринкаст в README (ScreenRec, живой прогон GUI-терминала); опц. narrated-MP4 (навык `narrated-slides-video`).
5. **CI-гейт:** `.github/workflows/ci.yml` — pytest+openspec validate на push/PR; первый прогон поймал 2 регрессии (mcp<2, nbformat) — починено, CI зелёный.
6. **Учёт фидбэка прошлого курса:** `search_docs`→опц. tool (декларация=код), README native tool-calling; скринкаст требует **живой записи экрана** (change `add-reviewer-feedback-alignment`, archived).
7. **Максимум (appendix):** MCP-клиент (`mcp_client.py`, stdio round-trip) + долговременная память в **PostgreSQL** (`long_term_memory`; откат на файл) — change `add-mcp-client-and-pg-memory`, archived.
8. **Defense-clarity:** A2A-хопы в живом логе (`· a2a …`) + углублены реплики 5–8 (change `add-a2a-trace`, archived). Осталось: живая запись экрана скринкаста.
9. **Fact-check:** `notebooks/fact_check.py` — сверка продукт↔ноутбуки (`path::symbol`, пути, заявленное↔код, детектор стабов), отчёт `docs/course/fact-check.md`, drift-guard в CI (change `add-fact-check`, archived).
10. **Скринкаст (живая запись):** `out/live/screencast.mp4` (~4.3 мин; intro+живой прогон+outro, RU-озвучка). Скрипты: `notebooks/record_live_terminal.py`, `notebooks/assemble_screencast.py`. ✅ Ссылка в README: https://screenrec.com/share/m2yuczTRj9 (ScreenRec, живой прогон GUI-терминала, `--max-cycles 1`, fidelity 0.91; файл в репо не коммитим).
11. **MCP-рантайм (A+B+C):** `mcp_server.py` += `run_analysis`/`search_code`/`read_report`/ресурс; `mcp_client.py` += конвертер + `MCPToolRuntime` + `MultiServerClient` + `--extra-mcp/--run`; `mcp_memory_server.py` + диспетчер памяти через MCP. change `extend-mcp-runtime` → spec `mcp-runtime` (archived). Ветка `feat/extend-mcp-runtime`, PR #1.
12. **A2A поверх MCP (D):** `mcp_validator_server.py`; `A2A_TRANSPORT=inproc|mcp` с фолбэком и `VALIDATOR_DETERMINISTIC`. change `mcp-a2a-transport` (archived). Ветка `feat/mcp-a2a-transport`, PR #2 (stacked на #1).
13. **Доки архитектуры и деки:** ADR-016/ADR-017, README/CONTEXT/alignment-matrix обновлены; в презентацию добавлены слайды MCP-рантайм и A2A-поверх-MCP.

## 🗂️ GitLab (сдача)
- **Новый проект (готов к сдаче):** `akulikov/openspec-archaeologist` (id 1415, private) —
  https://git.standard-data.ru/akulikov/openspec-archaeologist · `main` = `424cc62`.
  Создан через API в **личном** namespace (в группе курса создавать нельзя — нет Maintainer).
  Remote: `gitlab-oa`. Креды — в gitignored `.env` (`GITLAB_USER`/`GITLAB_PASSWORD`) и PAT (env `GITLAB`).
- **Старый репо** `razrabotka_ii_agentov_29_30_oktyabrya_2026/akulikov` (sdd-trainer) — **не тронут**.

## 📌 Ключевые файлы
- Отчёты eval: `eval/runs/{openspec-fw,sdd-trainer}/{report.json,metrics.json,README.md}`
- Cost: `docs/course/cost-control.md` · QA: `docs/course/review-fixes-2026-11-20.md`
- Матрицы: `docs/course/reuse-matrix*.{md,json}` · Прогоны: `docs/course/notebook-runs.md`
- Трекер: `TASKS-PERMANENT/2026-11-19-nastroyka-course-multiagent/notes/09_трекер_ноутбуков.md`
