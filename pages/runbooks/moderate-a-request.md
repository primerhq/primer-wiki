---
title: Moderate a request
summary: "A user's request that should live apart: plan it in a plan-seeded session, create a separate workspace, launch the agents and sessions the plan names."
tools: [workspaces__create_workspace_session, workspaces__list_workspace_templates, workspaces__create_workspace, workspaces__get_workspace_session, workspaces__read_workspace_session_messages, system__wait_for_event, system__create_agent, system__describe_tool]
related: [purpose-map, runbooks/conventions, runbooks/workspace-status, workspaces/create-and-delete, sessions/start-a-session]
runbook:
  kind: procedure
  does: "Run a user's request apart: plan it, create a separate workspace, launch the agents and sessions the plan names."
  inputs:
    - "the request, stated in one paragraph"
    - "a workspace template to materialise from"
    - "the plan's sessions (each named with its agent or runbook seed, with the agents the plan needs already existing or named for creation)"
  outputs:
    - "the separate workspace with the plan's sessions launched and running, verified by a session read"
---

## Goal
Run a user's request - one that should live apart from Primer's own session - in a separate workspace, with the agents or sessions the plan names in it.

## Preconditions
- the request is stated: what the work is, in one paragraph.
  - check: none (the user states it; if it is ambiguous, `system__ask_user` before step 1).
- a workspace template to materialise from.
  - check: `workspaces__list_workspace_templates` ([reference](reference/tools/workspaces/list_workspace_templates)) -> expected: at least one row. If none is configured, create one first with `workspaces__create_workspace_template` ([workspaces/templates](workspaces/templates)) - that runbook's surface - and come back.
- the live gate state of the writes this flow makes.
  - check: `system__describe_tool` ([reference](reference/tools/system/describe_tool)) on `workspaces__create_workspace`:

    ```json
    {"tool": "system__describe_tool", "arguments": {"toolset_id": "workspaces", "tool_name": "create_workspace"}}
    ```

    expected on a fresh install: no approval gate (the table below is what a fresh install ships; the operator can retune it, and the answer you just read is the truth for this install). If a gate IS live, step 3 parks on it and a person decides.

## Roles and gates
- runner: `user` (a normal user's request: Primer acts as the session's initiator).
- gated steps (the live gate at run time is read with `system__describe_tool`; the table is what a fresh install ships):
  - step 3 (create the workspace): `workspaces__create_workspace` - shipped gate: none; approver: n/a unless the operator has installed one via [runbooks/approval-policy](runbooks/approval-policy); card shows: the template id and the overrides.
  - step 4 (launch a session): `workspaces__create_workspace_session` - shipped gate: none (as above).
  - step 5, only if the plan names an agent that does not exist yet (create it before step 4): `system__create_agent` - shipped gate: required; approver: per the approval policy (a fresh install sets no admin-only restriction on it); card shows: the agent's id, model, temperature, `max_tool_turns`, `max_output_tokens`, tools, `compaction_tool_access`, `allow_external_tools`, `use_workspace_instructions` and `tts_voice` (the prompts, description and response_format are withheld).

## Steps
### 1. Plan the request
Start a planning session in your own workspace with `workspaces__create_workspace_session` ([reference](reference/tools/workspaces/create_workspace_session)). The create seeds the session with the plan runbook: the agent binding is `primer`, the `base_runbook` argument is `runbooks/plan-a-large-task`, and the request plus a one-paragraph context digest is `initial_instructions`. The arguments are:

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "<your workspace id>", "binding": {"kind": "agent", "agent_id": "primer"}, "name": "Plan the request", "base_runbook": "runbooks/plan-a-large-task", "initial_instructions": "<the request> Context: <one paragraph>. Plan the work: which workspace template fits, which agent or runbook-seeded session runs what, and the starting instructions for each session.", "autonomous": true}}
```

Wait for its end without polling with `system__wait_for_event` ([reference](reference/tools/system/wait_for_event)):

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.ended"], "fields": [{"path": "session_id", "op": "eq", "value": "<the planning session id>"}], "timeout_seconds": 3600}}
```

Read its final answer with `workspaces__read_workspace_session_messages` ([reference](reference/tools/workspaces/read_workspace_session_messages)):

```json
{"tool": "workspaces__read_workspace_session_messages", "arguments": {"workspace_id": "<your workspace id>", "session_id": "<the planning session id>", "tail": true, "limit": 20}}
```

Expected: a numbered plan naming the template, the agents or runbook-seeded sessions, and the per-session instructions. The planning session never executes; it returns the plan.

### 2. Pick the template
Call `workspaces__list_workspace_templates` and take the row whose config the plan names:

```json
{"tool": "workspaces__list_workspace_templates", "arguments": {"limit": 20}}
```

Expected: the template row; its `id` is the `template_id` of step 3.

### 3. Create the separate workspace
Call `workspaces__create_workspace` ([reference](reference/tools/workspaces/create_workspace)):

```json
{"tool": "workspaces__create_workspace", "arguments": {"template_id": "<the template id from step 2>"}}
```

Expected: the new `Workspace` row (`id`, `phase`). The caller is stamped owner of the workspace - full control of it - which is what lets Primer launch sessions in it next. If the precondition read found a live gate, the turn parks here until a person approves; do not retry the gated call.

### 4. Launch the sessions the plan names
One `workspaces__create_workspace_session` ([reference](reference/tools/workspaces/create_workspace_session)) per session in the plan, in the new workspace. A session the plan seeds with a runbook takes the agent binding `primer` and `base_runbook` with the runbook's path (the example below shows a build session); a session the plan runs on an existing agent takes that agent's binding:

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "<the workspace id from step 3>", "binding": {"kind": "agent", "agent_id": "primer"}, "name": "Run the planned build step", "base_runbook": "runbooks/build-platform-objects", "initial_instructions": "<the plan's starting instructions for it>", "autonomous": true, "auto_start": true}}
```

Expected: the session row. A session that should run a graph instead takes the graph binding: `{"kind": "graph", "graph_id": "<graph id>"}` with `graph_input` in place of the agent binding's role.

### 5. Create a missing agent first, only if the plan names one (gated)
If the plan names an agent that does not exist yet, create it with `system__create_agent` ([reference](reference/tools/system/create_agent)) BEFORE step 4: the call ships with a required approval gate, seeded disabled (the live state, `system__describe_tool`), so while the gate is enabled the turn parks here until a person approves; do not retry the gated call.

## Verification
- `workspaces__get_workspace_session` ([reference](reference/tools/workspaces/get_workspace_session)) on each launched session:

  ```json
  {"tool": "workspaces__get_workspace_session", "arguments": {"workspace_id": "<the workspace id>", "session_id": "<the session id>"}}
  ```

  expected: `{info, status}` with the lifecycle `running` (or `waiting` right after a clean turn) and `info.binding.agent_id` equal to the agent the plan named for that session, and, when the plan seeded it with a runbook, the session's `base_runbook` field naming that runbook.
- `system__describe_tool` on `workspaces__create_workspace` again: report the observed live gate. The Roles and gates table records shipped defaults; an operator's policy can differ, so follow the live answer rather than assuming a park or an ungated call.
- the bookkeeper flow reaches the new workspace: `workspaces__list_workspaces` lists it, and `workspaces__find_sessions` on it returns the launched sessions ([runbooks/workspace-status](runbooks/workspace-status)).

## Refusal and failure
- type=not-found (the template id) -> the template does not exist or is not readable by the person behind the run: re-run step 2 and pick a listed row.
- type=forbidden (step 3) -> the person may not materialise workspaces with this template (or the overrides name a secret file source, which is admin-only): stop and report which side the gate is on.
- type=approval_required -> parked; a person decides; do not retry the gated call.
- type=conflict (step 3) -> another create reached the workspace id first: retry with a different id, or read the existing row if it is the same request.
- type=validation-error (the session binding) -> the plan's agent id does not resolve or is not readable: re-read the agent roster ([this-install/agents](this-install/agents)) and correct the binding before re-launching.
- a session never leaves `created` / answers a `last_turn_error` in its state -> the workspace stands as built (a partial flow is a reported end state, not a silent retry); read the session's state and report the named error.

## Related
- [purpose-map](purpose-map): the index row this runbook serves.
- [runbooks/workspace-status](runbooks/workspace-status): the bookkeeper flow that surveys the workspace this one built.
- [workspaces/create-and-delete](workspaces/create-and-delete): the workspace's concept page.
- [sessions/start-a-session](sessions/start-a-session): the session's concept page.
- [runbooks/conventions](runbooks/conventions): the authoring rule this runbook follows.
