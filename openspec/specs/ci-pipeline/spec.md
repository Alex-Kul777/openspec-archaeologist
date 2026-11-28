# ci-pipeline Specification

## Purpose

CI-гейт проекта: автоматические проверки (тесты + валидация спецификаций) на push/PR.

## Requirements

### Requirement: CI-гейт на push и pull request
CI SHALL запускать проверки (тесты и валидацию спецификаций) на каждый push и pull request.

#### Scenario: Запуск проверок
- **WHEN** выполняется push или открывается pull request
- **THEN** запускается джоба, выполняющая `pytest` и `openspec validate --all`

#### Scenario: Провал проверок
- **WHEN** тесты или валидация спецификаций падают
- **THEN** джоба завершается неуспешно (красный статус)

### Requirement: Публикация статуса проверок
CI SHALL публиковать статус джобы, видимый в интерфейсе хостинга для коммита.

#### Scenario: Статус на коммите
- **WHEN** джоба завершается
- **THEN** её статус (success/failure) отображается на странице коммита или pull request
