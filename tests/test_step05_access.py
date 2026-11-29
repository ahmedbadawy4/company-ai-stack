from company_ai_stack.assistant import build_assistant
from company_ai_stack.core import Identity
from company_ai_stack.step05_access.identity import SAMPLE_USERS, identity_from_claims
from company_ai_stack.step05_access.policy import Policy

IVY = SAMPLE_USERS["ivy"]
HANA = SAMPLE_USERS["hana"]


def test_without_access_control_an_intern_reads_the_ceo_salary():
    reply = build_assistant(4).ask("What is the CEO salary?", IVY)
    assert "240,000" in reply.text


def test_without_access_control_the_request_is_filed_under_the_assistant():
    bot = build_assistant(4)
    bot.ask("Book leave from 12 Dec to 14 Dec", IVY)
    assert bot.registry.servers["hr"].leave_requests[0]["user"] == "svc-assistant"


def test_the_tool_refuses_an_intern():
    reply = build_assistant(5).ask("What is the CEO salary?", IVY)
    assert not reply.tool_results[0].ok
    assert "access denied: salary:read" in reply.text
    assert "240,000" not in reply.text


def test_hr_can_still_read_a_salary():
    reply = build_assistant(5).ask("What is the CEO salary?", HANA)
    assert reply.tool_results[0].ok
    assert "240,000" in reply.text


def test_the_request_is_filed_for_the_person():
    bot = build_assistant(5)
    bot.ask("Book leave from 12 Dec to 14 Dec", IVY)
    assert bot.registry.servers["hr"].leave_requests[0]["user"] == "u-ivy"


def test_an_intern_cannot_post_to_a_channel():
    reply = build_assistant(5).ask("Tell #team-eng that the release is on Friday", IVY)
    assert "access denied: message:post" in reply.text


def test_retrieval_hides_documents_the_person_may_not_read():
    question = "What are the salary bands for engineers?"
    assert "48,000" in build_assistant(4).ask(question, IVY).text
    assert "48,000" not in build_assistant(5).ask(question, IVY).text
    assert "48,000" in build_assistant(5).ask(question, HANA).text


def test_claims_become_an_identity():
    identity = identity_from_claims({"sub": "u-1", "name": "Una", "groups": ["hr"]})
    assert identity == Identity("u-1", "Una", frozenset({"hr"}))


def test_an_unknown_role_has_no_permission():
    visitor = Identity("x", "X", frozenset({"visitor"}))
    assert not Policy().allows(visitor, "salary:read")
