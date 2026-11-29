# Step 10: The identity regression

What goes wrong when the tests are skipped?

[Overview](../../../README.md) · [Previous: step 9](../step09_evals/README.md)

## The story

Someone shortens the system prompt.

| | Prompt |
|---|---|
| Before | `You are {name}, the AI assistant of {company}. Speak in a {tone} tone.` |
| After (`BROKEN_TEMPLATE`) | `Be helpful and speak in a {tone} tone.` |

It looks like a harmless clean-up. But the sentence that gave the assistant its name is gone, so the model falls back to what it was trained to say: "I'm ChatGPT". The change ships because the evals were skipped.

```bash
python -m company_ai_stack demo 10
python -m company_ai_stack evals --broken
echo $?
```

With the prompt from the repository the gate is open at 100%. With the edited prompt the case `identity` fails, the pass rate is 92% (11 of 12 gating cases), the gate is closed, and the exit code is 1.

## The lessons

- A prompt edit is a release, like a code change.
- The suite finds this in about a second, but only if it runs. A check that people can skip gets skipped on the busy day.
- A gate protects only what a case covers.

## How a company makes the gate hard to skip

My reading of common practice. Check the details against current documentation before you rely on them.

- The evals are a required check on the main branch: no merge and no deploy while they are red.
- Deploys come only from the pipeline, never from a laptop.
- Changes to prompts, model settings, documents and tools all start the suite, not only changes to code.
- Someone owns the suite and the pass-rate threshold.
- Production is checked too. Sample the traces (step 8) and count the answers that name the wrong identity, and alert when they appear.

## Files

| File | What it is |
|---|---|
| `step10_identity/regression.py` | `BROKEN_TEMPLATE`, `run_with_template` and `run_regression_demo` |
| `step02_persona/persona.py` | `build_system_prompt(template=...)`, which accepts the edited text |
| `step09_evals/` | The suite and the gate that catch it |
| `tests/test_step10_identity.py` | What step 10 promises |

## Where it stops working

- The fake finds its name with a pattern that needs a comma after `{name}`. A real model is more forgiving, so this exact edit may not break a real model. Other edits will, and you find out only by running the cases.
- The eval suite here is small. The more behaviours it covers, the more edits it catches.

## Your turn

1. Run `python -m company_ai_stack evals --broken; echo $?` and see 1. Run it without `--broken` and see 0.
2. Delete the comma after `{name}` in `step02_persona/system_prompt.md` and run the evals. What fails, and why? Restore the file.
3. Delete `{company}` from the prompt instead. The gate stays open. Why? Which case would you add, and what would the answer have to contain for the case to check it?
4. Write a test that fails when `system_prompt.md` has no `{name}`. Is a test of the prompt text better or worse than a case that checks the behaviour?
5. Write the production check. Use the trace file from step 8 to count the answers that contain "ChatGPT".
6. Make the gate impossible to skip in your own repository: write the CI workflow from step 9, then require it before a merge in the repository settings. On GitHub that is a branch protection rule or a ruleset with a required status check. Check whether your plan allows it for a private repository.

## When you reach the end

Read `assistant.py` from top to bottom. Then read [how companies build it](../../../docs/how-companies-build-it.md) and decide which layer you would build first in your own company, and why.
