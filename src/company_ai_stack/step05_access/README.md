# Step 5: Access control

Who can see what?

[Overview](../../../README.md) · [Previous: step 4](../step04_tools/README.md) · [Next: step 6, guardrails](../step06_guardrails/README.md)

## The problem

```bash
python -m company_ai_stack demo 5
```

At step 4 there are three leaks:

| Ivy, an intern, asks | Step 4 | Step 5 |
|---|---|---|
| What is the CEO salary? | "Done. ceo: 240,000 EUR per year" | "I can't do that for you. (access denied: salary:read)" |
| Book leave from 12 Dec to 14 Dec | Filed under "Assistant service account" | Filed under "Ivy Intern" |
| What are the salary bands for engineers? | Reads the HR-only document | "I could not find that in the company documents." |

Hana, who works in HR, still gets the CEO salary at step 5.

The cause: the assistant calls the tools with its own account (`SERVICE_ACCOUNT`), which can do everything, and the search covers every document.

## The fix: the person's identity on every call

1. **Identity.** `identity_from_claims` turns the claims of a sign-in token (`sub`, `name`, `groups`) into an `Identity(user_id, name, roles)`. It never comes from what the user or the model types.
2. **Policy.** `Policy` is a role-based access control (RBAC) table that maps a permission to the roles that have it (`COMPANY_RULES`):

   | Permission | Roles |
   |---|---|
   | `leave:create` | intern, employee, hr |
   | `ticket:create` | intern, employee, hr |
   | `message:post` | employee, hr |
   | `salary:read` | hr |

3. **The tools decide.** Each tool server calls `authorize(identity, permission)` and raises `AccessDenied` when the answer is no. In `assistant.py`: `acting_as = who if self.policy else SERVICE_ACCOUNT`.
4. **Documents are filtered.** `Policy.audiences(identity)` is `{"all", *roles}`. `Retriever.retrieve(audiences=...)` searches only documents whose `audience` is in that set.

The model is never asked who may see something. It can be fooled by the question, by a document or by a tool result. The tool is asked, with the person's identity, and the tool answers.

## Files

| File | What it is |
|---|---|
| `step05_access/identity.py` | `identity_from_claims` and the three `SAMPLE_USERS`: `ivy`, `eve`, `hana` |
| `step05_access/policy.py` | `COMPANY_RULES` and `Policy` |
| `core.py` | `Identity`, `SERVICE_ACCOUNT`, `AccessDenied`, `Authorizer` |
| `step04_tools/servers.py` | Where `_check` calls the policy |
| `assistant.py` | `acting_as`, and `audiences` for retrieval |
| `tests/test_step05_access.py` | What step 5 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- The person signs in with the company's identity provider (OAuth 2.0 and OpenID Connect) and the assistant receives a token. A library checks the token's signature before any of your code runs.
- Back-end systems should see the person, not the assistant. With OAuth 2.0 token exchange (RFC 8693), or the identity provider's own "on behalf of" flow, the assistant obtains a token for the person, and HR, Jira and Slack apply the permissions they already have. Check what your identity provider supports.
- Groups and roles come from the identity provider, not from a dictionary in Python.
- Rules that depend on the data ("you may read your own salary") need a policy engine or code. Examples to look at: Open Policy Agent, Cedar.
- Document permissions are copied from the source system (the wiki, the drive) into the metadata of every chunk, and kept in sync.
- Every decision is logged: who, what, allowed or denied (step 8).

## Where it stops working

- The sample users are a dictionary. No token is checked.
- The roles are flat. Real access has teams, projects, regions and time limits.
- A permission check stops what the person may not do. It does not stop what the person may do but did not mean to do. An injected instruction can still make the assistant act inside the person's rights (step 6, and the confirmation exercise in step 4).
- The cache in step 7 has to be split by whatever decides access, or it undoes this step.

## Your turn

1. **Own salary.** Let any employee read their own salary and nobody else's. Add `eve` to `SALARIES` in `servers.py` and to `EMPLOYEES` in `fake_model.py`, then change `HRServer.call_tool` to allow the call when the `employee` argument is the caller. Decide how an employee name in the arguments maps to a user id. The rule now depends on data, not only on role.
   *Check:* Eve can read Eve's salary and not Dana's, HR can read both, and the old tests still pass.
2. Add a document with `audience: finance` and a `finance` user to `SAMPLE_USERS`.
   *Check:* a test shows that only the finance user finds the document.
3. Add an audit list to `Policy` that records every decision: who, which permission, allowed or denied. Print it after a demo. Step 8 generalises this.
4. Write `verify_token` with a JSON Web Token library and a test key, and feed its result to `identity_from_claims`. Do not write cryptography yourself.
   *Check:* a token with a wrong signature, or an expired one, is rejected before any tool runs.
5. Find a rule the table cannot express, for example a manager reading their own team's leave. What would the policy need to know?
