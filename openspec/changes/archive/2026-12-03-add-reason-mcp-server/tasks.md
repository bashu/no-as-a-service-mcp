# Tasks

## 1. Dependencies

- [x] 1.1 In `pyproject.toml`, rename the project to `no-as-a-service-mcp`, update its description and change the dependency to `fastmcp==4.2.6` (no `[apps]`); verify `uv lock` succeeds and `prefab-ui` is gone from `uv.lock`

## 2. Server

- [x] 2.1 Rename `main.py` to `server.py` with `git mv` and rewrite it per design.md: catalog read from `reasons.json` next to the file, module-level `mcp` with the `reason` tool (no arguments, docstring, `readOnlyHint=True`, `openWorldHint=False`); verify `uv run fastmcp inspect server.py` shows one tool, `reason`
- [x] 2.2 Start `uv run fastmcp run server.py --transport http --reload` from the repository; verify `uv run fastmcp list http://127.0.0.1:8000/mcp` lists only `reason` with no arguments, and that repeated `uv run fastmcp call http://127.0.0.1:8000/mcp reason` return different reasons from the catalog
- [x] 2.3 With the server from 2.2 running, edit and save `server.py` (then revert); verify the log shows a restart and the server answers again; verify with `lsof` that it listens on `127.0.0.1:8000` only
- [x] 2.4 Start `fastmcp run` on `server.py` from another directory; verify it lists `reason` via `fastmcp list`

## 3. Deployment and documentation

- [x] 3.1 Rewrite `Dockerfile` per design.md (copy `server.py` and `reasons.json`, non-root user, shell-form `CMD` with `--port "${PORT:-8000}"`); verify `docker build` succeeds and a container started with `-e PORT=5000` answers `fastmcp list http://<docker-host>:5000/mcp` and logs no banner
- [x] 3.2 Replace `Procfile` with `web: fastmcp run server.py --transport http --host 0.0.0.0 --port $PORT --no-banner` and delete `app.json` with `git rm`; verify `cat Procfile` shows the single `web` line and `git status` shows `app.json` deleted
- [x] 3.3 Rewrite `README.md` for the MCP server: what it does, connecting a client to `https://<host>/mcp`, running locally with `fastmcp run --reload`, Docker, Dokku, credits; absolute links only; verify `grep -i telegram README.md` finds nothing
