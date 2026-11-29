# Architecture

<p align="center"><img src="images/overview.svg" width="100%" alt="How one question moves through company-ai-stack: an input guard, a semantic cache, a model router and retrieval, then the model with tools that run as the person, and an output guard. A blocked question and a cache hit leave early. The person's identity travels with the request, a trace records every step, and an eval suite with a release gate checks every change."></p>

The picture shows the whole assistant at a glance. The diagrams below are the detail: the request path, one permission check and the release flow.

## One request, through every layer

`Assistant.ask` in `src/company_ai_stack/assistant.py` is this picture in code.

```mermaid
flowchart TD
    user(["Employee"]) --> ident["Sign-in token becomes an Identity (step 5)"]
    ident --> inguard["Input guard (step 6)"]
    inguard -->|blocked| refuse(["Refusal"])
    inguard --> cache{"Semantic cache hit? (step 7)"}
    cache -->|yes| reuse(["Reuse the stored answer"])
    cache -->|no| route["Model router (step 7)"]
    route --> retrieve["Retrieve documents the person may read (steps 3 and 5)"]
    retrieve --> prompt["Prompt: system prompt (step 2), context, question"]
    prompt --> model["Model call (step 1)"]
    model -->|tool call| tools["Tool servers: HR, Jira, Slack (step 4), run as the person (step 5)"]
    tools --> model
    model --> outguard["Output guard (step 6)"]
    outguard --> answer(["Answer with sources"])
    trace["Trace and prompt log around every step (step 8)"]
    ident -.-> trace
    model -.-> trace
    tools -.-> trace
```

## Who decides what

The model is never asked who may see something. It can be fooled by the question, by a document or by a tool result. The tool is asked, with the person's identity, and the tool answers.

```mermaid
sequenceDiagram
    actor U as Intern
    participant A as Assistant
    participant H as HR tool
    U->>A: CEO salary?
    A->>H: get_salary for ceo, as the intern
    H->>H: check the intern's role in the policy
    H-->>A: access denied
    A-->>U: I can't do that for you
```

## How a change reaches the users

A change to the prompt, the model, the documents or a tool is a release. It goes through the eval suite and the gate.

```mermaid
flowchart LR
    change["Change: prompt, model, documents, tools"] --> evals["Eval suite (step 9)"]
    evals -->|every gating case passes| open{"Release gate"}
    evals -->|a gating case fails| blocked(["Release blocked"])
    open --> release(["Release"])
    release --> traces["Traces show real use (step 8)"]
    traces -->|a wrong answer becomes a new case| evals
```

## One layer per step

`Features.up_to(n)` switches on the layers of steps 1 to n. The demos and tests build the same assistant with a layer off and on.

| Step | Layer added | Where it acts | Files |
|---|---|---|---|
| 1 | The model behind a small interface | The call | `core.py`, `step01_wrapper/` |
| 2 | A system prompt | The first message | `step02_persona/` |
| 3 | Retrieval of company documents | The context | `step03_rag/` |
| 4 | Tools | The model's reply | `step04_tools/` |
| 5 | Identity and access control | Every tool call and every search | `step05_access/` |
| 6 | Guardrails | Before and after the model | `step06_guardrails/` |
| 7 | Cache, router, cost meter | Before the model | `step07_cost/` |
| 8 | Traces and prompt logs | Around everything | `step08_observability/` |
| 9 | Eval suite and release gate | Before every release | `step09_evals/` |
| 10 | The identity regression | The same gate, shown failing | `step10_identity/` |

## Design choices

- **One `ask` function.** The whole request path reads top to bottom in one place. A real system spreads the same steps over services and libraries. Learn the sequence first.
- **Features, not forks.** Every demo and test uses the same code with layers switched off or on. A failure and its fix differ by one switch.
- **A model interface of one method.** `Model.complete` takes messages and tools and returns text and tool calls. Everything else is built around it, so a provider can be replaced without touching the other layers.
- **A fake model.** It imitates the failures the steps are about, so every lesson repeats exactly. Real models need the same tests, run several times.
- **No dependencies.** The package uses only the standard library. Each exercise that needs a library says so.
