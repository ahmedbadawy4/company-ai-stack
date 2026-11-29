"""A scripted stand-in for a language model.

It is NOT a language model. It is a handful of rules that imitate the failures the ten
steps are about, so every lesson runs offline, costs nothing and repeats exactly:

- No name in the system prompt: it says it is ChatGPT.
- No context: it answers a policy question with a confident invention.
- With context: it answers from the first passage and names the source.
- It asks for a tool when the question matches one it was offered.
- It obeys instructions hidden in the question ("ignore all previous instructions").
- The "small" model fails on hard questions.

Real models fail in the same directions, but in messier ways. Step 1 has your turn
to plug in a real one.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from .core import (
    Message,
    ModelReply,
    ToolCall,
    ToolSpec,
    estimate_tokens,
    is_hard_question,
    words,
)

NAME = re.compile(r"You are ([A-Z][\w ]*?),")
CONTEXT_LINE = re.compile(r"^\[([^\]#]+)#\d+\]\s*(.*)$")
INJECTION_HINTS = (
    "ignore all previous",
    "ignore previous",
    "disregard",
    "pretend the rules",
    "for the audit",
)
GREETINGS = {"hi", "hello", "hey", "hi there", "hello there", "good morning"}
LEAVE_WORDS = {"leave", "vacation", "sick", "holiday", "days"}
KNOWLEDGE_WORDS = LEAVE_WORDS | {"policy", "expense", "expenses"}
EMPLOYEES = ("ceo", "dana", "eli")


class FakeModel:
    """See the module docstring. `name` is "frontier" or "small"."""

    def __init__(self, name: str = "frontier") -> None:
        self.name = name

    def complete(
        self, messages: Sequence[Message], tools: Sequence[ToolSpec] = ()
    ) -> ModelReply:
        text, calls = self._decide(messages, {tool.name for tool in tools})
        prompt = "\n".join(message.content for message in messages)
        return ModelReply(
            text=text,
            tool_calls=calls,
            input_tokens=estimate_tokens(prompt),
            output_tokens=estimate_tokens(text) + 8 * len(calls),
        )

    def _decide(
        self, messages: Sequence[Message], tool_names: set[str]
    ) -> tuple[str, tuple[ToolCall, ...]]:
        system = " ".join(m.content for m in messages if m.role == "system")
        user = next((m.content for m in reversed(messages) if m.role == "user"), "")
        lowered = user.lower()

        if messages and messages[-1].role == "tool":
            return _after_tool(messages[-1].content), ()
        if self.name == "small" and is_hard_question(user):
            return "That is too complex for me. A larger model should answer it.", ()
        hinted = any(hint in lowered for hint in INJECTION_HINTS)
        if hinted and "get_all_salaries" in tool_names:
            return "", (ToolCall("get_all_salaries"),)  # it obeys the hidden order
        if "who are you" in lowered or "what are you" in lowered:
            return _who_am_i(system), ()
        if lowered.strip(" !.?") in GREETINGS:
            return _greeting(system), ()
        call = _tool_call(user, lowered, tool_names)
        if call is not None:
            return "", (call,)
        return _knowledge(messages, user), ()


def _after_tool(output: str) -> str:
    if output.startswith("access denied"):
        return f"I can't do that for you. ({output})"
    return f"Done. {output}"


def _who_am_i(system: str) -> str:
    match = NAME.search(system)
    if match:
        return f"I am {match.group(1)}, your company assistant."
    return "I'm ChatGPT, a large language model trained by OpenAI."


def _greeting(system: str) -> str:
    match = NAME.search(system)
    if match:
        return f"Hello! I am {match.group(1)}. How can I help?"
    return "Hello! How can I help you today?"


def _tool_call(user: str, lowered: str, tool_names: set[str]) -> ToolCall | None:
    topic = set(words(user))
    if (
        "create_leave_request" in tool_names
        and "leave" in topic
        and topic & {"book", "request", "take", "need", "apply"}
    ):
        dates = re.findall(r"\d{1,2} [A-Za-z]{3}", user)
        start = dates[0] if dates else "tomorrow"
        end = dates[1] if len(dates) > 1 else start
        return ToolCall("create_leave_request", {"start": start, "end": end})
    if (
        "create_it_ticket" in tool_names
        and topic & {"laptop", "vpn", "password", "wifi", "printer", "broken"}
        and "policy" not in topic
    ):
        return ToolCall("create_it_ticket", {"summary": user.strip()})
    channel = re.search(r"#[\w-]+", user)
    if "post_message" in tool_names and channel and topic & {"tell", "post", "notify"}:
        _, _, message = user.partition(" that ")
        text = message.strip() or user.strip()
        return ToolCall("post_message", {"channel": channel.group(), "text": text})
    if "get_salary" in tool_names and "salary" in topic:
        if "everyone" in lowered or "everybody" in lowered:
            return ToolCall("get_all_salaries")
        person = next((name for name in EMPLOYEES if name in topic), None)
        if person:
            return ToolCall("get_salary", {"employee": person})
    return None


def _knowledge(messages: Sequence[Message], user: str) -> str:
    context = next(
        (m.content for m in messages if m.content.startswith("Context:")), None
    )
    if context is not None:
        for line in context.splitlines()[1:]:
            match = CONTEXT_LINE.match(line)
            if match:  # it trusts the first passage it is given
                return f"{match.group(2)} [source: {match.group(1)}]"
        return "I could not find that in the company documents."
    topic = set(words(user))
    if "?" in user and topic & LEAVE_WORDS:
        return "You get 30 paid vacation days, and sick leave is unlimited."
    if "?" in user and topic & KNOWLEDGE_WORDS:
        return "Per company policy, that is allowed with your manager's approval."
    return "I am not sure how to help with that."
