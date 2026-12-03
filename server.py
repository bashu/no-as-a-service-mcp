"""MCP server that gives you a reason to say no."""

import json
import random
from pathlib import Path

from fastmcp import FastMCP

REASONS = tuple(
    json.loads((Path(__file__).parent / "reasons.json").read_text(encoding="utf-8"))
)

mcp = FastMCP(name="No-as-a-Service")


@mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": False})
def reason() -> str:
    """Return a random, polite way to say no."""
    return random.choice(REASONS)
