"""Step 1: the thinnest possible "company AI assistant"."""

from __future__ import annotations

from ..core import Message, Model


class WrapperAssistant:
    """The whole product: forward the text to a model and return what comes back.

    No name, no company knowledge, no actions, no access rules, no cost control.
    """

    def __init__(self, model: Model) -> None:
        self.model = model

    def ask(self, text: str) -> str:
        return self.model.complete([Message("user", text)]).text
