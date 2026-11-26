# console-trainer Specification

## Purpose
Обеспечить консольный интерфейс (T1/T2/T3) для SDD Trainer: интерактивный REPL, демонстрационная оценка и сеанс на графе, с простым управлением ввода/вывода и выводом структурированных результатов.

## ADDED Requirements

### Requirement: CLI modes
The console CLI SHALL expose three modes (REPL default, --assess, --session) via argparse as implemented in the module entry point.

#### Scenario: Default REPL
- **WHEN** программа запускается без флагов
- **THEN** интерактивный цикл ввода/ответа запускается и принимает команды от пользователя.

#### Scenario: Assessment mode
- **WHEN** программа запускается с флагом --assess
- **THEN** запускается демонстрационный поток оценки и печатается структурированный результат Assessment.

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: Student / repo flags
The console CLI SHALL accept a --student argument (defaulting to DEFAULT_STUDENT) and a --repo-path argument as declared in the entry-point parser.

#### Scenario: Default student used
- **WHEN** --session is invoked without a --student argument
- **THEN** the CLI uses the configured default for the --student option when no explicit value is provided.

#### Scenario: Repo-path omitted
- **WHEN** --repo-path is not supplied
- **THEN** evaluation proceeds without passive repository analysis (no repo path provided to the CLI).

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: REPL message flow and error handling
The REPL SHALL read user input, call LLMManager.chat for each turn, print the model reply, and SHALL catch OpenAIError to print a user-facing diagnostic without crashing the loop.

#### Scenario: Normal chat turn
- **WHEN** the user types a non-empty line that is not an exit command
- **THEN** the user input is forwarded to LLMManager.chat and the returned reply is printed to stdout.

#### Scenario: LLM service unavailable
- **WHEN** LLMManager.chat raises openai.OpenAIError
- **THEN** OpenAIError is caught and a diagnostic message instructing to check the .env key is printed and the REPL continues.

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: Exit behaviour
The console SHALL terminate the interactive session on EOF/KeyboardInterrupt or on configured exit commands and SHALL print a farewell message ("До встречи!").

#### Scenario: Interactive exit commands
- **WHEN** the user inputs one of the configured exit commands (e.g. q/quit/exit) or triggers EOF/KeyboardInterrupt
- **THEN** the program prints a farewell message and terminates cleanly.

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: Assessment output formatting
When running assessment/demo mode the console SHALL print the Assessment fields and SHALL output the structured JSON via assessment.model_dump_json(...).

#### Scenario: Structured assessment printed
- **WHEN** an Assessment result is produced in --assess mode
- **THEN** the program prints the Assessment fields (justification/confidence/domain) and then the serialized JSON from model_dump_json.

_Evidence: src/sdd_trainer/__main__.py, src/sdd_trainer/console/__init__.py_
