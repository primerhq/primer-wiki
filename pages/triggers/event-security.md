---
title: "Event waits, canvas input and tool batches"
summary: "Keep event filters within the caller's workspace and distinguish ordinary yields from tool_wait batches."
order: 5
related: [triggers/waiting-for-events, human-in-the-loop/canvas, sessions/observe-a-session]
---

## What it is

A wait returns event data into an agent's context, so its filters and result are an authorization boundary. A lifecycle event is not permission to read another person's private input, and a tool batch is not a question or an approval to answer.

## Concepts

- A non-admin run may wait on the allowed lifecycle kinds: `session.*`, `workspace.*`, `canvas.*`, `tool.called`, `turn.started`, `trigger.fired` and `llm.called`. Other kinds and a glob broad enough to include them are refused before a wait is stored.
- Such a run may not supply `expr`; its field operations are `eq` and `prefix`, not `regex`. A named workspace must be readable; without a workspace constraint, delivery is pinned to the run's own workspace, unless an `eq` match names the run's own children or a session the person can read. Every delivery checks that the person can read the event's workspace, so revoking a grant stops it.
- A non-admin canvas wait must constrain its own workspace or session with an eq matcher. Canvas event-log envelopes omit entered `value` and Html `data`, even for an admin's wait and for your own session's event. Read the actual input through the session's canvas_get or canvas_wait; an event already dropped from the canvas event list may no longer carry it, while current values remain.
- A non-admin filter cannot infer hidden canvas input by matching the whole payload, value, data or descendants. The console's readable session canvas can still show that session's input; event-log redaction does not change workspace read permissions.
- Admin event filters may use bounded regex and data-only Rego. No principal may reference the host `opa` package or Rego template strings. Regex patterns are capped at 1000 characters and each match at 10 ms; an expression taking more than half a second is a non-match, and concurrent expression evaluation is bounded. Refusal is not a reason to retry the same unsafe expression.
- Returned event payloads scrub token, key, password, header and environment secrets. Broad key-name matching can also mask non-secret event_key or idempotency_key fields. Filters match the underlying data; the returned envelope is still scrubbed, and cannot be used to recover a secret.

## How to

1. Select the narrow kinds and readable workspace the task needs. Prefer eq or prefix filters rather than a broad glob.
2. Wait through the existing event tool and retain its actual result. For a canvas input, use the session-scoped canvas surface rather than guessing from a scrubbed event.
3. A person answers ask_user through its pending-question surface. Non-admin response schemas may not contain `pattern` or `patternProperties`, including through definitions or references; use enum, const or length constraints instead.
4. On a forbidden filter, fix its scope or ask the operator. A wait that cannot be authorized is not a subscription that will eventually work.

## Tool calls

See the exact worked calls on [waiting for events](triggers/waiting-for-events) and [canvas](human-in-the-loop/canvas). Standing event-log sink subscriptions have separate [admin operations](triggers); they do not change these restrictions on a run's wait.

## Tool calls that run as jobs

Several tool calls of one message can run as separate jobs (`tool_calls_as_claims_enabled`, on by default). A `yielded` record with `kind: "tool_wait"` carries the `outstanding_task_ids` and `notifying_task_ids` of one round; it is not a yielding tool, a question or an approval, so there is nothing to answer. A call of the round that needs an approval or an answer asks for it on its own, and a person decides it like any other.

## Gotchas

- A parked session holds no worker, but a stored park alone is not proof it has a supported wake path.
- `canvas.updated` carries no entered input; do not substitute it for the actual canvas event or current values.
- A secret masked in an event must be obtained through the legitimate credential workflow, never inferred by changing filters.

## Related

[Waiting for events](triggers/waiting-for-events), [canvas](human-in-the-loop/canvas), [approval context](approvals/decision-context), [observe a session](sessions/observe-a-session).
