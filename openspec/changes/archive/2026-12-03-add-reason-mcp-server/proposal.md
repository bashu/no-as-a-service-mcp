# Proposal

## Why

The repository was started from the Telegram bot template: `README.md`, `Dockerfile`, `Procfile` and `app.json` still
describe and launch a `bot` package that does not exist, and `main.py` holds a FastMCP stub with an empty `no(name)`
tool. The goal is a deliberately simple MCP server, as a FastMCP exercise, that gives any MCP client a random way to
say no and runs on Dokku from a Docker image.

## What Changes

- Rename `main.py` to `server.py` and turn it into the whole server: one tool, `reason`, with no arguments, returning a random reason from
  `reasons.json`; the stub tool `no(name)` is replaced.
- Read `reasons.json` once, when `server.py` is imported.
- Run the server with the FastMCP CLI (`fastmcp run server.py`) over Streamable HTTP only, with `--reload` for local
  development. No custom command, no stdio, no SSE.
- Keep the flat layout: no `src/` package, no build backend, no console scripts.
- Depend on `fastmcp` without the `[apps]` extra; no MCP App UI.
- Rename the project in `pyproject.toml` from `no-as-a-service-telegram` to `no-as-a-service-mcp`.
- Rewrite `Dockerfile`, `Procfile` and `README.md` for the MCP server; delete `app.json`, whose only content is the
  bot's worker formation. `.dockerignore` is left as is.

## Capabilities

### New Capabilities

- `reason-tool`: the reason catalog and the MCP `reason` tool that returns a random entry from it.
- `http-service`: how the server is reachable — Streamable HTTP via the FastMCP CLI and the listening address.

### Modified Capabilities

None.

## Impact

- Code: `main.py` renamed to `server.py` and rewritten; `reasons.json` stays at the repository root.
- Dependencies: `fastmcp[apps]==4.2.6` becomes `fastmcp==4.2.6`; `uv.lock` is regenerated and stays in VCS.
- Deployment: the container runs a `web` process listening on `$PORT` instead of a `worker`.
- Public interface: an MCP endpoint at `/mcp`, without authentication.
