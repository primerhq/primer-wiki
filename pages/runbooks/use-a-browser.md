---
title: Use a browser
summary: Drive a real browser inside a workspace to click, fill and read a page a fetch cannot reach, with its logins kept in the workspace.
tools: [workspaces__list_workspace_templates, workspaces__get_workspace_template, workspaces__list_workspaces, workspaces__create_workspace, workspace__exec, workspace__write, client__open_file, workspaces__create_workspace_template, system__describe_tool]
related: [purpose-map, web/search-and-fetch, workspaces/templates, workspaces/in-session-file-tools, human-in-the-loop/open-file, runbooks/conventions]
runbook:
  kind: procedure
  does: "Drive a real browser inside a workspace to click, fill or read a page a fetch cannot reach."
  inputs:
    - "a privileged local browser template an admin has shared with the runner"
    - "the page or site, and what to do there"
    - "a saved login, when the site needs one"
  outputs:
    - "the result, with the screenshot paths"
  invokes: []
---

## Goal
Open a real, scriptable browser inside a workspace for a page that a fetch tool cannot read or act on: a page that needs a click, a filled form, a login, or that hides its content behind a bot check. Keep one browser open at a time, close it when the task is done, and keep its logins and saved state inside the workspace, never on the shared host.

## Preconditions
Every check below is a read; finish it before any write.

1. A privileged local template for the browser exists, and the runner can read it (an admin shares it: see the admin-only part at the end). List templates with `workspaces__list_workspace_templates` ([reference](reference/tools/workspaces/list_workspace_templates)):

```json
{"tool":"workspaces__list_workspace_templates","arguments":{"limit":20}}
```

Read the one built for this (the worked id below is `browser`) with `workspaces__get_workspace_template` ([reference](reference/tools/workspaces/get_workspace_template)):

```json
{"tool":"workspaces__get_workspace_template","arguments":{"id":"browser"}}
```

Expected: `backend.kind` is `local` and `backend.privileged` is `true`. If no such template is readable, stop and ask an admin to create one.

2. The runner's own kept browser workspace, one per person who keeps logins in it. List with `workspaces__list_workspaces` ([reference](reference/tools/workspaces/list_workspaces)):

```json
{"tool":"workspaces__list_workspaces","arguments":{"retention":"kept","q":"browser","limit":20}}
```

Expected: zero or one row owned by the runner. Zero means Step 1 below creates it.

## Roles and gates
- runner: `user`. Reading the privileged template needs `read` access, which only an admin's share grants ([workspace templates](workspaces/templates)). Creating the kept workspace needs the ordinary create access every user has. Using it, exec, write and opening a file for the person, needs `full` access on that workspace, the same as any workspace.
- `workspace__exec`, `workspace__write` and `client__open_file` are core session and client tools, not a policy-gated toolset's tool: they carry no approval policy ([in-session file tools](workspaces/in-session-file-tools), [open a file for the user](human-in-the-loop/open-file)). The one write behind a gateable toolset is `workspaces__create_workspace`; its shipped gate is `none` today. Read the live policy before relying on that with `system__describe_tool` ([reference](reference/tools/system/describe_tool)):

| scoped write | shipped gate | who approves / card |
|---|---|---|
| `workspaces__create_workspace` | none | no shipped approval card |

```json
{"tool":"system__describe_tool","arguments":{"toolset_id":"workspaces","tool_name":"create_workspace"}}
```

## Steps
### 1. Find or create the kept browser workspace
When Preconditions found no row, create one from the browser template:

```json
{"tool":"workspaces__create_workspace","arguments":{"id":"my-browser","template_id":"browser","purpose":"A real browser, kept across tasks, for pages a fetch cannot reach.","retention":"kept"}}
```

Expected: the stored row, `phase=pending` then `running`. Keep the returned id for every later call; `my-browser` is a worked example, not a reserved name.

### 2. Install agent-browser once
Check whether the wrapper already exists:

```json
{"name":"workspace__exec","arguments":{"command":"test -x bin/agent-browser && echo yes || echo no","description":"check whether the agent-browser wrapper is installed","access":"read"}}
```

When it answers `no`, install the CLI and the browser it drives. These two lines are the only place a bare `agent-browser` command belongs; every later command goes through the wrapper, so its state stays in the workspace instead of the shared host home:

```json
{"name":"workspace__exec","arguments":{"command":"npm install -g agent-browser","description":"install the agent-browser CLI"}}
```

```json
{"name":"workspace__exec","arguments":{"command":"agent-browser install","description":"download the Chrome for Testing build agent-browser drives","timeout_ms":300000}}
```

Write the wrapper, verbatim:

```json
{"name":"workspace__write","arguments":{"path":"bin/agent-browser","content":"#!/bin/sh\n# Runs agent-browser with this workspace's own home, so its vault, saved state and config stay here.\nhere=\"$(cd \"$(dirname \"$0\")/..\" && pwd)\"\nmkdir -p \"$here/.browser-home\"\nHOME=\"$here/.browser-home\" exec agent-browser \"$@\"\n"}}
```

Then make it runnable:

```json
{"name":"workspace__exec","arguments":{"command":"chmod +x bin/agent-browser","description":"make the agent-browser wrapper runnable"}}
```

### 3. Open, act and screenshot, one browser per task
Name the task's session and open the page:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check open https://example.com/invoices","description":"open the page for this task"}}
```

Read what is on the page before acting on it:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check snapshot -i","description":"read the page's interactive elements","access":"read"}}
```

Act on a ref the snapshot named, for example a click:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check click @e14","description":"open the invoice the task needs"}}
```

Save what the page shows, and let the person see it:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check screenshot screenshots/invoice-check/01-invoice.png","description":"save a screenshot of the result","writes":["screenshots/"]}}
```

```json
{"name":"client__open_file","arguments":{"path":"screenshots/invoice-check/01-invoice.png"}}
```

Close the browser once the task is done, before starting the next task's session:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check close","description":"close the browser at the end of the task"}}
```

Keep one browser open at a time in the workspace: open the next task's session only after the previous one closed.

### 4. Log in without a password on a command line
A tool argument and a shell command both end up in the transcript or the process list, so the password itself never goes through either. The person types it directly into the console's attached terminal for this workspace, not through a tool call ([not-agent-callable](not-agent-callable)):

```bash
bin/agent-browser auth save acme --password-stdin
```

They are prompted for the account name, then type or paste the password, which `agent-browser` reads from its own standard input. Once it is saved, sign in for a task:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check auth login acme","description":"sign in with the saved credential"}}
```

### 5. When the page shows a bot wall, switch to Camoufox
A page that fails with `navigator.webdriver` visible, or that otherwise answers differently to Chrome than to a real browser, needs a stealthier engine. Install Camoufox once, into its own virtual environment (an unmanaged install into the host's own Python refuses):

```json
{"name":"workspace__exec","arguments":{"command":"python3.11 -m venv .venv-cam && .venv-cam/bin/pip install 'camoufox[geoip]' && .venv-cam/bin/python -m camoufox fetch","description":"install Camoufox into its own virtual environment","timeout_ms":600000}}
```

Find the installed binary and note its path in `agents.md` ([agents.md](workspaces/agents-md)), so the next task does not repeat the install:

```json
{"name":"workspace__exec","arguments":{"command":"find \"$HOME/Library/Caches\" -iname camoufox -type f 2>/dev/null","description":"find the installed Camoufox binary","access":"read"}}
```

Open through the wrapper with the Firefox engine and that path:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --engine firefox --executable-path \"<path from agents.md>\" --session invoice-check open https://example.com/invoices","description":"open the page through Camoufox"}}
```

The rest of the loop, snapshot, act, screenshot, close, stays the same.

## Verification
- The task's last screenshot exists:

```json
{"name":"workspace__exec","arguments":{"command":"test -f screenshots/invoice-check/01-invoice.png && echo found","description":"confirm the screenshot was written","access":"read"}}
```

Expected: `found`, confirming the file the person was shown actually exists, not just that the call answered.

- The browser is closed, so nothing is left running for the next task to collide with:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --session invoice-check get url","description":"confirm the session has no open browser after close","access":"read"}}
```

Expected: the session reports it has no open browser, not a stale page.

## Refusal and failure
| result | meaning and next move |
|---|---|
| `type=not-found` | the named template or workspace does not exist. Recheck the Preconditions; if the template is missing, ask an admin for it (below). |
| `type=forbidden` | the runner cannot read the privileged template, or lacks `full` access to the kept workspace. Ask whoever shares the template, or the workspace's owner, rather than retrying with a different id. |
| a non-zero exit from an `agent-browser` command | read stderr in the result. A bind or path-resolution failure under a plain, non-privileged template is the sandbox refusing the browser's own daemon socket or Node's module resolution: use the browser template from the admin-only part, not an ordinary local one. |
| the page still shows a bot wall after the Camoufox switch | stop and report it. This runbook covers one engine switch, not a general bypass. |

## Related
- [search and fetch](web/search-and-fetch): read a page as markdown first; come here only when that is not enough.
- [workspace templates](workspaces/templates): the template this runbook builds its workspace from.
- [in-session file tools](workspaces/in-session-file-tools): the exec and write tools every step uses.
- [open a file for the user](human-in-the-loop/open-file): showing the person a screenshot.
- [runbook conventions](runbooks/conventions): the structure this page follows.

## Admin only: create the browser template
> Admin only: a run below admin gets `forbidden` on these calls; ask an admin.

A privileged local template runs every command unwrapped, with the host's own access: anyone it is shared with can reach past this one workspace into whatever the host process can reach. Share it only with people already trusted with that ([workspace templates](workspaces/templates)). Create it with the idle timeout and a short socket directory agent-browser needs (a workspace-rooted path can be longer than the Unix domain socket limit), and, only on a host behind a TLS-intercepting proxy, its CA bundle variables:

```json
{"tool":"workspaces__create_workspace_template","arguments":{"entity":{"id":"browser","description":"A privileged local workspace for driving a real browser","provider_id":"local","backend":{"kind":"local","privileged":true},"env":{"AGENT_BROWSER_IDLE_TIMEOUT_MS":"600000","AGENT_BROWSER_SOCKET_DIR":"/tmp/ab-sock"}}}}
```

Share it ([access policy](runbooks/access-policy)) only with the people who will use it. Everyone else keeps using an ordinary, sandboxed local template, which cannot run a browser at all: it refuses the daemon's own socket bind and, for a plain Node install, the module resolution a browser driver needs.
