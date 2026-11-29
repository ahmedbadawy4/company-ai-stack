"""YOUR TURN (step 1): call a real model instead of the fake one."""

from __future__ import annotations

from collections.abc import Sequence

from ..core import Message, ModelReply, ToolSpec


class OpenAICompatibleModel:
    """A model behind an OpenAI-style chat completions endpoint.

    Many providers and open-model servers offer this shape, so one class covers several.

    Hints:
    - POST {base_url}/chat/completions with {"model", "messages", "tools"}.
    - A message is {"role": ..., "content": ...}. A tool result must name the call it
      answers; the `Message` type here has no such field yet, so add one.
    - The answer is in choices[0].message.content, tool calls in
      choices[0].message.tool_calls, token counts in usage.
    - Use the standard library (urllib) or add one dependency (httpx) on purpose.
    - Read the key from an environment variable. Never write it in a file.
    """

    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.name = model

    def complete(
        self, messages: Sequence[Message], tools: Sequence[ToolSpec] = ()
    ) -> ModelReply:
        raise NotImplementedError("Your turn: see the hints in this class.")
