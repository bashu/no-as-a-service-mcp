# http-service Specification

## Purpose

Makes the server reachable over the network as a web service, so it can run in a container behind Dokku's proxy.

## Requirements

### Requirement: Streamable HTTP transport

The server SHALL be run over the Streamable HTTP transport, with MCP served at the path `/mcp`. The documented and
deployed ways to run it MUST NOT use the stdio or SSE transports.

#### Scenario: Client connects over HTTP

- **GIVEN** the server is running
- **WHEN** an MCP client connects to `http://<host>:<port>/mcp` and lists tools
- **THEN** the session is established and the `reason` tool is listed

### Requirement: Deployed listening address

In the container, the server SHALL listen on all interfaces on the port given by the `PORT` environment variable.

#### Scenario: Port set by Dokku

- **GIVEN** the container is started with `PORT=5000`
- **WHEN** the server starts
- **THEN** it accepts connections on `0.0.0.0:5000`

### Requirement: Local development run

Run locally as documented, the server SHALL listen on `127.0.0.1:8000` only and SHALL restart when its source files
change.

#### Scenario: Local run

- **WHEN** a developer starts the server with the documented local command
- **THEN** it accepts connections on `127.0.0.1:8000` and not on other interfaces

#### Scenario: Reload on change

- **GIVEN** the server is running locally with the documented command
- **WHEN** `server.py` is saved with a change
- **THEN** the server restarts and serves the changed code

### Requirement: No outbound calls at startup

The deployed server MUST NOT contact external services when it starts.

#### Scenario: Container start

- **WHEN** the container starts
- **THEN** the server starts without the FastMCP update check or any other outbound request

### Requirement: Unauthenticated public service

The server SHALL accept MCP requests without authentication.

#### Scenario: Anonymous tool call

- **WHEN** a client without any credentials calls `reason` over `/mcp`
- **THEN** the call succeeds
