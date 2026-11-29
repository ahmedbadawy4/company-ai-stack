"""Step 2: give the assistant a name, a role and a tone with a system prompt."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

TEMPLATE_FILE = Path(__file__).with_name("system_prompt.md")


@dataclass(frozen=True)
class Persona:
    name: str = "Aria"
    company: str = "Acme Corp"
    tone: str = "friendly and concise"


def build_system_prompt(
    persona: Persona, *, grounded: bool = False, template: str | None = None
) -> str:
    """The first message of every conversation.

    `template` replaces the file text. Step 10 uses that to show what happens when
    someone edits the prompt and the tests are skipped.
    """
    if template is None:
        template = TEMPLATE_FILE.read_text(encoding="utf-8")
    text = template.strip().format(
        name=persona.name, company=persona.company, tone=persona.tone
    )
    if grounded:
        text += (
            "\n- Answer only from the context you are given. If it does not "
            "contain the answer, say you could not find it in the company documents."
        )
    return text
