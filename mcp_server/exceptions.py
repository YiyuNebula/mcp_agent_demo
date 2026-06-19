"""MCP Server 统一异常定义与错误码映射。"""

from __future__ import annotations

from typing import Any


class MCPError(Exception):
    """MCP Server 基础异常。"""

    code: int = -32603
    is_tool_error: bool = False

    def __init__(self, message: str, *, data: Any | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.data = data

    def to_jsonrpc_error(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.data is not None:
            payload["data"] = self.data
        return payload

    def to_tool_result(self) -> dict[str, Any]:
        return {
            "content": [{"type": "text", "text": self.message}],
            "isError": True,
        }


class JSONParseError(MCPError):
    """JSON 解析失败。"""

    code = -32700


class InvalidRequestError(MCPError):
    """无效 JSON-RPC 请求。"""

    code = -32600


class MethodNotFoundError(MCPError):
    """方法不存在。"""

    code = -32601


class ParameterError(MCPError):
    """参数校验失败。"""

    code = -32602
    is_tool_error = True


class InternalError(MCPError):
    """服务器内部错误。"""

    code = -32603


class NetworkTimeoutError(MCPError):
    """网络请求超时。"""

    code = -32001
    is_tool_error = True


class FileNotFoundMCPError(MCPError):
    """文件不存在。"""

    code = -32002
    is_tool_error = True


class ToolNotFoundError(MCPError):
    """工具不存在。"""

    code = -32003
    is_tool_error = True
