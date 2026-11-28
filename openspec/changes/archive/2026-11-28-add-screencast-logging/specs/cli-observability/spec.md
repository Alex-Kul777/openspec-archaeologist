# cli-observability (delta) — add-screencast-logging

## ADDED Requirements

### Requirement: Идентификатор прогона и git-sha в заголовке
CLI SHALL печатать в заголовке запуска идентификатор прогона (`run-id`) и короткий git-sha продукта.

#### Scenario: Строки идентичности в заголовке
- **WHEN** прогон начинается
- **THEN** в заголовке есть строки `run-id` и `git-sha`

#### Scenario: Продукт вне git-репозитория
- **WHEN** git недоступен или продукт не в репозитории
- **THEN** `git-sha` принимает значение `unknown`, а прогон не падает

### Requirement: Машинный JSONL-экспорт лога
CLI SHALL уметь писать лог в машинном формате JSONL по флагу `--log-file <path>`, по одному JSON-объекту на событие.

#### Scenario: Экспорт при заданном флаге
- **WHEN** задан `--log-file run.jsonl`
- **THEN** каждое событие лога дублируется в файл JSON-объектом с полями `ts`, `kind`, `line`

#### Scenario: Без флага файл не создаётся
- **WHEN** `--log-file` не задан
- **THEN** JSONL-файл не создаётся

#### Scenario: Число событий совпадает
- **WHEN** прогон завершён
- **THEN** число строк в JSONL равно числу строк полного лога

### Requirement: Цветной вывод в терминале
CLI SHALL подсвечивать маркеры лога ANSI-цветами в интерактивном терминале и SHALL отключать цвета при `--no-color`, `NO_COLOR` или не-TTY.

#### Scenario: Цвет в TTY
- **WHEN** вывод идёт в терминал (TTY)
- **THEN** маркеры разных типов (START/END/LLM/tool/retry) окрашены

#### Scenario: Отключение цвета
- **WHEN** задан `--no-color` или переменная `NO_COLOR`
- **THEN** вывод не содержит ANSI-кодов

#### Scenario: Машинные форматы без цвета
- **WHEN** лог попадает в `report.json` или JSONL
- **THEN** в них не содержится ANSI-кодов
