# store-and-configuration Specification

## Purpose
Provide a persistent store abstraction and root-selection mechanism for OpenSpec data (specs, changes, artifacts) that is independent of any particular filesystem layout.
Expose CLI-level configuration for creating and registering stores (via `store setup`) and for selecting stores when running normal commands.
Ensure that commands which operate on OpenSpec projects (including view-like dashboards) consistently resolve the correct store root based on registry configuration and project pointers.

## ADDED Requirements

### Requirement: Store-aware root resolution for normal commands
Normal commands SHALL resolve an OpenSpec root by consulting registered store entries and metadata helpers, using a nearest `openspec/` ancestor, a global `defaultStore` fallback, or raising a StoreError with documented diagnostic codes when resolution fails.

#### Scenario: Selecting a registered store by id
- **WHEN** a normal command is invoked with a `--store <id>` option and the root-selection logic executes.
- **THEN** the resolver SHALL either return the registered store’s root via the backend registry or throw a StoreError with a store-related diagnostic code such as `invalid_store_id` or `unknown_store`.

#### Scenario: Fallback to default store when no local root
- **WHEN** a normal command is executed without `--store` and there is no ancestor directory containing `openspec/`.
- **THEN** the resolver SHALL either use a configured `defaultStore` as the root or report a StoreError indicating there is `no_root_with_registered_stores` or `no_openspec_root`.

_Evidence: src/core/root-selection.ts, src/core/store/foundation.ts, src/core/store/registry.ts, src/core/store/errors.ts_

### Requirement: Avoid treating the home directory as a phantom OpenSpec root
The root-selection logic SHALL avoid classifying the user’s home directory as an OpenSpec root in cases where a store id like `specs` or `changes` resides under `~/openspec/<id>`, ensuring commands operate within the intended store root.

#### Scenario: Store under ~/openspec/specs or ~/openspec/changes
- **WHEN** a store is created with id `specs` or `changes` at a path under `~/openspec/<id>` and subsequent commands run in a subdirectory of the home tree.
- **THEN** root-selection SHALL not treat `$HOME` itself as the OpenSpec root, and commands SHALL continue to consult the store registry and default store logic instead of landing changes outside the store.

#### Scenario: Normal root search in home subtree
- **WHEN** a normal command is executed somewhere under the user’s home directory without an explicit `--store` flag.
- **THEN** the resolver SHALL select the nearest ancestor containing an `openspec/` directory, or fall back to store registry/default store behavior, rather than assuming the home directory is the root.

_Evidence: src/core/root-selection.ts, test/commands/store-phantom-root.test.ts_

### Requirement: Consistent store resolution for view-like commands
View-like commands SHALL use the same store-aware root-selection mechanism as list and status, including support for project configurations that point to external stores and shared cwd-based fallback behavior.

#### Scenario: Project pointing at external store
- **WHEN** a project’s `openspec/config.yaml` points at a registered store and a view-like command is invoked from that project directory.
- **THEN** the view command’s root-selection SHALL resolve the external store root so that the rendered dashboard reflects the store’s contents rather than an empty view.

#### Scenario: CWD fallback shared with list/status
- **WHEN** a view-like command is executed in a directory without an explicit store flag but with standard root-selection behavior available.
- **THEN** view-like commands SHALL use the same cwd-based fallback behavior as list/status, selecting either the nearest `openspec/` ancestor or an appropriate store fallback.

_Evidence: src/core/root-selection.ts, test/cli-e2e/view-store-resolution.test.ts_

### Requirement: CLI exposure of store setup capabilities
The CLI command registry SHALL define a `store` command with a `setup` subcommand that includes an optional `id` positional and store-related flags, and SHALL expose a `--store` flag on the `change` command to allow store targeting.

#### Scenario: Creating or registering a local store
- **WHEN** generating or consuming command metadata for the `store setup` subcommand in CLI tooling such as shell completions or help.
- **THEN** the CLI completion registry SHALL treat the `id` positional as optional and offer `--path`, `--init-git`, and `--no-init-git` flags as part of the `store setup` command definition.

#### Scenario: Targeting a store in change creation
- **WHEN** building or querying the command definition for the `change` command in the completion registry.
- **THEN** the CLI registry SHALL expose a `--store` flag on the `change` command so that change creation can be associated with a specific registered store.

_Evidence: src/core/completions/command-registry.ts_

### Requirement: Configuration and schema references tied to store-backed workflows
Documentation under docs-lab for configuration and schemas SHALL acknowledge and describe that project configuration and workflow schemas operate within a store-backed environment where root selection and store ownership matter.

#### Scenario: Referencing configuration docs from store behavior
- **WHEN** authors or tools consult docs-lab configuration references to understand how stores and roots are configured.
- **THEN** configuration documentation SHALL describe how project-level config (such as `openspec/config.yaml`) interacts with store selection, consistent with the existence of external store pointers used by root-selection.

#### Scenario: Referencing schema docs from store-backed workflows
- **WHEN** users read docs-lab schema references in the context of workflows that rely on a backing store.
- **THEN** schema documentation SHALL reflect that workflows and artifacts may be owned or influenced by a registered store, aligning schema usage with the store abstraction.

_Evidence: docs-lab/reference/configuration/index.md, docs-lab/reference/schemas/index.md, src/core/root-selection.ts_
