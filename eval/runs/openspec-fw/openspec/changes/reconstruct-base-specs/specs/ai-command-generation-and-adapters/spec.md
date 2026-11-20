# ai-command-generation-and-adapters Specification

## Purpose
Provide a unified mechanism for generating OpenSpec command artifacts and invocations across multiple AI/code assistant tools by defining tool-specific command adapters and a common registry-based interface.
Ensure that tools either use adapter-backed command files or skill-based invocations so that OpenSpec workflows can be driven consistently regardless of the tools’ native command formats.
Support OpenCode and other tools with concrete formatting rules that preserve their input contracts while inserting necessary argument placeholders for OpenSpec-generated commands.

## ADDED Requirements

### Requirement: Adapter-based command invocation resolution
The system SHALL resolve how a tool spells its OpenSpec commands by looking up the tool’s adapter in CommandAdapterRegistry and, if present, deriving a CommandInvocation via getInvocationForAdapter, otherwise returning undefined.

#### Scenario: Adapter-backed tool invocation is resolved
- **WHEN** resolveCommandInvocation is called with a toolId that has a registered adapter in CommandAdapterRegistry.
- **THEN** the function returns a CommandInvocation derived from the adapter, describing how the tool spells its OpenSpec commands.

#### Scenario: Non-adapter tool has no invocation
- **WHEN** resolveCommandInvocation is called with a toolId that is not present in CommandAdapterRegistry.
- **THEN** the function returns undefined, indicating the tool has no command names to spell via adapters.

_Evidence: src/core/command-surface.ts, src/core/command-generation/index.ts_

### Requirement: Command surface capability classification
The system SHALL classify a tool’s command surface capability as 'adapter-backed' when CommandAdapterRegistry has the toolId, as 'skills-invocable' for specific tools such as 'codex' and 'warp' without adapters, and as 'none' otherwise.

#### Scenario: Adapter-backed tool capability
- **WHEN** resolveCommandSurfaceCapability is called with a toolId that is present in CommandAdapterRegistry.
- **THEN** resolveCommandSurfaceCapability returns 'adapter-backed' for that tool.

#### Scenario: Skill-only tool capability
- **WHEN** resolveCommandSurfaceCapability is called with toolId equal to 'codex' or 'warp' and no adapter exists for it.
- **THEN** resolveCommandSurfaceCapability returns 'skills-invocable' for that tool.

_Evidence: src/core/command-surface.ts_

### Requirement: Central re-export of tool command adapters
The adapters index module SHALL re-export all supported tool command adapters so that they can be accessed and registered via a single central entry point.

#### Scenario: Importing adapters from index
- **WHEN** another module imports tool command adapters from 'src/core/command-generation/adapters/index.ts'.
- **THEN** the consumer obtains the named adapters (e.g., amazonQAdapter, claudeAdapter, opencodeAdapter) from the index module rather than individual files.

#### Scenario: Extending adapter set
- **WHEN** a new adapter file is created and its adapter symbol is re-exported from 'adapters/index.ts'.
- **THEN** adding a new adapter export makes it available through the centralized index for registry registration or other uses.

_Evidence: src/core/command-generation/adapters/index.ts_

### Requirement: OpenCode command file path convention
The OpenCode adapter SHALL derive command file paths under '.opencode/commands' with filenames following the pattern 'opsx-<commandId>.md' using path.join for portability.

#### Scenario: Deriving OpenCode command file path
- **WHEN** opencodeAdapter.getFilePath is called with a specific commandId string.
- **THEN** getFilePath returns a path of the form '.opencode/commands/opsx-<commandId>.md' using the OS-specific path separator.

#### Scenario: Command file directory structure
- **WHEN** OpenSpec infrastructure writes OpenCode command files using the path provided by opencodeAdapter.getFilePath.
- **THEN** command files are expected under the '.opencode/commands' directory following this naming convention.

_Evidence: src/core/command-generation/adapters/opencode.ts_

### Requirement: OpenCode frontmatter formatting and argument injection
The OpenCode adapter SHALL format command files with a YAML frontmatter 'description' field using escapeYamlValue and SHALL inject a '**Provided arguments**: $ARGUMENTS' line after the input block in the body unless the body already contains argument placeholders or explicitly states that no input is required.

#### Scenario: Formatting OpenCode command with argument injection
- **WHEN** opencodeAdapter.formatFile is called with CommandContent whose body includes an '**Input**:' block and no existing argument placeholder or 'None required' marker.
- **THEN** the formatted file contains YAML frontmatter with an escaped description and a body in which '**Provided arguments**: $ARGUMENTS' is appended after the '**Input**:' block.

#### Scenario: Preserving bodies with existing placeholders or no-input markers
- **WHEN** opencodeAdapter.formatFile is called with CommandContent whose body already contains '$ARGUMENTS', a numbered argument placeholder, or an '**Input**: None required' line.
- **THEN** the formatted file body is left unchanged apart from frontmatter, without adding a '**Provided arguments**' line.

_Evidence: src/core/command-generation/adapters/opencode.ts_
