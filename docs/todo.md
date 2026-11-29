# To-do list

One place to tick things off, step by step.

Each step has three kinds of work:

- **Learn.** The exercises in the step's README. Do them in order.
- **Build.** Replace a stand-in with the real thing a company would run.
- **Decide.** A question your company has to answer before the build makes sense.

Items marked **Check** are facts I did not look up again. Read the current documentation before you rely on them.

## Before you start

- [ ] Install and run: `pip install -e ".[dev]"`, then `python -m company_ai_stack demo 1`, then `pytest`.
- [ ] Read [learning-path.md](learning-path.md) and [architecture.md](architecture.md).

## Step 1: the wrapper ([README](../src/company_ai_stack/step01_wrapper/README.md))

- [ ] Learn: exercises 1 to 5.
- [ ] Build: a real model class (`OpenAICompatibleModel`). Done when `ask("Who are you?")` returns the real model's answer and the key comes from an environment variable.
- [ ] Build: one internal function that every model call goes through.
- [ ] Decide: the provider or the hosting, which data may leave the company, and what the provider keeps. **Check** the provider's current data terms.

## Step 2: persona ([README](../src/company_ai_stack/step02_persona/README.md))

- [ ] Learn: exercises 1 to 4.
- [ ] Build: the prompt in the repository, reviewed like code. One prompt for each product or audience.
- [ ] Decide: what the assistant is for and what it is not for, and who may approve a prompt change.

## Step 3: retrieval ([README](../src/company_ai_stack/step03_rag/README.md))

- [ ] Learn: exercises 1 to 5. Exercise 1, the stale document, matters most.
- [ ] Build: a real embedding model and a vector store. Try one before you choose. **Check** the current features of pgvector, OpenSearch and the managed options.
- [ ] Build: an ingestion job that runs again when a document changes, and removes deleted and superseded documents.
- [ ] Build: metadata filters (audience, status, owner), keyword search together with vector search, and tests for retrieval alone.
- [ ] Decide: which documents are in scope, who owns each one, and how a document is marked superseded.

## Step 4: tools ([README](../src/company_ai_stack/step04_tools/README.md))

- [ ] Learn: exercises 1 to 5.
- [ ] Build: argument validation, confirmation before writes, timeouts and retries.
- [ ] Build: one real MCP server. **Check** the current MCP specification and SDK first.
- [ ] Decide: which system gets a tool server first, which of its actions are reads and which are writes, and who approves a write.

## Step 5: access control ([README](../src/company_ai_stack/step05_access/README.md))

- [ ] Learn: exercises 1 to 5.
- [ ] Build: token verification, and groups taken from the identity provider.
- [ ] Build: calls to back-end systems as the person, with token exchange or the provider's "on behalf of" flow. **Check** what your identity provider supports (RFC 8693 is OAuth 2.0 token exchange).
- [ ] Build: document permissions copied into the chunk metadata and kept in sync, and a log of every decision.
- [ ] Decide: which groups exist, which rules depend on the data, and who reviews permissions.

## Step 6: guardrails ([README](../src/company_ai_stack/step06_guardrails/README.md))

- [ ] Learn: exercises 1 to 4.
- [ ] Build: an input and output classifier or a provider guardrail service. **Check** the current options.
- [ ] Build: personal-data detection, an attack test set in the evals, and confirmation for risky actions.
- [ ] Decide: what must never leave the company, what happens when a request is blocked (message, log, alert), and who reviews blocked requests.

## Step 7: cost ([README](../src/company_ai_stack/step07_cost/README.md))

- [ ] Learn: exercises 1 to 5.
- [ ] Build: a gateway in front of the providers, real prices in the meter, a cache with expiry and invalidation, and budgets and alerts for each team. **Check** the provider features for prompt caching and batch work.
- [ ] Build: a measured rate of wrong cache hits and of wrong routes.
- [ ] Decide: who pays, the budget for each team, and how much quality to trade for money.

## Step 8: observability ([README](../src/company_ai_stack/step08_observability/README.md))

- [ ] Learn: exercises 1 to 5.
- [ ] Build: OpenTelemetry export, redaction before storing, retention and access rules for prompt logs, dashboards and alerts.
- [ ] Decide: who may read the prompts, how long they are kept, and who receives the alerts.

## Step 9: evals ([README](../src/company_ai_stack/step09_evals/README.md))

- [ ] Learn: exercises 1 to 5.
- [ ] Build: the CI workflow with the gate as a required check, cases taken from real questions, repeated runs with a pass rate, and separate suites for retrieval, tools and safety.
- [ ] Build: scoring of a sample of real traffic.
- [ ] Decide: who owns the suite, the pass-rate threshold, and which cases may be non-gating and for how long.

## Step 10: the identity regression ([README](../src/company_ai_stack/step10_identity/README.md))

- [ ] Learn: exercises 1 to 6.
- [ ] Build: the suite starts on every change to a prompt, a model setting, a document or a tool. Deploys come only from the pipeline. A production check counts the wrong identity.
- [ ] Decide: who may override a closed gate, and how the override is recorded.

## The whole repository

- [ ] Read `assistant.py` from top to bottom, then redraw the request path from memory.
- [ ] Choose the layer you would build first in your company, and write down why.
- [ ] Add the CI workflow on GitHub (step 9, exercise 4). The repository is there as a private repository and has no workflow yet.
- [ ] Choose a license. There is none, so all rights are reserved by the author.
- [ ] Before you publish, check that steps 5 to 8 (access control, guardrails, cost control, logging) do not overlap with work you do for an employer or a client, and check any contract that covers your own projects.
- [ ] The README says the steps follow a short explainer video. I do not know who made it. If you publish, add its author and a link, or remove that sentence.

## Facts I did not look up again

These names and facts come from my own knowledge. I did not check them against current documentation while writing.

- MCP lists and runs tools with the JSON-RPC methods `tools/list` and `tools/call`.
- RFC 8693 is OAuth 2.0 token exchange.
- Product names used as examples: pgvector, OpenSearch, vLLM, Open Policy Agent, Cedar, OpenTelemetry, and the OWASP Top 10 for LLM applications.
- Many providers and open-model servers accept requests in the same chat completions format (`step01_wrapper/real_model.py` relies on this).
- Provider features for prompt caching and batch work.
- Whether your GitHub plan lets a private repository require a passing check before a merge (step 10, exercise 6).
- "What a company does for real" in every step README, and the whole of [how-companies-build-it.md](how-companies-build-it.md), are my reading of common practice. They are not a survey.
