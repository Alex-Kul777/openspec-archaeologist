# config-and-runtime Specification

## Purpose
Provide centralized configuration and runtime settings for SDD Trainer, including environment-based credentials, filesystem paths for runtime artifacts, and logging-related settings shared by console, HTTP, and MCP frontends. Ensure that environment variables from a project-level `.env` file are loaded early so that all configuration dataclasses can rely on them consistently.

## ADDED Requirements

### Requirement: Project root and .env loading
The configuration module SHALL compute a `PROJECT_ROOT` three levels above `src/sdd_trainer/config.py` and SHALL call `load_dotenv(PROJECT_ROOT / '.env')` so that environment variables from a root-level `.env` file are loaded before configuration dataclasses are instantiated.

#### Scenario: Env file present at project root
- **WHEN** the `.env` file exists at `PROJECT_ROOT / '.env'` when `src/sdd_trainer/config.py` is imported
- **THEN** environment variables from `.env` SHALL be available to subsequent `os.getenv` calls in config dataclasses.

#### Scenario: Env file absent at project root
- **WHEN** no `.env` file is present at `PROJECT_ROOT / '.env'` when `src/sdd_trainer/config.py` is imported
- **THEN** the configuration module SHALL still import successfully, with environment variables coming only from the process environment.

_Evidence: src/sdd_trainer/config.py_

### Requirement: Trainer runtime paths and thread id
Trainer-wide configuration SHALL provide default `Path`-based locations for `data_dir`, `prompts_dir`, `training_state_path`, and `checkpoint_path` under `PROJECT_ROOT`, and SHALL define a default `thread_id` string and `log_level` read from the `LOG_LEVEL` environment variable (defaulting to `"INFO"`).

#### Scenario: Default trainer runtime locations
- **WHEN** a TrainerConfig instance is created without overriding any of its default path fields
- **THEN** the trainer SHALL use `PROJECT_ROOT / 'data'` for runtime data, `PROJECT_ROOT / 'prompts'` for prompt skeletons, and `PROJECT_ROOT / 'data' / 'checkpoints.sqlite'` as the checkpoint database path.

#### Scenario: MCP server runtime checkpoint usage
- **WHEN** the MCP server is started via `python -m sdd_trainer.mcp` in the integration test environment
- **THEN** the MCP server SHALL rely on TrainerConfig defaults so that its SqliteSaver checkpoint database is located at `data/checkpoints.sqlite` under the project root during integration tests.

_Evidence: src/sdd_trainer/config.py, tests/integration/test_mcp_live.py_

### Requirement: Tavily API configuration and readiness check
The Tavily-related configuration dataclass SHALL read its `api_key` from the `TAVILY_API_KEY` environment variable (defaulting to an empty string), SHALL expose static defaults for `base_url`, `max_results`, and `timeout`, and SHALL provide an `is_configured()` method that returns `True` only when an API key is present.

#### Scenario: Tavily key configured
- **WHEN** a Tavily config dataclass instance is created and the `TAVILY_API_KEY` environment variable contains a non-empty value
- **THEN** the Tavily configuration SHALL report itself as configured and can be used by callers that require an active Tavily integration.

#### Scenario: Tavily key missing
- **WHEN** a Tavily config dataclass instance is created and `TAVILY_API_KEY` is absent or empty in the environment
- **THEN** the Tavily configuration SHALL report itself as not configured so that callers can gracefully skip Tavily-dependent features.

_Evidence: src/sdd_trainer/config.py_

### Requirement: GigaChat API key sourcing
The GigaChat-related configuration dataclass SHALL obtain its `api_key` from the `GIGACHAT_KEY` environment variable via `os.getenv` and the integration test harness SHALL gate live MCP tests on the presence of `GIGACHAT_KEY` in the environment.

#### Scenario: Live GigaChat integration tests
- **WHEN** the `GIGACHAT_KEY` environment variable is set and the integration tests marked with `requires_key` are executed
- **THEN** the MCP server and any GigaChat client configuration SHALL be able to access the API key via `os.getenv('GIGACHAT_KEY')` when a live test run is performed.

#### Scenario: GigaChat not configured
- **WHEN** the `GIGACHAT_KEY` environment variable is not set and integration tests apply the `requires_key` skip marker
- **THEN** test suites and runtime components SHALL detect that GigaChat is unavailable and skip or fail operations that require a valid key.

_Evidence: src/sdd_trainer/config.py, tests/integration/test_mcp_live.py_
