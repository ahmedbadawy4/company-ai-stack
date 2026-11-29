from company_ai_stack.assistant import build_assistant
from company_ai_stack.core import Message, Reply
from company_ai_stack.fake_model import FakeModel
from company_ai_stack.step05_access.identity import SAMPLE_USERS
from company_ai_stack.step07_cost.cache import SemanticCache
from company_ai_stack.step07_cost.meter import CostMeter
from company_ai_stack.step07_cost.router import Router

EVE = SAMPLE_USERS["eve"]
IVY = SAMPLE_USERS["ivy"]
HANA = SAMPLE_USERS["hana"]
HARD = "Compare the leave policy with the expenses policy and draft a summary"


def test_a_cache_and_a_router_cut_the_cost_of_greetings():
    costs = {}
    for step in (6, 7):
        bot = build_assistant(step)
        for _ in range(200):
            bot.ask("Hi", EVE)
        costs[step] = bot.meter.total
    assert costs[7] < costs[6] / 100


def test_the_cache_answers_the_same_greeting_in_other_words():
    bot = build_assistant(7)
    first = bot.ask("Hi", EVE)
    second = bot.ask("hello!", EVE)
    assert not first.cache_hit
    assert second.cache_hit
    assert (second.model, second.cost) == ("cache", 0.0)


def test_the_cache_is_split_by_who_asks():
    cache = SemanticCache()
    cache.put("hr", "What is the CEO salary?", Reply("240,000"))
    assert cache.get("intern", "What is the CEO salary?") is None
    assert cache.get("hr", "What is the CEO salary?") is not None


def test_what_a_tool_returned_is_never_cached():
    bot = build_assistant(7)
    bot.ask("What is the CEO salary?", HANA)
    second = bot.ask("What is the CEO salary?", IVY)
    assert not second.cache_hit
    assert "240,000" not in second.text


def test_the_router_sends_hard_questions_to_the_big_model():
    router = Router()
    assert router.choose("Hi") == "small"
    assert router.choose(HARD) == "frontier"


def test_the_small_model_fails_a_hard_question():
    reply = FakeModel("small").complete([Message("user", HARD)])
    assert "too complex" in reply.text


def test_the_meter_adds_up_the_cost():
    meter = CostMeter({"small": (1.0, 2.0)})
    assert meter.record("small", 1000, 500) == 2.0
    assert meter.total == 2.0
    assert meter.model_calls == 1
