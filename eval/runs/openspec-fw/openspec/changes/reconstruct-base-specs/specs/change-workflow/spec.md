# change-workflow Specification

## Purpose
Обеспечить валидацию метаданных изменений и сформировать контракты контекста/политики статусов для рабочих процессов изменения; определить шаблоны команд (propose/update) с явными guardrails для операций планирования.

## ADDED Requirements

### Requirement: Change metadata must declare schema
Change metadata SHALL include a 'schema' field that is a non-empty string as defined by ChangeMetadataSchema.

#### Scenario: Missing schema field
- **WHEN** a change metadata object is validated without a schema field
- **THEN** WHEN a change metadata object is validated without a schema field THEN validation SHALL fail because 'schema' is required by ChangeMetadataSchema.

#### Scenario: Present schema field
- **WHEN** a change metadata object contains a non-empty schema string
- **THEN** WHEN a change metadata object contains a non-empty schema string THEN validation SHALL accept it as satisfying the required 'schema' property.

_Evidence: src/core/change-metadata/schema.ts_

### Requirement: Created date format
If present, the 'created' field in change metadata SHALL conform to YYYY-MM-DD format as enforced by ChangeMetadataSchema.

#### Scenario: Correct created date format
- **WHEN** the created field is present as '2024-01-30'
- **THEN** WHEN the created field is present as '2024-01-30' THEN validation SHALL accept it because it matches the YYYY-MM-DD regex.

#### Scenario: Incorrect created date format
- **WHEN** the created field is present as '01-30-2024'
- **THEN** WHEN the created field is present as '01-30-2024' THEN validation SHALL reject it because it does not match the required YYYY-MM-DD format.

_Evidence: src/core/change-metadata/schema.ts_

### Requirement: Initiative link identifier format
The 'initiative' field, when present, SHALL be an object with 'store' and 'id' properties that MUST be kebab-case identifiers as enforced by InitiativeLinkSchema and isKebabId.

#### Scenario: Valid initiative link
- **WHEN** initiative is provided with store='my-store' and id='some-initiative'
- **THEN** WHEN initiative is provided with store='my-store' and id='some-initiative' THEN validation SHALL accept it because both values satisfy isKebabId.

#### Scenario: Invalid initiative link
- **WHEN** initiative is provided with store='MyStore' or id='Some Initiative'
- **THEN** WHEN initiative is provided with store='MyStore' or id='Some Initiative' THEN validation SHALL reject it because values must be kebab-case.

_Evidence: src/core/change-metadata/schema.ts, src/core/change-metadata/index.ts_

### Requirement: Propose workflow artifacts (default schema)
The OPSX Propose command template SHALL (for the default spec-driven schema) include creation of proposal.md, specs/<capability-path>/spec.md, design.md, and tasks.md as the planning artifacts.

#### Scenario: Propose uses default spec-driven artifact list
- **WHEN** the OPSX: Propose command template is used with the default spec-driven schema
- **THEN** WHEN the OPSX: Propose command template is used with the default spec-driven schema THEN it SHALL create (or document creation of) the planning artifacts proposal.md, specs/<capability-path>/spec.md, design.md, and tasks.md as listed in the template content.

_Evidence: src/core/templates/workflows/propose.ts_

### Requirement: Action context construction for repo-local mode
buildActionContext SHALL return an ActionContext with mode 'repo-local', sourceOfTruth 'repo', planningArtifacts equal to the input.artifactIds, and requiresAffectedAreaSelection set to false.

#### Scenario: Build action context sets fixed mode and source
- **WHEN** buildActionContext is called with an ActionContextInput containing artifactIds
- **THEN** WHEN buildActionContext is called with an ActionContextInput containing artifactIds THEN the returned ActionContext SHALL have mode set to 'repo-local', sourceOfTruth set to 'repo', and planningArtifacts set to the same list of artifactIds.

#### Scenario: Requires affected area selection default
- **WHEN** buildActionContext computes the ActionContext
- **THEN** WHEN buildActionContext computes the ActionContext THEN it SHALL set requiresAffectedAreaSelection to false as returned in the function body.

_Evidence: src/core/change-status-policy.ts_

### Requirement: summarizePlanningHome mapping
summarizePlanningHome SHALL return undefined for a falsy input, otherwise it SHALL return an object containing kind, root, changesDir and defaultSchema copied from the provided PlanningHome.

#### Scenario: Undefined planningHome
- **WHEN** summarizePlanningHome is called with undefined
- **THEN** WHEN summarizePlanningHome is called with undefined THEN it SHALL return undefined.

#### Scenario: Mapping planningHome to summary
- **WHEN** summarizePlanningHome is called with a PlanningHome object
- **THEN** WHEN summarizePlanningHome is called with a PlanningHome object THEN it SHALL return a PlanningHomeSummary that copies kind, root, changesDir and defaultSchema from the input.

_Evidence: src/core/change-status-policy.ts_
