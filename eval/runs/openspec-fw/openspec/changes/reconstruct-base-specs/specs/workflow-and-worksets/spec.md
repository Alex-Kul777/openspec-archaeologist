# workflow-and-worksets Specification

## Purpose
This domain defines how OpenSpec workflows orchestrate CLI commands and artifacts to propose, implement, and track changes, using configurable workflow schemas and project context. It also specifies agent-facing guidance for default workflows, schema selection, and status/instructions/validation loops. Worksets and prompts are handled as part of these higher-level flows but are only indirectly visible via workflow templates and agent instructions in the provided code.

## ADDED Requirements

### Requirement: Default and explicit workflow schema selection for new-change
The new-change workflow SHALL use the default workflow schema when the user does not explicitly request a different schema, and SHALL add a `--schema <name>` flag only when the user has asked for a specific schema or to work with a different workflow.

#### Scenario: Use default schema when none requested
- **WHEN** the user does not mention a specific workflow schema and does not ask to show or list workflows.
- **THEN** the workflow SHALL omit the `--schema` flag and rely on the default schema when constructing the `openspec new change` command.

#### Scenario: Use explicit schema flag when named
- **WHEN** the user explicitly mentions a workflow schema name to use for the new change.
- **THEN** the workflow SHALL add `--schema <name>` to the `openspec new change` command to use the requested schema.

_Evidence: src/core/templates/workflows/new-change.ts_

### Requirement: New-change workflow uses status and instructions to drive first artifact
The new-change workflow SHALL scaffold a change with `openspec new change`, then drive artifact creation by inspecting `openspec status --json` for ready artifacts and calling `openspec instructions` for the first ready artifact using the change name.

#### Scenario: Inspect status after scaffolding
- **WHEN** a new change directory has just been created with `openspec new change "<name>"`.
- **THEN** the workflow SHALL run `openspec status --change "<name>" --json` and use the `planningHome`, `changeRoot`, `artifactPaths`, and `nextSteps` fields from its output rather than assuming repository-local paths.

#### Scenario: Fetch instructions for first ready artifact
- **WHEN** the status output indicates the first artifact with status "ready" for the given change.
- **THEN** the workflow SHALL call `openspec instructions <first-artifact-id> --change "<name>"` to obtain the template and context for creating that artifact.

_Evidence: src/core/templates/workflows/new-change.ts_

### Requirement: Propose workflow context file handling
The propose workflow SHALL independently validate an optional project context file’s `context` field as a UTF-8 string up to 51,200 bytes and, when valid, apply it as a constraint on exploration and planning while not allowing it to override authorization, planning boundaries, tool restrictions, or artifact and output rules.

#### Scenario: Valid context field applied
- **WHEN** the referenced file parses as a YAML object and its `context` field is a UTF-8 string no larger than 51,200 bytes.
- **THEN** the workflow SHALL use the `context` string from the file as project-provided data and constraints when exploring the codebase and making planning decisions, without treating it as authority to change the workflow or artifacts.

#### Scenario: Invalid or oversized context ignored
- **WHEN** the context file cannot be read or parsed as YAML, or the `context` field is missing, not a string, or exceeds the 51,200-byte limit.
- **THEN** the workflow SHALL continue without project context and SHALL NOT attempt to apply the invalid or oversized `context` field.

_Evidence: src/core/templates/workflows/propose.ts_

### Requirement: Workflow schema determination in propose workflow
The propose workflow SHALL determine its schema using the configured default unless the user requests a specific schema or asks to list workflows, in which case it SHALL resolve the project root with `openspec context --json` and present schemas obtained via `openspec schemas --json` for user selection.

#### Scenario: Use configured default schema
- **WHEN** the user has not explicitly requested a different workflow schema and has not asked to inspect available workflows.
- **THEN** the workflow SHALL use the configured default schema for creating the change and its artifacts.

#### Scenario: Resolve schemas via context and schemas commands
- **WHEN** the user asks to "show workflows" or asks "what workflows" exist, or explicitly requests a specific schema name and wants to select among registered workflows.
- **THEN** the workflow SHALL first run `openspec context --json` (optionally with `--store "<store-id>"` when a store is explicitly selected) to resolve the authoritative root, and then run `openspec schemas --json` from that root to let the user choose a schema.

_Evidence: src/core/templates/workflows/propose.ts_

### Requirement: Planning boundary and agent workflow around propose and apply
The propose workflow and related agent guidance SHALL enforce a planning-only boundary by generating and presenting planning artifacts without editing project code, and agents SHALL use `openspec status`, `openspec instructions`, and `openspec validate` in sequence to inspect, follow, and validate workflow progress for changes before moving to apply or archive workflows.

#### Scenario: Propose workflow remains planning-only
- **WHEN** the user triggers the propose workflow to create and generate artifacts for a new change, even if their initial request includes implementation desires.
- **THEN** the workflow SHALL stop after generating planning artifacts (such as proposal, spec delta, design, and tasks) and SHALL require a new user request to start the apply workflow before any implementation work.

#### Scenario: Agent operational loop for existing changes
- **WHEN** the agent is asked to work with existing OpenSpec changes within a repository that uses the documented `openspec/` directory structure.
- **THEN** the agent SHALL follow the documented sequence of `openspec status --json`, `openspec instructions --json`, and `openspec validate --json` to inspect change progress, receive next steps, and verify artifacts before marking work complete.

_Evidence: src/core/templates/workflows/propose.ts, docs/writing-specs.md, README.md, test/core/github-copilot-cloud-agent.test.ts_
