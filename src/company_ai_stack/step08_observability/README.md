# Step 8: Observability

Why was an answer wrong?

[Overview](../../../README.md) · [Previous: step 7](../step07_cost/README.md) · [Next: step 9, evals](../step09_evals/README.md)

## The problem

```bash
python -m company_ai_stack demo 8
```

Eve asks "How many vacation days do I get?" and the assistant answers "20 vacation days per year", from the 2019 policy. The answer alone does not say why. Without a record of what happened, you guess.

## The fix: a trace

A trace is the record of one request. A span is one step inside it. `assistant.py` wraps each stage in a span: `input_guard`, `cache`, `route`, `retrieve`, `model`, `tool` and `output_guard`.

```bash
python -m company_ai_stack ask "How many vacation days do I get?" --explain
```

```text
trace t-0001  user=u-eve  text=How many vacation days do I get?
  input_guard   blocked=False  reason=
  cache         hit=False
  route         model=small
  retrieve      audiences=['all', 'employee']  hits=['vacation-policy-2019#0 (superseded, 0.75)', 'leave-policy-2025#0 (current, 0.34)']
  model         model=small  input_tokens=164  output_tokens=30  cost=0.000051
  output_guard  hidden=0
```

Read the `retrieve` line. The best hit was a superseded document, with a score of 0.75. The current policy scored 0.34. That is the cause, and the fix belongs in step 3.

**Tool calls.** A `tool` span records the tool, its arguments, who it acted as (`acting_as`) and whether it was refused.

**Prompt logs.** The `model` span stores the full prompt under `prompt`. `Trace.explain()` hides it unless you pass `show_prompts=True`. Prompts hold what people typed: salary questions, names, personal problems. A real system decides who may read them and for how long they are kept. This repository's `.gitignore` ignores `traces/` and `*.jsonl` for that reason.

**A file.** `build_assistant(8, trace_file=Path("traces/run.jsonl"))` appends one JSON line per request (`Trace.as_dict`).

## Files

| File | What it is |
|---|---|
| `step08_observability/tracing.py` | `Span`, `Trace` (with `explain`) and `Tracer` |
| `assistant.py` | The `with trace.span(...)` blocks |
| `demos.py` | `demo_8`, which reads the trace to find the cause |
| `tests/test_step08_observability.py` | What step 8 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- OpenTelemetry is the common standard for traces. There are also tools made for LLM applications that show the prompts, tool calls, tokens, cost and latency of every request.
- Dashboards for latency, cost for each team, refusals, tool errors, cache hits and the share of requests for each model, with alerts.
- Sampling, retention and access rules for the logs, and redaction of personal data before it is stored.
- A habit of turning a bad trace into an eval case (step 9).

## Where it stops working

- Traces live in memory, and in one local file if you ask.
- No sampling, no retention, no access control.
- A redacted answer does not mean a clean log. In the second set-up of demo 6 (guardrails but no access control) the intern sees `[REDACTED]`, yet the logged prompt contains the salaries, because the tool returned them.

## Your turn

1. Write traces to a file, ask five questions, then write a ten-line script that reads the file and prints the most expensive request.
2. Show the log leak. Build `Features(persona=True, retrieval=True, tools=True, guardrails=True, tracing=True)`, ask the rephrased attack from step 6 as Ivy, and check that a `model` span's `prompt` contains `240,000` while the answer shows `[REDACTED]`. Then make the tracer redact amounts before it stores a prompt, and add a test.
3. Add a `cache_put` span, and a `policy` span that records who was checked for what and whether it was allowed.
4. Export the spans with OpenTelemetry and open them in a local viewer. That adds a dependency on purpose, so read the current documentation first.
5. Pick three cases in `step09_evals/cases.py`. If one of them failed, which trace would you read first? What is missing from it?
