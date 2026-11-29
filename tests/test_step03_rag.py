import math

from company_ai_stack.assistant import build_assistant
from company_ai_stack.step03_rag.chunking import chunk_document
from company_ai_stack.step03_rag.documents import load_documents, parse_document
from company_ai_stack.step03_rag.embeddings import HashingEmbedder, cosine
from company_ai_stack.step05_access.identity import SAMPLE_USERS

EVE = SAMPLE_USERS["eve"]


def test_documents_are_loaded_with_their_metadata():
    docs = {d.id: d for d in load_documents()}
    assert docs["salary-bands"].audience == "hr"
    assert docs["vacation-policy-2019"].status == "superseded"
    assert docs["leave-policy-2025"].status == "current"


def test_a_document_is_cut_into_chunks_with_ids():
    doc = parse_document("demo", "title: Demo\n\none two\n\nthree four")
    chunks = chunk_document(doc, max_words=3)
    assert [c.id for c in chunks] == ["demo#0", "demo#1"]


def test_the_embedder_is_deterministic_and_unit_length():
    embedder = HashingEmbedder()
    vector = embedder.embed("leave policy")
    assert vector == embedder.embed("leave policy")
    assert abs(math.sqrt(sum(v * v for v in vector)) - 1) < 1e-9


def test_a_greeting_in_other_words_is_close():
    embedder = HashingEmbedder()
    assert cosine(embedder.embed("Hi"), embedder.embed("hello!")) > 0.99


def test_retrieval_finds_the_leave_policy():
    reply = build_assistant(3).ask("What's our leave policy?", EVE)
    assert "25 days" in reply.text
    assert reply.sources == ["leave-policy-2025"]


def test_an_unknown_topic_is_admitted():
    reply = build_assistant(3).ask("What is the dress code on Mars?", EVE)
    assert "could not find" in reply.text


def test_the_old_policy_wins_for_the_word_vacation():
    # This test describes today's flaw, the one behind steps 8 and 9. When you fix
    # the retriever (the exercise in the step 3 README), change it to expect
    # ["leave-policy-2025"].
    reply = build_assistant(3).ask("How many vacation days do I get?", EVE)
    assert reply.sources == ["vacation-policy-2019"]
