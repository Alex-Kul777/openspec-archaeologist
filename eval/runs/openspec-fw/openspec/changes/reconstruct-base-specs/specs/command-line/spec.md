# command-line Specification

## Purpose
Provide the CLI entrypoint and command wiring: parse argv, expose subcommands and flags, allow passthrough of unknown options where intended, emit deprecation guidance for noun-based commands, and generate shell completion helpers.

## ADDED Requirements

### Requirement: CLI entrypoint argument parsing
The CLI SHALL expose a runCli(argv) entrypoint that calls program.parse(argv) to parse command-line arguments.

#### Scenario: runCli parses argv
- **WHEN** runCli is called with an argv array
- **THEN** program.parse(argv) is invoked to drive Commander.js parsing and action dispatch

_Evidence: src/cli/index.ts: export function runCli(argv = process.argv) { program.parse(argv); }, src/cli/index.ts: export { program };_

### Requirement: Published binary invokes built CLI
The published binary SHALL import the built CLI entrypoint (dist/cli/index.js) and call runCli() to start the CLI.

#### Scenario: Binary starts CLI
- **WHEN** the top-level bin/openspec.js is executed as the program entry
- **THEN** runCli() is invoked and the CLI begins parsing and dispatching

_Evidence: bin/openspec.js: import { runCli } from '../dist/cli/index.js';, bin/openspec.js: runCli();_

### Requirement: Deprecation hook for noun commands
Noun-based commands (e.g., the 'spec' command) SHALL attach a preAction hook that emits a deprecation warning to stderr.

#### Scenario: Spec noun command warns
- **WHEN** any `openspec spec ...` subcommand is invoked (preAction hook fires)
- **THEN** a deprecation warning is written to stderr before the command action runs

_Evidence: src/cli/commands/spec.ts: specCommand.hook('preAction', () => { console.error('Warning: The "openspec spec ..." commands are deprecated. Prefer verb-first commands ...'); });, src/cli/commands/spec.ts: const specCommand = rootProgram.command('spec').description('Manage and view OpenSpec specifications');_

### Requirement: Show command allows passthrough
The top-level 'show' command SHALL be configured to allow unknown options to pass through to the underlying implementation and SHALL explicitly add a hidden --store-path option to avoid silent swallowing.

#### Scenario: Allow unknown flags
- **WHEN** the top-level 'show' command is executed with flags not explicitly defined on the parent command
- **THEN** unknown options are not rejected by Commander and are available to the underlying action implementation

#### Scenario: Hidden option prevents silent swallow
- **WHEN** hiddenStorePathOption() is added to the 'show' command
- **THEN** an explicitly added hidden option prevents Commander from silently swallowing similarly named options

_Evidence: src/cli/index.ts: .addOption(hiddenStorePathOption()), src/cli/index.ts: .allowUnknownOption(true), src/cli/index.ts: .action(async (itemName?: string, options?: { json?: boolean; type?: string; noInteractive?: boolean; [k: string]: any }) => { ... });, src/cli/index.ts: program.command('show [item-name]').description('Show a change or spec').option('--json', 'Output as JSON')_

### Requirement: Shell completion generation
Completion generators SHALL produce shell-specific completion scripts by iterating CommandDefinition metadata (flags, subcommands, positionals) and emitting per-shell function/case logic.

#### Scenario: Zsh subcommand functions
- **WHEN** generating zsh completions for a CommandDefinition with subcommands
- **THEN** a per-subcommand zsh completion function is emitted that calls the sanitised function name

#### Scenario: Bash command cases include flags and subcommands
- **WHEN** generating bash completions from CommandDefinition metadata
- **THEN** bash completion code emits a top-level command list and per-command case blocks that suggest flags and subcommands

_Evidence: src/core/completions/types.ts: export interface CommandDefinition { name: string; description: string; flags: FlagDefinition[]; subcommands?: CommandDefinition[]; acceptsPositional?: boolean; positionalType?: PositionalType; positionals?: PositionalDefinition[]; }, src/core/completions/generators/zsh-generator.ts: for (const subcmd of cmd.subcommands) { lines.push(`        ${subcmd.name})`); lines.push(`          _openspec_${this.sanitizeFunctionName(cmd.name)}_${this.sanitizeFunctionName(subcmd.name)}`); }, src/core/completions/generators/zsh-generator.ts: if (cmd.subcommands) { for (const subcmd of cmd.subcommands) { lines.push(''); lines.push(...this.generateSubcommandFunction(cmd.name, subcmd)); } }, src/core/completions/generators/bash-generator.ts: if [[ $cword -eq 1 ]]; then local commands="${commandList}"; ... case "$cmd" in ${commandCases} esac_
