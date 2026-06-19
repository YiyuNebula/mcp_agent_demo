"""MCP 协议方法处理器：initialize / tools/list / tools/call。"""

from __future__ import annotations

from typing import Any

from mcp_server.config import ServerConfig
from mcp_server.exceptions import ParameterError
from mcp_server.registry import ToolRegistry


class MCPHandlers:
    """标准 MCP JSON-RPC 方法实现。"""

    def __init__(self, registry: ToolRegistry, config: ServerConfig | None = None) -> None:
        self._registry = registry
        self._config = config or ServerConfig.from_env()
        self._initialized = False

    def initialize(self, params: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(params, dict):
            raise ParameterError("initialize 参数必须是对象")

        self._initialized = True
        return {
            "protocolVersion": self._config.protocol_version,
            "capabilities": {
                "tools": {"listChanged": False},
            },
            "serverInfo": {
                "name": self._config.server_name,
                "version": self._config.server_version,
            },
        }

    def tools_list(self, params: dict[str, Any]) -> dict[str, Any]:
        _ = params
        return {"tools": self._registry.list_tools()}

    def tools_call(self, params: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(params, dict):
            raise ParameterError("tools/call 参数必须是对象")

        name = params.get("name")
        if not isinstance(name, str) or not name:
            raise ParameterError("缺少有效的工具名称 name")

        arguments = params.get("arguments", {})
        if arguments is None:
            arguments = {}
        if not isinstance(arguments, dict):
            raise ParameterError("arguments 必须是 JSON 对象")

        return self._registry.call(name, arguments)

    def ping(self, params: dict[str, Any]) -> dict[str, Any]:
        _ = params
        return {}

    def as_route_table(self) -> dict[str, Any]:
        return {
            "initialize": self.initialize,
            "ping": self.ping,
            "tools/list": self.tools_list,
            "tools/call": self.tools_call,
        }
