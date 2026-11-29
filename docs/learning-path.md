# Learning path

How to use this repository so that you learn how the parts of a company AI assistant fit together.

## How to work through a step

1. Read the step's `README.md`: the problem, the fix and what a company does for real.
2. Run the demo: `python -m company_ai_stack demo N`. Read the output before you read the code.
3. Read the code of the step. Each file is short on purpose.
4. Do "Your turn" in the README. Run `pytest` after every change.
5. Write down, in your own words, how the layer works and where it stops working.

Do the steps in order. Step N is built on steps 1 to N-1, and the demos show that: "before" is the assistant with N-1 layers, "after" has N.

## After each step you can explain

| Step | You can explain |
|---|---|
| 1 | Why a wrapper around a provider's API is not yet "our own AI", and why the model sits behind a small interface |
| 2 | What a system prompt does, and why a persona is not knowledge |
| 3 | The RAG pipeline end to end: documents, chunks, embeddings, vector store, retrieval, answer with a source. And two ways it goes wrong: old documents and documents the person may not read |
| 4 | Tool calling: the model asks, your code decides and runs. What a tool server is, and why tool arguments are untrusted |
| 5 | Why tools must run as the person, how a token's claims become an identity, role-based access control, and access control on documents |
| 6 | Prompt injection, why rules about wording fail, and why the permission check at the source is the real lock |
| 7 | A semantic cache, a model router and a cost meter, and why a cache must be split by who is asking |
| 8 | What a trace is, what to record at each step, and why prompt logs are sensitive |
| 9 | An eval suite and a release gate, and how a wrong answer becomes a test case |
| 10 | Why skipping the evals is how regressions ship, and what makes a gate impossible to skip |

## Words used in this repository

| Word | Meaning |
|---|---|
| Model | The language model. You call it through an API and it continues a conversation |
| System prompt | The first message of a conversation. It tells the model who it is and how to behave |
| Hallucination | A confident answer that is not backed by facts |
| Embedding | A list of numbers that stands for a text. Similar texts get similar numbers |
| Vector database | A store that finds the embeddings closest to a query quickly |
| RAG | Retrieval-augmented generation. Find the company's passages first, put them in the prompt, answer from them |
| Tool calling | The model answers with "call this function with these arguments". Your code runs it and gives the result back |
| MCP | Model Context Protocol. A standard way for an assistant to find and call tools on a server |
| OAuth, OpenID Connect | The standard sign-in flows. The token says who the user is |
| RBAC | Role-based access control. Permissions belong to roles and people have roles |
| Prompt injection | Text that tries to change the assistant's instructions |
| Guardrail | A check before or after the model |
| Semantic cache | Reuse an earlier answer for a question that means the same |
| Model router | Send each question to the cheapest model that can answer it |
| Trace, span | The record of one request, and one step inside it |
| Eval | A test of AI behaviour: a question and what a good answer must do |
| Release gate | A rule that blocks a release when the evals fail |

## Ask your own question

```bash
python -m company_ai_stack ask "Book leave from 12 Dec to 14 Dec" --as ivy --step 4
python -m company_ai_stack ask "Book leave from 12 Dec to 14 Dec" --as ivy --step 5
```

Compare the two. The sample people are `ivy` (intern), `eve` (engineer) and `hana` (HR). The fake model only understands the phrases listed in `fake_model.py`. That is the price of running offline: to try a new phrase, teach the fake, or plug in a real model (step 1).
