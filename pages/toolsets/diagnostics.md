---
title: The diagnostics toolset
summary: "The self-repair toolset: the installation facts, the logs, metrics and traces, the patch store over the installed code, the restart, GitHub status, remote step"
tools: [diagnostics__installation, diagnostics__logs, diagnostics__metrics, diagnostics__traces, diagnostics__github_status, diagnostics__remote_preference, diagnostics__issue_link, diagnostics__copy_installation, diagnostics__apply_patch, diagnostics__revert_patch, diagnostics__restart, diagnostics__set_remote_preference, diagnostics__open_pull_request, diagnostics__open_issue]
related: [toolsets/builtin-toolsets, runbooks/diagnose-and-repair, not-agent-callable]
---

## What it is
The `diagnostics` toolset is the self-repair surface of this install. The primer agent is granted it at seed; an admin can grant it to other agents. It is the toolset the [diagnose-and-repair runbook](runbooks/diagnose-and-repair) drives. The admin floor is the toolset itself: every tool needs the admin role, because the reads describe every user's work and the writes change the installed platform. The six writes ship a `required` approval gate on a row stored disabled (no tool is approval-gated by default on a fresh install), decided by an admin only; the live gate is read with `system__describe_tool` at run time.

## The tools
### The reads
- `diagnostics__installation` - the version, the Python version, the install shape (`docker`, `pip`, `source`), the package root, the upstream repository and the ref to clone for this version (the release tag when the version is a release, else the commit when known), where the logs go, the tracing and metrics endpoints, the storage provider kind (not its connection string), the data directory, and the applied self-repair patches still in place. No secrets.
- `diagnostics__logs` - the in-memory ring buffer of the last records (default 5,000, `self_repair.log_buffer_records`), filtered by the minimum level, the logger prefix, a text contains, the session id, the trace id, since and limit (default 200, max 1,000). When a `log_file` is set, older lines from it with the same filters. Every returned string passes the same redaction the span exporter uses.
- `diagnostics__metrics` - the samples (name, labels, value) of the in-process Prometheus registry, filtered by a name prefix and a label match. No HTTP round trip, so it works when the metrics endpoint is gated or private.
- `diagnostics__traces` - the finished spans of the bounded in-memory buffer (default 2,000, `self_repair.span_buffer_spans`), filtered by the trace id, a name prefix, the error status and since, a flat list with the parent ids so a reader can rebuild the tree. A failing log record carries the trace id that leads to its trace.
- `diagnostics__github_status` - whether `gh` is installed and logged in for github.com and whether git has a stored credential for github.com, with the login name when known. Never a token.
- `diagnostics__remote_preference` - the stored remote choice of the self-repair flow, one singleton row (`remote_action` one of `ask`, `fork_pull_request`, `issue`, `none`; `ask` by default).
- `diagnostics__issue_link` - a prefilled `issues/new` URL for the upstream repository, the body trimmed to stay under the URL length GitHub accepts, with a note when it is trimmed. No login needed.

### The writes
- `diagnostics__copy_installation` - copies the installed package into a workspace clone, over the clone's package directory, after the clone (the release tag when the version is a release, the source commit when known, else the default branch). It writes into the workspace through the workspace registry's file API, so it works for local, Docker and Kubernetes workspaces. The tests come from the cloned ref while the code under test is the installed code. Gated: none (the admin role floor only).
- `diagnostics__apply_patch` - applies a unified diff to the installed package. Every path must resolve inside the package root (no parent escapes, no absolute paths, no symlink escapes) and every hunk must apply, or nothing is written. The verification record is required (the workspace id, the test command and its result line), and an empty one is refused. Before the write, the originals are copied to the patch's directory of the data directory with a manifest (time, version, files, the sha256 before and after, the verification record, the session that applied it). The result names the patch id and the changed files. Gated: `required`, admin only.
- `diagnostics__revert_patch` - restores the stored originals of a patch when the files still hold the patched content (the sha256 check), else it refuses and says which file changed since. Gated: `required`, admin only.
- `diagnostics__restart` - stops taking new work, lets the in-flight tool calls finish up to a bound, and re-executes the same process (the same interpreter, arguments and environment), so the PID and the container stay and the sessions resume through their leases. It answers before the re-exec. An edit to the installed files survives a restart and a container restart, but not a container recreate, an image upgrade or a pip reinstall. Gated: `required`, admin only.
- `diagnostics__set_remote_preference` - stores the remote choice (the `remote_action` of the singleton row, one of `ask`, `fork_pull_request`, `issue`, `none`). Gated: `required`, admin only.
- `diagnostics__open_pull_request` - forks the upstream under the logged-in account when needed, applies the diff to a shallow temporary clone of the fork at the installed ref (on the server, never from a workspace, so a non-local sandbox works and the credential never enters a workspace), commits, pushes the branch, and opens the pull request against the upstream. It uses `gh` when logged in; otherwise the stored git credential through the GitHub API, and the credential stays in the Authorization header only. Gated: `required`, admin only.
- `diagnostics__open_issue` - opens an issue on the upstream repository, the root cause, the evidence and the diff in the body. Gated: `required`, admin only.

## Related
- [runbooks/diagnose-and-repair](runbooks/diagnose-and-repair): the procedure that drives this toolset.
- [toolsets/builtin-toolsets](toolsets/builtin-toolsets): the toolset landscape this page joins.
- [not-agent-callable](not-agent-callable): the human step this toolset hands to a person (the opened issue link).
