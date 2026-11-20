# mcp-integration Specification

## Purpose
Provide an MCP server integration for the SDD Trainer that allows MCP clients to drive training sessions over stdio and Streamable HTTP within the same process. Reuse the existing trainer components (LLM, memory/checkpoints, graph and tools) while ensuring MCP protocol streams are clean and transport security is correctly configured for local usage.

## ADDED Requirements

### Requirement: Stdio MCP server entry point
The MCP stdio entry point `python -m sdd_trainer.mcp` SHALL check `GigaChatConfig.is_configured()`, emit configuration diagnostics to stderr and exit with code 1 when not configured, and otherwise construct `MemoryManager` and `LLMManager`, create the MCP server via `create_server` and run it over the stdio transport using `server.run("stdio")` while keeping stdout reserved for the MCP protocol stream.

#### Scenario: Missing GigaChat key aborts MCP server startup
- **WHEN** `python -m sdd_trainer.mcp` is invoked and `GigaChatConfig.is_configured()` returns False because `GIGACHAT_KEY` is not set in the environment
- **THEN** the MCP server process SHALL exit with status code 1 after printing a configuration hint to stderr, and no MCP protocol stream SHALL be emitted on stdout.

#### Scenario: Configured environment starts stdio MCP server
- **WHEN** `python -m sdd_trainer.mcp` is invoked and `GigaChatConfig.is_configured()` returns True with a valid `GIGACHAT_KEY`
- **THEN** the process SHALL instantiate `MemoryManager` and `LLMManager`, call `create_server(llm, checkpointer=memory.get_checkpointer())`, and invoke `server.run("stdio")` so that MCP clients can communicate with the trainer over stdio.

_Evidence: src/sdd_trainer/mcp/__main__.py, src/sdd_trainer/mcp/__init__.py_

### Requirement: Single-process FastAPI and MCP HTTP integration
The FastAPI application serving the SDD Trainer SHALL mount the MCP server's `streamable_http_app()` at `/mcp` so that the Streamable HTTP MCP endpoint is available as `POST /mcp/` with `/mcp` redirecting to `/mcp/`, and both REST and MCP protocols SHALL share the same graph, checkpointer, and LLM within a single process.

#### Scenario: Mounted MCP HTTP endpoint path behavior
- **WHEN** the FastAPI application mounts the MCP server's `streamable_http_app()` at the `/mcp` path as described in `sdd_trainer.app`
- **THEN** the resulting MCP Streamable HTTP endpoint SHALL be accessible as `POST /mcp/` on the FastAPI app, with bare `/mcp` performing a 307 redirect to `/mcp/` in accordance with standard trailing-slash behavior expected by Streamable HTTP clients.

#### Scenario: Shared trainer components across REST and MCP
- **WHEN** both the REST API and the MCP Streamable HTTP server are started within the same FastAPI application process
- **THEN** the MCP HTTP endpoint SHALL use the same underlying graph, checkpointer and LLM instances as the REST API within that FastAPI process, avoiding separate services or duplicated state.

_Evidence: src/sdd_trainer/app.py_

### Requirement: Streamable HTTP session manager lifespan handling
The FastAPI application integrating the MCP Streamable HTTP endpoint SHALL adopt the mounted MCP app's lifespan context to ensure that the MCP session manager is started and stopped correctly, compensating for Starlette not executing mounted sub-app lifespans by default.

#### Scenario: Lifespan under uvicorn or TestClient
- **WHEN** the FastAPI app is run under uvicorn or inside a FastAPI/Starlette `TestClient` context
- **THEN** the application SHALL adopt the mounted MCP app's lifespan context so that the Streamable HTTP session manager is started when the server begins handling requests and stopped when the application shuts down.

#### Scenario: No independent sub-app lifespan execution
- **WHEN** the MCP `streamable_http_app()` is mounted as a sub-application on the FastAPI app
- **THEN** the MCP session manager SHALL not rely on Starlette automatically running the sub-app lifespans, instead depending on the parent FastAPI app's adopted lifespan to manage MCP session lifecycle.

_Evidence: src/sdd_trainer/app.py_

### Requirement: Transport security configuration for local MCP HTTP access
The MCP Streamable HTTP server integration SHALL configure the MCP SDK's `transport_security` allowlist so that localhost access to the trainer is permitted for local MCP clients while DNS-rebinding protection remains enabled for other hosts.

#### Scenario: Localhost connections from MCP clients
- **WHEN** an MCP client initiates a Streamable HTTP session against the trainer using a localhost URL as documented in ADR-001 notes
- **THEN** the MCP server's Streamable HTTP transport configuration SHALL allow requests from localhost so that MCP clients like OpenClaw can successfully connect to `http://localhost:<port>` without being blocked by DNS-rebinding protection.

#### Scenario: Protection against non-allowed hosts
- **WHEN** HTTP MCP requests are made to the trainer from non-localhost hosts that are not included in the configured allowlist
- **THEN** the underlying MCP SDK's DNS-rebinding protection SHALL remain enabled, with the allowlist configured to accept localhost while continuing to reject hosts not explicitly allowed.

_Evidence: src/sdd_trainer/app.py_

### Requirement: Reuse of existing trainer state in MCP tools
The MCP server created by `create_server` SHALL act as a thin wrapper over the existing trainer graph, tools, and memory, exposing session tools like `start_session`, `answer_calibration`, and `answer_clarification` that advance the checkpointed graph one step per call and persist state via the existing `SqliteSaver` across both stdio and Streamable HTTP transports.

#### Scenario: Session tools over stdio
- **WHEN** an MCP client (such as Claude Desktop or Cline) connects over stdio to `python -m sdd_trainer.mcp` and invokes the documented session tools
- **THEN** the MCP stdio server SHALL expose session tools (`start_session`, `answer_calibration`, `answer_clarification`) that operate over the existing graph, tools, and memory, advancing the checkpointed graph one step per call with session state persisted via the existing `SqliteSaver`.

#### Scenario: Shared checkpointer between HTTP and stdio MCP
- **WHEN** the MCP server is instantiated via `create_server` in both the stdio entry point and the FastAPI application and clients interact with session tools over either transport
- **THEN** both the stdio and HTTP MCP servers SHALL use the same underlying checkpointer and graph state as the main trainer, ensuring that session progress and questions are consistent across transports.

_Evidence: src/sdd_trainer/mcp/__init__.py, src/sdd_trainer/app.py_
