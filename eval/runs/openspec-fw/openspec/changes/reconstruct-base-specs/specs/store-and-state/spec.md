# store-and-state Specification

## Purpose
Provide persistence and validation for store metadata and the store registry, atomic updates with file locking, and helpers to resolve and normalize git backend configurations for stores.

## ADDED Requirements

### Requirement: Read-metadata-missing-handling
The code SHALL return null rather than throwing when attempting to read store metadata and the underlying file read fails with a file-not-found (ENOENT) error.

#### Scenario: Missing metadata file
- **WHEN** the store metadata file does not exist (read raises ENOENT) THEN the read function returns null.
- **THEN** the call returns null.

_Evidence: src/core/store/foundation.ts:try/catch around readStoreMetadataState, src/core/store/foundation.ts:isFileNotFoundError_

### Requirement: Write-metadata-serialization
The code SHALL serialize store metadata using serializeStoreMetadataState and write it to the store metadata path via FileSystemUtils.writeFile when persisting metadata state.

#### Scenario: Write metadata
- **WHEN** writeStoreMetadataState is called with a StoreMetadataState THEN it SHALL serialize the state and write it to the metadata path.
- **THEN** the metadata is serialized and written to the store metadata path.

_Evidence: src/core/store/foundation.ts:writeStoreMetadataState, src/core/store/foundation.ts:serializeStoreMetadataState_

### Requirement: Resolve-and-validate-git-backend
The code SHALL validate and resolve git store backend inputs by enforcing a non-empty local path, resolving it to an absolute/canonical path that must exist, validating optional remote/branch are non-empty when present, and returning a normalized git backend config.

#### Scenario: Empty local path
- **WHEN** resolveGitStoreBackendConfig is called with an input whose localPath is an empty string THEN it SHALL throw an error stating the local path must not be empty.
- **THEN** the function throws an error indicating the local path must not be empty.

#### Scenario: Valid local path and optional fields
- **WHEN** resolveGitStoreBackendConfig is given a non-empty localPath that exists and optional non-empty remote/branch THEN it SHALL return an object with type 'git', a normalized local_path, and include remote/branch fields if present.
- **THEN** the function returns a git backend config with canonicalized local_path and optional remote/branch when provided.

_Evidence: src/core/store/foundation.ts:resolveGitStoreBackendConfig, src/core/store/foundation.ts:normalizeExistingPathForStorage_

### Requirement: Read-registry-file-or-null
The code SHALL return null when the registry file is absent and SHALL read-and-parse the registry file contents when the file exists.

#### Scenario: Registry file missing
- **WHEN** readStoreRegistryState is called and the registry file path does not exist as a file THEN it SHALL return null.
- **THEN** the registry read function returns null.

#### Scenario: Registry file present
- **WHEN** the registry file exists THEN readStoreRegistryState SHALL read its contents and parse them via parseStoreRegistryState.
- **THEN** the function parses and returns the registry state from the file.

_Evidence: src/core/store/foundation.ts:readStoreRegistryState, src/core/store/foundation.ts:parseStoreRegistryState_

### Requirement: Atomic-registry-update-with-lock
The code SHALL perform registry updates under a file lock: it SHALL acquire a lock on the registryPath.lock, read the current state, apply the updater, write the new state atomically, and always release the lock.

#### Scenario: Concurrent registry update
- **WHEN** updateStoreRegistryState is invoked THEN it SHALL acquire a file lock for the registry (registryPath.lock) before reading/updating and SHALL release the lock in a finally block; if the lock cannot be acquired the lock factory produces a store registry busy error.
- **THEN** acquireFileLock is used and a registry-busy error can be produced.

#### Scenario: Successful registry update
- **WHEN** the lock is acquired and the updater returns a next state THEN updateStoreRegistryState SHALL write the next state via writeStoreRegistryState (atomic write) and return it, then release the lock.
- **THEN** the updater result is written atomically and returned.

_Evidence: src/core/store/foundation.ts:updateStoreRegistryState, src/core/store/foundation.ts:writeStoreRegistryState, src/core/store/foundation.ts:storeRegistryLockError_
