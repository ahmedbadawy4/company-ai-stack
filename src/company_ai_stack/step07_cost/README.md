# Step 7: Cost

How do you stop paying for every "hi"?

[Overview](../../../README.md) · [Previous: step 6](../step06_guardrails/README.md) · [Next: step 8, observability](../step08_observability/README.md)

## The problem

Ten thousand employees say "Hi". Every greeting is a model call.

```bash
python -m company_ai_stack demo 7
```

| | Model calls | Cost (made-up prices) |
|---|---|---|
| Without step 7 | 10,000 | 4.50 EUR |
| With step 7 | 1 | about 0 EUR |

## The fix: three parts

1. **Semantic cache.** `SemanticCache` stores answers by the meaning of the question, not by its exact text. "Hi" and "hello!" find the same entry, because their similarity is at least 0.9. The cache is split by a `scope`, which here is the person's roles.
2. **Model router.** `Router.choose` sends a simple question to the small, cheap model and a hard one to the frontier model. The order matters: look in the cache first, and only then choose a model.
3. **Cost meter.** `CostMeter` counts the calls and the money for every model. `PRICES` are invented, in EUR per 1,000 tokens.

In `Assistant._answer` the order is: cache, then route, then the model call.

The demo also shows that a hard question still goes to the big model:

```text
'Hi'                                                   -> small
'Compare the leave policy with the expenses policy '   -> frontier
```

## Two traps built in

- **Scope.** An answer made for an HR user must never go to an intern. The cache scope is the sorted roles (`scope = ",".join(sorted(who.roles))` in `assistant.py`). Without it the cache would undo step 5: a cache hit skips retrieval, so it skips the document filter too (exercise 2 shows this).
- **Tool results.** What a tool returned is never cached (`if self.cache and not reply.tool_results`). Such an answer holds personal or live data.

## Files

| File | What it is |
|---|---|
| `step07_cost/cache.py` | `SemanticCache` |
| `step07_cost/router.py` | `Router` |
| `step07_cost/meter.py` | `CostMeter` and the made-up `PRICES` |
| `core.py` | `estimate_tokens` and `is_hard_question` |
| `assistant.py` | The cache and route spans, and the meter in `_call_model` |
| `tests/test_step07_cost.py` | What step 7 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- An LLM gateway: one service in front of the providers that handles keys, rate limits, budgets for each team, caching, routing, fallbacks and logging.
- Provider features. Prompt caching (a cheaper price for a repeated start of the prompt) is a different thing from the semantic cache here. Some providers also offer batch interfaces for work that can wait. Read the current documentation.
- A cache needs an expiry, a way to clear entries when documents change, a scope that covers everything that decides who may see an answer, and a measured rate of wrong hits.
- Routers are often small classifiers or rules, and they are wrong sometimes. A wrong route means a worse answer, so measure it with evals (step 9).
- Budgets and alerts for each team and each day.

## Where it stops working

- The router uses the same rule that the fake small model fails on, so it is right by construction. Real questions are not that tidy.
- The scope is roles only. That is correct only while everything personal arrives through tools. If a person's name or data is in the prompt, scope by person.
- Different questions can look alike. "How many days of annual leave do I get" and "How many days of sick leave do I get" score 0.67 with the toy embedder. At a threshold of 0.6 they would share an answer.
- The prices are invented and the token counts are estimates (about 1.3 per word).

## Your turn

1. Lower `SemanticCache.threshold` until two different questions share an answer. Write down the value and the pair.
2. Remove the scope on purpose. In `Assistant._answer`, set `scope = ""`. Ask "What are the salary bands for engineers?" as Hana, then as Ivy.
   *Check:* Ivy now gets the HR-only answer from the cache, with `cache_hit=True`. Restore the scope and add a test that Ivy gets "I could not find that in the company documents."
3. Give cache entries a time to live, and clear the cache when the documents change. Test it with a fake clock.
4. Write a router that can be wrong (word count and a keyword list). Run the evals, measure how often the small model's answer fails and how much money you save, then decide the trade-off and write it down.
5. Add a daily budget to `CostMeter`. When it is spent, either send everything to the small model or refuse. Which is better for the users?
