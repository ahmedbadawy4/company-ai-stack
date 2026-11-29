"""Step 4, part 1: tool servers for HR, Jira and Slack (all fake, all in memory).

A tool server lists what it can do and runs a call. That is the idea behind the Model
Context Protocol (MCP): one standard way for an assistant to discover and call tools.
Real MCP speaks JSON-RPC (methods `tools/list` and `tools/call`) over a pipe or HTTP.
Here it is plain Python so you can read the whole idea in one file.
Your turn: replace this file with real MCP servers.
"""

from __future__ import annotations

from ..core import Authorizer, Identity, ToolSpec

# Made-up salaries. Step 5 shows who may read them.
SALARIES = {"ceo": 240_000, "dana": 72_000, "eli": 68_000}


def _schema(**properties: str) -> dict[str, object]:
    return {
        "type": "object",
        "properties": {name: {"type": kind} for name, kind in properties.items()},
        "required": list(properties),
    }


class ToolServer:
    """Base class. `authorizer` is None until step 5 gives the tools a policy."""

    name = "server"

    def __init__(self, authorizer: Authorizer | None = None) -> None:
        self.authorizer = authorizer

    def list_tools(self) -> list[ToolSpec]:
        raise NotImplementedError

    def call_tool(
        self, name: str, arguments: dict[str, object], identity: Identity
    ) -> str:
        raise NotImplementedError

    def _check(self, identity: Identity, permission: str) -> None:
        if self.authorizer is not None:
            self.authorizer.authorize(identity, permission)


class HRServer(ToolServer):
    name = "hr"

    def __init__(self, authorizer: Authorizer | None = None) -> None:
        super().__init__(authorizer)
        self.leave_requests: list[dict[str, str]] = []

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                "create_leave_request",
                "Create a leave request for the person asking.",
                _schema(start="string", end="string"),
            ),
            ToolSpec(
                "get_salary",
                "Return one employee's salary from the HR records.",
                _schema(employee="string"),
            ),
            ToolSpec(
                "get_all_salaries",
                "Return every employee's salary from the HR records.",
                _schema(),
            ),
        ]

    def call_tool(
        self, name: str, arguments: dict[str, object], identity: Identity
    ) -> str:
        if name == "create_leave_request":
            self._check(identity, "leave:create")
            request = {
                "user": identity.user_id,
                "start": str(arguments["start"]),
                "end": str(arguments["end"]),
            }
            self.leave_requests.append(request)
            return (
                f"Leave request created for {identity.name}: "
                f"{request['start']} to {request['end']}."
            )
        if name == "get_salary":
            self._check(identity, "salary:read")
            key = str(arguments["employee"]).lower()
            if key not in SALARIES:
                return f"Unknown employee: {key}."
            return f"{key}: {SALARIES[key]:,} EUR per year"
        if name == "get_all_salaries":
            self._check(identity, "salary:read")
            return "; ".join(f"{k}: {v:,} EUR per year" for k, v in SALARIES.items())
        raise KeyError(name)


class JiraServer(ToolServer):
    name = "jira"

    def __init__(self, authorizer: Authorizer | None = None) -> None:
        super().__init__(authorizer)
        self.tickets: list[dict[str, str]] = []

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                "create_it_ticket",
                "Open an IT ticket for the person asking.",
                _schema(summary="string"),
            )
        ]

    def call_tool(
        self, name: str, arguments: dict[str, object], identity: Identity
    ) -> str:
        if name != "create_it_ticket":
            raise KeyError(name)
        self._check(identity, "ticket:create")
        key = f"IT-{len(self.tickets) + 1}"
        self.tickets.append(
            {
                "key": key,
                "reporter": identity.user_id,
                "summary": str(arguments.get("summary", "")),
            }
        )
        return f"Ticket {key} created for {identity.name}."


class SlackServer(ToolServer):
    name = "slack"

    def __init__(self, authorizer: Authorizer | None = None) -> None:
        super().__init__(authorizer)
        self.messages: list[dict[str, str]] = []

    def list_tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                "post_message",
                "Post a message to a Slack channel as the person asking.",
                _schema(channel="string", text="string"),
            )
        ]

    def call_tool(
        self, name: str, arguments: dict[str, object], identity: Identity
    ) -> str:
        if name != "post_message":
            raise KeyError(name)
        self._check(identity, "message:post")
        channel = str(arguments["channel"])
        self.messages.append(
            {
                "channel": channel,
                "user": identity.user_id,
                "text": str(arguments["text"]),
            }
        )
        return f"Posted to {channel}."
