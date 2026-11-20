# Ревью и фиксы — 2026-11-20 (QA adopted-кода)

Независимое ревью продукта тремя субагентами (read-only) + устранение найденного.

## Ревьюеры

| Направление | Вердикт | Итог |
|---|---|---|
| Ядро `src/openspec_archaeologist/` | SHIP-WITH-FIXES | 1 blocker, 4 major, 8 minor, 4 nit |
| Ноутбуки `notebooks/adapted/*` | **PASS** | 13/13, 200 `_adopted`, 0 error-outputs |
| Соответствие spec↔код↔ноутбуки | PASS с условиями | GAP (метрика), PARTIAL (инструменты), стейл-ссылки |

## Исправлено (commit `ee34db2`)

| ID | Проблема | Фикс |
|---|---|---|
| **B1** | `curator` падал `KeyError: 'reconstruction'` на пустых доменах (ветка Router) | `state.get("reconstruction") or Reconstruction(specs=[], ...)` |
| **M1** | `llm.structured()` не метрил токены → отчёт `usage=0` (главная метрика не работала) | `with_structured_output(..., include_raw=True)` + `METER.record(raw)` |
| **M2** | reasoning-токены задваивались в `total_tokens` и `cost_usd` | `total = prompt + completion`; стоимость — один раз |
| **M3** | `scratch` (краткосрочная память) не попадал в промпты | добавлен в промпты Analyst и SpecAuthor |
| **M4** | не было «≥2 инструментов в одном вызове» (только пре-инъекция RAG) | `llm.call_tools()` — реальный tool-calling: `search_code` + `read_file` |
| **N1** | `with_retry` ретраил и permanent-ошибки (auth/4xx/валидацию) | ретрай только transient (`_retryable`) |
| housekeeping | ссылки на удалённый change, несуществующий `ADR-006-a2a-protocol.md`, «10/13» | → `openspec/specs/course-alignment/`, `docs/adr/ADR.md`, `13/13` |

Регресс-тесты: `tests/test_review_fixes.py` (B1, M2, N1, M4). Всего **31/31** зелёных.

## Осталось (minor/nit, не блокеры)

N2 (единый A2A task id), N3 (мёртвый код `trim_messages`/`trim_by_tokens`/`search_docs`),
N4 (`grandalf` не используется), N5 (расположение `architecture.svg`), N6–N8 и «nits» —
безопасно отложены в follow-up.

## Известный блокер

`eval-refresh` (п. 4.2 — токены/стоимость в отчётах) и ре-прогон ноутбуков
З2/З4/З4доп/З5 приостановлены: у LLM-ключа курса (`litellm.standard-data.ru`) исчерпан
бюджет (`422 budget_exceeded`, 10.009/10.0). Возобновить после поднятия лимита.
