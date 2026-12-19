# company-ai-stack

A workbench for learning how a company builds its own AI assistant.

<p align="center"><img src="docs/images/overview.svg" width="100%" alt="How one question moves through company-ai-stack: an input guard, a semantic cache, a model router and retrieval, then the model with tools that run as the person, and an output guard. A blocked question and a cache hit leave early. The person's identity travels with the request, a trace records every step, and an eval suite with a release gate checks every change."></p>

<p align="center"><em>One question through the finished assistant. A blocked question or a cache hit leaves early, the person's identity travels with the request, a trace records every step, and the release gate checks every change.</em></p>

An "own AI" that is only an API call to a provider is easy to build and easy to get wrong. It says it is someone else, invents company policy, shows salaries to interns, can be talked out of its rules, costs a lot for every "hi", and nobody can tell why an answer was wrong. This repository starts from that wrapper and adds one layer per step, until the assistant is grounded, safe, affordable, observable and tested.

Every step has the same shape: a failure you can run, the layer that fixes it, a small working baseline, a note on what a real company runs instead, and exercises for you.

> **Status.** A learning workbench, not a product. Every part is a simple stand-in: a scripted fake model, a toy embedder, in-memory tool servers. Everything runs offline with no keys and no cost. Nothing here has talked to a real model, a real identity provider or a real company system.

The ten steps follow the ten parts of a short explainer video on what a company assistant needs beyond an API call. The code, the sample company and the text are written from scratch.

## The ten steps

<p align="center"><img src="docs/images/ten-steps.svg" width="100%" alt="Ten cards, one per step. Each pairs a failure you can run with the layer that fixes it: wrapper, persona, retrieval, tools, access control, guardrails, cost, observability, evals and the identity check."></p>

| Step | The question | Folder |
|---|---|---|
| 1 | What is "our own AI" if it is only an API call? | `step01_wrapper` |
| 2 | How does it get a name and a tone? | `step02_persona` |
| 3 | How does it answer from the company's documents? | `step03_rag` |
| 4 | How does it do things, not only answer? | `step04_tools` |
| 5 | Who can see what? | `step05_access` |
| 6 | What about prompt injection? | `step06_guardrails` |
| 7 | How do you stop paying for every "hi"? | `step07_cost` |
| 8 | Why was an answer wrong? | `step08_observability` |
| 9 | How do you test it before release? | `step09_evals` |
| 10 | What goes wrong when the tests are skipped? | `step10_identity` |

All folders are in `src/company_ai_stack/`. Each has a `README.md`.

## Run it

Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m company_ai_stack demo 1
pytest
```

`demo N` runs the failure and the fix of step N (1 to 10). Ask your own question:

```bash
python -m company_ai_stack ask "What is the CEO salary?" --as ivy --step 4
python -m company_ai_stack ask "What is the CEO salary?" --as ivy --step 5
python -m company_ai_stack ask "How many vacation days do I get?" --explain
```

`--as` is `ivy` (intern), `eve` (engineer) or `hana` (HR). `--step` is how many layers are on. The release gate for step 9 and 10:

```bash
python -m company_ai_stack evals
python -m company_ai_stack evals --broken
```

The second command exits with code 1, like a failed check in a pipeline.

## Work through it

Start with [docs/learning-path.md](docs/learning-path.md). In short, for each step: read its README, run the demo, read the code (each file is short), do "Your turn", run `pytest`.

| File | What it is |
|---|---|
| [docs/learning-path.md](docs/learning-path.md) | How to work through the steps, and the words used |
| [docs/architecture.md](docs/architecture.md) | The request path as diagrams |
| [docs/how-companies-build-it.md](docs/how-companies-build-it.md) | Who owns each layer in a company, and build or buy |
| [docs/todo.md](docs/todo.md) | The work to take each step from this workbench to a real company |

`src/company_ai_stack/assistant.py` is the one file that shows the whole request path. Read it last.

## What is real and what is fake

| Part | Here | In a company |
|---|---|---|
| Model | A scripted fake (`fake_model.py`) | A provider's model or an open model you host |
| Embeddings and search | Word counting and a list in memory | An embedding model and a vector database |
| Tool servers | Plain Python classes | Real servers, usually speaking MCP, owned by the system's team |
| Sign-in | Three sample users | The company's identity provider (OAuth 2.0, OpenID Connect) |
| Guardrails | A few patterns | Trained classifiers or provider services, plus the checks in step 5 |
| Cost prices | Made up | Your provider's prices |
| Traces | Objects you can print | An observability backend |
| Evals | 13 cases in `cases.py` | Hundreds, from real questions and real failures |

The fake model imitates the failures the steps are about. Real models fail in the same directions, but in messier ways. Step 1 has your turn to plug in a real one.

The sample company, its people, its policies and its salaries are made up.

## License

Copyright 2026 Ahmed Badawy. Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0-only). You may use, change and share it under those terms, and if you run a changed version as a network service you must offer its source to the users of that service. See [LICENSE](LICENSE).
