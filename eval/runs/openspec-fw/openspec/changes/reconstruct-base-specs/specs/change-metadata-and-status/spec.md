# change-metadata-and-status Specification

## Purpose
Define how OpenSpec change records carry metadata, how that metadata is validated and extended, and how status/instructions workflows interpret metadata and configuration to drive change lifecycle behavior.
Ensure that CLI commands interacting with changes (e.g., status, validate) consistently use schema-driven metadata for reporting and validation while safely handling unknown or custom keys.

## ADDED Requirements

### Requirement: Recognized change metadata keys and extension handling
The change metadata loader SHALL recognize only the top-level keys listed in `CHANGE_METADATA_KNOWN_KEYS`, ignore any additional `x-`-prefixed extension keys, and emit warnings for other unrecognized keys while still populating known fields.

#### Scenario: Unknown non-extension keys produce warnings
- **WHEN** a change is loaded whose `.openspec.yaml` metadata file contains keys that are not in `CHANGE_METADATA_KNOWN_KEYS` and do not start with `x-`.
- **THEN** the loaded change context SHALL include a warning mentioning each unrecognized non-extension key present in the metadata file.

#### Scenario: Extension keys do not produce warnings
- **WHEN** a change is loaded whose `.openspec.yaml` metadata file contains only recognized keys and additional `x-`-prefixed extension keys.
- **THEN** the loaded change context SHALL not include warnings related to those extension keys, and recognized keys remain available on the metadata object.

_Evidence: src/core/change-metadata/schema.ts, test/core/validation.unknown-metadata-keys.test.ts_

### Requirement: Schema-driven validation of change metadata
Change metadata SHALL be validated using `ChangeMetadataSchema`, requiring a non-empty `schema` field and enforcing the documented formats and types for optional fields such as `created`, `goal`, `affected_areas`, and `initiative`.

#### Scenario: Missing schema field is rejected
- **WHEN** change metadata is parsed and the `schema` field is empty or missing.
- **THEN** validation SHALL report an error indicating that `schema` is required.

#### Scenario: Invalid created date format is rejected
- **WHEN** change metadata includes a `created` field whose value does not match the `YYYY-MM-DD` pattern.
- **THEN** validation SHALL report an error that `created` must be in `YYYY-MM-DD` format.

_Evidence: src/core/change-metadata/schema.ts_

### Requirement: Initiative link structure and kebab-case identifiers
The optional `initiative` field in change metadata SHALL conform to `InitiativeLinkSchema`, using strict object validation and kebab-case identifiers validated via `isKebabId` for both `store` and `id`.

#### Scenario: Invalid kebab-case in store or id is rejected
- **WHEN** metadata includes an `initiative` object whose `store` or `id` value fails the `isKebabId` check.
- **THEN** validation SHALL add a custom issue stating that the respective label must be kebab-case with lowercase letters, numbers, and single hyphen separators.

#### Scenario: Valid initiative link passes strict validation
- **WHEN** metadata includes an `initiative` with both `store` and `id` in valid kebab-case and no extra properties.
- **THEN** the `initiative` field SHALL be accepted without additional issues and be available as a typed `InitiativeLink` in the metadata.

_Evidence: src/core/change-metadata/schema.ts_

### Requirement: Status workflow uses per-change metadata schema
The status workflow SHALL read the `schema` field from per-change metadata when present and use it to determine and display the schema driving that change’s status reporting.

#### Scenario: Metadata-only change drives status schema
- **WHEN** a change directory contains `.openspec.yaml` with a `schema` field (e.g., `spec-driven`) and status is requested for that change via the CLI.
- **THEN** the status output SHALL reflect the `schema` value defined in the change’s `.openspec.yaml` file.

#### Scenario: Missing metadata schema falls back to default behavior
- **WHEN** a change is created without an explicit `schema` in its `.openspec.yaml` and status is requested.
- **THEN** the status workflow SHALL not attempt to read a `schema` from per-change metadata and instead apply whatever default or configuration-driven schema behavior is implemented.

_Evidence: test/commands/artifact-workflow.test.ts, src/core/change-metadata/schema.ts_

### Requirement: Immediate reflection of configuration changes in status and instructions
The instructions and related workflows SHALL read configuration from `openspec/config.yaml` on each invocation so that changes to fields like `schema` and `context` are reflected immediately in their outputs without process restart.

#### Scenario: Initial config context in instructions
- **WHEN** `openspec/config.yaml` is written with a `schema` and `context`, and instructions are requested for a change.
- **THEN** the instructions output SHALL contain content derived from the initial configuration (e.g., the `context` field) without requiring a restart.

#### Scenario: Updated config context in subsequent instructions
- **WHEN** `openspec/config.yaml` is modified after the initial instructions run and instructions are requested again for the same change.
- **THEN** a subsequent instructions call SHALL reflect the updated configuration content, indicating that configuration changes are picked up immediately.

_Evidence: test/commands/artifact-workflow.test.ts_

### Requirement: Change-related CLI commands accept change identifiers and support validation
Change-focused CLI subcommands such as `validate` and `status` SHALL be wired in the command registry to accept change identifiers (using the `change-id` type) and to expose flags that control validation strictness, JSON output, and interactive behavior.

#### Scenario: Validate command with optional change-id positional
- **WHEN** a user runs the `change validate` command with or without specifying a `change-name` positional.
- **THEN** the CLI SHALL accept an optional `change-name` positional of type `change-id` for the `validate` subcommand and route it to change proposal validation logic.

#### Scenario: Status command flags for JSON and non-interactive operation
- **WHEN** a user runs a `status`-related change command and supplies `--json` or `--no-interactive` flags as defined in the command registry.
- **THEN** the CLI SHALL expose JSON and non-interactive flags for the `status`-related subcommands, enabling machine-readable status reporting and scripted usage.

_Evidence: src/core/completions/command-registry.ts_
