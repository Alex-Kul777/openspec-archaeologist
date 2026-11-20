# cli-and-commands Specification

## Purpose
Provide a command-line interface for managing OpenSpec projects, exposing user-facing commands through a single entrypoint. Coordinate parsing of CLI arguments and delegation to per-command handlers implemented in TypeScript.

## ADDED Requirements

### Requirement: Single CLI entrypoint for OpenSpec commands
The OpenSpec CLI SHALL expose a single top-level entrypoint that accepts subcommands as documented and routes them to their respective handlers.

#### Scenario: Invoking the CLI without subcommands
- **WHEN** a user invokes the openspec binary with no subcommand and with standard help flags (such as --help as documented).
- **THEN** the CLI SHALL display general usage information for the openspec tool and exit with a non-error status.

#### Scenario: Invoking a documented subcommand
- **WHEN** a user runs the openspec binary with a subcommand name that is described in the CLI documentation.
- **THEN** the CLI SHALL route execution to the corresponding command handler so that the subcommand’s documented behavior is performed.

_Evidence: src/cli/index.ts, docs/cli.md, docs-lab/reference/cli.md_

### Requirement: Per-command handler modules
Each supported CLI subcommand (such as config, context, doctor, schema, spec, store, and workset) SHALL have its behavior implemented in a dedicated command module under src/cli/commands that the CLI entrypoint calls into.

#### Scenario: Executing a configuration-related command
- **WHEN** a user runs the openspec CLI with arguments that select the config subcommand.
- **THEN** the CLI SHALL delegate execution to the implementation exported from the corresponding config command module.

#### Scenario: Executing a schema-related command
- **WHEN** a user runs the openspec CLI with arguments that select the schema subcommand.
- **THEN** the CLI SHALL delegate execution to the implementation exported from the corresponding schema command module.

_Evidence: src/cli/index.ts, src/cli/commands/config.ts, src/cli/commands/context.ts, src/cli/commands/doctor.ts, src/cli/commands/schema.ts, src/cli/commands/spec.ts, src/cli/commands/store.ts, src/cli/commands/workset.ts_

### Requirement: Shared command helper utilities
Command implementation modules under src/commands SHALL rely on shared helper utilities (such as shared-gather and shared-output) for common behaviors like input gathering and output formatting to maintain consistency across commands.

#### Scenario: Producing human-readable output
- **WHEN** a command needs to render structured data or messages to the terminal.
- **THEN** the command implementation SHALL use the shared output helper to format and emit results consistently with other commands.

#### Scenario: Gathering contextual input
- **WHEN** a command requires additional input or project context beyond the raw CLI flags.
- **THEN** the command implementation SHALL use the shared gather helper to collect any required context or arguments from the user or environment in a standardized way.

_Evidence: src/cli/index.ts, src/commands/config.ts, src/commands/context.ts, src/commands/doctor.ts, src/commands/schema.ts, src/commands/spec.ts, src/commands/store.ts, src/commands/change.ts, src/commands/completion.ts, src/commands/feedback.ts, src/commands/install-standalone.ts, src/commands/shared-gather.ts, src/commands/shared-output.ts, src/commands/show.ts, src/commands/validate.ts_

### Requirement: Documented options and flags per command
For each CLI command described in the CLI documentation, the corresponding handler module SHALL define options and flags that align with the documented usage and semantics.

#### Scenario: Using documented options for a command
- **WHEN** a user specifies options or flags on a subcommand that are listed in the CLI reference documentation.
- **THEN** the command implementation SHALL interpret those options in a manner consistent with their description in the documentation.

#### Scenario: Requesting help for a specific command
- **WHEN** a user requests help for a subcommand using the documented help mechanism (such as a --help flag).
- **THEN** the CLI SHALL display help content that reflects the command’s available options and usage as defined by its handler module and documentation.

_Evidence: docs/cli.md, docs-lab/reference/cli.md, src/cli/commands/*.ts, src/commands/*.ts_

### Requirement: Published binary delegating to TypeScript entrypoint
The published openspec binary (bin/openspec.js) SHALL invoke the compiled form of the TypeScript CLI entrypoint (originating from src/cli/index.ts via src/index.ts) so that end users can access CLI functionality without running Node.js manually.

#### Scenario: Running the installed openspec binary
- **WHEN** a user runs the openspec executable installed from the project or package manager.
- **THEN** the binary SHALL delegate to the compiled JavaScript produced from the TypeScript entrypoint so that the documented CLI commands are available.

#### Scenario: Building the CLI from sources
- **WHEN** the project is built according to its documented build process.
- **THEN** the build output SHALL produce an executable entry that is functionally equivalent to invoking the TypeScript CLI entrypoint via Node.js.

_Evidence: docs/cli.md, docs-lab/reference/cli.md, bin/openspec.js, src/index.ts, src/cli/index.ts_
