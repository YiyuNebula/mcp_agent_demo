"""工具注册表：管理 tools/list 与 tools/call 路由。"""

from __future__ import annotations

from typing import Any

from tools.base import BaseTool

from mcp_server.exceptions import ToolNotFoundError


class ToolRegistry:
    """维护所有已注册 MCP 工具。"""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"工具已存在: {tool.name}")
        self._tools[tool.name] = tool

    def register_many(self, tools: list[BaseTool]) -> None:
        for tool in tools:
            self.register(tool)

    def list_tools(self) -> list[dict[str, Any]]:
        return [tool.to_mcp_definition() for tool in self._tools.values()]

    def get(self, name: str) -> BaseTool:
        tool = self._tools.get(name)
        if tool is None:
            raise ToolNotFoundError(f"工具不存在: {name}")
        return tool

    def call(self, name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
        tool = self.get(name)
        return tool.run(arguments or {})
