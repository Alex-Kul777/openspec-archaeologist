# Пример работы: `astra_elite` (NOVA DRIFT) — детальный лог + визуалы

**Дата:** 2026-11-28 · **Модель:** `gpt-5-mini` · **Источник:** https://github.com/Rai220/astra_elite
**Проект:** [`openspec-archaeologist`](../../../) · **Матрица:** [`docs/course/alignment-matrix.md`](../../../docs/course/alignment-matrix.md)

Сквозной прогон с **детальным живым логом** (для скринкаста): заголовок запуска, шаги `[#N]`,
детали каждого LLM-вызова (токены/`$`/латентность), вызовов инструментов, RAG-поиска,
накопительные итоги и записанные артефакты.

## Команда

```bash
openspec-archaeologist https://github.com/Rai220/astra_elite \
    --out ./out --report ./out/report.json         # + --verbose | --quiet
```

## Итог

| Показатель | Значение |
|---|---|
| Доменов | 5 (`core-game-logic`, `gfx-3d-renderer`, `audio-music`, `nes-runtime`, `web-player-and-tests`) |
| Требований | 22 |
| Вызовов LLM | 36 |
| Токенов | 170 469 |
| Стоимость | **$0.1634** |
| Время | 528 c |
| fidelity (цикл 1 → 2) | 0.92 → 0.89 (coverage 0.90) |

---

## 🖼️ Визуалы

### 1. Граф крю (LangGraph)
![pipeline](images/pipeline.png)

### 2. Детальный живой лог
![runlog](images/runlog.png)

### 3. Метрики по блокам (токены / время)
![metrics](images/metrics.png)

### 4. Восстановленные домены (мультимодальный артефакт)
![architecture](images/architecture.png)

---

## 🎯 Моменты alignment-matrix = доказательства из лога

| № | Критерий | Доказательство в логе |
|---|---|---|
| 1 | LangGraph + структурированная генерация | `▶ START [#1] explore ⇐ crew.explorer.explore`; `· LLM gpt-5-mini in=2120 out=2534 … finish=stop`; `llm.structured (→ DomainMap)` |
| 2 | Router + Reflector | `[Router] доменов=5 → ветка 'spec_author'`; `[Reflector] ok=False цикл 1/2 → 'revise'`, затем `цикл 2/2 → 'curate'` |
| 3 | Состояние + память | блок `curator`; `[Curator] долгосрочная память: memory/astra_elite.md` |
| 4 | Агенты + A2A | 5 персон; `(A2A task 014014cef1ed)`; `a2a.json` |
| 5 | LLM + ≥2 tools + RAG | `· RAG "combat" → 3 hits: …`; `· tool search_code({'query':'combat'}) → 2494 chars`; `tool-calls: search_code×2, read_file×8` |
| 6 | Метрики эффективности/качества | `· LLM … $0.0041 11.8s`; `• Σ накоплено: tokens=…  $…  t=…s`; `■ END validate (…)`; `Итого: 170469 токенов / 36 вызовов / $0.1634 / 528.1s` |

## 🧭 Что теперь в логе (детализация ×2)

- **Заголовок запуска** — провайдер, модели, `max_tokens`/timeout/retries, бюджет, embeddings.
- **Шаги** — `▶ START [#N]`; накопительные `• Σ накоплено`.
- **LLM-вызовы** — `· LLM <model> in=… out=… total=… $… …s finish=…`.
- **Инструменты** — `· tool <name>(<args>) → N chars  …s`.
- **RAG** — `· RAG "<query>" → k hits: path(score) …`.
- **Артефакты** — `• записан <path> (<bytes>)`.
- **Ретраи** — `! retry n/attempts: <cause>`.
- **Уровни** — `--verbose` (полные аргументы/хиты), `--quiet` (без стрима).

---

## 📂 Артефакты

| Файл | Что это |
|---|---|
| `run.log` | детальный живой лог (≈200 строк) |
| `report.json` | полный отчёт: `analysis`, `domains`, `reconstruction`, `critique`, `a2a`, `log`, `usage` |
| `a2a.json` | транскрипт протокола A2A |
| `openspec/` | результат: `specs/<domain>/spec.md` + change `reconstruct-base-specs/` |
| `images/` | визуалы (PNG+SVG) |
| `render_visuals.py` | перегенерация визуалов из `run.log`/`report.json` |

```bash
python examples/astra_elite/2026-11-28/render_visuals.py
```
