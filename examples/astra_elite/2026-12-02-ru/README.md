# Demo run: astra_elite (NOVA DRIFT) — РУССКИЙ вывод (SPEC_LANG=ru)

**Дата:** 2026-12-02 · **Модель:** gpt-5.1 · **SPEC_LANG:** `ru` ·
**Репозиторий:** https://github.com/Rai220/astra_elite

Прогон с **сильной моделью** (gpt-5.1) и русской локализацией выводов: вся
человекочитаемая проза (Purpose, названия и тексты требований, сценарии WHEN/THEN,
design, tasks) — на русском; структурные ключи (`## Purpose`, `### Requirement:`,
`#### Scenario:`, `WHEN`/`THEN`, нормативный `SHALL`) остаются английскими, поэтому
`openspec validate` и метрики продолжают работать.

| Метрика | Значение |
|---|---|
| Доменов специфицировано | 6 |
| fidelity (LLM-judge) | 0.82 |
| coverage | 0.70 |
| ok | True |
| стоимость прогона | $0.7954 |
| время | 612 с (~10 мин) |
| openspec validate | 7/7 passed |

Домены: `asset-pipeline`, `audio-system`, `build-and-packaging`,
`core-gameplay`, `graphics-and-effects`, `web-player`.

Команда:

```bash
SPEC_LANG=ru MODEL_STRONG=gpt-5.1 LLM_BUDGET_USD=2 \
  openspec-archaeologist https://github.com/Rai220/astra_elite \
  --out examples/astra_elite/2026-12-02-ru/openspec \
  --report examples/astra_elite/2026-12-02-ru/report.json \
  --max-cycles 2
```

Артефакты: `openspec/` (6 спеков + change `reconstruct-base-specs`), `report.json`,
`run.log` (детальный лог прогона).

> Примечание по метрикам: это сопоставимо с историческим прогоном на gpt-5.1
> (`RESULT.md`: fidelity 0.83 / coverage 0.68). Замечания судьи — в основном
> `unsupported` (часть логики `core-gameplay` живёт только в собранной ROM,
> а не в исходниках), не языковые.
