# Прогон ноутбуков курса — статус (фаза 3)

**Дата:** 2026-11-20 · Адаптер: `notebooks/adapt_and_run.py` (Colab→`.env`, безопасный `input()`, `!pip` нейтрализуются).

## ✅ Прогнаны (13/13) — 0 ошибок
| Ноутбук | Файл | Примечание |
|---|---|---|
| З1 Базовые механизмы | `notebooks/adapted/З1 Базовые механизмы.ipynb` | struct-gen, tool-calls |
| З2 Архитектурные паттерны | `З2 Архитектурные паттерны.ipynb` | HITL `input()` зафиксирован |
| З3 Память и состояние | `З3 Память и состояние.ipynb` | |
| З4 Протоколы и координация | `З4 Протоколы и координация.ipynb` | python_a2a, acp_sdk |
| З4доп Протоколы (доп) | `З4доп Протоколы (доп).ipynb` | KQML/ANP |
| З5 Инструменты и RAG | `З5 Инструменты и RAG.ipynb` | |
| З5доп RAG (доп) | `З5доп RAG (доп).ipynb` | chromadb, matplotlib |
| З7 Метрики | `З7 Метрики.ipynb` | tiktoken, LLM-judge |
| З8 Практикум | `З8 Практикум.ipynb` | RAG+SQLite+ACL+guardrail |
| Доп. Мультимодальность | `Доп Мультимодальность.ipynb` | |
| Доп. GigaChat | `Доп GigaChat.ipynb` | через cloud.ru (OpenAI-совместимый) |
| З6 MCP | `З6 MCP.ipynb` | Postgres 16; ngrok/OpenAI-hosted — пропущены |
| Доп. Обработка ошибок | `Доп Обработка ошибок.ipynb` | Langfuse Cloud (SDK 4.x: `start_as_current_observation`+`set_current_trace_io`) |

## ⚠️ Не прогнаны (0) — требуют внешних сервисов
| Ноутбук | Причина | План |
|---|---|---|
| ~~З6~~ | ✅ **Прогнан** (Postgres 16 онлайн; секции ngrok/OpenAI-hosted MCP пропущены — внешний сервис) | Готово: `notebooks/adapted/З6 MCP.ipynb` |
| ~~З6 (первая версия)~~ (устарело) | Нужен **Postgres** (`apt-get install postgresql` + PL/pgSQL-роли) и Colab-датасет `california_housing_train.csv` | Локальная замена на SQLite упирается в schema-квалифицированные системные таблицы (`public.sqlite_master`). Помечено отклонением. |
| ~~Доп. Обработка ошибок~~ | ✅ **Прогнан** (Langfuse Cloud; API обновлён под SDK 4.x) | Готово: `notebooks/adapted/Доп Обработка ошибок.ipynb`; trace подтверждён через Langfuse API |
| ~~Доп. GigaChat~~ | ✅ **Прогнан** через cloud.ru (GigaChat/GigaChat-3-Pro), ключ cloud.ru в `.env` | Готово: `notebooks/adapted/Доп GigaChat.ipynb` |

## Как запускать
```bash
cd projects/openspec-archaeologist && . .venv/bin/activate
python notebooks/adapt_and_run.py "<исходный.ipynb>" "notebooks/adapted/<имя>.ipynb" --cwd "$PWD"
```

## Повторный прогон после правок кода (2026-11-20 → 2026-11-26)
После фиксов ревью (токены/reasoning, scratch-в-промпте, tool-calling) перегенерированы
против текущего кода: **З7** (метрики), **З8** (практикум) — вручную проверены (метрика
ненулевая, reasoning не задвоен).

**2026-11-26:** бюджет LLM-ключа поднят ($10 → $20) — блокер снят. Перегенерированы
**З2** (116 cells, 17 adopted), **З4** (119, 22), **З4доп** (61, 12), **З5** (153, 19) —
все с **0 error-outputs**, на модели `gpt-5-mini` с потолками (`LLM_MAX_TOKENS=2048`,
`LLM_TIMEOUT_S=120`). Итог: **все 13 ноутбуков прогнаны против финального кода, 0 ошибок**.

> Побочно найден и исправлен регресс: `reasoning_effort` шлюз отвергает для
> `gpt-5-mini` (`400 UnsupportedParamsError`) — параметр сделан opt-in (по умолчанию выкл.).

## Вывод
Все концептуальные разделы курса, релевантные проекту, подтверждены рабочим прогоном.
Прогнаны все 13/13, их логика отражена в проекте (RAG/инструменты, guardrails/трассировка,
MCP-задел).
