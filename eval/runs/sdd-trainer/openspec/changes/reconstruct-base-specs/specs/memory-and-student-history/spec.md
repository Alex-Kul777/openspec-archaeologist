# memory-and-student-history Specification

## Purpose
Persistence and in-memory representation of per-student training state and domain-level assessments: хранение/чтение прогресса по доменам, обновление результата квизов и предоставление чекпойнтера для продолжения сессий.

## ADDED Requirements

### Requirement: Persist domain progress shape
The TrainingStateStore SHALL persist per-domain progress as a dictionary keyed by domain with entries containing the fields "score", "streak" and "completed_lessons".

#### Scenario: Fresh student state
- **WHEN** no training-state.json exists and TrainingStateStore.load() is called
- **THEN** loading state for a new student SHALL return a structure containing a top-level 'domains' mapping (empty until domains are recorded).

#### Scenario: Stored entry visible after record
- **WHEN** TrainingStateStore.record_quiz_result(...) has been called for a domain
- **THEN** the persisted state SHALL contain the updated domain entry under ['domains'][<domain>].

_Evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py_

### Requirement: Update policy for quiz results
record_quiz_result SHALL always set the domain's 'score' to the latest provided score and SHALL update 'streak' and 'completed_lessons' according to pass/fail (pass: streak += 1 and completed_lessons += 1; fail: streak = 0 and completed_lessons unchanged).

#### Scenario: Passed quiz increments streak and completed lessons
- **WHEN** record_quiz_result(domain, score, passed=True) is called
- **THEN** record_quiz_result SHALL set 'score' to the provided latest score, increment 'streak' by one, and increment 'completed_lessons' by one.

#### Scenario: Failed quiz resets streak and keeps completed count
- **WHEN** record_quiz_result(domain, score, passed=False) is called
- **THEN** record_quiz_result SHALL set 'score' to the provided latest score, set 'streak' to 0 and leave 'completed_lessons' unchanged.

_Evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py_

### Requirement: Independent domain tracking
The TrainingStateStore SHALL maintain separate progress entries per domain so that updates for one domain do not affect other domains.

#### Scenario: Multiple domains
- **WHEN** record_quiz_result is called for different domain names
- **THEN** each domain SHALL have its own independent progress entry under the top-level 'domains' mapping.

_Evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py_

### Requirement: Lazy checkpointer and file creation
MemoryManager SHALL lazily open and return a LangGraph SqliteSaver as the checkpointer (creating the sqlite file on demand) and SHALL reuse the same saver instance until close() is called.

#### Scenario: Create sqlite file on first get_checkpointer
- **WHEN** MemoryManager.get_checkpointer() is called for the first time with a non-existing checkpoint_path
- **THEN** MemoryManager.get_checkpointer SHALL return a SqliteSaver instance and SHALL create the sqlite file at the configured checkpoint_path if it did not exist.

#### Scenario: Same instance until close
- **WHEN** get_checkpointer is called multiple times and close() is invoked between calls
- **THEN** repeated calls to MemoryManager.get_checkpointer SHALL return the same SqliteSaver instance until MemoryManager.close() is called, after which a new call SHALL reopen and return a new instance.

_Evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py_

### Requirement: Corrupt state file handling
TrainingStateStore.load SHALL raise ValueError when the persisted state file exists but is not valid JSON.

#### Scenario: Invalid JSON in file
- **WHEN** the state file exists and is not valid JSON and load() is invoked
- **THEN** TrainingStateStore.load SHALL raise ValueError if the training-state.json file exists but contains invalid JSON.

_Evidence: src/sdd_trainer/core/memory.py_
