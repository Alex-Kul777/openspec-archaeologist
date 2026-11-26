# schemas-and-templates Specification

## Purpose
Provide a public entry surface for OpenSpec schema types and to expose skill-based template implementations through a compatibility facade; also to package and validate spec-driven templates used by artifact generation and tests.

## ADDED Requirements

### Requirement: Export base schema symbols
src/core/schemas/index.ts SHALL re-export ScenarioSchema, RequirementSchema, type Scenario and type Requirement from './base.schema.js'.

#### Scenario: When consumers import base schema symbols
- **WHEN** a module imports { ScenarioSchema, RequirementSchema, type Scenario, type Requirement } from 'src/core/schemas/index.ts' and compiles
- **THEN** they SHALL be able to import ScenarioSchema, RequirementSchema, Scenario, and Requirement from src/core/schemas/index.ts

_Evidence: src/core/schemas/index.ts_

### Requirement: Export spec schema
src/core/schemas/index.ts SHALL re-export SpecSchema and type Spec from './spec.schema.js'.

#### Scenario: When consumers import spec schema
- **WHEN** a module imports { SpecSchema, type Spec } from 'src/core/schemas/index.ts' and compiles
- **THEN** they SHALL be able to import SpecSchema and type Spec from src/core/schemas/index.ts

_Evidence: src/core/schemas/index.ts_

### Requirement: Export change/delta schema symbols
src/core/schemas/index.ts SHALL re-export DeltaOperationType, DeltaSchema, ChangeSchema, type DeltaOperation, type Delta and type Change from './change.schema.js'.

#### Scenario: When consumers import change schema symbols
- **WHEN** a module imports { DeltaOperationType, DeltaSchema, ChangeSchema, type DeltaOperation, type Delta, type Change } from 'src/core/schemas/index.ts' and compiles
- **THEN** they SHALL be able to import DeltaOperationType, DeltaSchema, ChangeSchema and the types DeltaOperation, Delta, Change from src/core/schemas/index.ts

_Evidence: src/core/schemas/index.ts_

### Requirement: Export skill templates facade
src/core/templates/index.ts SHALL re-export the skill-templates implementation (export * from './skill-templates.js') to provide a compatibility facade for template consumers.

#### Scenario: When tooling imports templates
- **WHEN** a module imports from 'src/core/templates/index.ts' to access skill templates
- **THEN** they SHALL be able to obtain the skill templates API by importing from src/core/templates/index.ts

_Evidence: src/core/templates/index.ts, test/core/templates/skill-templates-parity.test.ts_

### Requirement: Spec-driven packaged artifact titles and schema resolution
Packaged templates for the 'spec-driven' schema SHALL include artifacts with ids proposal, specs, design and tasks whose template files' first lines SHALL match the pinned titles; the schema resolver SHALL resolve to a project-local schema directory when present.

#### Scenario: When packaged spec-driven artifacts are examined
- **WHEN** packagedArtifacts() is filtered for schemaName === 'spec-driven' and loadTemplate(schemaName, templateName) is called, THEN the first line of each template SHALL equal the expected title as asserted in the test
- **THEN** the artifacts for the schema named 'spec-driven' SHALL include artifact ids proposal, specs, design and tasks and the corresponding templates' first lines SHALL match the pinned titles (# Proposal, # Spec Delta, # Design, # Tasks)

#### Scenario: When a project declares a schema locally
- **WHEN** a project creates openspec/schemas/<schema>/schema.yaml and a template file and getSchemaDir('spec-driven', tempDir) is invoked
- **THEN** the schema resolver SHALL prefer the project schema directory when getSchemaDir('spec-driven', projectRoot) is called

_Evidence: test/core/artifact-graph/instruction-loader.test.ts, test/commands/schema.test.ts_
