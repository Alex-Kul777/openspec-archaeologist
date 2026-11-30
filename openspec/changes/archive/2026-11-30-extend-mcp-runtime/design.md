# Design — extend-mcp-runtime

## A. MCP-сервер как фасад продукта

Сервер (`mcp_server.py`) уже экспонирует файловые инструменты. Добавляем полноценный
фасад, чтобы внешний хост мог **пользоваться продуктом**, а не только читать файлы.

- `search_code(repo_path, query, k=5)` → `CodeIndex(repo_path).build().search(query, k)`.
  Возвращает список `{path, score, text}`. RAG остаётся *в процессе сервера*: эмбеддинги
  считаются из env серверного процесса (ключ хоста) — это и есть причина, по которой
  RAG нельзя было отдать «бесплатно», теперь он доступен как инструмент, если у хоста
  есть ключ.
- `run_analysis(repo, out, report, max_cycles, rag)` → тонкая обёртка над `graph.run`:
  возвращает `{fidelity, coverage, ok, issues, tokens, calls, cost_usd, output_dir, report}`.
  Long-running и потенциально дорогой: документируем, что требует `OPENAI_API_KEY`/
  провайдера в env сервера. В тестах **не исполняется** — только проверяется регистрация.
- `read_report(path)` → bounded чтение JSON-отчёта (лимит символов, защита от traversal
  через разрешённый префикс `OA_REPORTS_DIR`/абсолютный путь).
- resource `openspec://last-report` → последний `*.json` в `OA_REPORTS_DIR` (по mtime);
  если пусто — возвращает диагностическое сообщение, не падает.

Почему resource, а не только tool: MCP-ресурсы — то, что IDE/Claude Desktop умеют
открывать «как документ»; это делает восстановленный отчёт частью рабочего пространства
клиента.

## B. Динамический MCP-runtime (клиент)

Цель — перенести из `З6 MCP.ipynb` (яч. 97/105) паттерн «MCP tool → OpenAI tool → loop»,
но провайдер-агностично.

- **Конвертер схем** (`mcp_tool_to_openai_chat_tool`): принимает и объект MCP `Tool`
  (атрибуты `name/description/inputSchema`), и `dict`. Санитизирует имя, гарантирует
  `type: object`. Чистая функция → детерминированные тесты без сети.
- **MCPToolRuntime**: держит объект с `list_tools()`/`call(name,args)` (это может быть
  `MCPClient` или `MultiServerClient`). `run(dialog, llm_call, max_turns)`:
  1) `tools = convert(await client.list_tools())`; 2) `msg = llm_call(dialog, tools)`;
  3) если `msg.tool_calls` пуст → вернуть `msg.content`; 4) иначе для каждого вызова
  `await client.call(name, json.loads(args))`, добавить `role:"tool"` и повторить.
  `llm_call` **инъектируется** → в тестах подменяется фейком, реального LLM нет.
- **MultiServerClient**: соединяет N stdio-серверов (`AsyncExitStack`), агрегирует
  `list_tools`; при совпадении имён — префикс `server__tool`; `call` маршрутизирует
  по карте `name → (client, real_name)`.
- **CLI**: `--extra-mcp CMD` (повторяемый, `shlex.split`) подключает внешние серверы;
  `--run "задача"` поднимает OpenAI-совместимый клиент из `Settings` и крутит
  `MCPToolRuntime` (реальный LLM — по env, в тестах не запускается).

Зачем это продукту: Analyst сможет черпать доказательства не только из репозитория,
но и из внешних MCP-источников (GitHub/Jira/FS), подключённых флагом — без изменения
кода крю.

## C. Память как MCP-сервис

Чтобы «MCP + БД» сложились органично (как Postgres-сервер в ноутбуке), выносим память
в отдельный MCP-сервис, не ломая текущий in-process путь.

- `memory.py`:
  - `store_save(repo, note)` / `store_load(repo)` — **прямое** хранилище (Postgres при
    DSN, иначе файл), без обращения к MCP (защита от рекурсии);
  - `memory_mcp_cmd() -> list[str] | None` — парсит `MEMORY_MCP_CMD` (`shlex`);
  - `remember`/`recall`: если `memory_mcp_cmd()` задан → MCP round-trip к серверу
    памяти (`mem_save`/`mem_load`, `call_server_tool_argv`), при ошибке — фолбэк на
    `store_*`; иначе сразу `store_*`.
- `mcp_memory_server.py`: FastMCP `mem_save(repo, note)`, `mem_load(repo, limit=50)`,
  `mem_list()` — все вызовы идут в `store_save`/`store_load` (истина в одном месте).
- Конфигурация: `MEMORY_MCP_CMD="python -m openspec_archaeologist.mcp_memory_server"`
  включает серверный путь; без переменной всё работает как раньше.

Границы ответственности: сервер памяти **не** вызывает `remember/recall` (иначе
рекурсия); только `store_*`. `remember/recall` — единственная точка выбора транспорта.

## Дальше: D — MCP как транспорт меж-агентной композиции (A2A)

Сейчас `a2a.py` — внутрипроцессный (ADR-006: `send/stream` эмулируются, можно заменить
на `python_a2a` по HTTP). Эскиз перевода на MCP (отдельный change `mcp-a2a-transport`):

1. **Валидатор как сервис.** `mcp_validator_server.py`: tool `validate(reconstruction)`
   → `Critique`. Запускается отдельным процессом (`python -m …`).
2. **SpecAuthor как MCP-клиент.** В `crew/spec_author.py` вместо прямого вызова
   `validator` — `MCPToolRuntime`/`MCPClient` вызывает `validate` у внешнего сервиса;
   A2A-конверт (`A2AMessage` с `performative`) передаётся в payload, ответ — `critique`.
3. **Композиция крю.** `MultiServerClient` умеет поднять несколько агентов-сервисов
   (SpecAuthor, Validator) и маршрутизировать — «агенты как независимые сервисы».
4. **Плюсы:** настоящая межпроцессная координация (падение/рестарт агента не роняет
   весь граф), масштабирование агентов по хостам, переиспользование в чужих оркестраторах.
   **Минусы:** сериализация состояния (`SpecDraft`/`Critique`), latency, нужен контроль
   версий контрактов. Поэтому — отдельным change с обратной совместимостью (флаг
   `A2A_TRANSPORT=inproc|mcp`).
