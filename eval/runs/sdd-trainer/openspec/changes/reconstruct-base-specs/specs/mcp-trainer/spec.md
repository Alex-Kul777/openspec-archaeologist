# mcp-trainer Specification

## Purpose
Provide an in-process MCP (Streamable HTTP) server that exposes the trainer session tools over the MCP protocol and a stdio CLI entrypoint to run it. Integrate the Streamable HTTP app into the main FastAPI process at /mcp so MCP clients can connect locally.

## ADDED Requirements

### Requirement: exported-factory
The package SHALL export SERVER_NAME and create_server for use by external code.

#### Scenario: Import exposes API
- **WHEN** the package sdd_trainer.mcp is imported
- **THEN** the names create_server and SERVER_NAME are available to callers

_Evidence: src/sdd_trainer/mcp/__init__.py_

### Requirement: stdio-entrypoint-wires-components
The stdio CLI entrypoint SHALL wire a configured LLMManager and MemoryManager checkpointer and SHALL run the MCP server over the stdio transport.

#### Scenario: Unconfigured credentials
- **WHEN** GigaChatConfig().is_configured() returns False
- **THEN** main() prints a human message to stderr and exits with a non-zero status

#### Scenario: Configured run
- **WHEN** GigaChatConfig().is_configured() returns True
- **THEN** the MCP server's run('stdio') method is invoked and the MemoryManager is closed on exit

_Evidence: src/sdd_trainer/mcp/__main__.py_

### Requirement: stdout-protocol-stderr-diagnostics
The MCP server package SHALL reserve stdout for the MCP protocol and SHALL emit diagnostics to stderr/logging instead of printing to stdout.

#### Scenario: Startup diagnostic to stderr
- **WHEN** the CLI detects missing configuration
- **THEN** the startup diagnostic is written to stderr

#### Scenario: Protocol stdout preserved
- **WHEN** the MCP server is running
- **THEN** diagnostic output SHALL not be printed to stdout (protocol stream remains clean)

_Evidence: src/sdd_trainer/mcp/server.py, src/sdd_trainer/mcp/__main__.py_

### Requirement: streamable-http-mounted
The FastMCP Streamable HTTP app SHALL be mounted at /mcp on the FastAPI application so that the MCP initialize handshake travels the mounted path.

#### Scenario: Mount presence
- **WHEN** the application is constructed for tests or runtime
- **THEN** a Mount route for the Streamable HTTP app is present on the FastAPI app

#### Scenario: Initialize handshake travels mount
- **WHEN** a TestClient (or uvicorn) runs the app lifespan with the mount in place
- **THEN** the Streamable HTTP initialize handshake travels the mounted /mcp path and the trainer announces its MCP server name

_Evidence: src/sdd_trainer/app.py, tests/unit/test_http_app.py_

### Requirement: session-tools-advance-one-step
Session tools SHALL advance the checkpointed graph by exactly one step per call and SHALL rely on the checkpoint as the authoritative session state.

#### Scenario: Tool advances graph
- **WHEN** a session tool is invoked with the student's answer
- **THEN** the server resumes from the checkpointer, advances the graph one step and returns events up to the next interrupt

#### Scenario: Stateless tools
- **WHEN** the server process restarts between tool invocations
- **THEN** a server restart between calls does not lose session state because the checkpoint is authoritative

_Evidence: src/sdd_trainer/mcp/server.py_
