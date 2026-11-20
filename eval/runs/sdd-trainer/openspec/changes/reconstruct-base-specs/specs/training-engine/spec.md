# training-engine Specification

## Purpose
Provide the core training logic for Spec-Driven Development, including a central conversation graph, lesson and quiz handling, and student-facing assessment flows, so that multiple frontends (console, HTTP, MCP) can share a single "personal AI tutor" engine.
Coordinate the different transports around one evolving LangGraph-based trainer graph that uses LLM, tools, and memory modules grouped under `sdd_trainer.core`.

## ADDED Requirements

### Requirement: Single evolving trainer graph across phases
The training engine SHALL expose a single underlying trainer graph that is reused as transports evolve from console (phase 1) to FastAPI (phase 2) to FastAPI + MCP (phase 3), as stated in the package-level documentation.

#### Scenario: Console frontend uses the shared graph
- **WHEN** the trainer is used in phase 1 via a console-based interface as described in the package docstring.
- **THEN** the console phase SHALL interact with the same core trainer graph that later phases build upon.

#### Scenario: FastAPI+MCP frontend reuses the graph
- **WHEN** the trainer is used in phase 3 with FastAPI and MCP transports as described in the package docstring.
- **THEN** the FastAPI+MCP phase SHALL still be built around that single core trainer graph rather than introducing a separate engine.

_Evidence: src/sdd_trainer/__init__.py, src/sdd_trainer/core/__init__.py_

### Requirement: Core package groups trainer subsystems
The training engine core SHALL organize the LLM client, LangGraph-based graph, tools, and memory modules under the `sdd_trainer.core` package as documented in its module docstring.

#### Scenario: LLM client is part of core
- **WHEN** developer code needs to perform LLM calls for training dialogues.
- **THEN** the LLM client subsystem SHALL be located under the `sdd_trainer.core` package so that trainer logic can import it from a consistent namespace.

#### Scenario: Graph, tools, memory co-located in core
- **WHEN** developer code constructs or interacts with the conversation/training graph.
- **THEN** the graph, tools, and memory subsystems SHALL also reside in the `sdd_trainer.core` package, as indicated by the package docstring.

_Evidence: src/sdd_trainer/core/__init__.py_

### Requirement: Graph exposes documented routing policy constants
The training engine graph module SHALL expose routing policy constants such as `CLARIFICATION_THRESHOLD` and `MAX_CLARIFICATION_ROUNDS` in a way that unit tests under `tests/unit/test_graph.py` can import and validate them.

#### Scenario: Clarification threshold constant is available
- **WHEN** tests under `tests/unit/test_graph.py` check the default routing policy constants.
- **THEN** the graph module SHALL define a `CLARIFICATION_THRESHOLD` constant that unit tests can import and compare against the documented value.

#### Scenario: Max clarification rounds constant is available
- **WHEN** tests under `tests/unit/test_graph.py` verify the number of clarification rounds.
- **THEN** the graph module SHALL define a `MAX_CLARIFICATION_ROUNDS` constant that unit tests can import and compare against the documented value.

_Evidence: tests/unit/test_graph.py_

### Requirement: RouteDecision enumeration covers main learning paths
The training engine SHALL define a `RouteDecision` model whose `path` field supports at least the values `knows_it`, `partial`, `new_topic`, and `clarification`, as asserted by `tests/unit/test_graph.py` using its JSON schema.

#### Scenario: RouteDecision schema lists all paths
- **WHEN** tests inspect `RouteDecision.model_json_schema()` and compare the `path` enum values.
- **THEN** the `RouteDecision` model SHALL support at least the routing paths `knows_it`, `partial`, `new_topic`, and `clarification` so that its JSON schema enumerates these options for tests.

#### Scenario: Graph can branch based on RouteDecision.path
- **WHEN** the training flow decides how to proceed based on the learner's assessed understanding.
- **THEN** the conversation graph SHALL be able to branch into the corresponding nodes for these four paths when a `RouteDecision` instance is produced.

_Evidence: tests/unit/test_graph.py_

### Requirement: DocsDecision model provides a structured contract
The training engine SHALL provide a `DocsDecision` model whose JSON schema includes at least the properties `needs_docs`, `query`, and `reason`, enabling tests to treat it as the structured contract for documentation search decisions.

#### Scenario: DocsDecision schema exposes core properties
- **WHEN** tests call `DocsDecision.model_json_schema()` and inspect its `properties` keys.
- **THEN** the `DocsDecision` model SHALL expose at least the properties `needs_docs`, `query`, and `reason` in its JSON schema so tests can treat it as the structured contract for documentation search decisions.

#### Scenario: Graph can decide whether to search docs
- **WHEN** a graph node evaluates if fresh documentation examples are needed for a topic.
- **THEN** the conversation graph SHALL use `DocsDecision.needs_docs` to decide whether to invoke documentation search tools before responding to the learner.

_Evidence: tests/unit/test_graph.py_
