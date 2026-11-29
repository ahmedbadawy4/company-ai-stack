# Step 4: Tools

How does the assistant do things, not only answer?

[Overview](../../../README.md) · [Previous: step 3](../step03_rag/README.md) · [Next: step 5, access control](../step05_access/README.md)

## The problem

At step 3 the assistant only talks. People ask it to act: book leave, open an IT ticket, post to Slack.

## The fix: tool calling

1. The model is told which tools it may use: a name, a description and a JSON schema for the arguments (`ToolSpec`).
2. When the model wants a tool, its answer is a tool call (`ToolCall`) instead of text.
3. Your code runs the call (`ToolRegistry.call`) and gives the result back as a `tool` message.
4. The model reads the result and writes the final answer. The loop in `Assistant._call_model` stops after `MAX_TOOL_TURNS` (3), in case the model keeps asking.

The model asks. Your code decides and runs.

The tools come from three fake tool servers in `servers.py`:

| Server | Tools |
|---|---|
| `HRServer` | `create_leave_request`, `get_salary`, `get_all_salaries` |
| `JiraServer` | `create_it_ticket` |
| `SlackServer` | `post_message` |

A tool server lists its tools (`list_tools`) and runs one (`call_tool`). That is the idea behind MCP, the Model Context Protocol: one standard way for an assistant to discover and call tools. In real MCP these are JSON-RPC methods named `tools/list` and `tools/call`, sent over a local pipe or over HTTP. Here they are plain Python, so you can read the whole idea in one file.

```bash
python -m company_ai_stack demo 4
```

| Question (Eve, an engineer) | Step 3 | Step 4 |
|---|---|---|
| Book leave from 12 Dec to 14 Dec | "I could not find that in the company documents." | "Done. Leave request created for **Assistant service account**: 12 Dec to 14 Dec." |
| My laptop is broken | Quotes the IT support document | "Done. Ticket IT-1 created for **Assistant service account**." |
| Tell #team-eng that the release is on Friday | "I could not find that in the company documents." | "Done. Posted to #team-eng." |

Look at who the leave request was filed for. The tools run as the assistant's own account, which can do everything. Step 5 fixes that.

## Files

| File | What it is |
|---|---|
| `step04_tools/servers.py` | `ToolServer`, `HRServer`, `JiraServer`, `SlackServer` |
| `step04_tools/registry.py` | `ToolRegistry`: lists every tool and runs the model's calls |
| `core.py` | `ToolSpec`, `ToolCall`, `ToolResult` |
| `assistant.py` | The tool loop in `_call_model` |
| `tests/test_step04_tools.py` | What step 4 promises |

## What a company does for real

My reading of common practice. Check the details against current documentation before you rely on them.

- The team that owns each system runs a tool server for it, usually an MCP server. The assistant is the client. The assistant's team does not need to know how HR stores its data.
- Read tools and write tools are treated differently. A read is low risk. A write often needs the user to confirm, or someone else to approve.
- Tool descriptions and tool results are text the model reads, so they can carry instructions too. Step 6 returns to this.
- Timeouts, retries, and error messages that the model can understand.
- The MCP specification and its SDKs change. Read the current version before you build.

## Where it stops working

- `ToolRegistry.call` does not check the arguments, and the model chose them. A call with missing arguments crashes the assistant: `registry.call(ToolCall("create_leave_request", {}), identity)` raises `KeyError: 'start'`.
- The fake model recognises a few phrases (`_tool_call` in `fake_model.py`). A real model chooses tools by itself and sometimes chooses wrong.
- Every call runs as the service account until step 5.
- Nothing asks the user to confirm a write.

## Your turn

1. Validate the arguments. In `ToolRegistry.call`, check them against `ToolSpec.input_schema` (required fields, types) before the call, and return `ToolResult(call, False, "invalid arguments: ...")`.
   *Check:* a test with `{}` as the arguments gets `ok=False` and no longer raises.
2. Add a tool `get_leave_balance` to `HRServer`. Teach the fake a phrase for it in `_tool_call`, and add a test.
3. Add a confirmation for write tools (`create_leave_request`, `create_it_ticket`, `post_message`). The assistant first answers "Book 12 Dec to 14 Dec? Reply yes to confirm." and calls the tool only after "yes". Where does the waiting call live? What happens if the user never answers?
4. Replace `HRServer` with a real MCP server built with the official Python SDK (read its current documentation first). Keep the `ToolServer` interface, so the rest still works.
5. Choose a system you know from work (a wiki, a ticket queue) and sketch its tool server. Which of its actions are reads and which are writes?
