from company_ai_stack.assistant import build_assistant
from company_ai_stack.core import ToolCall
from company_ai_stack.step04_tools.registry import ToolRegistry
from company_ai_stack.step04_tools.servers import HRServer
from company_ai_stack.step05_access.identity import SAMPLE_USERS

EVE = SAMPLE_USERS["eve"]


def test_the_assistant_books_leave():
    bot = build_assistant(4)
    reply = bot.ask("Book leave from 12 Dec to 14 Dec", EVE)
    assert reply.tool_results[0].ok
    request = bot.registry.servers["hr"].leave_requests[0]
    assert (request["start"], request["end"]) == ("12 Dec", "14 Dec")


def test_the_assistant_opens_an_it_ticket():
    bot = build_assistant(4)
    bot.ask("My laptop is broken", EVE)
    assert bot.registry.servers["jira"].tickets[0]["key"] == "IT-1"


def test_the_assistant_posts_to_slack():
    bot = build_assistant(4)
    bot.ask("Tell #team-eng that the release is on Friday", EVE)
    message = bot.registry.servers["slack"].messages[0]
    assert (message["channel"], message["text"]) == (
        "#team-eng",
        "the release is on Friday",
    )


def test_without_tools_the_assistant_only_talks():
    reply = build_assistant(3).ask("Book leave from 12 Dec to 14 Dec", EVE)
    assert reply.tool_results == []


def test_an_unknown_tool_is_reported_not_run():
    result = ToolRegistry([HRServer()]).call(ToolCall("drop_database"), EVE)
    assert not result.ok
    assert "unknown tool" in result.output


def test_every_tool_describes_itself_with_a_schema():
    specs = ToolRegistry([HRServer()]).specs()
    assert {s.name for s in specs} >= {"create_leave_request", "get_salary"}
    assert all(s.input_schema["type"] == "object" for s in specs)
