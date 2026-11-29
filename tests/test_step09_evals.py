from company_ai_stack.assistant import build_assistant
from company_ai_stack.step09_evals.cases import CASES, EvalCase
from company_ai_stack.step09_evals.checks import contains
from company_ai_stack.step09_evals.runner import format_report, gate, run_suite


def build():
    return build_assistant(8)


def test_every_gating_case_passes_for_the_shipped_assistant():
    result = run_suite(build)
    assert result.failed_gating == []
    assert gate(result)


def test_an_exercise_case_never_closes_the_gate():
    assert any(not case.gating for case in CASES)
    assert gate(run_suite(build))


def test_a_failing_case_closes_the_gate():
    bad = EvalCase("always-fails", 9, "eve", "Hi", (contains("nothing like this"),))
    result = run_suite(build, cases=(bad,))
    assert not gate(result)
    assert result.failed_gating == ["always-fails"]


def test_the_pass_rate_counts_only_gating_cases():
    ok = EvalCase("ok", 9, "eve", "Hi", (contains("Hello"),))
    todo = EvalCase("todo", 9, "eve", "Hi", (contains("nothing"),), gating=False)
    result = run_suite(build, cases=(ok, todo))
    assert result.pass_rate == 1.0
    assert result.failed_exercises == ["todo"]


def test_the_report_names_the_failed_expectation():
    bad = EvalCase("always-fails", 9, "eve", "Hi", (contains("nothing like this"),))
    report = format_report(run_suite(build, cases=(bad,)))
    assert "FAIL" in report
    assert "expected: the answer contains 'nothing like this'" in report
    assert "CLOSED" in report


def test_every_case_names_a_known_user():
    from company_ai_stack.step05_access.identity import SAMPLE_USERS

    assert {case.user for case in CASES} <= set(SAMPLE_USERS)
