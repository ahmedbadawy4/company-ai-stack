import pytest

from company_ai_stack.__main__ import main
from company_ai_stack.assistant import Features, build_assistant
from company_ai_stack.demos import DEMOS
from company_ai_stack.step05_access.identity import SAMPLE_USERS

EVE = SAMPLE_USERS["eve"]


def test_features_turn_on_one_layer_per_step():
    assert Features.up_to(1) == Features()
    assert Features.up_to(4).tools
    assert not Features.up_to(4).access_control
    assert Features.up_to(8) == Features(True, True, True, True, True, True, True)
    assert Features.up_to(10) == Features.up_to(8)


def test_the_same_question_gives_the_same_answer():
    first = build_assistant(8).ask("What's our leave policy?", EVE)
    second = build_assistant(8).ask("What's our leave policy?", EVE)
    assert first.text == second.text


def test_the_command_line_asks_a_question(capsys):
    assert main(["ask", "Who are you?", "--step", "2"]) == 0
    assert "Aria" in capsys.readouterr().out


def test_the_command_line_can_print_the_trace(capsys):
    assert main(["ask", "What's our leave policy?", "--explain"]) == 0
    assert "retrieve" in capsys.readouterr().out


@pytest.mark.parametrize("step", sorted(DEMOS))
def test_every_demo_runs(step, capsys):
    DEMOS[step]()
    assert capsys.readouterr().out.startswith(f"Step {step}.")
