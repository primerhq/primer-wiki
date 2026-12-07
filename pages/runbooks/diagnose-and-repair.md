---
title: Diagnose and repair
summary: "Diagnose and repair an unexpected platform error: the evidence, a root cause or a stop, the verified fix with its record, the restart, the remote step"
audience: admin
tools: [diagnostics__installation, diagnostics__logs, diagnostics__traces, diagnostics__metrics, sessions__get_session_turn_log, workspaces__create_workspace, workspace__exec, workspace__write, diagnostics__copy_installation, diagnostics__apply_patch, diagnostics__restart, health__health, diagnostics__remote_preference, diagnostics__github_status, system__ask_user, diagnostics__set_remote_preference, diagnostics__open_pull_request, diagnostics__open_issue, diagnostics__issue_link, diagnostics__revert_patch, system__describe_tool]
related: [purpose-map, toolsets/diagnostics, runbooks/conventions, runbooks/manage-a-workspace, sessions/observe-a-session, not-agent-callable]
runbook:
  kind: procedure
  does: "Diagnose and repair an unexpected platform error: root cause with evidence, the verified fix with its record, restart and health, the remote step per preference"
  inputs:
    - "an unexpected platform error seen in the platform's own work (an error, a failure, a tool failing in a way its documentation does not explain), or a person's request to look into one"
    - "when the error is from a session's turn, that session's id"
  outputs:
    - "a stated root cause with its evidence, or a stop that names the configuration or environment change to make"
    - "when a code cause is verified, the applied patch id and its changed files, a clean health read, the rerun of the failing operation, and the remote step taken per the stored preference"
---

## Goal
Diagnose an unexpected platform error and repair it when the repair can be verified. Use this flow when the platform itself fails in a way its documentation does not explain, when a tool answers with an error its reference page does not cover, or when a person asks you to look into one. The repair ends with a verified fix applied to the installed code, a clean health read, the failing operation rerun, and the step that carries the fix upstream, when the stored preference says to. Three things never happen in this flow. A patch is never applied without its verification record. Secrets are never pasted into a title or a body. The platform never acts remotely without the stored choice.

## Preconditions
- the runner is an admin.
  - check: step 1 IS the check: `diagnostics__installation` -> expected: the installation facts row, no `forbidden`. Every read of this flow needs the admin role, because the logs and traces describe every user's work. A `forbidden` answer means the runner is below admin: stop, and ask an admin to run this flow.
- the error to diagnose is at hand.
  - check: the observed failure is named (its message, the tool that produced it, the turn it appeared in), and - when the failure is from a session's turn - the session's id, so its turn log can be read in step 2.
- nothing is written before the evidence is read: the first write of the flow is the workspace create in step 4.

## Roles and gates
> Admin only: a run below admin gets `forbidden` on these calls; ask an admin.

- runner: `admin` (every read and every write of this flow needs the admin role).
- gated steps (a fresh install ships; the live gate is read with `system__describe_tool` at run time):

| scoped write | shipped gate | who approves / card |
|---|---|---|
| `diagnostics__copy_installation` | required | admin only; the workspace id and the clone path |
| `diagnostics__apply_patch` | required | admin only; the diff, its verification record and the changed files |
| `diagnostics__revert_patch` | required | admin only; the patch id and the files it restores |
| `diagnostics__restart` | required | admin only; the reason |
| `diagnostics__set_remote_preference` | required | admin only; the stored remote choice |
| `diagnostics__open_pull_request` | required | admin only; the diff, the branch, the title and the upstream repository |
| `diagnostics__open_issue` | required | admin only; the title and the body |

The shipped rows are stored disabled on a fresh install (no tool is approval-gated by default): an operator enables a row to turn its gate on, and the live read below tells which. Before the first write, read the live policy of every planned write with `system__describe_tool` ([reference](reference/tools/system/describe_tool)):

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "copy_installation"}}
```

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "apply_patch"}}
```

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "revert_patch"}}
```

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "restart"}}
```

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "set_remote_preference"}}
```

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "open_pull_request"}}
```

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "diagnostics", "tool_name": "open_issue"}}
```

Expected: current schemas, role floors and live approval policies. A live `required` gate parks the turn at the write until a person approves; do not retry or work around the gate. A `none` live gate means the stored row is disabled on this install; the role floor still applies.

## Steps
### 1. Read the installation facts
Call `diagnostics__installation` (its entry is on the [toolset page](toolsets/diagnostics)):

```json
{"tool": "diagnostics__installation", "arguments": {}}
```

Expected: the version and the ref to clone for it (the release tag when the version is a release, else the commit when known), the Python version, the install shape (`docker`, `pip` or `source`), the package root, where the logs go, the tracing and metrics endpoints, the storage provider kind, and the applied self-repair patches still in place. This row is the precondition check above, and the ref it names drives step 5.

### 2. Read the evidence around the failure
Call `diagnostics__logs` with the filters around the failure (the minimum level, the logger prefix, a text contains, the session id, the trace id, since and limit; when a `log_file` is set, older lines from it come through the same filters):

```json
{"tool": "diagnostics__logs", "arguments": {"min_level": "WARNING", "since": "<a time around the failure>", "limit": 200}}
```

Expected: the structured records (time, level, logger, message, exception text, and the trace id, span id and session id when set), every string already redacted. A failing record carries the trace id that leads to its trace.

Call `diagnostics__traces` on that trace id:

```json
{"tool": "diagnostics__traces", "arguments": {"trace_id": "<the trace id from a failing record>"}}
```

Expected: the spans of the trace, filtered by the trace id, a name prefix, the error status and since, a flat list with the parent ids.

Call `diagnostics__metrics` when the failure is about volume or timing (the samples of the in-process registry, filtered by a name prefix and a label match, no HTTP round trip):

```json
{"tool": "diagnostics__metrics", "arguments": {"name_prefix": "<a metric name prefix>"}}
```

When the failure is from a session's turn, call `sessions__get_session_turn_log` ([reference](reference/tools/sessions/get_session_turn_log)) on the session:

```json
{"tool": "sessions__get_session_turn_log", "arguments": {"session_id": "<the session id>"}}
```

Expected: the turn-log events of that session (the tool calls, the results, the park reasons) around the failing turn.

### 3. State the root cause, or stop
State the root cause with its evidence. Each claim names the record, span or line that proves it (a log record with its trace id, a turn-log event, a metric).

- the cause is configuration or the environment (a setting, a missing provider row, a wrong value, a resource the platform cannot see) -> stop here. Say what to change and who changes it. No patch, no restart, no remote step.
- the cause is in the installed code -> continue with step 4.
- no cause the evidence supports -> stop and report the evidence as is. Never patch a guess.

### 4. Create the workspace
Call `workspaces__create_workspace` ([reference](reference/tools/workspaces/create_workspace)), local by default (Docker or Kubernetes when the operator's providers allow it):

```json
{"tool": "workspaces__create_workspace", "arguments": {"id": "self-repair", "template_id": "local-default"}}
```

Expected: the stored workspace row, initially `phase=pending`; it is usable immediately. The clone, test and fix work below runs in a session bound to this workspace (the session's file and shell tools are bound to it and take no `workspace_id`, every path relative to the workspace root). Start a session in a new workspace the way [runbooks/manage-a-workspace](runbooks/manage-a-workspace) does.

### 5. Clone the upstream at the ref
In that session, call `workspace__exec` ([reference](reference/tools/workspace/exec)) with the clone command for the install shape, at the ref step 1 named for this version (the upstream repository is `primerhq/primer` by default; the operator may have configured a different one):

- a release version (every install shape) clones the release tag:

```json
{"name": "workspace__exec", "arguments": {"command": "git clone --depth 1 --branch <release tag> https://github.com/primerhq/primer.git", "description": "clone the upstream at the release tag"}}
```

- a non-release version with a known commit takes the full clone and the checkout of the commit:

```json
{"name": "workspace__exec", "arguments": {"command": "git clone https://github.com/primerhq/primer.git && git -C primer checkout <commit>", "description": "clone the upstream at the commit"}}
```

- a source install clones the local checkout instead (the package root from step 1 is the running code itself).

Expected: the repository in `primer/`, a subdirectory of the working directory of the session.

### 6. Overlay the installed code
Call `diagnostics__copy_installation` (its entry is on the [toolset page](toolsets/diagnostics)):

```json
{"tool": "diagnostics__copy_installation", "arguments": {"workspace_id": "<the workspace id>", "path": "<the clone path inside the workspace>"}}
```

It copies the installed package into the clone, over the clone's package directory, after the clone. From here on the tests come from the cloned ref while the code under test is the installed code, so a fix that passes in the workspace proves against exactly what is running.

Then commit the overlay as a baseline, so the diff step exports only the fix:

```json
{"name": "workspace__exec", "arguments": {"command": "cd primer && git add -A primer && git -c user.name=primer -c user.email=primer@localhost commit -qm \"installed code\"", "description": "baseline commit of the installed code overlay"}}
```

Expected: one commit holding the installed code (or `nothing to commit` when the installed code equals the ref).

### 7. Fail it, fix it, verify it
Install the test dependencies and write the failing test or the reproduction that shows the error (the test file with `workspace__write`, the commands with `workspace__exec`):

```json
{"name": "workspace__exec", "arguments": {"command": "cd primer && uv sync --all-extras --dev", "description": "install the test dependencies"}}
```

Run the failing test. Expected: it fails with the observed error. A reproduction that cannot fail is not a reproduction.

Make the fix with the file tools, then run that test plus the tests of the touched modules:

```json
{"name": "workspace__exec", "arguments": {"command": "cd primer && uv run pytest <the test paths> -n0 -q", "description": "run the failing test and the tests of the touched modules"}}
```

Expected: the failing test passes and the touched modules' tests stay green. A fix that breaks another test is not a fix; iterate until both hold.

### 8. Export the diff
Export the fix as a unified diff of the package files, paths relative to the package root:

```json
{"name": "workspace__exec", "arguments": {"command": "cd primer && git add -A primer && git diff --cached --relative=primer/", "description": "export the fix as a unified diff"}}
```

Expected: a diff whose paths start with `a/` and `b/` relative to the package directory (for example `a/agent/x.py`), holding only the fix, new files included and tests excluded.

### 9. Apply the patch
Call `diagnostics__apply_patch` (its entry is on the [toolset page](toolsets/diagnostics)) with the diff and the verification record. The verification is required and records what proved the fix (the workspace id, the test command and its result line); the tool refuses an empty one. Keep the verification record and the step 10 restart reason free of secrets, because both are stored verbatim (the patch's manifest and the restart journal) and re-served to admins, and the outgoing redaction masks only shaped credentials:

```json
{"tool": "diagnostics__apply_patch", "arguments": {"diff": "<the exported diff>", "verification": {"workspace_id": "<the workspace id>", "command": "<the test command>", "result": "<the passing result line>"}}}
```

Gated step: when the operator has turned its approval gate on (the rows ship disabled on a fresh install), the turn parks here until a person approves; do not retry the gated call. Expected: the patch id and the changed files. The diff must apply cleanly to the installed package (every path inside the package root, every hunk applied), or nothing is written, and the originals are stored in the patch's directory of the data directory before the write.

### 10. Restart
Call `diagnostics__restart` with the reason:

```json
{"tool": "diagnostics__restart", "arguments": {"reason": "<the patch id and the failure it fixes>"}}
```

Gated step: when the operator has turned its approval gate on (the rows ship disabled on a fresh install), the turn parks here until a person approves. The process stops taking new work, lets the in-flight tool calls finish up to a bound, and re-executes the same process (the same interpreter, arguments and environment), so the PID and the container stay and the sessions resume through their leases. The call answers before the re-exec.

### 11. Health and rerun
Call `health__health` ([reference](reference/tools/health/health)):

```json
{"tool": "health__health", "arguments": {}}
```

Expected: the healthy end state. Then rerun the failing operation, the one that started this flow. A rerun that still fails is a regression of the fix: call `diagnostics__revert_patch` (its entry is on the [toolset page](toolsets/diagnostics)) with the patch id to restore the originals (it refuses and names the file when a file changed since the patch, instead of forcing it), and rerun the diagnosis from step 3 with the new evidence.

### 12. The remote step per the stored preference
Call `diagnostics__remote_preference` (its entry is on the [toolset page](toolsets/diagnostics)):

```json
{"tool": "diagnostics__remote_preference", "arguments": {}}
```

Expected: the stored `remote_action` (`ask`, `fork_pull_request`, `issue` or `none`).

- `none` -> do nothing upstream. The fix stays on this install.
- `ask` and a login exists (check with `diagnostics__github_status`, which reports whether `gh` is installed and logged in for github.com and whether git has a stored credential for github.com, with the login name when known and never a token) -> ask the person once:

```json
{"tool": "system__ask_user", "arguments": {"prompt": "The fix is applied and verified. Where should it go upstream?", "choices": [{"label": "Open a pull request", "description": "Fork the upstream repository and open a pull request with the diff."}, {"label": "Open an issue", "description": "Open an issue with the root cause, the evidence and the diff."}, {"label": "Do nothing", "description": "Keep the fix on this install only."}]}}
```

Store the answer with `diagnostics__set_remote_preference` and never ask again unless the operator resets the choice in the console.
- `fork_pull_request` (or the person just chose it) -> call `diagnostics__open_pull_request`. The server forks the upstream under the logged-in account when needed, applies the diff to a temporary clone of the fork (never from a workspace), pushes the branch, and opens the pull request against the upstream. It uses `gh` when logged in; otherwise the stored git credential through the GitHub API, and the credential stays in the Authorization header only. Expected: the pull request URL.

```json
{"tool": "diagnostics__open_pull_request", "arguments": {"diff": "<the exported diff>", "branch": "sr/<a short branch name>", "title": "<one line naming the failure and the fix>", "body": "<the root cause, the evidence and the verification record>"}}
```

- `issue` (or the person just chose it) -> call `diagnostics__open_issue` with the root cause, the evidence and the diff in the body. Expected: the issue URL.

```json
{"tool": "diagnostics__open_issue", "arguments": {"title": "<one line naming the failure>", "body": "<the root cause, the evidence and the diff>"}}
```

- no GitHub login at all -> the API calls cannot be made. `diagnostics__issue_link` needs no login; it returns the prefilled `issues/new` URL (the body trimmed to stay under the URL length GitHub accepts, with a note when trimmed) for the person to open.

```json
{"tool": "diagnostics__issue_link", "arguments": {"title": "<one line naming the failure>", "body": "<the root cause and the diff>"}}
```

Every body is redacted the same way as the logs before it leaves the server.

## Verification
- the applied patch is live. Re-read `diagnostics__installation`; the applied-patch list carries the patch id and its files (a patch whose recorded version differs from the running version reads as stale, and it is not reapplied).
- `health__health` reads the healthy end state, and the failing operation of step 11 reran cleanly.
- the live gates are unchanged. Re-read the live policy of the writes with `system__describe_tool` and confirm it is the one the table and the before-reads named (this flow never changes an approval policy).
- the remote end state is durable. A re-read of `diagnostics__remote_preference` carries the stored choice, and - when one was made - the pull request or issue URL was returned with no secret in its body (the same redaction as the logs).

## Refusal and failure
- type=forbidden (a call below the admin floor) -> the runner is not an admin. Stop and ask an admin (the admin-only line of Roles and gates).
- a `diagnostics__logs` read that answers nothing for the failure window -> widen the window (`since`, `limit` up to 1,000) or read the `log_file` lines the tool can reach. Never claim a cause the evidence does not carry.
- `diagnostics__apply_patch` refuses the diff (a path that escapes the package root, a hunk that does not apply) -> nothing is written. Re-derive the diff from the workspace (the `diagnostics__copy_installation` overlay is the ground truth), not from the upstream ref.
- a read-only install (a container with a read-only root filesystem, a system site-packages) -> a clear refusal with no file half-written. The repair is not possible on this install; report it as the configuration cause of the step 3 stop rule.
- `diagnostics__revert_patch` refuses (a file changed since the patch) -> it names the file. Do not force it. Read the file, verify the state, and report the patch state to a person.
- `health__health` unhealthy after the restart -> revert the patch and rerun the diagnosis from step 3 with the new evidence.
- the pull request's fork is still pending, or no login exists when one was needed -> the retryable refusal and the `diagnostics__issue_link` fallback of step 12.
- type=approval_required at a gated step -> parked. A person decides; do not retry.

## Related
- [toolsets/diagnostics](toolsets/diagnostics): the toolset this runbook drives, one entry per tool.
- [purpose-map](purpose-map): the index row this runbook serves.
- [runbooks/manage-a-workspace](runbooks/manage-a-workspace): the session start a separate workspace needs for the clone and test work.
- [sessions/observe-a-session](sessions/observe-a-session): the turn-log read this flow uses for a session's turn.
- [not-agent-callable](not-agent-callable): the human step this flow hands to a person (the opened issue link, the configuration change of a stop).
- [runbooks/conventions](runbooks/conventions): the authoring rule this runbook follows.
