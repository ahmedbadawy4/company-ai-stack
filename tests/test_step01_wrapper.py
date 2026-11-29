from company_ai_stack.assistant import build_assistant
from company_ai_stack.fake_model import FakeModel
from company_ai_stack.step01_wrapper.wrapper import WrapperAssistant


def test_the_wrapper_claims_to_be_the_provider_model():
    assert "ChatGPT" in WrapperAssistant(FakeModel()).ask("Who are you?")


def test_the_wrapper_invents_company_policy():
    answer = WrapperAssistant(FakeModel()).ask("What's our leave policy?")
    assert "30 paid vacation days" in answer


def test_step_one_of_the_assistant_is_the_wrapper():
    question = "Who are you?"
    assert build_assistant(1).ask(question).text == WrapperAssistant(FakeModel()).ask(
        question
    )
