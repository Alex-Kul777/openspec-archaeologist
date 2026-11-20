# console-trainer Specification

## Purpose
Provide a command-line interface for the SDD/OpenSpec trainer that lets a user run interactive training-related flows (including a calibration assessment demo and a session mode), select a student identity, optionally point to a repository for analysis, and view structured assessment results in the terminal.
Offer a thin console “transport” that connects user input and output with the underlying training engine and graph-based session logic, while keeping business logic outside the console layer.
Document the intended interactive lesson/quiz/socratic loop and persistence behavior for the console trainer phase 1, even where the detailed implementation is handled in other components.

## ADDED Requirements

### Requirement: CLI SHALL expose assess and session modes
The console entrypoint SHALL define command-line flags `--assess` and `--session` via `argparse` to switch between a calibration assessment demo mode and a full trainer session mode.

#### Scenario: Running calibration assessment demo
- **WHEN** the user invokes `sdd_trainer` (or `python -m sdd_trainer`) with the `--assess` flag.
- **THEN** the CLI SHALL recognize the `--assess` flag and execute the code path that produces a structured `Assessment` result for printing.

#### Scenario: Running trainer session mode
- **WHEN** the user invokes `sdd_trainer` (or `python -m sdd_trainer`) with the `--session` flag.
- **THEN** the CLI SHALL recognize the `--session` flag and execute the code path that runs a trainer session on the graph as described in the docstring (assessment, routing, lesson, quiz, and persistence).

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: CLI SHALL support selecting a student identity
The console application SHALL provide a `--student` command-line option with a default value so that the active student identity can be specified or overridden for a session.

#### Scenario: Using default student
- **WHEN** the user runs the trainer with `--session` but does not pass the `--student` argument.
- **THEN** the console SHALL use the configured `DEFAULT_STUDENT` name for any logic that depends on the student identity, such as deriving a thread id or checkpoint key as implied by the help text.

#### Scenario: Overriding student name
- **WHEN** the user runs the trainer with `--session` and passes an explicit `--student` value.
- **THEN** the console SHALL use the user-supplied value as the student name for downstream session logic, including any mapping to `thread_id` or checkpointing mechanisms implemented in the training engine.

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: CLI SHALL support optional repository path for assessment
The console application SHALL define a `--repo-path` command-line option that, when provided, is forwarded to the training engine for passive repository-based assessment in addition to self-report.

#### Scenario: Self-report only assessment
- **WHEN** the user runs the assessment or session modes without providing `--repo-path`.
- **THEN** the trainer SHALL perform assessment based solely on self-reporting mechanisms, without attempting repository analysis, as implied by the absence of a repo path in the CLI arguments.

#### Scenario: Assessment with repository analysis
- **WHEN** the user runs the assessment or session modes with a `--repo-path` argument pointing to a repository.
- **THEN** the trainer SHALL pass the provided repository path into the underlying analysis flow (e.g., `analyze_student_repo` scanning `openspec/` as described in the help text) to augment assessment with repository-based signals.

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: CLI SHALL print structured assessment output
When displaying an `Assessment` result, the console trainer SHALL print both a labeled human-readable summary of key fields and a structured JSON representation generated via `model_dump_json`.

#### Scenario: Human-readable assessment
- **WHEN** an `Assessment` object has been produced by the training engine and is ready to be displayed to the user.
- **THEN** the console SHALL print the justification, confidence, and domain fields in a human-readable format using separate lines with labels and the corresponding field values.

#### Scenario: JSON assessment output
- **WHEN** the same `Assessment` object is being displayed and the console has already printed the human-readable summary.
- **THEN** the console SHALL print a JSON serialization of the `Assessment` object using `model_dump_json(indent=2, ensure_ascii=False)` or an equivalent call, so that the structured result is visible in the terminal.

_Evidence: src/sdd_trainer/__main__.py_

### Requirement: Console layer SHALL remain thin glue without embedded business logic
The console trainer SHALL act as a thin transport layer that wires argument parsing, configuration, and I/O to external training engine and graph components, while avoiding placement of core training business logic inside the console package.

#### Scenario: Delegating trainer flow to graph/session logic
- **WHEN** a session is started via the `--session` mode and the trainer enters the lesson/quiz/socratic loop.
- **THEN** the console SHALL rely on external components (such as a LangGraph graph, training-state mechanisms, and checkpointers referenced in docstrings) to drive decisions about lessons, quizzes, and socratic questions, rather than implementing that decision logic directly in the console code.

#### Scenario: Delegating model invocation and configuration
- **WHEN** the console needs to send user input to the LLM or retrieve an assessment or lesson content.
- **THEN** the console SHALL use configuration objects (e.g., `GigaChatConf`) and training engine modules to perform network calls or LLM interactions, avoiding direct OpenAI/cloud API calls embedded in CLI parsing or printing routines.

_Evidence: src/sdd_trainer/console/__init__.py, src/sdd_trainer/__main__.py_
