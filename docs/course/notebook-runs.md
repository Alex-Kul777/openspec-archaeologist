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

## Повторный прогон после правок кода (2026-11-20)
После фиксов ревью (токены/reasoning, scratch-в-промпте, tool-calling) перегенерированы
против текущего кода: **З7** (метрики), **З8** (практикум) — вручную проверены (метрика
ненулевая, reasoning не задвоен). **З2 / З4 / З4доп / З5** перегенерировать не удалось:
у LLM-ключа курса исчерпан бюджет (`422 budget_exceeded`, 10.0/10.0) — сделать после
поднятия лимита.

## Вывод
Все концептуальные разделы курса, релевантные проекту, подтверждены рабочим прогоном.
Прогнаны все 13/13, их логика отражена в проекте (RAG/инструменты, guardrails/трассировка,
MCP-задел).
