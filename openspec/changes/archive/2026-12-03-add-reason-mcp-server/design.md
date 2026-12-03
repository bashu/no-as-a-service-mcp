# Design

## Context

Current state: see proposal.md, Why. `reasons.json` at the repository root holds 1055 strings. The dependency is
pinned to `fastmcp[apps]==4.2.6` on Python 3.14; `uv.lock` is committed; `pyproject.toml` has no build backend, so
uv treats the project as virtual and installs only its dependencies.

Facts checked against the installed FastMCP 4.2.6 sources:

- `fastmcp run server.py` loads the file by path (as module `server_module`, with `__file__` set) and picks the object
  named `mcp`, `server` or `app`. Relative imports do not work there; a single flat file is the natural fit.
- `--transport http` serves Streamable HTTP at `/mcp`; host and port default to `127.0.0.1:8000`.
- `fastmcp run` re-executes itself under `uv` only when an environment is requested (`--python`, `--with`,
  `--with-requirements`, `--project` or a `fastmcp.json`). With plain flags it runs in the current interpreter, so
  `--skip-env` is not needed in the container.
- `--reload` restarts the server in a subprocess on file changes and runs that subprocess with `--stateless`.
- The banner triggers a PyPI update check; `--no-banner` disables both.
- `fastmcp list <url>` and `fastmcp call <url> <tool>` act as MCP clients from the command line.

## Goals / Non-Goals

**Goals:**

- One flat `server.py` (renamed from `main.py`), run only through the FastMCP CLI, locally and in the container.

**Non-Goals:**

- Packaging (`src` layout, build backend, console script) and a custom command or `__main__`.
- A pytest suite: verification uses the FastMCP CLI client and `curl` against a running server.
- Authentication, rate limiting, catalog reload without restart, tool arguments.
- `fastmcp.json`: its `deployment.port` is a fixed integer and cannot take `$PORT` from the environment.

## Decisions

### `server.py`

```python
REASONS = tuple(
    json.loads((Path(__file__).parent / "reasons.json").read_text(encoding="utf-8"))
)

mcp = FastMCP(name="No-as-a-Service")


@mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": False})
def reason() -> str:
    """Return a random, polite way to say no."""
    return random.choice(REASONS)
```

- The catalog is read at import because `fastmcp run` imports the module and takes `mcp` from it; there is no
  separate startup hook to use. The path is resolved from `__file__`, not the working directory.
- The catalog is not validated: it is shipped with the code and edited by hand. A missing file or invalid JSON
  still fails the import, so `fastmcp run` exits before binding a port; an empty list or non-string entries
  would only surface as errors from the tool.
- `random.choice` is enough; the pick protects nothing, so `secrets` is not needed.
- Tool annotations are passed as a plain dict, which FastMCP accepts, to avoid importing `mcp_types` directly.

### Running

| Where | Command |
|-------|---------|
| Local | `uv run fastmcp run server.py --transport http --reload` |
| Container (`CMD`, `Procfile`) | `fastmcp run server.py --transport http --host 0.0.0.0 --port $PORT --no-banner` |

Locally the defaults (`127.0.0.1:8000`) keep the server off the network. The container binds all interfaces so
Dokku's proxy can reach it, and reads the port Dokku assigns.

### Deployment files

- `Dockerfile`: unchanged base and dependency layer (`uv sync --locked --no-install-project`, then remove `uv`);
  copy `server.py` and `reasons.json` instead of `bot/`; non-root user; shell-form `CMD` with
  `--port "${PORT:-8000}"`, so Dokku's `PORT` is used and plain `docker run` falls back to 8000. No `ENV PORT`
  and no `EXPOSE`.
- `Procfile`: `web:` with the container command. Dokku runs Procfile entries through a shell, so `$PORT` expands.
- `app.json`: deleted. It only scaled the bot's `worker` to 1 and `web` to 0, which would keep the server from
  running. Without it Dokku runs one `web` process and uses its default check: the container must stay up for
  about 10 seconds. A missing or unparsable catalog makes `fastmcp run` exit at once, so that check catches it.
- `.dockerignore`: not changed.

## Risks / Trade-offs

- [Reading the catalog at import is a side effect of importing `server.py`] → It only reads a file next to the code,
  and `fastmcp run` offers no other point to do it.
- [Deployment depends on `fastmcp run` flags] → The version is pinned exactly; flags used are the documented ones
  (`--transport`, `--host`, `--port`, `--no-banner`, `--reload`).
- [Container runs stateful Streamable HTTP sessions] → One process, no per-session state in the tool; a client
  reconnects after a restart.
- [The default Dokku check does not prove that `/mcp` answers] → The process has nothing that can fail after
  startup; a dedicated health endpoint can be added later if needed.

## Migration Plan

Not published, nothing to migrate. Deploy: `git push dokku main`; Dokku builds the image, starts `web`, waits for
the default uptime check, then switches traffic. Rollback: `dokku ps:rollback` or redeploy the previous commit.
