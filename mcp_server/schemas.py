from pydantic import BaseModel, Field
from typing import Any, Dict, Optional, List

# JSON-RPC 基础模型
class JsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: Optional[int | str]
    method: str
    params: Optional[Dict[str, Any]] = None

class JsonRpcResponse(BaseModel):
    jsonrpc: str = "2.0"
    id: Optional[int | str] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = Field(None, description="出错时携带错误信息")

# MCP 工具入参定义模板
class ReadFileInput(BaseModel):
    file_path: str = Field(description="需要读取的本地文本文件路径")

class WeatherInput(BaseModel):
    city_name: str = Field(description="需要查询天气的城市名称")

# 工具参数映射表
TOOL_INPUT_SCHEMAS = {
    "read_file": ReadFileInput,
    "get_weather": WeatherInput
}

# 工具描述结构
class ToolInfo(BaseModel):
    name: str
    description: str
    inputSchema: Dict[str, Any]