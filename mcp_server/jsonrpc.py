"""JSON-RPC 2.0 请求/响应封装，复用 jsonrpc.common 标准类型。"""

from __future__ import annotations

import json
from typing import Any, Callable

from jsonrpc.common import InvalidRequest, Request, Response

from mcp_server.exceptions import (
    InternalError,
    InvalidRequestError,
    JSONParseError,
    MCPError,
    MethodNotFoundError,
)


def parse_request(raw_body: str) -> Request:
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise JSONParseError(f"JSON 解析失败: {exc}") from exc

    if not isinstance(payload, dict):
        raise InvalidRequestError("请求体必须是 JSON 对象")

    try:
        request = Request.from_dict(dict(payload))
        request.check()
        return request
    except InvalidRequest as exc:
        raise InvalidRequestError(str(exc) or "无效 JSON-RPC 请求") from exc


class JSONRPCDispatcher:
    """将 MCP 方法注册为 JSON-RPC handler 并统一分发。"""

    def __init__(self) -> None:
        self._dispatcher: dict[str, Callable[..., Any]] = {}

    def register(self, method: str, handler: Callable[..., Any]) -> None:
        self._dispatcher[method] = handler

    def dispatch(self, raw_body: str) -> dict[str, Any]:
        request = parse_request(raw_body)

        handler = self._dispatcher.get(request.method)
        if handler is None:
            raise MethodNotFoundError(f"未知方法: {request.method}")

        params = request.kwargs or {}
        if not isinstance(params, dict):
            params = {}

        try:
            result = handler(params)
        except MCPError:
            raise
        except Exception as exc:
            raise InternalError(f"方法 {request.method} 执行失败: {exc}") from exc

        if request.id is None:
            return {}

        return Response(id=request.id, result=result).json_equivalent()

    @staticmethod
    def build_error_response(
        request_id: Any | None,
        error: MCPError,
    ) -> dict[str, Any]:
        if request_id is None:
            return {}

        return Response(
            id=request_id,
            error=error.to_jsonrpc_error(),
        ).json_equivalent()
