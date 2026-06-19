import json
import sys
from typing import Callable, Dict, Any
from .schemas import (
    JsonRpcRequest, JsonRpcResponse, TOOL_INPUT_SCHEMAS, ToolInfo
)

class MCPServer:
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def register_tool(self, name: str, desc: str, handler: Callable):
        """注册业务工具"""
        self.tools[name] = {
            "desc": desc,
            "handler": handler
        }

    def handle_raw_request(self, raw_line: str) -> Optional[str]:
        try:
            data = json.loads(raw_line.strip())
            req = JsonRpcRequest(**data)
            match req.method:
                case "initialize":
                    return self._make_response(req.id, {"protocolVersion": "0.1.0"})
                case "ping":
                    return self._make_response(req.id, {"pong": True})
                case "tools/list":
                    tool_list = []
                    for name, info in self.tools.items():
                        schema_cls = TOOL_INPUT_SCHEMAS[name]
                        tool_list.append(ToolInfo(
                            name=name,
                            description=info["desc"],
                            inputSchema=schema_cls.model_json_schema()
                        ).model_dump())
                    return self._make_response(req.id, {"tools": tool_list})
                case "tools/call":
                    tool_name = req.params.get("name")
                    args = req.params.get("arguments", {})
                    if tool_name not in self.tools:
                        return self._make_error(req.id, -32601, f"工具 {tool_name} 不存在")
                    schema_cls = TOOL_INPUT_SCHEMAS[tool_name]
                    try:
                        valid_args = schema_cls(**args)
                    except Exception as e:
                        return self._make_error(req.id, -32602, f"参数校验失败: {str(e)}")
                    result = self.tools[tool_name]["handler"](**valid_args.model_dump())
                    return self._make_response(req.id, {"content": result})
                case _:
                    return self._make_error(req.id, -32601, f"未知方法 {req.method}")
        except Exception as e:
            return self._make_error(None, -32700, f"解析请求异常: {str(e)}")

    def _make_response(self, req_id, result):
        return json.dumps(JsonRpcResponse(id=req_id, result=result).model_dump())

    def _make_error(self, req_id, code, msg):
        err_data = {"code": code, "message": msg}
        return json.dumps(JsonRpcResponse(id=req_id, error=err_data).model_dump())

    def run_stdio(self):
        """标准输入输出运行MCP服务"""
        while True:
            raw = sys.stdin.readline()
            if not raw:
                break
            resp = self.handle_raw_request(raw)
            if resp:
                sys.stdout.write(resp + "\n")
                sys.stdout.flush()

# 全局服务实例
mcp_server = MCPServer()