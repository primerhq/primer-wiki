---
title: "Sleep and watch files"
summary: "Wait for a set time or until a workspace file changes: sleep's two modes and a watch that returns at once."
order: 2
tools: [workspace_ext__sleep, workspace_ext__watch_files]
related: [triggers/waiting-for-events, workspaces/files-and-log]
---
## What it is
`workspace_ext__sleep` waits for a fixed duration and `workspace_ext__watch_files` waits until a workspace path changes. Neither holds your turn: `sleep` in `wake` mode and `watch_files` return at once with a `wait_id`, you carry on or end your turn, and the result arrives later as a message; `sleep` in `hold` mode waits up to 60 seconds in place. See and cancel the waits with `system__list_waits` and `system__cancel_wait`.

## Concepts
- `workspace_ext__sleep` takes `seconds` (zero allowed, fractional allowed) and a `mode`. In `hold` mode it waits up to 60 seconds in place and then answers `{requested_seconds, elapsed_seconds}`; a cancel adds `cancelled: true` and `cancel_reason`. In `wake` mode it returns at once with a `wait_id` and the elapsed result arrives as a message when the seconds pass. A `seconds` of zero answers at once.
- `workspace_ext__watch_files` takes `paths` (1 to 200 workspace-relative paths; files, directories and globs: a directory matches a change to anything beneath it at any depth, a glob such as `src/*.py` matches within its own level, and `.` is the whole workspace), an optional `timeout_seconds` and `batch_window_ms` (0 to 5000, default 250). Absolute paths and `..` segments are refused up front with `type=bad-request`. It returns at once with a `wait_id`; when something under a watched path changes the result arrives as a message `{timed_out: false, changes: [...]}`; a deadline with no change arrives as `{timed_out: true, changes: [], elapsed_seconds: ...}`; a cancel arrives as `{cancelled, ...}`. Each change carries `{path, event_type, mtime_after}`.
- `batch_window_ms` coalesces a burst: after the first change, the watcher waits that long for more before resuming once, so a compile that touches fifty files is one answer, not fifty.
- With no `timeout_seconds` the watch lasts until something changes or it is cancelled. `sleep` takes the seconds you give it.
- The wait is durable: the wait is stored, so the message that delivers its result can run on a different worker process.
- Both tools are invisible to outside MCP clients: MCP v1 has no park and resume, so yielding tools are not exposed there; an outside client polls the workspace instead (for example `workspaces__read_workspace_file`).
- `workspace_ext__watch_files` needs a workspace session: the watcher resolves the paths from the workspace's filesystem root, and a call without one is a `bad-request`. `sleep` needs no workspace.

## How to
1. Choose the wait that matches the event: a fixed delay for `sleep`, a path change for `watch_files`, a platform event for `system__wait_for_event` (triggers/waiting-for-events) and a person for `system__ask_user`.
2. For `watch_files`, name the exact files or the smallest directories that hold them, and set `timeout_seconds` only when you must go on even if nothing changes.
3. Raise `batch_window_ms` for noisy sources (a long compile, a large tree) so the burst lands as one resume.
4. Read the answer: continue on a change or an elapsed sleep, decide on `timed_out` whether to re-watch or proceed, and stop waiting on a cancel.

## Tool calls
### Sleep
`workspace_ext__sleep` in `hold` mode waits up to 60 seconds in place; in `wake` mode it returns at once with a `wait_id` and the result arrives as a message.

```json
{"tool": "workspace_ext__sleep", "arguments": {"seconds": 30, "mode": "hold"}}
```

Reference: [`workspace_ext__sleep`](reference/tools/workspace_ext/sleep)

### Watch files
`workspace_ext__watch_files` returns at once with a `wait_id`; the change or the timeout arrives as a message.

```json
{"tool": "workspace_ext__watch_files", "arguments": {"paths": ["out/report.md"], "timeout_seconds": 300, "batch_window_ms": 500}}
```

Reference: [`workspace_ext__watch_files`](reference/tools/workspace_ext/watch_files)

## Gotchas
- Use these for things a machine does; `system__ask_user` is the tool for a person, and `system__wait_for_event` is the tool for platform events (triggers/waiting-for-events).
- A watch of a path that changes every few seconds (a log under a chatty process) keeps delivering results as fast as they happen: watch the artifact you care about, not the stream.
- The changes answer reports what changed, not what the new content is: read the file after the resume (`workspaces/files-and-log`).
- Outside MCP clients cannot call these tools at all; for an outside poller, the workspace file read is the surface.

## Related
[Waiting for events](triggers/waiting-for-events), [files and log](workspaces/files-and-log).
