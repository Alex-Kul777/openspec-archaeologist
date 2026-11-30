# Architecture Decision Records

## ADR-001: Проект = фьюжн A+B «OpenSpec Archaeologist»
Date: 2026-11-19
Status: accepted
Context: Итоговый проект курса «Построение мультиагентной системы» (SberUniversity). Нужно выбрать идею из приложений автора + пожеланий владельца (переиспользовать sdd-trainer, проверить crew-подход Крестникова, проверить гипотезу реконструкции OpenSpec).
Decision: Строим агентскую крю, реконструирующую базовый набор OpenSpec-спек из brownfield-репозиториев.
Consequences:
  - + закрывает идеи №1/№2/№3 одновременно
  - + соответствует авторской идее «SWE-агент»
  - - объём большой; нужен фокус на 1–2 стеках

## ADR-002: Ground truth для метрики качества — sdd-trainer
Date: 2026-11-19
Status: accepted
Context: Нужен эталон для оценки качества реконструкции.
Decision: Используем репозиторий `Alex-Kul777/sdd-trainer`: у него есть реальные `openspec/specs/*` (Requirement SHALL + Scenario WHEN/THEN). Реконструируем из кода (скрыв `openspec/`) и сравниваем с эталоном.
Consequences:
  - + измеримый precision/recall требований
  - + тот же стек (Python), что и система
  - - один репо — слабая статистика; добавим astra_elite как качественный прогон

## ADR-003: Demo-репозиторий — astra_elite (NOVA DRIFT)
Date: 2026-11-19
Status: accepted
Context: Нужен наглядный brownfield-репо без OpenSpec.
Decision: `Rai220/astra_elite` — NES-игра (cc65/C+asm, JS-тулзы, 36 файлов) без `openspec/`.
Consequences:
  - + реальный нетривиальный код, богатый README с правилами
  - - не Python; проверяет универсальность реконструкции

## ADR-004: Размещение — новый GitHub-репозиторий, затем копия в GitLab
Date: 2026-11-19
Status: accepted
Context: Требование сдачи курса — GitLab (`git.standard-data.ru`, ветка `main`).
Decision: Основной репозиторий `Alex-Kul777/openspec-archaeologist` (private, GitHub); затем копия в GitLab-папку курса.
Consequences:
  - + удобная разработка на GitHub
  - - нужно синхронизировать перед сдачей

## ADR-005: Глубина реконструкции
Date: 2026-11-19
Status: accepted
Context: Насколько глубоко восстанавливать спеки.
Decision: Домены + требования (SHALL/WHEN-THEN) **и сразу** `design.md` + `tasks.md`.
Consequences:
  - + полный набор артефактов change-цикла
  - - выше риск «выдумок» в design/tasks → усиливаем Validator

## ADR-006: Протокол межагентного взаимодействия — A2A
Date: 2026-11-19
Status: accepted
Context: Критерий 4 требует ≥2 агента + протокол из интенсива.
Decision: SpecAuthor ↔ Validator через A2A (`python_a2a`), задачи со статусами working/input-required/completed.
Consequences:
  - + современный протокол, легко демонстрировать
  - - нужен отдельный сервер-поток в демо
  - ~ транспорт уточнён в ADR-017: по умолчанию in-process, опционально MCP (`A2A_TRANSPORT=mcp`)

## ADR-007: Доступ к LLM — litellm.standard-data.ru (Standard Data), OpenAI-модели
Date: 2026-11-19
Status: accepted
Context: Ключ курса — LiteLLM-виртуальный (`sk-`), нужен для `https://litellm.standard-data.ru/v1`. Локальный cloud.ru-ключ там не работает (ожидает `sk-`), но работает на `foundation-models.api.cloud.ru`.
Decision: Используем litellm.standard-data.ru. Модели: `gpt-5.1` (strong), `gpt-5-mini` (fast), эмбеддинги `text-embedding-3-small` (для RAG). Ключ — в локальном `.env` (gitignored).
Consequences:
  - + соответствие ноутбукам курса
  - + есть embedding-модель для RAG (критерий adv-3)
  - - ключ не в репозитории; у teacher — свой `.env` из `.env.example`

## ADR-008: Стек — Python 3.12 + LangGraph 1.x + langchain-openai
Date: 2026-11-20
Status: accepted
Context: Грилл Q1/Q3. Нужен оркестратор графа и LLM-обёртка, совместимые со стеком курса.
Decision: Python 3.12, LangGraph 1.x, langchain-openai (OpenAI-совместимый клиент).
Consequences:
  - + переиспользуем паттерны и код sdd-trainer
  - + локально уже есть python 3.12

## ADR-009: Оркестрация — LangGraph, узлы-персоны
Date: 2026-11-20
Status: accepted
Context: Грилл Q3. Нужен детерминированный граф с циклом ревизии.
Decision: LangGraph; узлы = персоны (explore→analyze→route→spec_author→validate→curator). Router и Reflector — архитектурные паттерны.
Consequences:
  - + критерий 1 (LangGraph) и критерий 2 (≥2 паттерна) закрыты
  - - цикл Reflector ограничен, чтобы не зациклиться

## ADR-010: RAG по коду — локальное векторное хранилище
Date: 2026-11-20
Status: accepted
Context: Грилл Q4. Агентам нужны релевантные фрагменты кода.
Decision: Локальный FAISS/Chroma + `text-embedding-3-small` (litellm). Индекс строится на этапе explore.
Consequences:
  - + критерий adv-1 (RAG)
  - - нужен доп. шаг индексации (может быть медленным на больших репо; ограничиваем размером)

## ADR-011: Ингест репозитория — локальный git clone + файловый скан
Date: 2026-11-20
Status: accepted
Context: Грилл Q5. Как читать код целевого репо.
Decision: `git clone` (gh/URL) в temp, затем файловый скан (адаптация `analyze_repo` из sdd-trainer); GitHub API — только метаданные (лицензия, языки).
Consequences:
  - + работает офлайн после клона, не упирается в лимиты API
  - - нужен git-доступ к private-репо

## ADR-012: Метрика качества — валидатор + эмбеддинг-матчинг + LLM-judge
Date: 2026-11-20
Status: accepted
Context: Грилл Q6. Нужен измеримый harness.
Decision: `openspec validate` (структура) + сопоставление требований по эмбеддингам + LLM-judge по рубрике (fidelity) → precision/recall относительно ground truth (sdd-trainer).
Consequences:
  - + критерий 6 (метрика качества) закрыт
  - - LLM-judge даёт шум; фиксируем промпт и температуру 0

## ADR-013: Переиспользование sdd-trainer — копирование модулей с атрибуцией
Date: 2026-11-20
Status: accepted
Context: Грилл Q7. Итоговый проект индивидуальный, форк нежелателен.
Decision: Копируем нужное (`analyze_repo`, LLM-обёртка, MCP-задел) с атрибуцией в NOTICE; новую логику (крю реконструкции, RAG, A2A, метрики) пишем сами.
Consequences:
  - + чистая граница «новое vs заимствованное»
  - - дублирование кода (осознанно)

## ADR-014: OpenSpec CLI как dev-инструмент валидации
Date: 2026-11-20
Status: accepted
Context: Нужно объективно проверять, что сгенерированные спеки валидны по конвенциям OpenSpec (критерий 6).
Decision: Ставим `@fission-ai/openspec` (CLI 2.1.1) как devDependency (Node 24). Change-спеки рендерим в delta-форме (`## ADDED Requirements`), стабильные — `## Requirements`. Валидация: `openspec validate --all`.
Consequences:
  - + все 3 прогона: 7/7 items valid (6 specs + 1 change)
  - + критерий 6 получает машинную проверку, а не только LLM-judge
  - - тянет node_modules (в .gitignore); нужен Node для повторной валидации

## ADR-015: Вендоринг mattpocock/skills в .agents/skills/
Date: 2026-11-20
Status: accepted
Context: Владелец попросил установить набор инженерных agent-skills mattpocock/skills в проект.
Decision: Установка официальным установщиком в режиме editable-copy: `npx skills@latest add mattpocock/skills -a opencode --copy -y` → `.agents/skills/` (39 скиллов) + `skills-lock.json` (pinned commit, MIT).
Consequences:
  - + скиллы редактируемы и лежат в проекте; версии воспроизводимы (lock)
  - + скиллы планирования (grill-with-docs, to-spec) соответствуют тому, что уже используется
  - - +920 КБ в репозитории; обновление — вручную (`npx skills@latest update`)

## ADR-016: MCP — сервер-фасад + динамический рантайм + память-сервис (A+B+C)
Date: 2026-11-30
Status: accepted
Context: Минимальный MCP (4 файловых инструмента + клиент list/call) не покрывал содержательно задел З6 («два независимых сервиса», tool-loop по MCP, Postgres как MCP-ресурс). Change `extend-mcp-runtime`.
Decision:
  - Сервер-фасад: к файловым инструментам добавлены `run_analysis` (полный прогон `graph.run`), `search_code` (RAG через `CodeIndex`), `read_report` и MCP-ресурс `openspec://last-report`.
  - Клиентский рантайм: `mcp_tool_to_openai_chat_tool(s)` + `MCPToolRuntime` (tool-loop с инъекцией `llm_call`) + `MultiServerClient` (агрегация, префикс при коллизии) + CLI `--extra-mcp`/`--run`.
  - Память как MCP-сервис: `mcp_memory_server.py` (`mem_save/mem_load/mem_list`); `memory.remember/recall` — диспетчер через MCP при `MEMORY_MCP_CMD`, иначе Postgres/файл.
Consequences:
  - + настоящий MCP round-trip и переиспользование в чужих хостах; Analyst может тянуть внешние MCP-источники
  - + обратная совместимость: старые API сохранены, MCP-память включается только при `MEMORY_MCP_CMD`
  - - серверный процесс должен иметь ключи провайдера/эмбеддингов для `run_analysis`/`search_code`

## ADR-017: A2A поверх MCP — агент как отдельный сервис (D)
Date: 2026-11-30
Status: accepted
Context: A2A (ADR-006) был внутрипроцессным. Задел — межпроцессная координация (З6, «два независимых сервиса»). Change `mcp-a2a-transport`.
Decision: `A2A_TRANSPORT=inproc|mcp`. В `mcp` — Validator как отдельный сервис `mcp_validator_server.py` (`validate_critique`), SpecAuthor зовёт его по MCP (`mcp_client.call_server_tool_argv`). Graceful-фолбэк на in-process судью; `VALIDATOR_DETERMINISTIC=1` — no-LLM режим. A2A-payload помечается `via=inproc|mcp`. По умолчанию — `inproc`.
Consequences:
  - + межпроцессная композиция агентов (рестарт/масштабирование по отдельности), доказуемо (whoami/pid сервиса)
  - + нулевой риск для дефолта; двойная деградация (транспорт + модель)
  - - сериализация `SpecDraft`/`Critique` по протоколу; latency вызова сервиса

## ADR-018: Язык реконструированных спецификаций — SPEC_LANG (en по умолчанию, ru опционально)
Date: 2026-11-30
Status: accepted
Context: Выход продукта был полностью на английском (промпты русские, но код/идентификаторы/формат OpenSpec — англоязычные). Владелец спросил про частичный русский ради понятности терминологии (доменный «сленг»). Формат OpenSpec машинно-проверяемый: `openspec validate`, `tools.py` (счёт `SHALL`), `eval/harness.py` (парсинг по `### Requirement:`), Validator (`malformed` = «нет SHALL / нет WHEN-THEN»). Проверено: русская проза проходит `openspec validate --all` (7/7), если структурные ключи остаются английскими.
Decision: `SPEC_LANG=en|ru` (по умолчанию `en` — стандартный артефакт). В режиме `ru` проза (Purpose, требования, WHEN/THEN, design, tasks) — на русском; структурные ключи (`## Purpose`, `### Requirement:`, `#### Scenario:`, `WHEN/THEN`, нормативный `SHALL`) и идентификаторы кода/аббревиатуры — без перевода. Языковая директива добавляется в промпт `spec_author`; опциональный `GLOSSARY_PATH` (строки «термин — пояснение») инъектится в промпт для консистентной терминологии.
Consequences:
  - + человекочитаемость для русской защиты/ревью при сохранении машинной валидности и метрик
  - + терминология управляется глоссарием, а не сплошным переводом (сленг/аббревиатуры сохраняются)
  - - авто-метрика fidelity (embedding-cosine к англоязычному эталону) просядет на `ru`; для авто-оценки держать `en`
  - - смешение языков в одном артефакте требует дисциплины (ключи/идентификаторы — только EN)
