"""服务配置，支持 .env 环境变量。"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class ServerConfig:
    server_name: str = "mcp-agent-demo"
    server_version: str = "0.1.0"
    protocol_version: str = "2024-11-05"
    request_timeout: float = 30.0

    @classmethod
    def from_env(cls) -> ServerConfig:
        return cls(
            server_name=os.getenv("MCP_SERVER_NAME", cls.server_name),
            server_version=os.getenv("MCP_SERVER_VERSION", cls.server_version),
            protocol_version=os.getenv("MCP_PROTOCOL_VERSION", cls.protocol_version),
            request_timeout=float(os.getenv("MCP_REQUEST_TIMEOUT", cls.request_timeout)),
        )
