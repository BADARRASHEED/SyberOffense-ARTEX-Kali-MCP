import argparse
import secrets
from pathlib import Path

import uvicorn
from starlette.responses import JSONResponse
from mcp.server.mcpserver import MCPServer

TOKEN_FILE = Path(__file__).resolve().parent / "mcp.token"

mcp = MCPServer("SyberOffense Kali MCP")


@mcp.tool()
def lab_status() -> str:
    """Verify MCP diagnostic server functionality."""
    return "SyberOffense Kali MCP server is operational."


class BearerAuth:
    def __init__(self, app, token):
        self.app = app
        self.token = token

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            supplied = headers.get(b"authorization", b"")
            expected = f"Bearer {self.token}".encode()

            if not secrets.compare_digest(supplied, expected):
                response = JSONResponse(
                    {"error": "Unauthorized"},
                    status_code=401,
                    headers={"WWW-Authenticate": "Bearer"}
                )
                await response(scope, receive, send)
                return

        await self.app(scope, receive, send)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    token = TOKEN_FILE.read_text().strip()

    if len(token) < 32:
        raise RuntimeError("Invalid authentication token.")

    app = mcp.streamable_http_app(
        host=args.host,
        streamable_http_path="/mcp"
    )

    app = BearerAuth(app, token)

    uvicorn.run(
        app,
        host=args.host,
        port=args.port
    )
