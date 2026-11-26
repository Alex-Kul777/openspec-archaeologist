# Tasks

## command-line
- [x] Implement and export a runCli(argv = process.argv) wrapper that calls program.parse(argv) and export the Commander program instance. _(evidence: src/cli/index.ts)_
- [x] Provide a small top-level executable (bin/openspec.js) that imports runCli from the built dist/cli/index.js and invokes runCli() so the published package starts the CLI. _(evidence: bin/openspec.js, dist/cli/index.js)_
- [x] Register the 'spec' noun command with a preAction hook that writes a deprecation warning to stderr and register its 'show' subcommand and options. _(evidence: src/cli/commands/spec.ts)_
- [x] Register a top-level 'show' command with numerous JSON and change/spec-specific flags, add a hidden store-path option, and call .allowUnknownOption(true) to permit option passthrough to underlying implementations. _(evidence: src/cli/index.ts)_
- [x] Implement completion generation for bash and zsh by walking CommandDefinition structures to emit shell-specific functions and case logic for commands, flags and subcommands. _(evidence: src/core/completions/types.ts, src/core/completions/generators/zsh-generator.ts, src/core/completions/generators/bash-generator.ts)_

## artifact-graph
- [x] Implement ArtifactGraph construction that builds an artifacts Map from schema.artifacts and a declarationOrder Map mapping artifact ids to their index in the schema list; add tests verifying graph creation and basic accessors. _(evidence: src/core/artifact-graph/graph.ts, test/core/artifact-graph/graph.test.ts)_
- [x] Implement compareByDeclarationOrder comparator that orders artifact ids by their declaration index, preserves declaration-order tie-breaking for siblings, and sorts unknown ids last. _(evidence: src/core/artifact-graph/graph.ts)_
- [x] Provide resolver helpers: setPackageSchemasDir override setter, getPackageSchemasDir that uses import.meta.url to resolve built-in schemas when not overridden, getUserSchemasDir using getGlobalDataDir(), and getProjectSchemasDir(projectRoot). _(evidence: src/core/artifact-graph/resolver.ts, test/core/artifact-graph/resolver.test.ts)_
- [x] Add SchemaLoadError class that extends Error and stores schemaPath and optional cause to improve error diagnostics when schema loading/parsing fails. _(evidence: src/core/artifact-graph/resolver.ts)_

## change-workflow
- [ ] Implement ChangeMetadataSchema using zod with fields schema (required string), created (optional YYYY-MM-DD), goal, affected_areas, initiative (with kebab-case store/id), skip_specs and retire_capabilities as documented. _(evidence: src/core/change-metadata/schema.ts)_
- [ ] Implement change status policy helpers: summarizePlanningHome and buildActionContext to produce stable summaries and ActionContext objects for repo-local workflows. _(evidence: src/core/change-status-policy.ts)_
- [ ] Author command templates for workflow operations (OPSX: Propose and OPSX: Update) including explicit guardrails: artifact lists for default schema, selection guidance, and rules about editing only concrete existingOutputPaths. _(evidence: src/core/templates/workflows/propose.ts, src/core/templates/workflows/update-change.ts)_
- [ ] Provide and export isKebabId utility and wire it into the InitiativeLinkSchema super-refinement so initiative identifiers are validated consistently. _(evidence: src/core/change-metadata/schema.ts, src/core/change-metadata/index.ts)_
- [ ] Create CLI command wiring that uses the templates and policies: new-change/propose, status, instructions and update flows, and document the recommended invocation patterns in README. _(evidence: src/commands/workflow/new-change.ts, src/commands/workflow/status.ts, src/commands/workflow/index.ts, README.md)_

## command-generation
- [ ] Implement generateCommand to obtain the adapter invocation via getInvocationForAdapter, conditionally rewrite command bodies with transformCommandInvocations when needsInvocationRewrite returns true, and return an object built from adapter.getFilePath and adapter.formatFile. _(evidence: src/core/command-generation/generator.ts, src/core/command-generation/invocation.ts, src/core/command-generation/index.ts)_
- [ ] Collect and export known adapters (at least claudeAdapter, cursorAdapter, devinAdapter) from the adapters index and re-export them from the command-generation index for direct consumer access. _(evidence: src/core/command-generation/adapters/index.ts, src/core/command-generation/index.ts)_
- [ ] Implement resolveCommandInvocation and resolveCommandSurfaceCapability to consult CommandAdapterRegistry and getInvocationForAdapter, following the rules for adapter-backed and skills-invocable tools described in code. _(evidence: src/core/command-surface.ts, src/core/command-generation/index.ts, src/core/command-generation/invocation.ts)_
- [ ] Ensure adapters implement the ToolCommandAdapter interface with getFilePath(id) and formatFile(content) so the generator can produce path and fileContent values. _(evidence: src/core/command-generation/generator.ts, src/core/command-generation/types.js, src/core/command-generation/adapters/index.ts)_
- [ ] Provide or adapt tests that assert CommandAdapterRegistry.get returns adapter objects for known tool ids (e.g. 'claude', 'cursor', 'devin', 'junie', 'atomcode') and that these adapters expose a toolId property matching the requested id. _(evidence: test/core/command-generation/registry.test.ts, test/core/command-generation/adapters.test.ts)_

## schemas-and-templates
- [x] Create an index module that re-exports base schema symbols (ScenarioSchema, RequirementSchema, Scenario, Requirement) from base.schema.js. _(evidence: src/core/schemas/index.ts)_
- [x] Add re-exports for SpecSchema and type Spec from spec.schema.js in the schemas index module. _(evidence: src/core/schemas/index.ts)_
- [x] Add re-exports for change/delta symbols (DeltaOperationType, DeltaSchema, ChangeSchema and types) from change.schema.js in the schemas index module. _(evidence: src/core/schemas/index.ts)_
- [x] Implement a compatibility facade for templates by creating src/core/templates/index.ts that re-exports the skill-templates implementation (export * from './skill-templates.js'). _(evidence: src/core/templates/index.ts, src/core/templates/skill-templates.js)_
- [x] Package the spec-driven templates and add tests that assert each artifact's template title and that the schema resolver prefers project-local schemas (tests create schema.yaml and template files under a temporary project schema directory). _(evidence: test/core/artifact-graph/instruction-loader.test.ts, test/commands/schema.test.ts)_

## store-and-state
- [x] Implement reading and writing of store metadata with validation and serialization (readStoreMetadataState wrapper returning null on ENOENT, writeStoreMetadataState using serializeStoreMetadataState and FileSystemUtils.writeFile). _(evidence: src/core/store/foundation.ts, src/core/store/index.ts)_
- [x] Implement registry file read/write and parsing (readStoreRegistryState, writeStoreRegistryState) including atomic writes via writeFileAtomically. _(evidence: src/core/store/foundation.ts)_
- [x] Implement updateStoreRegistryState to acquire a file lock, invoke an updater with the current registry state, write the updated state, and release the lock; include a specialized lock error via makeLockErrorFactory. _(evidence: src/core/store/foundation.ts)_
- [x] Add Git backend resolution and validation (resolveGitStoreBackendConfig) that resolves local paths to absolute, checks existence, normalizes via canonicalizeExistingPath, and validates optional remote/branch strings. _(evidence: src/core/store/foundation.ts)_
- [x] Define Zod schemas for registry and metadata (RegistryStateSchema, MetadataStateSchema) and use them in serializeStoreRegistryState / serializeStoreMetadataState to validate outgoing state and produce structured diagnostics on invalid state. _(evidence: src/core/store/foundation.ts)_
- [x] Provide utility helpers to list registry entries and detect a store root (listStoreRegistryEntries, isStoreRoot) based on the registry structure and store metadata presence. _(evidence: src/core/store/foundation.ts)_
