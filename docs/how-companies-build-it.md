# How companies build their own AI stack

This is my reading of the pattern, not a survey. Names of products are examples to look at, not recommendations. Check what each one does today before you rely on it.

## The idea

A company assistant is a model plus everything around it. The model is usually bought or hosted from an open model. The layers around it are what the company builds, and they are what the ten steps are about.

## The layers, who owns them, build or buy

| Layer (step) | What it does | Usually owned by | Usually | Examples to look at |
|---|---|---|---|---|
| Model access (1) | Calls a model, hides the provider behind one interface | Platform team | Buy the model, build the interface | Managed model services from the cloud providers, provider APIs, open models served with a server such as vLLM |
| Persona and prompts (2) | Name, role, tone and rules in the system prompt | The team that owns the assistant | Build | Prompts kept in the repository and reviewed like code |
| Knowledge (3) | Finds the company's documents and answers from them | Data or platform team | Build the pipeline, buy the store | pgvector, OpenSearch, managed vector databases; embedding models from the model providers |
| Actions (4) | Lets the assistant do things in company systems | The team that owns each system | Build one tool server per system | MCP servers and the official MCP SDKs |
| Identity and access (5) | Knows who is asking and enforces what they may see | Security or identity team | Reuse the company's identity provider | OpenID Connect, OAuth 2.0 token exchange (RFC 8693), your IdP's groups; policy engines such as Open Policy Agent or Cedar |
| Guardrails (6) | Looks at inputs and outputs, blocks what must not pass | Security team with the assistant's team | Buy services, add own rules | Guardrail services from the cloud providers, your own deny rules and test sets |
| Cost control (7) | Cache, routing, budgets and limits | Platform team, finance | Build or buy a gateway | An LLM gateway in front of the providers |
| Observability (8) | Traces, prompt logs, dashboards, alerts | Platform or SRE team | Buy the backend, build the instrumentation | OpenTelemetry, tracing tools made for LLM applications |
| Evals and release (9, 10) | The test set, the runner and the gate | The team that owns the assistant | Build the cases, buy the frameworks | Eval frameworks and your CI system |

## The order companies usually go in

My reading: most start with a wrapper (step 1), add a persona (2), notice the invented answers and add retrieval (3), add tools (4) when people ask the assistant to do things, then are forced into identity and guardrails (5, 6) by the first near miss or by the security review. Cost (7) arrives with the first big bill. Observability (8) arrives with the first wrong answer nobody can explain. Evals (9) often arrive last, usually after a regression like step 10.

You can go in the opposite order for the parts that are cheap to start with. A small eval set (9) and traces (8) on day one make every later step safer, because you can see what each layer changed.

## What the layers share

- **Identity runs through everything.** Retrieval filters by it, tools check it, the cache is split by it and the logs record it. Adding it late means touching every layer.
- **Every layer needs a test.** A layer without an eval case is a layer that can break without anyone knowing.
- **Everything the model reads is untrusted.** The question, retrieved documents and tool results can all carry instructions. Defences belong where the data and the actions are.

## Questions to ask in your own company

1. Which identity provider issues the tokens, and can a back-end system accept a token on behalf of a person?
2. Where do the documents live, who owns them, and what marks an old version as superseded?
3. Which system owners would run a tool server, and what is each one's approval rule for a write?
4. Who pays for the model calls, and what stops one team from spending the budget?
5. Where would the traces go, and who may read the prompts in them?
6. Who owns the eval set, and what blocks a release when it fails?
