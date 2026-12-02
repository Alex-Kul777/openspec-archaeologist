# Example: astra_elite (NOVA DRIFT)

Demo-прогон на репозитории **без** `openspec/`.

- Источник: https://github.com/Rai220/astra_elite
- NOVA DRIFT — космическая игра под NES: cc65/C + asm (`src/`), JS/Python-тулзы
  (`tools/`), браузерный плеер (`play.html`, `index.html`), сборка `build.sh`. 36 файлов.

```bash
# из корня проекта
openspec-archaeologist https://github.com/Rai220/astra_elite \
    --out ./examples/astra_elite/openspec --report ./examples/astra_elite/report.json
```

Ожидаемо: домены вроде `trade-market`, `starship-upgrades`, `combat`, `galaxy-map`,
`player-shell`; требования с SHALL/WHEN-THEN, опирающиеся на `src/main.c`, `src/render.s`,
`README.md`. Результат — `openspec/` внутри `examples/astra_elite/`.

---

## 🔎 Прогоны с визуалами и живым логом

- **2026-11-28 — детальный лог (×2)**: заголовок запуска, шаги `[#N]`, детали
  LLM/инструментов/RAG, накопительные итоги, артефакты.  
  ➡️ [`2026-11-28/README.md`](2026-11-28/README.md)
- **2026-11-27 — базовый живой лог**: граф, картинка лога, метрики, домены.  
  ➡️ [`2026-11-27/README.md`](2026-11-27/README.md)
- **2026-12-02 — РУССКИЙ вывод (SPEC_LANG=ru, gpt-5.1)**: полностью русифицированные спеки.  
  ➡️ [`2026-12-02-ru/README.md`](2026-12-02-ru/README.md)
