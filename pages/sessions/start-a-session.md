---
title: "Start a session"
summary: "Start an agent or graph in a workspace with a brief, and decide whether it runs at once."
order: 2
tools: [workspaces__create_workspace_session]
related: [sessions/observe-a-session, sessions/messaging-other-sessions, graphs/run-a-graph, workspaces/create-and-delete]
---
## What it is
`workspaces__create_workspace_session` starts a session: one agent or graph working inside a workspace on the brief you give it. The answer is the new session row; keep its `id`, every other session tool needs it.

## Concepts
- **`workspace_id`** names the workspace the session works in. Starting a session needs `full` access to that workspace for the person behind your run, wherever your session runs; a workspace that person holds no access to answers `not-found`, as an unknown id does, and `read` alone answers `forbidden`.
- **`binding`** says what runs: `{"kind": "agent", "agent_id": "..."}` or `{"kind": "graph", "graph_id": "..."}`. Either kind takes an optional `profile_id`, a model profile used for this session instead of the agent's own; in a graph session, by every agent node that names no `profile_id` of its own.
- **`name`** (optional) is a short name for the session: a few words that say its task, never an id. Given, the session is titled with it in the session list; without one, the session takes its title from its first brief.
- **The brief.** An agent gets `initial_instructions`, its first user message. A graph gets `graph_input`, any JSON; when the graph's begin node has an input schema, `graph_input` is required and is checked against it before the session is created.
- **`auto_start`** (default `true`) arms the first turn at once, and the answer reads `status` `running`. With `false` the session is created `created` and stays inert: nothing runs it until a message reaches it (`workspaces__steer_workspace_session`) or a person starts it from the console.
- **`autonomous`** decides how the session ends. Leave it out for an agent session you will keep talking to: after each clean turn it rests (`session_state` `parked`) and waits for the next message. Set `autonomous: true` when the session should end when its agent finishes, so `session.ended` fires and a poll for `ended` works. A graph session ends after its run without it.
- **`report_back`** (default `false`) has the platform report the session's end to a session instead of your session waiting for it. The report goes to `parent_session_id` when you give one, otherwise to the calling session; a call with no calling session and no `parent_session_id` is a `bad-request` that names the field. The new session's row records that target as its `parent_session_id`, so the Audit list nests the child under it. On the child's `session.ended` - every end path, clean, failed or cancelled - the platform sends the report from the child session as a machine message, at most once per child; the target side reads it as a message from another session ([messaging other sessions](sessions/messaging-other-sessions)). For work you hand off, `autonomous: true` with `report_back: true` is the default shape: the child ends when it is done, the report reaches you, and you stay free to talk while the work runs. The console's Create session form carries the same choice as a "Report back to" select, so a session the person starts there can report to the session chosen in it.
- **`base_prompt`** (optional) is a launch-time base prompt: standing instructions this session's own agent(s) follow on EVERY turn, assembled at the head of the session's system prompt. It is set once here and never written again - no steer, restart or update touches it - so it survives compaction (the compactor never sees system material) and survives a park-and-resume (every resumed turn rebuilds from the stored row). A graph session hands it to every node agent; a sub-agent you invoke from the session does NOT inherit it.
- **`parent_session_id`** records lineage only. Cancelling that session does not cancel its child.
- **`priority`** is an optional integer from 0 to 1,000,000. Omit it on a direct start for 0. A tool called during a turn inherits the calling session's priority, even if you name a different parent. A smaller number would raise urgency and is forbidden.
- **`metadata`** is a free-form object stored on the row.
- **Rank.** A session started from your session runs at your run's rank (the principal that started your run). A session started over MCP with no calling session is recorded as unattributed and runs as an ordinary user.
- With `auto_start`, the returned session has a durable first turn queued for a worker. With `auto_start: false`, it waits for an explicit start. A calling session that ends or changes turns while its child is being prepared can receive a conflict.

### If the connection drops during creation

If you know the session ID, use `GET /v1/sessions/{session_id}` to check whether its session row was published. If you lost the ID, use `sessions__list_sessions` filtered by `workspace_id` to look for published rows. A matching name or prompt cannot identify which request created a row.

The workspace slot list (`workspaces__list_workspace_sessions`) can show a running slot left by an abandoned attempt. An empty row lookup can also precede publication while the original request is still in flight. Retrying creates a new request and can start a second session.

## How to
1. Pick the workspace. Use one workspace per task, so the sessions of one task share files and nothing else.
2. Make sure the agent or graph exists (`system__get_agent`, `system__get_graph`); a missing one is refused.
3. Write the brief: the goal, the inputs, where to put the result, and when to stop. The session sees only what you write here and what is in the workspace.
4. Decide `autonomous` and `report_back`: `autonomous: true` for a one-shot job, `report_back: true` so the platform messages you when it ends instead of your session waiting for it; leave both out for a session you will keep steering.
5. Call `workspaces__create_workspace_session` with a short `name` that says the task (a few words, never an id) and keep the returned `id`.
6. Get the result. With `report_back`, the report arrives as a message from the child when it ends; check it against your plan and continue. For a short wait the person is not waiting on, wait for `session.ended` with `system__wait_for_event` (below, and [waiting for events](triggers/waiting-for-events)): the call returns at once with a `wait_id`, and the result arrives as a message when the session ends. It works only for an autonomous session (an interactive target is refused before the wait is created). Outside a session, poll `workspaces__get_workspace_session` until `status` is `ended`. For an interactive session, poll the transcript instead ([observe a session](sessions/observe-a-session)).
7. Read the result from the transcript or from the file the brief named.

## Tool calls
### Start an agent session that ends when it is done
Start the agent on a one-shot brief; `autonomous: true` makes the session end after its turn.

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "ws-docs", "binding": {"kind": "agent", "agent_id": "code-reviewer"}, "name": "Review parser.py error handling", "initial_instructions": "Review src/parser.py for error handling. Write your findings to reports/parser-review.md, then stop.", "autonomous": true}}
```

Reference: [`workspaces__create_workspace_session`](reference/tools/workspaces/create_workspace_session)

### Start a graph session
Run a graph on a structured input; the graph session ends when the run ends.

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "ws-docs", "binding": {"kind": "graph", "graph_id": "incident-pipeline"}, "name": "Work incident INC-1042", "graph_input": {"ticket": "INC-1042"}}}
```

### Start a session that reports back
The default for work you hand off: `autonomous: true` makes the session end when it is done, and `report_back: true` has the platform message you when it does. The brief carries your session id and asks the child to message you when it needs a decision, so it can reach you before it ends:

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "ws-docs", "binding": {"kind": "agent", "agent_id": "code-reviewer"}, "name": "Review parser.py error handling", "initial_instructions": "Review src/parser.py for error handling. Write your findings to reports/parser-review.md. If you need a decision, message sess-3f9a1c8d2b7e with workspaces__message_session, then stop.", "autonomous": true, "report_back": true}}
```

The report arrives from the child session when it ends, one block: `Session <name or id> (<id>) in workspace <workspace id> ended: <ended_reason>.`, then `Final answer:` and the final answer cut to 2,000 characters (with "(cut; read the full transcript with workspaces__read_workspace_session_messages)" when cut), or `No final answer was recorded.` when the child has none, plus the `last_turn_error` code when the session failed. An idle session starts its next turn with the report; a busy one reads it at its next turn boundary; a paused one keeps it queued. It is delivered at most once per child. A crash between the send and its record can repeat the report once.

### Create a session without running it
`auto_start: false` creates the session and leaves it inert until a message reaches it.

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "ws-docs", "binding": {"kind": "agent", "agent_id": "code-reviewer"}, "name": "Wait for the go-ahead", "initial_instructions": "Wait for the go-ahead before you start.", "auto_start": false}}
```

### Wait for the session to end
From inside your own session, wait for the child to end without polling. Use the `id` the create call returned. The call returns at once with a `wait_id`, and the result arrives as a message when the child ends: the session keeps reading messages while it waits, so the wait does not hold the person back. This is the alternative to `report_back` when you want the result of a specific child as a message.

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.ended"], "fields": [{"path": "session_id", "op": "eq", "value": "sess-3f9a1c8d2b7e"}], "timeout_seconds": 1800}}
```

## Gotchas
- An interactive agent session never ends by itself. A wait for `session.ended` on it waits until the timeout; start it with `autonomous: true` or watch its transcript.
- The report is the child's final answer cut to 2,000 characters: for the full work, read the transcript the cut note names with `workspaces__read_workspace_session_messages`.
- A restart (reopen) of an ended session keeps its `base_prompt`: the restart's input is recorded as a new message (it does not rewrite the row's first message), and the base prompt stays as set at launch.
- A missing agent or graph is refused with `validation-error`, and nothing is created.
- A graph that cannot run is refused with every problem listed in one message: no nodes, not exactly one begin node, no end node, an end node the begin node cannot reach, or a loop without `max_iterations`.
- A `graph_input` that does not match the begin node's schema is refused with the path of the first mismatch.
- A workspace this deployment refuses (a workspace on a local provider where the workers are remote) is refused with an error that says so; a workspace being deleted answers `not-found`.
- A session tool sees this session only for a person with access to its workspace (`read` to see it, `full` to drive it): share the workspace with whoever must drive it.

## Related
[observe a session](sessions/observe-a-session), [control a session](sessions/control-a-session), [run a graph](graphs/run-a-graph), [create and delete a workspace](workspaces/create-and-delete), [waiting for events](triggers/waiting-for-events).
