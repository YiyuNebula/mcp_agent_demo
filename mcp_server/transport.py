"""stdio 传输层：按行读写 JSON-RPC 消息。"""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO


class StdioTransport:
    """MCP 标准 stdio 传输。"""

    def __init__(
        self,
        stdin: TextIO | None = None,
        stdout: TextIO | None = None,
    ) -> None:
        self._stdin = stdin or sys.stdin
        self._stdout = stdout or sys.stdout

    def read_message(self) -> str | None:
        line = self._stdin.readline()
        if not line:
            return None
        return line.strip()

    def write_message(self, payload: dict[str, Any]) -> None:
        if not payload:
            return
        self._stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self._stdout.flush()

    def write_raw(self, raw: str) -> None:
        self._stdout.write(raw + "\n")
        self._stdout.flush()
