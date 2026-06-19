"""MCP Agent Demo 入口。"""

from __future__ import annotations

from mcp_server.registry import ToolRegistry
from mcp_server.server import MCPServer
from tools import ToolTemplateA, ToolTemplateB


def build_server() -> MCPServer:
    registry = ToolRegistry()
    registry.register_many([ToolTemplateA(), ToolTemplateB()])
    return MCPServer(registry=registry)


def main() -> None:
    build_server().run()


if __name__ == "__main__":
    main()
