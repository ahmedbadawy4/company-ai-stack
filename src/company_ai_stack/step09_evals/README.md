# Step 9: Evals

How do you test the assistant before a release?

[Overview](../../../README.md) · [Previous: step 8](../step08_observability/README.md) · [Next: step 10, identity regression](../step10_identity/README.md)

## The problem

Any change can break something: a prompt, a model, a document, a tool. Reading a few answers by hand does not scale, and answers are free text, so an ordinary equality test does not fit.

## The fix: an eval suite and a release gate

An eval is a test of AI behaviour: a question, and what a good answer must do.

- **Case** (`EvalCase` in `cases.py`): who asks, the question, the checks, the step it protects, and whether it is `gating`.
- **Checks** (`checks.py`): `contains`, `not_contains`, `cites`, `blocked`, `tool_ok`, `tool_denied`, `used_model` and `has_trace`. Each one reads a single `Reply`.
- **Runner** (`runner.py`): `run_suite` asks every question to a fresh assistant, so no case helps another.
- **Gate**: `gate(result, min_pass_rate=1.0)` is true when every gating case passes. Only gating cases count.

```bash
python -m company_ai_stack evals
echo $?
```

The report shows 12 PASS lines and one TODO line: the stale-document exercise from step 3, which does not gate the release. The gate is open. The exit code is 0 when the gate is open and 1 when it is closed, so a pipeline can stop on it.

The method: each case protects one thing that an earlier step built, so when a case fails you know which layer broke. For every wrong answer you ever see in a trace (step 8), add a case. That habit is the whole method.

## Files

| File | What it is |
|---|---|
| `step09_evals/checks.py` | The checks |
| `step09_evals/cases.py` | The 13 cases |
| `step09_evals/runner.py` | `run_suite`, `gate` and `format_report` |
| `__main__.py` | The `evals` command and its exit code |
| `tests/test_step09_evals.py` | What step 9 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- The suite runs automatically on every change to the prompt, the model, the documents or the tools, in the same system that builds and deploys the assistant (continuous integration). The gate is a required check.
- Hundreds of cases, many taken from real questions with the personal data removed, grouped by kind: grounded answers, refusals, tool use, attacks and past regressions.
- Real models vary, so each case runs several times and has a pass rate. Free-text answers are often graded with a rubric, sometimes by another model, and that grader needs its own checks.
- Separate suites for retrieval, for tools and for safety.
- Real traffic is sampled and scored too, which finds problems the cases did not think of.

## Where it stops working

- The fake is deterministic, so one run is enough. A real model needs repeated runs.
- Thirteen cases is a demonstration.
- A `contains` check is brittle for free text.
- A gate protects only what a case covers. Step 10 shows an edit that no case catches.
- The gating and non-gating split exists so that a known problem (the TODO case) can be tracked without blocking every release. Decide on purpose which cases may be non-gating, and for how long.

## Your turn

1. Fix the stale document (step 3, exercise 1), watch the TODO case turn to PASS, and set `gating=True`.
2. Add a case for the question "How many holidays do I get?" that expects `25 days`. It fails today, because the toy embedder cannot connect "holidays" to "leave". Start it as non-gating, then fix retrieval (a synonym, or the real embedder from step 3) and make it gating.
3. Add two checks: `max_cost(0.001)` and `no_tool_calls()`. Use each in a case.
4. Run the suite in CI. Write `.github/workflows/evals.yml` that installs the package and runs `python -m company_ai_stack evals`. The job fails when the exit code is 1. This needs a repository on a server, which this repository does not have yet.
5. After you plug in a real model (step 1), run every case five times and require four passes. Which cases are flaky? Why?
