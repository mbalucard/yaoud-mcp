from yaoud_mcp.server import mcp
from mcp.server.fastmcp import Context
from yaoud_mcp.mcp_tools.auth import resolve_auth
import json


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    return a * b


@mcp.tool()
async def test_headers(ctx: Context) -> str:
    """Test headers"""
    auth = await resolve_auth(ctx)
    return json.dumps(auth)
