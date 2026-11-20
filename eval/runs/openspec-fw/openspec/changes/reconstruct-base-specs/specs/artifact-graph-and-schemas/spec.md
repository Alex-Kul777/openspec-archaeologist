# artifact-graph-and-schemas Specification

## Purpose
Define how OpenSpec represents artifacts and their dependencies via schemas and an artifact graph, and how schema-declared ordering influences workflows and recommendations for creating and reviewing artifacts.
Align schema-driven artifact sequencing with the documented intent of schema authors, especially for the built-in spec-driven workflow, and provide templates and documentation that make these schemas usable by tooling and users.

## ADDED Requirements

### Requirement: Artifact graph construction from schema artifacts
The ArtifactGraph SHALL be constructed from a schema object’s `artifacts` list such that each declared artifact (e.g., those in the spec-driven schema) is available in the graph keyed by its id.

#### Scenario: Constructing graph for spec-driven schema
- **WHEN** the system loads `schemas/spec-driven/schema.yaml` and constructs an ArtifactGraph instance from its `artifacts` array
- **THEN** the graph SHALL contain entries for each artifact id defined in the schema’s artifacts list, including `proposal`, `specs`, `design`, and `tasks`.

_Evidence: src/core/artifact-graph/graph.ts, schemas/spec-driven/schema.yaml, docs-lab/reference/schemas/spec-driven/index.md_

### Requirement: Declaration-order-based tie-breaking among ready artifacts
When multiple artifacts become ready at the same time, the artifact graph SHALL break ties by the artifacts’ declaration order in the schema’s `artifacts:` list, with ids missing from the schema ordered last to preserve a total ordering.

#### Scenario: Siblings with shared dependency becoming ready
- **WHEN** two sibling artifacts (such as `specs` and `design` in the spec-driven schema) have identical dependencies and become ready at the same time
- **THEN** the CLI or workflow SHALL recommend `specs` before `design` when following the schema’s documented sequence, rather than ordering them alphabetically.

#### Scenario: Artifacts not declared in schema
- **WHEN** an artifact id exists in the graph but is not present in the schema’s `artifacts:` list
- **THEN** these artifacts SHALL be ordered after schema-declared artifacts so that overall ordering of ids remains deterministic.

_Evidence: src/core/artifact-graph/graph.ts_

### Requirement: Spec-driven schema defines canonical artifact set and sequence
The spec-driven schema and its templates SHALL define the canonical artifact set (`proposal`, `specs`, `design`, `tasks`) and their documented sequence (proposal → specs → design → tasks) for spec-driven changes.

#### Scenario: Propose workflow using spec-driven schema
- **WHEN** the user or configuration selects the spec-driven schema for a change
- **THEN** the workflow SHALL treat `proposal`, `specs`, `design`, and `tasks` as the core artifacts for the change and follow the documented sequence `proposal -> specs -> design -> tasks`.

#### Scenario: Template-based artifact creation
- **WHEN** a spec-driven artifact is marked missing and needs to be created by tooling
- **THEN** the system SHALL use the corresponding template file (e.g., `proposal.md` for the `proposal` artifact) when creating a missing artifact defined by the spec-driven schema.

_Evidence: schemas/spec-driven/schema.yaml, schemas/spec-driven/templates/proposal.md, schemas/spec-driven/templates/spec.md, schemas/spec-driven/templates/design.md, schemas/spec-driven/templates/tasks.md, docs-lab/reference/schemas/spec-driven/index.md_

### Requirement: Conditional artifacts respected but do not gate required artifacts
Workflows operating on the artifact graph SHALL respect instructions that mark certain artifacts (such as spec-driven’s `design.md`) as conditional and may skip them, but dependencies from required artifacts to these conditional artifacts SHALL be treated as enablers rather than hard gates so that required artifacts are still created.

#### Scenario: Design.md marked conditional
- **WHEN** `openspec instructions <artifact-id> --change "<name>" --json` reports that the `design` artifact’s `instruction` field makes it optional
- **THEN** the workflow SHALL skip creating `design.md` when its instruction marks it conditional, but it SHALL still proceed to create any required artifacts (`proposal`, `specs`, `tasks`) even if they list `design` as a dependency.

#### Scenario: Required artifact blocked only by skipped conditional dependency
- **WHEN** a required artifact is reported as `blocked` only because a conditional dependency has been deliberately skipped
- **THEN** the workflow SHALL treat the required artifact as writeable and create it even though its conditional dependency remains skipped.

_Evidence: src/core/templates/workflows/propose.ts, schemas/spec-driven/templates/design.md, docs-lab/reference/schemas/spec-driven/index.md_

### Requirement: Schema-driven required set completion for propose workflow
The propose workflow SHALL use the schema’s required artifact set to drive creation and completion, creating missing required artifacts, re-checking for newly unblocked artifacts, and concluding only when all required artifacts are either completed or explicitly skipped, with a final status summary based on the artifact graph state.

#### Scenario: Create missing artifacts and re-check state
- **WHEN** the propose workflow runs for a change using a schema that defines a required set
- **THEN** the workflow SHALL create every artifact in the required set that is missing, re-checking state after each creation because creating one artifact can unblock others, and stop when each required artifact is `done`, `skipped`, or deliberately skipped.

#### Scenario: Summarize final status after completion
- **WHEN** the propose workflow has finished creating or skipping all artifacts in the required set
- **THEN** the workflow SHALL summarize the change name, location, list of created artifacts, conditional artifacts skipped and why, and state that all artifacts needed for implementation are ready.

_Evidence: src/core/templates/workflows/propose.ts, schemas/spec-driven/schema.yaml, docs-lab/reference/architecture/index.md_
