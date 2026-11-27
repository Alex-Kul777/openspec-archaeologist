# Пример работы: `astra_elite` (NOVA DRIFT) — живой лог + визуалы

**Дата:** 2026-11-27 · **Модель:** `gpt-5-mini` · **Источник:** https://github.com/Rai220/astra_elite
**Проект:** [`openspec-archaeologist`](../../../) · **Регламент-матрица:** [`docs/course/alignment-matrix.md`](../../../docs/course/alignment-matrix.md)

Полный сквозной прогон на реальном brownfield-репозитории: клон → RAG-индекс → крю
(LangGraph) → восстановленный `openspec/`. Ниже — **наглядные артефакты** и **доказательства**
по каждому моменту из `alignment-matrix.md` (взяты прямо из лога исполнения).

## Команда

```bash
# из корня проекта
openspec-archaeologist https://github.com/Rai220/astra_elite \
    --out ./out --report ./out/report.json
```

## Итог прогона

| Показатель | Значение |
|---|---|
| Доменов предложено / специфицировано | 6 / 6 |
| Требований восстановлено | 24 (2-й цикл Reflector) |
| Вызовов LLM | 46 |
| Токенов | 190 320 |
| Стоимость | **$0.158** |
| Время | 516 c |
| A2A-задач | 6 |

---

## 🖼️ Визуалы

### 1. Граф крю (LangGraph) — 5 агентов, Router + Reflector
![pipeline](images/pipeline.png)

### 2. Живой лог работы (терминал)
![runlog](images/runlog.png)

### 3. Метрики по блокам — токены и время (критерий 6)
![metrics](images/metrics.png)

### 4. Восстановленные домены (мультимодальный артефакт)
![architecture](images/architecture.png)

---

## 🎯 Моменты alignment-matrix = доказательства из лога

| № | Критерий курса | Чем доказан в этом прогоне (лог) |
|---|---|---|
| 1 | LangGraph + контролируемая генерация | `▶ START explore ⇐ crew.explorer.explore`; `· llm.structured (→ DomainMap)`; все ответы — pydantic-объекты |
| 2 | ≥2 паттерна MAS (Router + Reflector) | `[Router] доменов=6 → ветка 'spec_author'`; `[Reflector] ok=False цикл 1/2 → 'revise'`, затем `цикл 2/2 → 'curate'` |
| 3 | Состояние + память | блок `curator`; `[Curator] долгосрочная память: memory/astra_elite.md` |
| 4 | ≥2 агента + протокол A2A | 5 персон в графе; `[SpecAuthor] … (A2A task c5f89077f92c)`; `a2a.json` (6 транскриптов) |
| 5 | LLM + ≥2 tools + RAG | `▶ START build_rag_index (чанков=131)`; `· llm.call_tools (домен=…)`; `tool-calls: read_file×12, search_code×4` |
| 6 | Метрики эффективности и качества | `■ END … +N tok · T s`; `Итого: 190320 токенов / 46 вызовов / $0.1580 / 516.0s`; `fidelity`/`coverage` в `report.json` |

---

## 📂 Артефакты

| Файл | Что это |
|---|---|
| `run.log` | живой лог исполнения (блоки, время `ЧЧ:ММ:СС`, модуль/метод, метрики) |
| `report.json` | полный JSON-отчёт: analysis, domains, specs, critique, a2a, usage |
| `a2a.json` | транскрипт протокола A2A (SpecAuthor ↔ Validator) |
| `openspec/` | **результат**: `specs/<domain>/spec.md` (SHALL + WHEN-THEN) и change `reconstruct-base-specs/` (proposal/design/tasks) |
| `images/` | визуалы (PNG+SVG): `pipeline`, `metrics`, `architecture`; `runlog.png`; `architecture-domains.svg` — исходный артефакт инструмента |
| `render_visuals.py` | перегенерация визуалов из `run.log`/`report.json` (matplotlib, детерминированно) |

Перегенерировать картинки:

```bash
python examples/astra_elite/2026-11-27/render_visuals.py
```
