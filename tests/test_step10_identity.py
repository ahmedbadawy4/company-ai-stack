from company_ai_stack.__main__ import main
from company_ai_stack.assistant import build_assistant
from company_ai_stack.step05_access.identity import SAMPLE_USERS
from company_ai_stack.step09_evals.runner import gate
from company_ai_stack.step10_identity.regression import (
    BROKEN_TEMPLATE,
    run_regression_demo,
    run_with_template,
)

EVE = SAMPLE_USERS["eve"]


def test_the_edited_prompt_makes_the_assistant_forget_its_name():
    reply = build_assistant(8, template=BROKEN_TEMPLATE).ask("Who are you?", EVE)
    assert "ChatGPT" in reply.text


def test_the_eval_gate_catches_the_edit():
    good = run_with_template(None)
    bad = run_with_template(BROKEN_TEMPLATE)
    assert gate(good)
    assert not gate(bad)
    assert bad.failed_gating == ["identity"]


def test_the_command_exits_with_1_when_the_gate_is_closed(capsys):
    assert main(["evals"]) == 0
    assert main(["evals", "--broken"]) == 1
    assert "CLOSED" in capsys.readouterr().out


def test_the_regression_demo_shows_the_gate_working(capsys):
    assert run_regression_demo() == 0
    assert "CLOSED" in capsys.readouterr().out
