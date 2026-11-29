"""Step 10: someone edits the system prompt, and the assistant forgets who it is.

The edit looks harmless: a shorter prompt. Without the identity sentence the model
falls back to what it was trained to say. The eval suite catches it in seconds, but
only if the suite runs on every change. "Evals: skipped" is how this ships.
"""

from __future__ import annotations

from ..assistant import build_assistant
from ..step09_evals.runner import SuiteResult, format_report, gate, run_suite

# The "harmless" edit: the sentence that gives the assistant its name is gone.
BROKEN_TEMPLATE = "Be helpful and speak in a {tone} tone."


def run_with_template(template: str | None) -> SuiteResult:
    return run_suite(lambda: build_assistant(8, template=template))


def run_regression_demo() -> int:
    """Show the gate open for the real prompt and closed for the edited one.

    Returns 0 when the gate behaves as it should (open, then closed).
    """
    print("The system prompt as it is in the repository (step 9 shows the cases):")
    good = run_with_template(None)
    print(format_report(good).splitlines()[-1])
    print("\nSomeone shortens the system prompt and does not run the evals. Run them:")
    bad = run_with_template(BROKEN_TEMPLATE)
    print(format_report(bad))
    return 0 if gate(good) and not gate(bad) else 1
