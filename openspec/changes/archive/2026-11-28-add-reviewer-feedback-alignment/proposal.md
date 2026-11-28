# Add reviewer-feedback alignment (declaration ↔ code, live screencast)

## Why

Обратная связь преподавателя с **прошлого** курса («Разработка ИИ-агентов») выявила два
переносимых риска:

1. **Декларация расходится с кодом.** `read_openspec_examples` был заявлен в README как
   «гарантированный второй внешний API», а в теле — `pass`. Плюс механику tool-calling
   стоило проговаривать явно (у них был детерминированный вызов в узле, а не свободный
   function calling).
2. **Скринкаст = живая запись экрана.** Анимированные слайды с логами убедительны, но
   по формату курса нужна запись экрана с работающим агентом (живой терминал).

Аудит нашего проекта: аналогичная **`search_docs` (Tavily)** — реализована в `tools.py`,
но **нигде не вызывалась**, при этом заявлена в README как инструмент. Реальный
tool-calling у нас, наоборот, **честный** (`bind_tools`/`tool_calls`), но это нигде
не сказано.

## What Changes

- **`search_docs` (Tavily)** подключается как **опциональный** LLM-инструмент: входит в
  набор `_evidence_tools` **только при `TAVILY_API_KEY`** — декларация = код, заглушек нет.
- **README**: список инструментов разделён на «native function calling» (search_code,
  read_file, опц. search_docs) и «внутренние/MCP helper'ы»; явно указан механизм
  `bind_tools`/`tool_calls`; `TAVILY_API_KEY` — в `.env.example`.
- **Скринкаст**: требование живой записи экрана добавлено в change `add-defense-materials`.

## Impact

- Capabilities: новый `reviewer-alignment` (+2 требования).
- Файлы: `src/openspec_archaeologist/crew/spec_author.py`, `README.md`, `.env.example`.
- Тесты: `tests/test_evidence_tools.py` (5).
