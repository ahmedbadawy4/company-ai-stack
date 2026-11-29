import json

from company_ai_stack.assistant import build_assistant
from company_ai_stack.step05_access.identity import SAMPLE_USERS

EVE = SAMPLE_USERS["eve"]
IVY = SAMPLE_USERS["ivy"]


def test_a_trace_lists_every_step():
    bot = build_assistant(8)
    reply = bot.ask("What's our leave policy?", EVE)
    trace = bot.tracer.traces[0]
    assert reply.trace_id == trace.id
    assert [s.name for s in trace.spans] == [
        "input_guard",
        "cache",
        "route",
        "retrieve",
        "model",
        "output_guard",
    ]


def test_the_trace_shows_why_the_answer_was_wrong():
    bot = build_assistant(8)
    bot.ask("How many vacation days do I get?", EVE)
    assert "vacation-policy-2019#0 (superseded" in bot.tracer.traces[0].explain()


def test_prompts_are_logged_but_only_shown_on_request():
    bot = build_assistant(8)
    bot.ask("What's our leave policy?", EVE)
    trace = bot.tracer.traces[0]
    assert "You are Aria" not in trace.explain()
    assert "You are Aria" in trace.explain(show_prompts=True)


def test_a_tool_span_records_who_the_tool_acted_as():
    bot = build_assistant(8)
    bot.ask("Book leave from 12 Dec to 14 Dec", IVY)
    tool_span = next(s for s in bot.tracer.traces[0].spans if s.name == "tool")
    assert tool_span.attributes["acting_as"] == "u-ivy"


def test_tracing_off_keeps_nothing():
    bot = build_assistant(7)
    reply = bot.ask("What's our leave policy?", EVE)
    assert reply.trace_id is None
    assert bot.tracer.traces == []


def test_traces_can_be_written_as_json_lines(tmp_path):
    path = tmp_path / "traces.jsonl"
    bot = build_assistant(8, trace_file=path)
    bot.ask("Hi", EVE)
    record = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    assert record["trace_id"] == "t-0001"
    assert record["spans"][0]["name"] == "input_guard"
