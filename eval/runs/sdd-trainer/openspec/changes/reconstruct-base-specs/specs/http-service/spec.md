# http-service Specification

## Purpose
Provide a FastAPI-based HTTP interface that exposes the trainer’s functionality over REST and Server-Sent Events (SSE) in a single process, while also mounting the MCP Streamable HTTP endpoint at `/mcp`. Support human-in-the-loop quiz workflows and local development/usage via a simple entrypoint script.

## ADDED Requirements

### Requirement: Single-process FastAPI app with REST, SSE, and MCP
The HTTP service SHALL run REST, SSE, and the MCP Streamable HTTP endpoint together within a single FastAPI process, with the MCP app mounted at `/mcp`.

#### Scenario: Run HTTP server via module entrypoint
- **WHEN** `python -m sdd_trainer.app` is executed.
- **THEN** the same FastAPI process SHALL serve REST, SSE, and the MCP endpoint at `/mcp` as part of one application.

#### Scenario: Run HTTP server via root shim
- **WHEN** `python app.py` is executed in the repository root.
- **THEN** the `main` function from `sdd_trainer.app` SHALL start a FastAPI server that exposes REST, SSE, and the mounted MCP endpoint in one process.

_Evidence: src/sdd_trainer/app.py, app.py_

### Requirement: Shared graph, checkpointer, and LLM across HTTP and MCP
The HTTP service SHALL share the same conversation graph, checkpointer, and LLM instance between its REST/SSE endpoints and the mounted MCP Streamable HTTP endpoint.

#### Scenario: Create app for unit testing
- **WHEN** `_app(...)` in `tests/unit/test_http_app.py` calls `create_app(...)` with a fake LLM, in-memory saver, and temporary training-state store.
- **THEN** the resulting FastAPI application SHALL use the provided `LLMManager`, `checkpointer`, and `TrainingStateStore` for all HTTP interactions.

#### Scenario: Serve MCP streamable HTTP endpoint
- **WHEN** the FastAPI application created in `sdd_trainer.app` mounts `FastMCP.streamable_http_app()` at `/mcp`.
- **THEN** the mounted MCP Streamable HTTP endpoint at `/mcp` SHALL operate over the same underlying graph, checkpointer, and LLM as the REST and SSE endpoints.

_Evidence: src/sdd_trainer/app.py, tests/unit/test_http_app.py_

### Requirement: Configurable training state store for HTTP app
The HTTP service SHALL use a configurable `TrainingStateStore` path so that training state persistence can be redirected (e.g., to a temporary file in tests) instead of always using the repository’s runtime `data/training-state.json`.

#### Scenario: Unit tests use temporary training-state file
- **WHEN** `_app(...)` in tests constructs a `TrainingStateStore` pointing at a `tempfile.mkdtemp()` directory.
- **THEN** the created FastAPI app SHALL persist training state to the temporary `training-state.json` file instead of the production `data/training-state.json` path.

#### Scenario: Runtime uses configured store path
- **WHEN** `create_app(...)` is invoked with a specific `TrainingStateStore` instance in production or testing.
- **THEN** the HTTP service SHALL read and write training state using the path configured in the `TrainingStateStore` passed to `create_app(...)`.

_Evidence: tests/unit/test_http_app.py_

### Requirement: Fake LLM and dependency seams for testing
The HTTP service’s FastAPI app factory (`create_app`) SHALL support injection of a fake LLM, checkpointer, training-state store, and optional `docs_search`/`repo_analyzer` seams to enable unit testing without external dependencies.

#### Scenario: Inject fake LLM replies
- **WHEN** `_app(replies=...)` is called in unit tests with a list of canned replies.
- **THEN** the FastAPI app returned by `_app(...)` SHALL generate responses based on the sequence of replies provided to `FakeOpenAI`, without performing any real network calls.

#### Scenario: Override docs search and repo analyzer
- **WHEN** `_app(...)` is invoked with `docs_search` or `repo_analyzer` provided via the `seams` keyword arguments.
- **THEN** the HTTP app SHALL use the injected `docs_search` and `repo_analyzer` implementations instead of its defaults for the duration of the test.

_Evidence: tests/unit/test_http_app.py_

### Requirement: Mounted MCP app lifespan integration and transport security
The HTTP service SHALL integrate the mounted MCP app’s lifespan into the main FastAPI lifespan and configure MCP transport security to permit localhost access while preserving DNS rebinding protection.

#### Scenario: Start app under uvicorn or TestClient
- **WHEN** the combined FastAPI app (REST + SSE + mounted MCP) is run under uvicorn or within a FastAPI `TestClient` context.
- **THEN** the FastAPI application’s lifespan context SHALL start and stop the MCP Streamable HTTP session manager even though Starlette does not run mounted sub-app lifespans by default.

#### Scenario: Localhost transport security configuration
- **WHEN** the MCP streamable HTTP app factory configures `transport_security` for a trainer running as a local service reachable at `http://localhost:<port>`.
- **THEN** the MCP Streamable HTTP app SHALL be configured with transport security that allows localhost connections while retaining DNS rebinding protection.

_Evidence: src/sdd_trainer/app.py_
