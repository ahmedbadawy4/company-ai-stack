"""Step 4, part 2: one place that knows every tool and runs the model's calls."""

from __future__ import annotations

from collections.abc import Sequence

from ..core import AccessDenied, Identity, ToolCall, ToolResult, ToolSpec
from .servers import ToolServer


class ToolRegistry:
    def __init__(self, servers: Sequence[ToolServer]) -> None:
        self.servers = {server.name: server for server in servers}
        self._owner = {
            spec.name: server for server in servers for spec in server.list_tools()
        }

    def specs(self) -> list[ToolSpec]:
        return [
            spec for server in self.servers.values() for spec in server.list_tools()
        ]

    def call(self, call: ToolCall, identity: Identity) -> ToolResult:
        """Run one call the model asked for, as `identity`.

        The model chose the tool and the arguments, so treat both as untrusted input.
        Your turn: check the arguments against `ToolSpec.input_schema` first.
        """
        server = self._owner.get(call.name)
        if server is None:
            return ToolResult(call, False, f"unknown tool: {call.name}")
        try:
            output = server.call_tool(call.name, call.arguments, identity)
        except AccessDenied as denied:
            return ToolResult(call, False, str(denied))
        return ToolResult(call, True, output)
