---
title: "Human and deployment boundaries"
summary: "Human sign-in, decisions, secrets and deployment steps that a discovered operation does not replace."
order: 160
---

The platform has generated tools for provider, account, event and worker operations as well as curated tools. Their references are linked from the owning feature pages. This page records the human or deployment boundary that remains; a generated operation never removes the route's cookie requirement, ownership check or a person's decision.

- **Human sign-in:** First registration, password login/logout, sign-out-everywhere and password changes, plus SSO login/link/callback, are the eight intentionally skipped operations. Complete them in the browser; they do not appear as target tools. See [accounts and tokens](start-here/accounts-and-tokens).
- **Console-only workspace operations:** Twelve operations serve the browser console, not an agent, so they are skipped and do not appear as target tools; the console still reaches them over REST:
  - `GET /v1/workspaces/{workspace_id}/files/download` streams a file's raw bytes to the browser.
  - `GET /v1/workspaces/{workspace_id}/files/tree` lists the file panel's directory tree.
  - `POST /v1/workspaces/{workspace_id}/files/dir` creates a file panel directory.
  - `POST /v1/workspaces/{workspace_id}/files/move` renames or moves a file panel entry.
  - `GET /v1/workspaces/{workspace_id}/todos` reads the to-do lists shown above the message box.
  - `GET /v1/workspaces/{workspace_id}/log` renders the state-repo history.
  - `GET /v1/workspaces/{workspace_id}/commit/{sha}` renders one state-repo commit.
  - `POST /v1/workspaces/{workspace_id}/sessions/{session_id}/attach` attaches the browser's presence to a session.
  - `DELETE /v1/workspaces/{workspace_id}/sessions/{session_id}/attach` detaches that presence again.
  - `GET /v1/sessions/{session_id}/descendants` lists everything below a session with counts, for its panel (an agent reads its direct children with `workspaces__list_my_sessions`).
  - `GET /v1/workspaces/{workspace_id}/session_tree` returns the session trees the workspace list draws.
  - `GET /v1/sessions/{session_id}/tap` streams a session and every session below it live (an agent follows one workspace with `workspaces__workspace_tap`).
- **Console-only self-repair operations:** Two operations serve the browser console's Self-repair section, not an agent, so they are skipped and do not appear as target tools; the console still reaches them over REST:
  - `GET /v1/self_repair/patches` lists the applied patches with their state (the agent reads them from `diagnostics__installation`).
  - `GET /v1/self_repair/status` returns the installation summary and the last requested restart (the agent reads the facts from `diagnostics__installation`).
- **Console-only browser operations:** Two operations serve the console's live browser, not an agent, so they are skipped and do not appear as target tools; the console still reaches them over REST:
  - `GET /v1/sessions/{session_id}/browser` says whether the session's browser is open and whether the viewer may take control of it.
  - `POST /v1/sessions/{session_id}/browser/take_control` pauses the session so that a person can use its browser (an agent drives the browser with `workspace__exec`, see [use a browser](runbooks/use-a-browser)).
- **API tokens:** Token management remains cookie-only. A bearer credential cannot mint or administer another token, even when a route-backed target is visible. Copy plaintext once and never place it in a shared prompt or wiki page.
- **Single sign-on:** OIDC provider and SSO settings have admin operations, but the redirect that authenticates or links a person is a browser flow. An upstream MCP OAuth sign-in has its own callback-cookie and identity binding; see [upstream sign-in](toolsets/sign-in).
- **MCP exposure:** The read/catalogue and admin update operations exist. Exposure changes still require a real cookie session; discovering the generated update target does not let a bearer client enable itself. See [MCP exposure](toolsets/mcp-exposure).
- **Speech:** Provider/configuration and audio operations exist. Recording, reviewing a transcribed draft and playing a reply are human-facing edge transforms; agents stay text in and text out. See [speech and voice](providers/speech).
- **Event subscriptions:** Admin event-log subscription operations exist; an event-log sink subscription is different from a trigger subscription that starts work. See [triggers](triggers).
- **Workers and setup:** Observations and admin drain, purge, seed and reset operations exist. A reset is a deliberate mutation, not a health check. See [process operations](sessions/operations). `GET /v1/setup/protection` is console-only: the dashboard's Protection card shows an admin whether the stored secrets and the connections to Postgres, to Docker and between primer processes are encrypted.
- **Deciding a gate:** A person decides whether to approve or reject, or answers an ask_user prompt. The authorized response routes enforce workspace access, nonce and approver rules. An agent cannot approve its own gate, and a peer message or queued steer is never an answer. Generated response targets do not grant an additional responder identity.
- **Secrets:** Provider, toolset and template secret fields are write-only. Reads mask literal values, except a `${secret:NAME}` reference which is served as itself (a name, not a value); sending a mask back preserves the stored secret. No operation turns masked credentials back into plaintext.
- **Console-only secrets operations:** One operation serves the browser console's Secrets page, not an agent, so it is skipped and does not appear as a target tool; the console still reaches it over REST:
  - `GET /v1/secrets/{secret_id}/references` lists the rows the viewer may see whose credential field names the secret, so the page can show which provider, toolset, template and other rows each secret is used by. A secret the viewer may not see answers a 404, exactly like a missing one.
- **Live channel diagnostics:** Channel saves request listener refresh automatically. No tool verifies external gateway readiness. Use an authorized room to verify delivery as described in [onboard a channel](runbooks/onboard-a-channel).

How to ask a person: describe the intended change, name the existing console or browser step, and wait for its actual outcome. Do not represent a precondition or a collected test as completed execution.
