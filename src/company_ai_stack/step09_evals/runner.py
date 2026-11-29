"""Step 9, part 3: run the cases and decide if the release may go out."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ..core import Reply
from ..step05_access.identity import SAMPLE_USERS
from .cases import CASES, EvalCase

if TYPE_CHECKING:
    from ..assistant import Assistant


@dataclass
class CaseResult:
    case: EvalCase
    reply: Reply
    failed: list[str]

    @property
    def passed(self) -> bool:
        return not self.failed


@dataclass
class SuiteResult:
    results: list[CaseResult]

    @property
    def gating(self) -> list[CaseResult]:
        return [r for r in self.results if r.case.gating]

    @property
    def pass_rate(self) -> float:
        gating = self.gating
        return sum(r.passed for r in gating) / len(gating) if gating else 1.0

    @property
    def failed_gating(self) -> list[str]:
        return [r.case.id for r in self.gating if not r.passed]

    @property
    def failed_exercises(self) -> list[str]:
        return [r.case.id for r in self.results if not r.case.gating and not r.passed]


def run_suite(
    build: Callable[[], Assistant], cases: Sequence[EvalCase] = CASES
) -> SuiteResult:
    """Ask every question to a fresh assistant, so no case helps another."""
    results = []
    for case in cases:
        reply = build().ask(case.question, SAMPLE_USERS[case.user])
        failed = []
        for check in case.checks:
            outcome = check(reply)
            if not outcome.ok:
                failed.append(outcome.expected)
        results.append(CaseResult(case, reply, failed))
    return SuiteResult(results)


def gate(result: SuiteResult, min_pass_rate: float = 1.0) -> bool:
    """True if the release may go out. Only gating cases count."""
    return result.pass_rate >= min_pass_rate


def format_report(result: SuiteResult, min_pass_rate: float = 1.0) -> str:
    lines = []
    for r in result.results:
        label = "PASS" if r.passed else ("FAIL" if r.case.gating else "TODO")
        suffix = "" if r.case.gating else "  (exercise, not gating)"
        lines.append(f"  {label}  step {r.case.step:<2} {r.case.id}{suffix}")
        for expected in r.failed:
            lines.append(f"        expected: {expected}")
        if r.failed:
            lines.append(f"        got:      {r.reply.text}")
    verdict = (
        "OPEN, the release may go out"
        if gate(result, min_pass_rate)
        else "CLOSED, the release is blocked"
    )
    lines.append(
        f"Pass rate on gating cases: {result.pass_rate:.0%}. Release gate: {verdict}."
    )
    return "\n".join(lines)
