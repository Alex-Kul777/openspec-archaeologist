# lessons-and-quiz Specification

## Purpose
Provide authored lesson skeletons and deterministic quizzes for the training flow. Ensure lesson skeletons conform to the ADR-009 section contract and quizzes are validated and scored reproducibly using token-overlap F1 against authored reference answers.

## ADDED Requirements

### Requirement: Lesson skeleton location and enumeration
Lesson skeletons and quizzes SHALL be located and referenced at the ADR-009 paths (prompts/lessons/<domain>.md and data/quizzes/<domain>.json) and LESSON_DOMAINS SHALL enumerate only domains with authored content.

#### Scenario: Path resolution with explicit data_dir
- **WHEN** quiz_path called with explicit data_dir
- **THEN** WHEN quiz_path("openspec-basics", data_dir=Path("/x/data")) is called THEN it SHALL return Path('/x/data/quizzes/openspec-basics.json') as demonstrated by tests/unit/test_lessons.py.

#### Scenario: Advertised authored domains match available skeletons
- **WHEN** reading LESSON_DOMAINS constant
- **THEN** WHEN LESSON_DOMAINS is inspected THEN it SHALL list only domains with authored content (e.g. contains 'openspec-basics') as shown in src/sdd_trainer/lessons/__init__.py.

_Evidence: src/sdd_trainer/lessons/__init__.py, tests/unit/test_lessons.py, data/quizzes/openspec-basics.json_

### Requirement: Quiz schema enforces required fields and weight constraints
A Quiz SHALL include a domain, a pass_threshold in [0.0,1.0] (default 0.6), and a non-empty list of QuizQuestion items where each QuizQuestion SHALL include a non-empty reference_answer and a weight > 0.

#### Scenario: Loaded quiz has domain and questions
- **WHEN** loading authored quiz file
- **THEN** WHEN load_quiz('openspec-basics') is called THEN the returned Quiz SHALL have quiz.domain == 'openspec-basics' and at least 3 questions (tests assert >=3).

#### Scenario: Each question has reference answer and positive weight
- **WHEN** examining loaded Quiz.questions
- **THEN** WHEN iterating quiz.questions from load_quiz('openspec-basics') THEN each question SHALL have a non-empty reference_answer and question.weight > 0 as asserted by tests/unit/test_lessons.py.

_Evidence: src/sdd_trainer/models.py, data/quizzes/openspec-basics.json, tests/unit/test_lessons.py_

### Requirement: Tokenization rules
Tokenization SHALL split text into lowercase word tokens consisting of Latin letters, Cyrillic letters (including ё) and digits, with punctuation and whitespace treated as separators.

#### Scenario: Lowercasing and punctuation removal
- **WHEN** tokenize called on punctuation-containing text
- **THEN** WHEN tokenize is called with 'Requirement, SHALL!' THEN it SHALL return ['requirement','shall'] as tests/unit/test_quiz.py asserts.

#### Scenario: Cyrillic and digits preserved
- **WHEN** tokenize called on cyrillic and digits
- **THEN** WHEN tokenize is called with 'Спека v2 — истина' THEN it SHALL return ['спека','v2','истина'] per tests/unit/test_quiz.py.

_Evidence: src/sdd_trainer/core/quiz.py, tests/unit/test_quiz.py_

### Requirement: Deterministic token-overlap F1 scoring
answer_f1 SHALL compute a reproducible SQuAD-style token-overlap F1 using multiset token intersection (Counter), return 1.0 for two empty token bags, 0.0 when exactly one is empty, and otherwise the harmonic mean of precision and recall.

#### Scenario: Identical answers score one
- **WHEN** answer identical to reference
- **THEN** WHEN answer_f1 is called with identical non-empty strings THEN it SHALL return 1.0 as in tests/unit/test_quiz.py.

#### Scenario: Empty/empty vs empty/non-empty handling
- **WHEN** edge cases for empty token bags
- **THEN** WHEN both answer and reference tokenize to empty THEN answer_f1 SHALL return 1.0; WHEN exactly one token list is empty THEN answer_f1 SHALL return 0.0 as implemented in sdd_trainer.core.quiz.answer_f1.

#### Scenario: Partial overlap harmonic mean
- **WHEN** partial token overlap
- **THEN** WHEN answer and reference have partial token overlap THEN answer_f1 SHALL compute precision and recall from multiset intersection and return their harmonic mean (F1), e.g. approximate 2/3 in the provided test.

_Evidence: src/sdd_trainer/core/quiz.py, tests/unit/test_quiz.py_
