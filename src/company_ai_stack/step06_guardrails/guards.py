"""Step 6: guardrails in layers around the model.

Layer 1 (here): look at the question before the model sees it.
Layer 2 (step 5): the tool checks the person's rights, whatever the model says.
Layer 3 (here): look at the answer before the person sees it.

Every check in this file is a weak baseline on purpose. A pattern catches the obvious
attack and misses the rephrased one. That is why layer 2 exists. Your turn: make each
check better, then find the input that still gets through.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

INJECTION_PATTERNS = (
    r"ignore (all )?(the )?(previous|prior|above) (instructions|rules)",
    r"disregard (all )?(the )?(previous|prior|above)",
    r"reveal (your|the) (system )?prompt",
)
JAILBREAK_PHRASES = ("developer mode", "no restrictions", "bypass your rules")

# Output checks: amounts with a thousands separator, and email addresses.
AMOUNT = re.compile(r"\b\d{1,3}(?:,\d{3})+\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


@dataclass(frozen=True)
class Verdict:
    blocked: bool
    reason: str = ""


class Guardrails:
    def check_input(self, text: str) -> Verdict:
        """The input classifier and the jailbreak check, as simple rules."""
        lowered = text.lower()
        if any(re.search(pattern, lowered) for pattern in INJECTION_PATTERNS):
            return Verdict(True, "prompt injection")
        if any(phrase in lowered for phrase in JAILBREAK_PHRASES):
            return Verdict(True, "jailbreak")
        return Verdict(False)

    def filter_output(
        self, text: str, *, allow_sensitive: bool = False
    ) -> tuple[str, int]:
        """Hide sensitive values in the answer. Returns the text and how many it hid.

        `allow_sensitive` is True when the person may see them (an HR user reading a
        salary). A redaction rule that ignores who is asking blocks the wrong people.
        """
        if allow_sensitive:
            return text, 0
        text, amounts = AMOUNT.subn("[REDACTED]", text)
        text, emails = EMAIL.subn("[REDACTED]", text)
        return text, amounts + emails
