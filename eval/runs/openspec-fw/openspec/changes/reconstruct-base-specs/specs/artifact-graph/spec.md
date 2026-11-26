# artifact-graph Specification

## Purpose
Model and resolve the graph of artifacts defined by a schema, provide deterministic ordering based on schema declaration order, and locate schema directories (package, user, project) for loading schemas. Provide error types for schema-load failures.

## ADDED Requirements

### Requirement: Initialize artifact maps from schema
The ArtifactGraph SHALL initialize its internal artifacts Map from schema.artifacts and SHALL record each artifact's declaration index in a declarationOrder Map.

#### Scenario: Construct graph from a schema with artifacts
- **WHEN** an ArtifactGraph is constructed with a SchemaYaml
- **THEN** the graph's artifacts Map SHALL contain entries for each artifact id from schema.artifacts and declarationOrder SHALL map each id to its index in the artifacts list

#### Scenario: Schema-backed getName/getVersion
- **WHEN** a schema with name and version is passed to the graph constructor or factory used by tests
- **THEN** callers that create a graph from a schema object SHALL be able to retrieve the schema name and version from the graph (as exercised by tests)

_Evidence: src/core/artifact-graph/graph.ts, test/core/artifact-graph/graph.test.ts_

### Requirement: Declaration-order based tie-breaking
The ArtifactGraph SHALL order artifact ids using the schema's declaration order for tie-breaking and SHALL place ids not present in the schema after declared ids.

#### Scenario: Tie between siblings declared in schema
- **WHEN** two artifact ids are both present in the schema and have the same readiness (tied by dependencies)
- **THEN** the comparator SHALL preserve the schema author's intent by ordering tied sibling artifacts according to their declaration order in the schema

#### Scenario: Ids not present in schema
- **WHEN** comparing an id declared in the schema with an id that is not present in the schema
- **THEN** ids not declared in the schema SHALL sort after ids that are declared in the schema

_Evidence: src/core/artifact-graph/graph.ts_

### Requirement: Schema directory helpers and override
The resolver SHALL provide functions to obtain the package, user, and project schema directories and SHALL allow the package schemas location to be overridden via setPackageSchemasDir.

#### Scenario: Override package schemas directory
- **WHEN** setPackageSchemasDir is called with a function that resolves a directory
- **THEN** getPackageSchemasDir SHALL return the value from the override function after setPackageSchemasDir is called with a resolver function

#### Scenario: Default package schemas directory computation
- **WHEN** no package schemas directory override has been installed
- **THEN** getPackageSchemasDir SHALL compute a path based on the module's import.meta.url and return a path joining to 'schemas' when no override is set

#### Scenario: User and project schema dirs
- **WHEN** callers request the user or project schema directory
- **THEN** getUserSchemasDir SHALL return getGlobalDataDir() joined with 'schemas' and getProjectSchemasDir(projectRoot) SHALL return projectRoot/openspec/schemas

_Evidence: src/core/artifact-graph/resolver.ts_

### Requirement: SchemaLoadError preserves context
The resolver SHALL expose a SchemaLoadError class that extends Error and SHALL include the failing schemaPath and optional cause as properties.

#### Scenario: Error constructed with path and cause
- **WHEN** a schema load fails and SchemaLoadError is constructed
- **THEN** code that throws a SchemaLoadError SHALL create an Error object whose properties include the schemaPath and an optional cause

_Evidence: src/core/artifact-graph/resolver.ts_
