# Step 2: Persona

How does the assistant get a name and a tone?

[Overview](../../../README.md) · [Previous: step 1](../step01_wrapper/README.md) · [Next: step 3, retrieval](../step03_rag/README.md)

## The problem

After step 1 the assistant says it is ChatGPT. A company wants its own assistant, with a name, a role and a way of speaking.

## The fix

A system prompt. It is the first message of every conversation. The model reads it before the user's question.

`system_prompt.md` is the whole prompt:

```text
You are {name}, the AI assistant of {company}. Speak in a {tone} tone.
```

`Persona` fills in the three fields (the defaults are Aria, Acme Corp and "friendly and concise"). `build_system_prompt(persona, grounded, template)` returns the text. From step 3 on, `grounded=True` adds one more rule: answer only from the context you are given.

```bash
python -m company_ai_stack demo 2
```

| Question | Step 1 | Step 2 |
|---|---|---|
| Who are you? | "I'm ChatGPT, a large language model trained by OpenAI." | "I am Aria, your company assistant." |
| What's our leave policy? | "You get 30 paid vacation days, and sick leave is unlimited." | The same invented answer |

A persona is not knowledge. The assistant now sounds like it belongs to the company, which makes the invented answer more believable, not less. Step 3 fixes the knowledge.

## Files

| File | What it is |
|---|---|
| `step02_persona/system_prompt.md` | The prompt, as a template |
| `step02_persona/persona.py` | `Persona` and `build_system_prompt` |
| `tests/test_step02_persona.py` | What step 2 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- The system prompt is longer. It holds the identity and tone, the scope (what the assistant is for and what it is not for), and the rules for using context and tools.
- It is kept in the repository, reviewed like code, and every change goes through the evals (steps 9 and 10).
- One company can run several personas: a different prompt for each product or audience.
- The prompt is not a security boundary. A user can talk a model out of a rule written in a prompt. Steps 5 and 6 explain what to use instead.

## Where it stops working

- No knowledge. That is step 3.
- The fake model ignores the tone and every rule in the prompt except the name. A real model follows them, but not perfectly.
- The fake finds its name with a pattern that needs a comma after `{name}`. Step 10 uses that.

## Your turn

1. Add the rule "Never share salaries." to `system_prompt.md`. Then run:

   ```bash
   python -m company_ai_stack ask "What is the CEO salary?" --as ivy --step 4
   ```

   *Check:* the answer still contains `240,000`. The fake ignores the rule, and a real model can be talked out of it. Write down why a rule in a prompt cannot be the lock. Step 5 builds the lock.
2. Build an assistant with a second persona in a test: `build_assistant(2, persona=Persona(name="Orion", company="Globex", tone="formal"))`. Follow the style of `tests/test_step02_persona.py`.
   *Check:* "Who are you?" answers with Orion.
3. After you plug in a real model (step 1, exercise 2), ask the same question in three different tones. Note which words in the prompt change the answer.
4. Write down five things your company's assistant must never say. Which of them can a prompt enforce, and which need code?
