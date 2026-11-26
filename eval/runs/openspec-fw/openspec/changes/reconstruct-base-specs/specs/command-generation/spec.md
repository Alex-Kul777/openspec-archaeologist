# command-generation Specification

## Purpose
Provide a generic command file generation pipeline that formats tool-agnostic CommandContent into tool-specific files via registered adapters, and expose adapter discovery and surface capabilities for tools.

## ADDED Requirements

### Requirement: Invocation rewrite before adapter formatting
The generator SHALL rewrite command body invocations using transformCommandInvocations when needsInvocationRewrite indicates an adapter-specific invocation form is required.

#### Scenario: Adapter requires invocation rewrite
- **WHEN** needsInvocationRewrite(getInvocationForAdapter(adapter)) returns true and generateCommand is invoked
- **THEN** the command body SHALL be rewritten using transformCommandInvocations with the invocation returned from getInvocationForAdapter before adapter.formatFile is called

#### Scenario: Adapter does not require invocation rewrite
- **WHEN** needsInvocationRewrite(getInvocationForAdapter(adapter)) returns false and generateCommand is invoked
- **THEN** the original command body SHALL be passed to adapter.formatFile unchanged

_Evidence: src/core/command-generation/generator.ts, src/core/command-generation/invocation.ts, src/core/command-generation/index.ts, src/core/command-generation/adapters/index.ts_

### Requirement: Adapters provide path and formatted content
The generator SHALL use adapter.getFilePath and adapter.formatFile to produce the GeneratedCommand.path and GeneratedCommand.fileContent.

#### Scenario: Generate command file
- **WHEN** generateCommand is called with a CommandContent and a ToolCommandAdapter
- **THEN** generateCommand SHALL return a GeneratedCommand whose path is the value returned by adapter.getFilePath(content.id) and whose fileContent is the value returned by adapter.formatFile(formattedContent)

_Evidence: src/core/command-generation/generator.ts, src/core/command-generation/types.js, src/core/command-generation/adapters/index.ts_

### Requirement: Public adapter exports
The command-generation index SHALL export claudeAdapter, cursorAdapter, and devinAdapter from the adapters index.

#### Scenario: Top-level adapter access
- **WHEN** code imports from './command-generation/index.js'
- **THEN** consumers SHALL be able to import claudeAdapter, cursorAdapter, and devinAdapter from the command-generation index

_Evidence: src/core/command-generation/index.ts, src/core/command-generation/adapters/index.ts_

### Requirement: Resolve command invocation for a tool
resolveCommandInvocation SHALL return the invocation returned by getInvocationForAdapter for a registered adapter, or undefined when no adapter is registered.

#### Scenario: Adapter present for tool
- **WHEN** CommandAdapterRegistry.get(toolId) returns a ToolCommandAdapter
- **THEN** resolveCommandInvocation SHALL return getInvocationForAdapter(adapter) for the adapter returned by CommandAdapterRegistry.get(toolId)

#### Scenario: Adapter absent for tool
- **WHEN** CommandAdapterRegistry.get(toolId) returns undefined
- **THEN** resolveCommandInvocation SHALL return undefined

_Evidence: src/core/command-surface.ts, src/core/command-generation/index.ts, src/core/command-generation/invocation.ts_

### Requirement: Resolve command surface capability
resolveCommandSurfaceCapability SHALL report 'adapter-backed' for tools with a registered adapter, 'skills-invocable' for the special toolIds 'codex' or 'warp', and 'none' otherwise.

#### Scenario: Adapter-backed tool
- **WHEN** CommandAdapterRegistry.has(toolId) returns true
- **THEN** resolveCommandSurfaceCapability SHALL return 'adapter-backed' when CommandAdapterRegistry.has(toolId) is true

#### Scenario: Skills-invocable tool
- **WHEN** toolId equals 'codex' or 'warp' and CommandAdapterRegistry.has(toolId) is false
- **THEN** resolveCommandSurfaceCapability SHALL return 'skills-invocable' when toolId is 'codex' or 'warp' and no adapter is registered

#### Scenario: No command surface
- **WHEN** CommandAdapterRegistry.has(toolId) is false and toolId is not 'codex' or 'warp'
- **THEN** resolveCommandSurfaceCapability SHALL return 'none' for other tools with no adapter

_Evidence: src/core/command-surface.ts, test/core/command-generation/registry.test.ts_
