---
title: "Waiting for events"
summary: "A wait returns at once with a wait_id and its result arrives as a message: which tools wait, sleep's two modes, and how a result reaches you."
order: 4
tools: [system__wait_for_event, workspace_ext__subscribe_to_trigger, workspace_ext__subscribe_to_channel_event]
related: [human-in-the-loop/ask-user, utilities/sleep-and-watch-files, sessions/messaging-other-sessions]
---
## What it is
A wait does not hold your turn. `system__wait_for_event` waits for a platform event, `workspace_ext__subscribe_to_trigger` for a trigger's next fire, and `workspace_ext__subscribe_to_channel_event` for a matching channel event: each returns at once with a `wait_id`, you carry on or end your turn, and when the thing you waited for happens its result arrives as a message that starts your next turn. Use one instead of polling. `system__ask_user` and an approval gate are the exception: they pause the turn until the person answers or decides. This page also lists every other tool that waits.

## Concepts
- **A wait returns at once.** The call answers immediately with a `wait_id`. The session is not parked, the worker is not held, and no compute waits. When the event (or the trigger fire, or the channel event) arrives, the platform messages the session the result and that message starts the session's next turn: the event, a timeout or a cancel. See what is subscribed with `system__list_waits`; end one with `system__cancel_wait`.
- **The exception: ask_user and an approval gate.** They still pause the turn: the call does not answer yet, the session parks, the worker is released, and the turn resumes with the answer as the call's result. No compute is used while they pause.
- **Every tool that waits:**

| Tool | What it does | Use it for |
|---|---|---|
| `system__ask_user` | pauses the turn until a person answers | a question only a person can answer ([ask the user](human-in-the-loop/ask-user)) |
| `system__wait_for_event` | returns at once with a `wait_id`; the event arrives as a message | a session ending, a trigger firing, a document landing |
| `workspace_ext__sleep` | `hold` waits up to 60 seconds in place; `wake` returns at once with a `wait_id` | a fixed delay ([sleep and watch files](utilities/sleep-and-watch-files)) |
| `workspace_ext__watch_files` | returns at once with a `wait_id`; a change arrives as a message | a build output or a report file |
| `workspace_ext__invoke_graph` | the graph runs and its result returns | a multi-step workflow ([run a graph](graphs/run-a-graph)) |
| `workspace_ext__subscribe_to_trigger` | returns at once with a `wait_id`; the fire arrives as a message | the next tick of a schedule, the next webhook call |
| `workspace_ext__subscribe_to_channel_event` | returns at once with a `wait_id`; the event arrives as a message | a command such as `/approve` in a room |
| `canvas__canvas_wait` | returns at once with a `wait_id`; the click arrives as a message | see [the canvas](human-in-the-loop/canvas) |

- **Through the door.** Called through `system__call_tool`, a waiting tool behaves the same: its `wait_id` is in the `call_tool` result.
- **Sessions only.** Only a workspace session can wait. With no session, `system__wait_for_event` and the subscribe tools answer `unsupported-surface`. MCP clients do not see the waiting tools at all: they poll.
- **Once, or every time.** A wait fires once. With `repeat: true`, `system__wait_for_event` stays and sends a message for every match, until you cancel it, `timeout_seconds` passes or the session can take no message. Each says `[wait <id> fired, still active]`; cancel that id. Your session's events never wake it (`canvas.event` aside), nor does `wait.changed`. File, command and record events name no session, so your own writes wake it: match a path or workspace you do not write to. A graph node cannot use it.
- **Time limits.** No wait has a time limit unless the call or the policy names one. A wait on an event, a file or a trigger lasts until it happens or the wait is cancelled, and questions, approvals, client tools, MCP tasks and graph runs wait until answered or stopped.
- **While you wait.** Your turn is free: the session can take other work, and a message from a person or another session starts a turn as usual. People with full access cancel one in the console's Subscriptions tab.

### `system__wait_for_event`
- `event_types` (at least one): globs over event types, such as `session.ended` or `session.*`.
- `fields`: matchers `{path, op, value}`, all of which must hold. `path` reads the envelope first (`event_type`, `entity_kind`, `entity_id`, `workspace_id`, `session_id`, `actor`), then the payload (`payload.ended_reason`). `op` is `eq` (the default), `prefix` or `regex`; `value` is a string. A missing path never matches.
- `repeat`: see above. `description`: one line of at most 200 characters that people see in the console.
- `expr`: a Rego module (`package primer.event_filter`, a boolean `match` rule) run on the event. It may not reference the `opa` package.
- The answer is `{event: {...}}` (the envelope, stored secrets masked), `{timed_out: true, elapsed_seconds, event_types}` or `{cancelled: true, cancel_reason}`.
- **Limits for a run that is not an admin's.** It may wait only on `session.*`, `workspace.*`, `canvas.*`, `llm.called`, `tool.called`, `trigger.fired`, `turn.started` and `wait.changed`, with globs that cannot match anything else (`*` and `agent.*` are refused). `regex` matchers and `expr` need an admin; `eq` and `prefix` are open to all. A wait on `canvas.*` must also name your own workspace or session with an `eq` matcher. It sees only workspaces your person can read: an `eq` matcher on `workspace_id` must name one, and a wait with none is pinned to your own workspace, so an event with no workspace (`session.wake`) never wakes it. A refusal answers `forbidden`.
- **The event types.** Sessions: `session.invoked`, `session.steered`, `session.messaged`, `session.replied`, `session.parked`, `session.resumed`, `session.ended` (payload `ended_reason`), `session.turn_failed` and `session.wake`. Workspaces: `workspace.file_changed`, `workspace.exec_started` and `workspace.exec_exited`. Also `trigger.fired` (`entity_id` is the trigger), `trigger.delivery_failed`, `turn.started`, `wait.changed` (a wait was made, fired or ended), `tool.called`, `llm.called`, `mcp.tool_called`, `approval.requested`, `approval.decided`, `graph.node_entered`, `graph.node_exited`, `collection.document_pushed`, `collection.document_deleted`, the `canvas.*` events, and `<kind>.created`, `<kind>.updated` and `<kind>.deleted` for agents, graphs, collections, documents and toolsets (`agent.created`).

### The subscribe tools
- `workspace_ext__subscribe_to_trigger` takes the trigger's `id`, never its slug. The trigger must exist and be enabled (`trigger_not_found_or_disabled` otherwise). It saves a one-shot `parked_session` subscription for this call; the next fire delivers the result as a message and deletes it ([subscriptions](triggers/subscriptions)).
- `workspace_ext__subscribe_to_channel_event` takes the `id` of an enabled `channel` trigger and an optional `event_matcher`. Every field you set must hold: `event_type` (required: `message.posted`, `command.invoked`, `component.acted`, `reaction.added`, `reaction.removed`, `message.edited`, `member.joined`, `bot.installed`, `bot.removed` or `room.created`), `surface`, `room_external_ids`, `command_name`, `mentions_bot`, `sender_roles_any`, `sender_ids_any` and `text_pattern`. Leave the matcher out to wake on any event of the trigger. An unsafe `text_pattern` answers `validation-error`.
- The answer is `{ok, fire_context, payload}` on the fire (`fire_context` has the trigger, `fired_at`, `scheduled_for` and `fire_id`, and a channel event under `event`; with no template the payload is the fire context), or `{cancelled: true, cancel_reason}`.
- The fire runs at no more than its owners' rank. If the trigger's owner ranks below the person who started your session, the fire is refused (`steer_outranks_fire`) and your wait stays until you cancel it.

## How to
1. Pick the tool from the table. For a platform event, use `system__wait_for_event`.
2. Write the narrowest filter: one event type and an `eq` matcher on the id you care about.
3. Set `timeout_seconds` only when you must act even if the event never comes.
4. Call the tool. You get a `wait_id`; carry on or end your turn.
5. Read the answer: act on `event`, and stop on `cancelled`. To hear of every match, pass `repeat: true` rather than waiting again.

## Tool calls
### Wait for a session to end
Match the session's id. Only an autonomous session ends by itself ([start a session](sessions/start-a-session)).

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.ended"], "fields": [{"path": "session_id", "op": "eq", "value": "sess-3f9a1c8d2b7e"}]}}
```

Reference: [`system__wait_for_event`](reference/tools/system/wait_for_event)

### Hear of every reply of a session
`session.replied` fires once per reply. An interactive session never ends by itself, so a wait on its `session.ended` alone is refused: wait on its replies, adding `session.ended` to hear of a cancel or a delete. For sessions you started, one subscription covers them all: [parent and child sessions](sessions/parent-and-child-sessions).

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.replied"], "fields": [{"path": "session_id", "op": "eq", "value": "sess-3f9a1c8d2b7e"}], "repeat": true, "description": "Every reply of the reviewer"}}
```

### Wait for a trigger to fire
`trigger.fired` names the trigger in `entity_id`, and the answer is the event itself.

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["trigger.fired"], "fields": [{"path": "entity_id", "op": "eq", "value": "tr-3f9a1c0b7d42"}]}}
```

### Subscribe to a trigger's next fire
`workspace_ext__subscribe_to_trigger` returns at once with a `wait_id`; the trigger's fire arrives as a message.

```json
{"tool": "workspace_ext__subscribe_to_trigger", "arguments": {"trigger_id": "tr-3f9a1c0b7d42"}}
```

Reference: [`workspace_ext__subscribe_to_trigger`](reference/tools/workspace_ext/subscribe_to_trigger)

### Wait for a command in a channel
`workspace_ext__subscribe_to_channel_event` returns at once with a `wait_id`; the event arrives as a message when someone runs `/approve` on the channel trigger.

```json
{"tool": "workspace_ext__subscribe_to_channel_event", "arguments": {"trigger_id": "tr-9b2e5f1a7c3d", "event_matcher": {"event_type": "command.invoked", "command_name": "approve"}}}
```

Reference: [`workspace_ext__subscribe_to_channel_event`](reference/tools/workspace_ext/subscribe_to_channel_event)

### List a session's subscriptions
`system__list_waits` lists everything that can wake a session: its waits and the triggers that feed it, each with `on`, `repeat`, `fired_count`, `ends_at` and `can_cancel`. Reading needs read on the workspace; `waits__get_session_waits` also takes a `state`.

```json
{"tool": "system__list_waits", "arguments": {"session_id": "sess-3f9a1c8d2b7e"}}
```

Reference: [`system__list_waits`](reference/tools/system/list_waits), [`waits__get_session_waits`](reference/tools/waits/get_session_waits)

### Stop a wait
`system__cancel_wait` stops one of them: nothing more is delivered for it, and an optional `reason` stays as its end note. A trigger's row is removed under the rule of deleting it. The route's tool is `waits__post_cancel_wait`.

```json
{"tool": "system__cancel_wait", "arguments": {"wait_id": "wait-8c4d2e1a9b3f", "reason": "the event is no longer of interest"}}
```

Reference: [`system__cancel_wait`](reference/tools/system/cancel_wait), [`waits__post_cancel_wait`](reference/tools/waits/post_cancel_wait)

## Gotchas
- A trigger that is switched off ends no wait on it: the wait lasts until the trigger is on again and fires, or until you cancel it.
- Without `repeat`, a wait for the end or the reply of a session that has ended answers at once: `{already_ended: true, session_id, ended_reason}`.
- A wait that names a session with `eq` on `session_id` ends when that session is deleted, with `{gone: true, session_id}`.
- Two sessions cannot each repeat on the other (`conflict`): they would wake each other for ever. Longer rings are not caught.
- An event from before your call does not wake you and is not replayed. Check the current state first, then wait.
- A wait on `session.*` with no matcher wakes on the first event of any session. Always add an `eq` matcher.
- Two sessions that each repeat on the other's replies keep waking each other.
- Deleting a trigger ends the waits on it with `cancelled: true`.

## Related
[ask the user](human-in-the-loop/ask-user), [sleep and watch files](utilities/sleep-and-watch-files), [messaging other sessions](sessions/messaging-other-sessions), [subscriptions](triggers/subscriptions), [start a session](sessions/start-a-session).
