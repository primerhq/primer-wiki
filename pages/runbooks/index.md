---
title: Runbooks
summary: "The runbook spectrum: the platform procedures and the generic playbooks, with the exact scoped tool calls, the approval gates, and the verifiable end state."
related: [purpose-map, runbooks/conventions, reference]
---
A runbook is a workflow an agent reads and carries out to achieve a task. The set spans a spectrum, from specific platform procedures (the exact scoped tool calls, the approval gates on the writes, the verification read) to generic playbooks (roles, phases, decision rules) that can drive open-ended work. The convention every runbook follows - the `runbook:` block, the two body shapes, the admin-only line, where an agent-made runbook lives: [runbooks/conventions](runbooks/conventions).

The wiki index ([index](index)) carries a generated Runbooks block built from the runbooks' `runbook:` blocks: one entry per runbook with its goal, kind, inputs, outputs, invoked runbooks and its parts as links. The list below is the same set in reading order; the goal-to-page rows for a runbook live in the [purpose map](purpose-map).

Four of the set are standing instructions for a session primer starts with them. Primer names the runbook's path in `base_runbook` on the session's create (`workspaces__create_workspace_session`); the server stores the page's text as the session's immutable `base_prompt`, and the session runs at the rank of the person behind it.

## The set

| runbook | the flow it dictates |
|---|---|
| [runbooks/access-policy](runbooks/access-policy) | change the access policy on an entity (who it is shared with) |
| [runbooks/approval-policy](runbooks/approval-policy) | change the approval policy on a tool (its gate, its approvers, its timeout) |
| [runbooks/configure-provider](runbooks/configure-provider) | configure a provider (LLM provider row, model check, model profile, bind) |
| [runbooks/configure-internal-collections](runbooks/configure-internal-collections) | enable the internal collections subsystem (the platform's own wiki store: model choice, config write, bootstrap, verify) |
| [runbooks/change-search-engine](runbooks/change-search-engine) | change the semantic search engine (the vector store provider) |
| [runbooks/web-fetch-refused-a-private-address](runbooks/web-fetch-refused-a-private-address) | allow the egress target an agent web tool refused on a private address (the corporate proxy range), and what the floor will not allow |
| [runbooks/moderate-a-request](runbooks/moderate-a-request) | Primer's moderator flow: create a separate workspace and launch the agents and sessions in it, planning the request in a primer session seeded with runbooks/plan-a-large-task |
| [runbooks/workspace-status](runbooks/workspace-status) | Primer's bookkeeper flow: status across all visible workspaces and sessions, with the park reasons |
| [runbooks/build-platform-objects](runbooks/build-platform-objects) | standing instructions for a seeded build session: construct or edit agents, graphs, triggers and python toolsets, and return what was built, by id |
| [runbooks/plan-a-large-task](runbooks/plan-a-large-task) | standing instructions for a seeded planning session: turn a task into a numbered plan whose steps name the agent or runbook and its input; never execute |
| [runbooks/find-what-exists](runbooks/find-what-exists) | standing instructions for a seeded exploration session: report what already exists for a topic, as a short digest of ids |
| [runbooks/run-a-tool-for-a-request](runbooks/run-a-tool-for-a-request) | standing instructions for a seeded tool session: run the right tool for one self-contained request, and return its result plainly |
| [runbooks/harvest-knowledge](runbooks/harvest-knowledge) | harvest what works from the person's past sessions, or find a skill and harvest one from a link, into `knowledge-<username>`: the items with their evidence (the skills with `kind: skill` and their verified mapping), the store kept lean, the digest, and its use |
| [runbooks/harvest-memories](runbooks/harvest-memories) | harvest what primer has learned about a person from their sessions into `memories-<username>`: the items with their evidence, the store kept lean, and its use before acting |
| [runbooks/manage-a-workspace](runbooks/manage-a-workspace) | create from a template, verify files and a session, then deliberately destroy the workspace |
| [runbooks/use-a-browser](runbooks/use-a-browser) | drive a real browser in a workspace for a page a fetch cannot reach, with its logins kept there |
| [runbooks/maintain-todos](runbooks/maintain-todos) | keep a workspace's shared todo list, and your own, in `.todo` files: add, take, finish, block or drop items, and tidy the finished ones |
| [runbooks/create-an-agent](runbooks/create-an-agent) | select a usable profile, approve a full agent definition and verify invocation |
| [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph) | approve a graph definition, run its nodes and verify the session output |
| [runbooks/enable-collection-search](runbooks/enable-collection-search) | approve background vector backfill, prove semantic hits and deliberately disable |
| [runbooks/ingest-a-knowledge-base](runbooks/ingest-a-knowledge-base) | store and import text, reread bodies and verify real retrieval |
| [runbooks/onboard-a-channel](runbooks/onboard-a-channel) | approve its source, bind incoming work and replies, prove real message delivery |
| [runbooks/wire-a-trigger](runbooks/wire-a-trigger) | approve a source, bind delivery, prove the worker answer and deliberate cleanup |
| [runbooks/configure-artifact-storage](runbooks/configure-artifact-storage) | probe a provider, select new writes and prove old/new bytes before cleanup |
| [runbooks/diagnose-and-repair](runbooks/diagnose-and-repair) | diagnose and repair an unexpected platform error: the facts and the evidence, a root cause or a stop, the verified fix with its record, the restart and health, the remote step per the stored preference |
| [runbooks/author-a-runbook](runbooks/author-a-runbook) | write a new runbook: choose the kind, write the block and body per the conventions, check the tools, red-team the draft, save it to the user's runbooks collection |
| [runbooks/adversarial-verification](runbooks/adversarial-verification) | red-team any work product: the claim ledger, a separate verifier that sees the claims, their evidence and the work itself, the evidence bar, at most 3 rounds |
| [runbooks/research-a-topic](runbooks/research-a-topic) | research a topic: frame the question, search and read the sources, verify the claims, write the report with the unresolved flagged |

The set grows as documented workflows land; every runbook listed here carries the `runbook:` block the index renders, and a matching purpose-mapped row in the same PR.

## Related
- [purpose-map](purpose-map): "I want to do X" -> the page that says how.
- [reference/](reference): the exact, validating call for every tool a runbook cites.
- [not-agent-callable](not-agent-callable): the human steps a runbook names.
