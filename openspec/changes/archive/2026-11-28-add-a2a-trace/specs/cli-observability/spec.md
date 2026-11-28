# cli-observability (delta) — add-a2a-trace

## ADDED Requirements

### Requirement: Логирование A2A-хопов
Лог SHALL отображать каждый переход протокола A2A между агентами (отправитель, получатель, перформатив, состояние, task-id).

#### Scenario: Строка A2A в логе
- **WHEN** агент отправляет сообщение A2A
- **THEN** в логе появляется строка `· a2a <from>→<to> <performative> (<state>) task=…`

#### Scenario: Транскрипт в отчёте
- **WHEN** прогон завершён
- **THEN** полный транскрипт сообщений доступен в отчёте (секция `a2a`)
