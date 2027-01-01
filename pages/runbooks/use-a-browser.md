---
title: Use a browser
summary: Drive a real browser inside a workspace to click, fill and read a page a fetch cannot reach, with its logins kept in the workspace.
tools: [workspaces__list_workspace_templates, workspaces__get_workspace_template, workspaces__list_workspaces, workspaces__create_workspace, workspace__exec, workspace__write, client__open_file, workspaces__create_workspace_template, workspaces__list_workspace_provider_choices, system__describe_tool, system__ask_user]
related: [purpose-map, web/search-and-fetch, workspaces/templates, workspaces/in-session-file-tools, human-in-the-loop/open-file, human-in-the-loop/ask-user, runbooks/conventions]
runbook:
  kind: procedure
  does: "Drive a real browser inside a workspace to click, fill or read a page a fetch cannot reach."
  inputs:
    - "a browser template: a container image that has a browser, or a privileged local template an admin has shared with the runner"
    - "the page or site, and what to do there"
    - "a person to sign in by hand, when the site needs it"
  outputs:
    - "the result, with the screenshot paths"
  invokes: []
---

## Goal
Open a real, scriptable browser inside a workspace for a page that a fetch tool cannot read or act on: a page that needs a click, a filled form, a login, or that hides its content behind a bot check. Close the browser when the task is done, and keep its logins and saved state inside the workspace, never on the shared host.

There are two kinds of browser workspace. A **container** (Docker, Podman or Kubernetes, also on a joined machine) runs an image that already holds the browser and `agent-browser`. A **privileged local** workspace runs on the server itself and needs the install of Step 2. Prefer the container: it needs no admin, and the page stays inside it.

## Preconditions
Every check below is a read; finish it before any write.

1. A template for the browser exists, and the runner can read it. List templates with `workspaces__list_workspace_templates` ([reference](reference/tools/workspaces/list_workspace_templates)):

```json
{"tool":"workspaces__list_workspace_templates","arguments":{"limit":20}}
```

Read the one built for this (the worked id below is `browser`) with `workspaces__get_workspace_template` ([reference](reference/tools/workspaces/get_workspace_template)):

```json
{"tool":"workspaces__get_workspace_template","arguments":{"id":"browser"}}
```

Expected: `backend.image` is a `primer-runtime-browser` image, or `backend.kind` is `local` and `backend.privileged` is `true`. If no such template is readable, [create one](#create-the-browser-template).

2. The runner's own kept browser workspace, one per person who keeps logins in it. List with `workspaces__list_workspaces` ([reference](reference/tools/workspaces/list_workspaces)):

```json
{"tool":"workspaces__list_workspaces","arguments":{"retention":"kept","q":"browser","limit":20}}
```

Expected: zero or one row owned by the runner. Zero means Step 1 below creates it.

## Roles and gates
- runner: `user`. A container template is the runner's own or a shared one. A privileged template needs an admin's share ([workspace templates](workspaces/templates)). Creating the kept workspace needs the ordinary create access every user has. Using it, exec, write and opening a file for the person, needs `full` access on that workspace, the same as any workspace.
- Watching the browser live needs `full` access. Taking control of it, which a person who signs in does, needs what the terminal needs: an admin, or `full` access on a workspace whose terminal an owner or admin turned on for users ([sharing and access](start-here/sharing-and-access)).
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

### 2. Install agent-browser once (privileged local only)
In a container the tool is there: skip this step, and write `agent-browser` wherever a call below says `bin/agent-browser`. In a local workspace, check whether the wrapper already exists:

```json
{"name":"workspace__exec","arguments":{"command":"test -x bin/agent-browser && echo yes || echo no","description":"check whether the agent-browser wrapper is installed","access":"read"}}
```

When it answers `no`, install the CLI first. This is the only place a bare `agent-browser` command belongs; it only installs the native binary, before any browser or state exists for it to put anywhere:

```json
{"name":"workspace__exec","arguments":{"command":"npm install -g agent-browser","description":"install the agent-browser CLI"}}
```

Write the wrapper, verbatim, before downloading the browser: `agent-browser install` saves Chrome for Testing under whichever home is active when it runs, so installing it before the wrapper exists puts the browser under the shared host home, where the wrapper's own, later calls (`HOME` set to `.browser-home`) cannot find it.

```json
{"name":"workspace__write","arguments":{"path":"bin/agent-browser","content":"#!/bin/sh\n# Runs agent-browser with this workspace's own home, so its vault, saved state and config stay here.\nhere=\"$(cd \"$(dirname \"$0\")/..\" && pwd)\"\nmkdir -p \"$here/.browser-home\"\nHOME=\"$here/.browser-home\" exec agent-browser \"$@\"\n"}}
```

Make it runnable, then download Chrome for Testing through it, so it lands under `.browser-home` where every later command looks for it:

```json
{"name":"workspace__exec","arguments":{"command":"chmod +x bin/agent-browser","description":"make the agent-browser wrapper runnable"}}
```

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser install","description":"download the Chrome for Testing build agent-browser drives, through the wrapper","timeout_ms":300000}}
```

After it succeeds, add one line to `agents.md` ([agents.md](workspaces/agents-md)) that agent-browser, the browser and the `bin/agent-browser` wrapper are installed, so a later task in this workspace skips the install.

### 3. Open, act and screenshot
Your session has its own browser: primer names it after the session (`AGENT_BROWSER_SESSION`), so leave `--session` out. A browser under another name is not the one a person sees in the console. Open the page:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser open https://example.com/invoices","description":"open the page for this task"}}
```

Read what is on the page before acting on it:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser snapshot -i","description":"read the page's interactive elements","access":"read"}}
```

Act on a ref the snapshot named, for example a click:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser click @e14","description":"open the invoice the task needs"}}
```

Save what the page shows, and let the person see it. `screenshot` does not create its destination folder, so make it first:

```json
{"name":"workspace__exec","arguments":{"command":"mkdir -p screenshots/invoice-check && bin/agent-browser screenshot screenshots/invoice-check/01-invoice.png","description":"save a screenshot of the result","writes":["screenshots/"]}}
```

```json
{"name":"client__open_file","arguments":{"path":"screenshots/invoice-check/01-invoice.png"}}
```

Close the browser once the task is done:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser close","description":"close the browser at the end of the task"}}
```

### 4. A sign-in is done by the person
Never ask for a password and never type one: a tool argument and a shell command both end up in the transcript. Open the login page, then ask with `system__ask_user` ([reference](reference/tools/system/ask_user)):

```json
{"name":"system__ask_user","arguments":{"prompt":"This site needs a sign-in. Press Open browser on this card, sign in on the page, then press Hand back."}}
```

The person signs in on the live page and hands back, which answers the question. Look at the page again before you go on:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser snapshot -i","description":"read the page after the sign-in","access":"read"}}
```

Primer then saves the cookies and page storage, so a later browser in this workspace starts signed in. The sign-ins belong to the workspace: its agents and everyone with `full` access on it can use them. **Clear sign-ins** in the browser pop-up removes them. When the person can only watch, they need the access above; do not ask for the password instead.

### 5. When the page shows a bot wall, switch to Camoufox
This step is for a privileged local workspace. The container image has Chromium only, so there report the bot wall.

A page that fails with `navigator.webdriver` visible, or that otherwise answers differently to Chrome than to a real browser, needs a stealthier engine. Install Camoufox once, into its own virtual environment (an unmanaged install into the host's own Python refuses). Camoufox needs Python 3.11 or newer; `python3.11` below is a worked example, use whichever interpreter on the host satisfies that:

```json
{"name":"workspace__exec","arguments":{"command":"python3.11 -m venv .venv-cam && .venv-cam/bin/pip install 'camoufox[geoip]' && .venv-cam/bin/python -m camoufox fetch","description":"install Camoufox into its own virtual environment","timeout_ms":600000}}
```

Ask Camoufox itself for the binary it installed, rather than guessing a cache path: `launch_options` resolves and returns the exact executable it would launch.

```json
{"name":"workspace__exec","arguments":{"command":".venv-cam/bin/python -c \"from camoufox.utils import launch_options; print(launch_options(headless=True)['executable_path'])\"","description":"ask Camoufox for its installed binary's path","access":"read"}}
```

Close the open browser first, since its engine is chosen when it starts, then open through the wrapper with the Firefox engine and that path:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser close","description":"close the Chrome browser before switching engine"}}
```

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser --engine firefox --executable-path \"<path the previous command printed>\" open https://example.com/invoices","description":"open the page through Camoufox"}}
```

The rest of the loop, snapshot, act, screenshot, close, stays the same.

### 6. Note what worked, per site
After the task, add one line to `agents.md` ([agents.md](workspaces/agents-md)) so the next task does not repeat the discovery: the site, the engine that worked (`chrome` or `firefox`), the Camoufox binary's path when Step 5 ran, and whether it needed a sign-in, never the password. For example: `example.com/invoices: engine firefox (Camoufox), needs a sign-in, binary path <printed in Step 5>`.

## Verification
- The task's last screenshot exists:

```json
{"name":"workspace__exec","arguments":{"command":"test -f screenshots/invoice-check/01-invoice.png && echo found","description":"confirm the screenshot was written","access":"read"}}
```

Expected: `found`, confirming the file the person was shown actually exists, not just that the call answered.

- The browser is closed. `close` ends the session's daemon, so it drops out of the active list rather than merely losing its page:

```json
{"name":"workspace__exec","arguments":{"command":"bin/agent-browser session list","description":"confirm the session's browser is no longer active","access":"read"}}
```

Expected: your session (the value of `AGENT_BROWSER_SESSION`) is not listed. A `get url` after `close` is not a valid check here: it would start a fresh browser instead of reporting that none is open.

## Refusal and failure
| result | meaning and next move |
|---|---|
| `type=not-found` | the named template or workspace does not exist. Recheck the Preconditions; if the template is missing, ask an admin for it (below). |
| `type=forbidden` | the runner cannot read the privileged template, or lacks `full` access to the kept workspace. Ask whoever shares the template, or the workspace's owner, rather than retrying with a different id. |
| a non-zero exit from an `agent-browser` command | read stderr in the result. A refused file, socket or path under a plain, non-privileged template is the sandbox: use a browser template, not an ordinary local one. `agent-browser: not found` in a container means that the template names an image without a browser. |
| the page still shows a bot wall after the Camoufox switch | stop and report it. This runbook covers one engine switch, not a general bypass. |

## Related
- [search and fetch](web/search-and-fetch): read a page as markdown first; come here only when that is not enough.
- [workspace templates](workspaces/templates): the template this runbook builds its workspace from.
- [in-session file tools](workspaces/in-session-file-tools): the exec and write tools every step uses.
- [open a file for the user](human-in-the-loop/open-file): showing the person a screenshot.
- [ask the user](human-in-the-loop/ask-user): the question that brings a person to the browser.
- [runbook conventions](runbooks/conventions): the structure this page follows.

## Create the browser template
Look for a provider that runs images:

```json
{"tool":"workspaces__list_workspace_provider_choices","arguments":{}}
```

When a row has a `browser_image`, name that image in a template on it. Any user may do this. The call below is for a `container` row; for a `kubernetes` row the `kind` is `kubernetes`, and for a `remote` row it is the one of these two that the machine offers ([add a remote machine](workspaces/add-a-remote-machine)):

```json
{"tool":"workspaces__create_workspace_template","arguments":{"entity":{"id":"browser","description":"A container with a real browser","provider_id":"docker-1","backend":{"kind":"container","image":"<the row's browser_image>"},"env":{"AGENT_BROWSER_IDLE_TIMEOUT_MS":"600000"}}}}
```

An image of your own is built `FROM` that one. Without such a row, a privileged local template is the other way.

### Admin only: a privileged local template
> Admin only: a run below admin gets `forbidden` on these calls; ask an admin.

A privileged local template runs every command unwrapped, with the host's own access: anyone it is shared with can reach past this one workspace into whatever the host process can reach. Share it only with people already trusted with that ([workspace templates](workspaces/templates)). Take the id of a row whose `kind` is `local` from the list above; do not assume it is `local` (an install may run more than one local provider). Create the template on it, with the idle timeout and, only on a host behind a TLS-intercepting proxy, its CA bundle variables. Primer gives each command its session name, sign-in file and a short socket folder, so the template sets none of them. The call below uses `local`, the built-in provider's id, as a worked example; use whatever the list returned:

```json
{"tool":"workspaces__create_workspace_template","arguments":{"entity":{"id":"browser","description":"A privileged local workspace for driving a real browser","provider_id":"local","backend":{"kind":"local","privileged":true},"env":{"AGENT_BROWSER_IDLE_TIMEOUT_MS":"600000"}}}}
```

Share it ([access policy](runbooks/access-policy)) only with the people who will use it. Everyone else keeps using an ordinary, sandboxed local template. A browser is not supported there.
