---
title: "Parent and child sessions"
summary: "Start child sessions, hear from all of them with one event subscription, and read, message or stop them with the child flag."
order: 7
tools: [workspaces__create_workspace_session, system__wait_for_event, workspaces__list_my_sessions, workspaces__read_workspace_session_messages, workspaces__message_session, system__cancel_wait]
related: [sessions/start-a-session, sessions/messaging-other-sessions, sessions/find-sessions, triggers/waiting-for-events]
---
## What it is
A session that another session starts is that session's **child**. A parent hears nothing by itself: it subscribes to its children's events with `system__wait_for_event`, goes on with other work or ends its turn, and each event arrives later as a message that starts a turn.

## Concepts
- **Who is a child.** `workspaces__create_workspace_session` called from a session makes the new session its child: `child` defaults to `true`, and `false` starts an independent session. A child can work in any workspace the person behind your run holds `full` access to, and can have children of its own, at any depth. Its row names you as `parent_session_id`.
- **The child knows its parent.** Its system prompt names your session id, asks it to message you with `workspaces__message_session` when it needs a decision, and says not to message you only to say it has finished.
- **Which event means what.** The event's `session_id` is the child, and `payload.parent_session_id` is the parent.

| event | means |
|---|---|
| `session.replied` | the child finished a turn. An interactive child now rests and waits for a message |
| `session.turn_failed` | a turn of the child failed |
| `session.ended` | the child ended, also when it failed or was cancelled. By itself only an autonomous child (`autonomous: true`, or a graph) ends |

- **An event only says that something happened.** Read what the child said with `workspaces__read_workspace_session_messages`.
- **The `child` flag.** `child: true` on a session tool means "a session below mine", a child or anything under it: no `workspace_id` is needed, and any other session is refused as `not-a-child`. It works on `workspaces__get_workspace_session`, `read_workspace_session_messages`, `message_session`, `steer_workspace_session`, `interrupt_workspace_session`, `pause_workspace_session`, `resume_workspace_session`, `cancel_workspace_session` and `restart_workspace_session`. On `workspaces__list_my_sessions` and `workspaces__find_sessions` it lists your **direct** children in every workspace, each with its `child_count`.
- **What a subscription covers.** You hear your children in every workspace that the person behind your run can read.
- **What a person sees.** In the console, `Multiplexed Chat` in the menu of a session with sessions below it shows its output and theirs in one list. What is typed there goes to the session at the top.

## How to
1. Start each child with a brief, and `autonomous: true` for a job that ends when it is done.
2. Subscribe once, with the call below that fits your children. One subscription covers all your direct children, also those you start later.
3. **Subscribe first, then look.** An event sent before the subscription is not seen, so call `workspaces__list_my_sessions` with `child: true` once and handle a child that is already done: its `state` is `ended`, or `parked` with no `parked_on`.
4. End your turn, or go on with other work.
5. When a message arrives, read that child's result and check it against your plan. Message the child again if the result is not good enough.
6. When no child is working, cancel the subscription.

## Tool calls
### Start a child
Keep the returned `id`.

```json
{"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "ws-docs", "binding": {"kind": "agent", "agent_id": "code-reviewer"}, "name": "Review parser.py error handling", "initial_instructions": "Review src/parser.py for error handling and write your findings to reports/parser-review.md.", "autonomous": true}}
```

Reference: [`workspaces__create_workspace_session`](reference/tools/workspaces/create_workspace_session)

### Hear from all your children
`value` is your own session id: `workspaces__list_my_sessions` marks it with `self: true`.

For children that end when they are done, the usual case, listen for the end only. It comes on every end, also a failed or cancelled one:

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.ended"], "fields": [{"path": "payload.parent_session_id", "op": "eq", "value": "sess-3f9a1c8d2b7e"}], "repeat": true, "description": "My child sessions"}}
```

For children that rest and are messaged again, listen for all three types. An autonomous child then sends two or three events for one result, so use this only when you have resting children:

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.replied", "session.turn_failed", "session.ended"], "fields": [{"path": "payload.parent_session_id", "op": "eq", "value": "sess-3f9a1c8d2b7e"}], "repeat": true, "description": "My child sessions"}}
```

The call returns at once with a `wait_id`. Each match arrives as `[wait <wait_id> fired, still active] wait_for_event (call ...): {"event": {...}}`.

Reference: [`system__wait_for_event`](reference/tools/system/wait_for_event)

### Hear from one child
Match its `session_id`. Without `repeat` the wait fires once, and a child that has already ended answers `{already_ended: true, ...}` at once.

```json
{"tool": "system__wait_for_event", "arguments": {"event_types": ["session.replied", "session.turn_failed", "session.ended"], "fields": [{"path": "session_id", "op": "eq", "value": "sess-8b1d04e7a2c9"}]}}
```

### Look once at your children
Each item has `id`, `workspace_id`, `state`, `parked_on` and `child_count`.

```json
{"tool": "workspaces__list_my_sessions", "arguments": {"child": true}}
```

Reference: [`workspaces__list_my_sessions`](reference/tools/workspaces/list_my_sessions)

### Read what a child said
The latest records of the child, in whichever workspace it is.

```json
{"tool": "workspaces__read_workspace_session_messages", "arguments": {"session_id": "sess-8b1d04e7a2c9", "child": true, "tail": true, "limit": 20}}
```

Reference: [`workspaces__read_workspace_session_messages`](reference/tools/workspaces/read_workspace_session_messages)

### Message a child again
A resting child starts its next turn with the message, and an ended one reopens (a cancelled one stays ended). An autonomous child ends again when it is done, so either subscription hears it; a resting child's reply reaches only the one with all three types.

```json
{"tool": "workspaces__message_session", "arguments": {"session_id": "sess-8b1d04e7a2c9", "child": true, "text": "Also check the retry path, then update reports/parser-review.md."}}
```

Reference: [`workspaces__message_session`](reference/tools/workspaces/message_session)

### Cancel the subscription
Use the `wait_id` the subscribe call returned; `system__list_waits` shows it again.

```json
{"tool": "system__cancel_wait", "arguments": {"wait_id": "wait-8c4d2e1a9b3f", "reason": "no child is working"}}
```

Reference: [`system__cancel_wait`](reference/tools/system/cancel_wait)

### Act on a whole group
`with_children: true` on `interrupt_workspace_session`, `pause_workspace_session`, `resume_workspace_session` or `cancel_workspace_session` also takes everything below the session; you need full access to all of it. Pause, not Stop, keeps a group still: a message wakes a stopped session, not a paused one. Resume lifts pauses; a paused one whose last turn failed tries again.

```json
{"tool": "workspaces__pause_workspace_session", "arguments": {"session_id": "sess-8b1d04e7a2c9", "child": true, "with_children": true}}
```

### Delete a session with sessions below it
`children: cascade` deletes them all, `keep` moves the direct ones up; without `children` the delete is refused as `has-children`. You cannot cascade a group you are in.

```json
{"tool": "workspace_sessions__delete_session", "arguments": {"workspace_id": "ws-docs", "session_id": "sess-8b1d04e7a2c9", "children": "cascade"}}
```

## Gotchas
- A child that waits on a person (`ask_user`, an approval) sends none of the three events until it goes on. `workspaces__list_my_sessions` with `child: true` shows what it waits on in `parked_on`.
- A child that ends a turn to wait for something of its own sends these events too, an autonomous one also `session.ended` (it reopens when its wait fires): read what it said before you call it done.
- A subscription on `payload.parent_session_id` matches your direct children, not theirs.
- Inside a graph node `repeat` is refused: wait for one child at a time.
- A child cannot repeat on your session while you repeat on your children (`conflict`): the two would wake each other for ever. It waits once, or you message it.
- Cancelling or ending your session does not stop its children: cancel them with `with_children`.

## Related
[start a session](sessions/start-a-session), [messaging other sessions](sessions/messaging-other-sessions), [find sessions](sessions/find-sessions), [waiting for events](triggers/waiting-for-events).
