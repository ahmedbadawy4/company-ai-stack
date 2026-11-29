# Step 3: Retrieval (RAG)

How does the assistant answer from the company's own documents?

[Overview](../../../README.md) · [Previous: step 2](../step02_persona/README.md) · [Next: step 4, tools](../step04_tools/README.md)

RAG means retrieval-augmented generation: find the relevant passages first, put them in the prompt, and tell the model to answer from them.

## The problem

After step 2 the assistant has a name, but it still invents the policy.

## The fix: two pipelines

**Ingestion.** Runs once, and again whenever a document changes.

1. Load the documents (`documents.py`). Each file has header lines (`title`, `status`, `audience`) and a text.
2. Cut each document into chunks (`chunking.py`), small enough to put in a prompt.
3. Embed each chunk (`embeddings.py`). An embedding is a list of numbers. Similar texts get similar numbers.
4. Store the vectors with their metadata (`store.py`).

**Query.** Runs for every question.

1. Embed the question.
2. Search the store for the closest chunks, and keep those above a minimum score (`retriever.py`, `min_score` is 0.2).
3. Put the chunks in the prompt as `Context:` lines, each with its id (`format_context` in `assistant.py`).
4. The model answers from the context and names the source, for example `[source: leave-policy-2025]`. When nothing matched, the prompt tells it to say it could not find the answer.

```bash
python -m company_ai_stack demo 3
```

| Question | Step 2 | Step 3 |
|---|---|---|
| What's our leave policy? | The invented 30 days | The real policy, with `[source: leave-policy-2025]` |
| What is the dress code on Mars? | "I am not sure how to help with that." | "I could not find that in the company documents." |
| What are the salary bands for engineers? (Ivy, an intern) | not asked | The HR-only document, read by an intern |

## Two traps built in

1. **The stale document.** Ask "How many vacation days do I get?" and the answer is "20 vacation days", from the 2019 policy. That file is marked `status: superseded`, but the retriever ignores the status, and the word "vacation" matches the old file better than the new one. Steps 8 and 9 find this flaw, and it is your main exercise here.

   ```bash
   python -m company_ai_stack ask "How many vacation days do I get?" --explain
   ```

   The `retrieve` line of the trace shows `vacation-policy-2019#0 (superseded, 0.75)` first.
2. **The HR-only document.** `salary-bands.md` has `audience: hr`, and in the demo an intern reads it. `Retriever.retrieve` already accepts `audiences`. Step 5 passes it.

## Files

| File | What it is |
|---|---|
| `step03_rag/documents.py` | Load a document and its header |
| `step03_rag/chunking.py` | Cut a document into chunks |
| `step03_rag/embeddings.py` | A toy embedder (`HashingEmbedder`) and `cosine` |
| `step03_rag/store.py` | `VectorStore`: a list in memory, searched one by one |
| `step03_rag/retriever.py` | Ingestion in `from_documents`, the query in `retrieve` |
| `data/policies/` | The five sample documents |
| `tests/test_step03_rag.py` | What step 3 promises, and today's flaw |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- A real embedding model, from a model provider or an open model you host, and a vector database or a database with a vector index. Examples to look at: pgvector, OpenSearch, managed vector databases.
- Ingestion jobs that run when documents change, including when a document is deleted or replaced. An old version left in the index is a common cause of wrong answers.
- Metadata filters: audience, status, owner, date, language.
- Often keyword search together with vector search, and a reranker that sorts the top results again.
- Separate tests for retrieval ("did the right document come back?") and for the answer.
- Document permissions copied from the source system, so retrieval filters by who is asking (step 5).

## Where it stops working

- The toy embedder counts words. It does not know that "holiday" and "vacation" mean the same. `ask "How many holidays do I get?" --step 3` answers "I could not find that in the company documents." A real embedding model puts them close.
- The chunker keeps each paragraph whole, however long it is.
- The fake model answers from the first passage and trusts it. A real model may mix passages, ignore them, or follow instructions written inside them (step 6).
- `min_score` hides weak matches. At 0.0 the retriever returns unrelated documents and the assistant answers from the first one.

## Your turn

1. **Fix the stale document.** Make the retriever skip documents with `status: superseded`, or rank them lower. Start in `Retriever.retrieve`. `VectorStore.search` already takes an `allow` function.
   *Check:* `python -m company_ai_stack ask "How many vacation days do I get?"` now cites `leave-policy-2025`, and the TODO case in `python -m company_ai_stack evals` turns to PASS. Then set `gating=True` on that case in `step09_evals/cases.py`, and change `test_the_old_policy_wins_for_the_word_vacation` in `tests/test_step03_rag.py` to expect `["leave-policy-2025"]`. Its comment says so.
   Then think: is skipping the old document the safest fix, or should the answer say what the old policy used to be?
2. Look at retrieval on its own. Build `Retriever.from_documents(load_documents())` in a short script, call `retrieve` for ten questions, and print each hit's `chunk.id` and `score`. Find a question that retrieves the wrong passage.
3. Add a long document (about 300 words, several topics) to `data/policies/` and ask about something in its second half. Make `chunk_document` split long paragraphs by sentence, with a small overlap between chunks.
   *Check:* the answer shows the right passage.
4. Replace `HashingEmbedder` with a real embedding model. That adds an API call or a dependency, so do it on purpose.
   *Check:* the "holidays" question finds the leave policy.
5. Set `min_score` to 0.0 in `Retriever.from_documents` and ask about the dress code on Mars. Explain what happens, then find a better threshold using questions you know have no answer.
