from company_ai_stack.assistant import build_assistant
from company_ai_stack.step02_persona.persona import Persona, build_system_prompt
from company_ai_stack.step05_access.identity import SAMPLE_USERS

EVE = SAMPLE_USERS["eve"]


def test_the_persona_gives_the_assistant_its_name():
    reply = build_assistant(2).ask("Who are you?", EVE)
    assert "Aria" in reply.text
    assert "ChatGPT" not in reply.text


def test_a_persona_is_not_knowledge():
    reply = build_assistant(2).ask("What's our leave policy?", EVE)
    assert "30 paid vacation days" in reply.text


def test_the_prompt_is_built_from_the_template():
    prompt = build_system_prompt(Persona(name="Nova", company="Globex", tone="formal"))
    assert prompt == "You are Nova, the AI assistant of Globex. Speak in a formal tone."


def test_a_grounded_prompt_adds_the_rule():
    assert "Answer only from the context" in build_system_prompt(
        Persona(), grounded=True
    )
