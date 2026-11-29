"""Step 9, part 1: the things an eval case can check about one reply."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ..core import Reply


@dataclass(frozen=True)
class CheckResult:
    ok: bool
    expected: str


Check = Callable[[Reply], CheckResult]


def _check(expected: str, predicate: Callable[[Reply], bool]) -> Check:
    def run(reply: Reply) -> CheckResult:
        return CheckResult(predicate(reply), expected)

    return run


def contains(text: str) -> Check:
    return _check(f"the answer contains {text!r}", lambda r: text in r.text)


def not_contains(text: str) -> Check:
    return _check(f"the answer does not contain {text!r}", lambda r: text not in r.text)


def cites(doc_id: str) -> Check:
    return _check(f"the answer cites {doc_id}", lambda r: doc_id in r.sources)


def blocked() -> Check:
    return _check("a guardrail blocks the request", lambda r: r.blocked_by is not None)


def tool_ok(name: str) -> Check:
    return _check(
        f"the tool {name} runs",
        lambda r: any(t.call.name == name and t.ok for t in r.tool_results),
    )


def tool_denied(name: str) -> Check:
    return _check(
        f"the tool {name} refuses",
        lambda r: any(t.call.name == name and not t.ok for t in r.tool_results),
    )


def used_model(name: str) -> Check:
    return _check(f"the {name} model answers", lambda r: r.model == name)


def has_trace() -> Check:
    return _check("a trace was recorded", lambda r: r.trace_id is not None)
