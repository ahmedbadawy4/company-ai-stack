"""Types shared by every step. Keep this file small: each step adds one layer on top."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class Identity:
    """Who is asking.

    In a real company this is built from the claims in the sign-in token
    (OAuth 2.0 / OpenID Connect). It never comes from what the user or the model types.
    """

    user_id: str
    name: str
    roles: frozenset[str] = frozenset()


# The assistant's own account. It can do everything. Calling tools with it is the
# mistake step 5 removes: a tool must see the person, not the assistant.
SERVICE_ACCOUNT = Identity(
    "svc-assistant", "Assistant service account", frozenset({"service"})
)
ANONYMOUS = Identity("anonymous", "Anonymous")


class AccessDenied(Exception):
    """A tool refuses because the person is not allowed (step 5)."""

    def __init__(self, permission: str) -> None:
        super().__init__(f"access denied: {permission}")
        self.permission = permission


class Authorizer(Protocol):
    """Decides if a person may do something. `Policy` in step 5 is one."""

    def authorize(self, identity: Identity, permission: str) -> None:
        """Return quietly if allowed, raise `AccessDenied` if not."""
        ...


@dataclass(frozen=True)
class Message:
    role: str  # "system", "user", "assistant" or "tool"
    content: str


@dataclass(frozen=True)
class ToolSpec:
    """What the model is told about a tool: a name, a description and a JSON schema."""

    name: str
    description: str
    input_schema: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolResult:
    call: ToolCall
    ok: bool
    output: str


@dataclass(frozen=True)
class ModelReply:
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    input_tokens: int = 0
    output_tokens: int = 0


class Model(Protocol):
    """Anything that can continue a conversation. Step 1 says why it is this small."""

    name: str

    def complete(
        self, messages: Sequence[Message], tools: Sequence[ToolSpec] = ()
    ) -> ModelReply: ...


@dataclass
class Reply:
    """What the assistant returns for one question, plus the facts the tests check."""

    text: str
    sources: list[str] = field(default_factory=list)
    tool_results: list[ToolResult] = field(default_factory=list)
    blocked_by: str | None = None
    cache_hit: bool = False
    model: str = "none"
    cost: float = 0.0
    trace_id: str | None = None


_WORD = re.compile(r"[a-z0-9]+")

# A made-up rule for "needs the big model". The fake small model fails on these
# questions, and the step 7 router uses the same rule to avoid sending them to it.
HARD_WORDS = frozenset(
    {"compare", "summarize", "summarise", "draft", "analyze", "plan"}
)
HARD_WORD_COUNT = 14


def words(text: str) -> list[str]:
    """Lower-case words and numbers, nothing else."""
    return _WORD.findall(text.lower())


def estimate_tokens(text: str) -> int:
    """Rough token count: about 1.3 per word. A real system asks the provider."""
    return round(len(text.split()) * 1.3) if text.strip() else 0


def is_hard_question(text: str) -> bool:
    tokens = words(text)
    return len(tokens) > HARD_WORD_COUNT or any(t in HARD_WORDS for t in tokens)
