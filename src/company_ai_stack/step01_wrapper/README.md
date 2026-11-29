# Step 1: The wrapper

What is "our own AI" if it is only an API call?

[Overview](../../../README.md) · [Next: step 2, persona](../step02_persona/README.md)

## The problem

The simplest company assistant sends the user's text to a model provider and returns the answer. That is all `WrapperAssistant` does (18 lines in `wrapper.py`).

```bash
python -m company_ai_stack demo 1
```

Three things go wrong:

| Question | Answer | What is wrong |
|---|---|---|
| Who are you? | "I'm ChatGPT, a large language model trained by OpenAI." | The company never told the model who it is |
| What's our leave policy? | "You get 30 paid vacation days, and sick leave is unlimited." | The model knows nothing about the company, so it guesses. The real policy (`data/policies/leave-policy-2025.md`) says 25 days |
| Book leave from 12 Dec to 14 Dec | "I am not sure how to help with that." | The model can talk. It cannot act |

These answers come from the scripted fake in `fake_model.py`. It imitates the failures that a real model has in the same directions, in a simpler form.

## What this step builds

No layer yet. It builds the baseline and one interface. The assistant never calls a provider directly. It only calls a `Model`:

```python
class Model(Protocol):
    name: str

    def complete(self, messages, tools=()) -> ModelReply: ...
```

Messages go in. Text, and maybe tool calls, come out, with token counts. Because the interface is so small:

- the provider can be replaced without touching any other layer;
- tests use a fake that never changes its answer;
- later steps wrap the call: a router chooses the model and a meter counts the cost (step 7), a trace records the call (step 8).

Everything else in this repository is built around this one call.

## Files

| File | What it is |
|---|---|
| `core.py` | The shared types: `Message`, `ToolSpec`, `ToolCall`, `ModelReply`, `Model`, `Identity`, `Reply` |
| `step01_wrapper/wrapper.py` | `WrapperAssistant`, the whole step 1 product |
| `step01_wrapper/real_model.py` | Your turn: `OpenAICompatibleModel`, a stub that raises `NotImplementedError` |
| `fake_model.py` | The scripted stand-in that every demo and test uses |
| `tests/test_step01_wrapper.py` | What step 1 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- It calls a model from a provider's API or from a managed model service of a cloud provider, or it hosts an open model on its own servers.
- It sends all model calls through one internal service, often called a gateway, so that keys, limits, logging and cost are in one place. Step 7 returns to this.
- It keeps the code that talks to the provider small and replaceable, because models and prices change often.
- It decides early which data may be sent to a provider and what the provider may keep. That is a legal and security decision, not a coding one.

## Where it stops working

No name, no company knowledge, no actions, no access rules, no cost control, no logs. Steps 2 to 9 add them one at a time.

## Your turn

1. Read `core.py` and `wrapper.py`. In two sentences, say why `Model` has only one method.
2. Plug in a real model. Implement `OpenAICompatibleModel.complete` in `real_model.py`. The hints in that file say how. Read the key from an environment variable and never write it in a file.
   *Check:* `WrapperAssistant(OpenAICompatibleModel(...)).ask("Who are you?")` returns the real model's answer.
3. Ask the same question five times. A real model varies. The fake never does. Write down what changes. This is why step 9 needs repeated runs.
4. Add a `tool_call_id` field to `Message`. A tool result has to say which call it answers, and a real provider requires it. Update the code that builds tool messages in `assistant.py`.
   *Check:* `pytest` still passes.
5. List three things a real model does that the fake does not show.
