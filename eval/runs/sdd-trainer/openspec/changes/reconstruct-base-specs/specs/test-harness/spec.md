# test-harness Specification

## Purpose
The test-harness domain validates configuration, LLM/MCP integration, and system behavior through unit and integration tests, and wires these checks into CI with coverage settings. It ensures live GigaChat and MCP interactions are exercised when secrets are present while enabling fast, isolated unit testing without network access.

## ADDED Requirements

### Requirement: GigaChat configuration defaults and env-based API key
The test harness SHALL verify that GigaChatConfig exposes the expected default base_url and model identifiers and that its api_key is derived from the GIGACHAT_KEY environment variable rather than being hardcoded.

#### Scenario: Default base URL and model IDs
- **WHEN** GigaChatConfig is instantiated without arguments in a unit test context
- **THEN** default instances of GigaChatConfig have the expected base_url, model, and fallback_model values.

#### Scenario: API key comes from environment
- **WHEN** the unit test modifies the GIGACHAT_KEY environment variable via monkeypatch and instantiates GigaChatConfig
- **THEN** GigaChatConfig.api_key reflects the current GIGACHAT_KEY environment variable and is empty when the variable is unset.

_Evidence: tests/unit/test_config.py_

### Requirement: Configuration is_configured semantics
The test harness SHALL assert that GigaChatConfig.is_configured() returns False for an empty api_key and True for a non-empty api_key.

#### Scenario: Empty key is not configured
- **WHEN** GigaChatConfig is instantiated with api_key="" in a unit test
- **THEN** is_configured() returns False for an empty api_key.

#### Scenario: Non-empty key is configured
- **WHEN** GigaChatConfig is instantiated with a non-empty api_key such as "test-key" in a unit test
- **THEN** is_configured() returns True.

_Evidence: tests/unit/test_config.py_

### Requirement: Live GigaChat integration via LLMManager
The test harness SHALL provide an integration test that exercises the live GigaChat API through LLMManager configured with GigaChatConfig, conditionally skipping execution when GIGACHAT_KEY is not set.

#### Scenario: Skip when GIGACHAT_KEY is missing
- **WHEN** tests/integration/test_gigachat_live.py runs and the GIGACHAT_KEY environment variable is absent
- **THEN** the integration test is marked as skipped with the reason indicating GIGACHAT_KEY is not set.

#### Scenario: Assess knowledgeable answer via live API
- **WHEN** test_assessment_structured_output_live executes with GIGACHAT_KEY set and uses LLMManager to assess KNOWLEDGEABLE_ANSWER
- **THEN** the live GigaChat endpoint is called through LLMManager configured with GigaChatConfig and returns a valid Assessment object.

_Evidence: tests/integration/test_gigachat_live.py, tests/unit/test_config.py_

### Requirement: MCP server unit testing over in-memory transport
The test harness SHALL unit-test the MCP server using the MCP SDK's in-memory transport and a fake OpenAI-compatible client so that tool calls exercise the full server stack without external network dependencies.

#### Scenario: Server created with fake OpenAI client
- **WHEN** create_server is invoked in tests/unit/test_mcp_server.py with LLMManager wired to a fake OpenAI-like client and the MCP SDK's in-memory transport is used
- **THEN** tool calls traverse FastMCP dispatch, the step engine, graph execution, checkpointer, and payload handling without real network I/O.

#### Scenario: MCP protocol exercised in memory
- **WHEN** create_connected_server_and_client_session is used in the unit tests to connect the server and client session
- **THEN** MCP tool invocations are carried over the SDK's in-memory transport to validate protocol handling.

_Evidence: tests/unit/test_mcp_server.py_

### Requirement: MCP stdio integration and environment-based skipping
The test harness SHALL include integration tests that spawn the real MCP server subprocess over stdio via the MCP SDK client, with conditional skipping based on required environment variables to avoid unintended live failures in unsupported environments.

#### Scenario: Skip live MCP tests when secrets are missing
- **WHEN** tests/integration/test_mcp_live.py is run without required environment variables such as GIGACHAT_KEY or TAVILY_API_KEY
- **THEN** the live MCP integration tests are marked as skipped instead of failing.

#### Scenario: Spawn MCP server over stdio
- **WHEN** the integration test starts the MCP server using "python -m sdd_trainer.mcp" with appropriate secrets configured
- **THEN** the test uses stdio_client and StdioServerParameters to drive an end-to-end MCP session and tools against the real server subprocess.

_Evidence: tests/integration/test_mcp_live.py_
