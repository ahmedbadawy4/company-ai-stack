"""Step 7, part 2: send simple questions to a small, cheap model."""

from __future__ import annotations

from ..core import is_hard_question


class Router:
    """Pick the cheapest model that can do the job: "small" or "frontier".

    The rule is the same one the fake small model fails on, so this router is perfect
    by construction. Real questions are not that tidy. Your turn: write a router that
    can be wrong, measure how often with the eval suite (step 9), and decide how much
    quality you will trade for money.
    """

    def choose(self, text: str) -> str:
        return "frontier" if is_hard_question(text) else "small"
