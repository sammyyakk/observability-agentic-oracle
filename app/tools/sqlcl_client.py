"""Client for the Oracle SQLcl MCP server."""

from __future__ import annotations

import asyncio
import json
import uuid
from dataclasses import dataclass
from typing import Any, Dict, Optional

import websockets
from langchain.tools.base import BaseTool
from opentelemetry.trace import SpanKind

from app.observability.tracing import get_tracer

SQLCL_DEFAULT_TOOL = "oracle.sql.run"


@dataclass(slots=True)
class SQLclResult:
    """Normalized response coming back from the MCP server."""

    raw: Dict[str, Any]

    @property
    def text(self) -> str:
        content = self.raw.get("result", {}).get("content", [])
        if not content:
            return ""
        first = content[0]
        if isinstance(first, dict) and first.get("type") == "text":
            return first.get("text", "")
        return json.dumps(content)


class SQLclMCPClient:
    """Thin wrapper around the Model Context Protocol for SQLcl."""

    def __init__(self, host: str, port: int, tool_name: str = SQLCL_DEFAULT_TOOL):
        self._endpoint = f"ws://{host}:{port}/"
        self._tool_name = tool_name
        self._lock = asyncio.Lock()
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._tracer = get_tracer(__name__)

    async def _ensure_connection(self) -> websockets.WebSocketClientProtocol:
        if self._ws and not self._ws.closed:
            return self._ws
        self._ws = await websockets.connect(self._endpoint, ping_interval=20, ping_timeout=20)
        return self._ws

    async def _call_tool_async(self, *, statement: str) -> SQLclResult:
        payload = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "tools/call",
            "params": {
                "name": self._tool_name,
                "arguments": {
                    "statement": statement,
                },
            },
        }
        async with self._lock:
            ws = await self._ensure_connection()
            with self._tracer.start_as_current_span(
                "sqlcl.call", kind=SpanKind.CLIENT, attributes={"db.statement": statement[:200]}
            ):
                await ws.send(json.dumps(payload))
                raw = await ws.recv()
        message = json.loads(raw)
        if "error" in message:
            raise RuntimeError(message["error"])
        return SQLclResult(raw=message)

    def call_tool(self, *, statement: str) -> SQLclResult:
        """Execute a SQL statement synchronously."""

        return asyncio.run(self._call_tool_async(statement=statement))

    async def close(self) -> None:
        if self._ws and not self._ws.closed:
            await self._ws.close()


class SQLclQueryTool(BaseTool):
    """LangChain tool powered by SQLcl MCP."""

    name = "oracle_sqlcl_query"
    description = (
        "Use this tool when you need authoritative, structured data from the Oracle database. "
        "It accepts plain SQL and returns structured text with result summaries and row counts."
    )

    def __init__(self, client: SQLclMCPClient):  # type: ignore[override]
        super().__init__()
        self._client = client

    def _run(self, query: str, run_manager: Optional[Any] = None) -> str:
        result = self._client.call_tool(statement=query)
        return result.text

    async def _arun(self, query: str, run_manager: Optional[Any] = None) -> str:
        result = await self._client._call_tool_async(statement=query)
        return result.text
