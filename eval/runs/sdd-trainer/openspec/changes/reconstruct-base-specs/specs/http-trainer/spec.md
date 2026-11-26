# http-trainer Specification

## Purpose
Provide a FastAPI-based HTTP server that exposes the trainer functionality over REST and the MCP Streamable HTTP protocol in a single process. The module implements the process entrypoint and wiring required to start the trainer (including configuration checks and manager initialization).

## ADDED Requirements

### Requirement: Entrypoint delegation
The top-level script (app.py) SHALL invoke sdd_trainer.app.main() when executed as a script.

#### Scenario: script invocation
- **WHEN** the package is started via python app.py
- **THEN** The top-level script invokes the application main function when run as a program.

_Evidence: app.py, src/sdd_trainer/app.py_

### Requirement: Mount Streamable HTTP (MCP) endpoint
The FastAPI application SHALL mount the FastMCP.streamable_http_app() at the /mcp path so the Streamable HTTP endpoint is served from the same process.

#### Scenario: mounted endpoint availability
- **WHEN** the FastAPI application is started
- **THEN** The Streamable HTTP protocol endpoint is served under the mounted path.

#### Scenario: trailing slash behaviour
- **WHEN** a client requests the mounted /mcp path without a trailing slash
- **THEN** Clients accessing the mount base path without a trailing slash receive the standard redirect to the route with trailing slash (the Streamable HTTP client follows this behaviour).

_Evidence: src/sdd_trainer/app.py, tests/unit/test_http_app.py_

### Requirement: REST endpoints mirroring MCP semantics
The application SHALL expose REST endpoints POST /sessions/{student}/start, POST /sessions/{student}/answer and GET /health whose semantics mirror the MCP session tools.

#### Scenario: start session
- **WHEN** a client POSTs to /sessions/{student}/start
- **THEN** The REST start call returns the calibration question payload used by the session tools.

#### Scenario: answer/resume session
- **WHEN** a client POSTs to /sessions/{student}/answer with a session answer
- **THEN** The REST answer call resumes the graph and returns the next interrupt payload or the final verdict.

_Evidence: src/sdd_trainer/app.py, tests/unit/test_http_app.py_

### Requirement: Startup configuration check
main() SHALL check GigaChatConfig.is_configured() and, if it returns False, print an explanatory message to stderr and call sys.exit(1).

#### Scenario: missing GigaChat key
- **WHEN** GigaChatConfig.is_configured() returns False during main() startup
- **THEN** main() prints an error to stderr and exits with status 1.

#### Scenario: configured startup
- **WHEN** GigaChatConfig.is_configured() returns True during main() startup
- **THEN** main() proceeds to construct the MemoryManager and LLMManager.

_Evidence: src/sdd_trainer/app.py_
