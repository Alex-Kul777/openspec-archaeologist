# mcp-a2a-transport Specification

## Purpose

Межпроцессная A2A-координация: Validator как отдельный MCP-сервис, выбираемый
транспортом (`A2A_TRANSPORT=inproc|mcp`) с graceful-деградацией на in-process
судью и детерминированным no-LLM режимом сервиса.

## Requirements

### Requirement: A2A-координация поверх MCP (межпроцессная)
Проект SHALL поддерживать выбор транспорта A2A (`A2A_TRANSPORT=inproc|mcp`), при
котором Validator выполняется как отдельный MCP-сервис, а SpecAuthor обращается к
нему по протоколу; при недоступности сервиса — SHALL деградировать на in-process
судью без падения прогона.

#### Scenario: Валидация через внешний MCP-сервис
- **WHEN** задан `A2A_TRANSPORT=mcp`
- **THEN** critique запрашивается у сервиса `validate_critique` по MCP, а A2A-конверт помечается `via=mcp`

#### Scenario: Откат на in-process при недоступном сервисе
- **WHEN** MCP-сервис валидатора недоступен
- **THEN** прогон продолжается с in-process судьёй, A2A-конверт помечается `via=inproc`, ошибки нет

#### Scenario: Детерминированный судья сервиса
- **WHEN** `VALIDATOR_DETERMINISTIC=1`
- **THEN** сервис возвращает детерминированный no-LLM Critique (fidelity/coverage/issues)
