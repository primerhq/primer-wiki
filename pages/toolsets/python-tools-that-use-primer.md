---
title: "Python tools that use primer"
summary: "How the code of a Python tool runs agents, reads and writes collections and files, and calls other tools."
audience: user
order: 5
related: [toolsets/python-toolsets, agents/invoke-an-agent, approvals/policies]
---
## What it is
A Python tool with a parameter named `ctx` can use primer from its code. It does a fixed series of steps without a model in between, and puts an agent where thinking is needed. Nothing is imported or installed, and the tool needs no key.

## Concepts
| Call | What it does |
|---|---|
| `ctx.agents.invoke(agent, input)` | Runs the agent, waits, and returns its answer as text. |
| `ctx.collections.search(collection, query, limit=20)` | The passages found, as a list. |
| `ctx.collections.read(collection, path)` | The text of a document. |
| `ctx.collections.write(collection, path, text)` | Creates or replaces a document. |
| `ctx.collections.list(collection, folder="")` | The documents below a folder. |
| `ctx.files.read(path)`, `ctx.files.write(path, text)`, `ctx.files.list(path)` | Files of the workspace the tool was called from. |
| `ctx.tools.call("web__web_search", query="...")` | Any other tool, by its full name, with its arguments. |

- A call waits and returns a plain value: text, a number, a list or a dictionary.
- A call that fails raises `PrimerError`. It has a `type` (`not-found`, `forbidden`, `approval-required`) and a message. `PrimerError` is already defined in the module. An error the code does not catch becomes the tool's error.
- `ctx` is still the dictionary of the call's ids, so `ctx["session_id"]` works.
- The time limit counts the tool's own work. The clock stands still while primer answers, so a tool with a limit of 60 seconds may run an agent that needs ten minutes. The agent's own limits and a Stop still end it.
- Each call is allowed or refused by the access of the person the tool runs for, never of the person who wrote it. Somebody who may not see a collection gets `not-found`. The list of tools of the agent that called the Python tool does not limit the code.
- The code may do whatever that person may, also change settings when an admin runs it. Run tools only from people you trust.
- In a page the code is held to what a page may do. It cannot name a secret with `${secret:NAME}` in a call there: put the reference in the toolset's `env` and read it with `os.environ`, which works everywhere.

## How to
1. Give the function a parameter named `ctx` and no annotation. It is not an argument of the tool, and the model does not see it.
2. Write the steps:

```python
@primer_tool(timeout_seconds=60)
def weekly_report(team: str, ctx) -> str:
    """Write the weekly report of a team.

    Use when someone asks for the weekly report of a team.

    Args:
        team: The name of the team.
    """
    notes = ctx.collections.search("team-notes", team, limit=5)
    try:
        report = ctx.agents.invoke("report-writer", f"Write the report of {team} from: {notes}")
    except PrimerError as error:
        return f"The report was not written: {error}"
    ctx.files.write(f"reports/{team}.md", report)
    return report
```

3. Create the toolset with `crud__create_python_toolset`, or change one you have (see [Python toolsets](toolsets/python-toolsets)).
4. Share the collections and agents the code uses with the people who will use the tool.

## Gotchas
- Nothing in the code can wait for a person. A tool that waits (`system__ask_user`, `system__wait_for_event`) is refused with `cannot-wait`, and one that needs an approval with `approval-required`, before it does anything. To have a person agree, put the approval policy on the Python tool itself.
- An agent that asks a question or needs an approval ends there, and `invoke` raises `needs-a-person` with the question in the message. What the agent did before stays done. Return the question, so that the model can ask it.
- The code acts as the person the tool runs for, not as its author. Access to the toolset is not access to what the code uses: a call to a collection, agent or tool this person may not use is refused, also where the author may. A Python tool cannot be called over MCP.
- The second function of a tool that waits (`@resumes`) uses primer too, with a parameter `ctx` beside `payload` and `meta`. It cannot wait again and cannot run a graph.
- When primer stops in the middle of a turn, the turn runs again, and the tool with it. The second function can run again in the same way. Code that writes should be safe to run twice.
- Calls from inside calls end at five with `too-deep`: a tool that runs an agent that uses the same tool, and so on.
- `ctx.files` raises `no-workspace` when the tool was called without a workspace, for example from a page.
- In a page, run an agent with `primer.runAgent`: it gets a session, and can wait. An agent a page runs with `primer.callTool("system__invoke_agent")`, or through `ctx.agents.invoke` in a tool it calls, has no session. Its tools act as the viewer and its Python tools use primer, but a tool that waits is refused.
- The code never runs inside a workspace, so `open("notes.md")` finds no file of it. Use `ctx.files`, which works for every kind of workspace.

## Related
[Python toolsets](toolsets/python-toolsets), [run an agent from a turn](agents/invoke-an-agent), [approval policies](approvals/policies), [files and log](workspaces/files-and-log).
