---
title: Runbooks
summary: "The runbook spectrum: the platform procedures and the generic playbooks, with the exact scoped tool calls, the approval gates, and the verifiable end state."
related: [purpose-map, runbooks/conventions, reference]
---
A runbook is a workflow an agent reads and carries out to achieve a task. The set spans a spectrum, from specific platform procedures (the exact scoped tool calls, the approval gates on the writes, the verification read) to generic playbooks (roles, phases, decision rules) that can drive open-ended work. The convention every runbook follows - the `runbook:` block, the two body shapes, the admin-only line, where an agent-made runbook lives: [runbooks/conventions](runbooks/conventions).

The wiki index ([index](index)) carries a generated Runbooks block built from the runbooks' `runbook:` blocks: one entry per runbook with its goal, kind, inputs, outputs, invoked runbooks and its parts as links. The list below is the same set in reading order; the goal-to-page rows for a runbook live in the [purpose map](purpose-map).

## The set

| runbook | the flow it dictates |
|---|---|
| [runbooks/access-policy](runbooks/access-policy) | change the access policy on an entity (who it is shared with) |
| [runbooks/approval-policy](runbooks/approval-policy) | change the approval policy on a tool (its gate, its approvers, its timeout) |
| [runbooks/configure-provider](runbooks/configure-provider) | configure a provider (LLM provider row, model check, model profile, bind) |
| [runbooks/configure-internal-collections](runbooks/configure-internal-collections) | enable the internal collections subsystem (the platform's own wiki store: model choice, config write, bootstrap, verify) |
| [runbooks/change-search-engine](runbooks/change-search-engine) | change the semantic search engine (the vector store provider) |
| [runbooks/moderate-a-request](runbooks/moderate-a-request) | Primer's moderator flow: plan with the planner, create a separate workspace, launch the agents and sessions in it |
| [runbooks/workspace-status](runbooks/workspace-status) | Primer's bookkeeper flow: status across all visible workspaces and sessions, with the park reasons |
| [runbooks/manage-a-workspace](runbooks/manage-a-workspace) | create from a template, verify files and a session, then deliberately destroy the workspace |
| [runbooks/create-an-agent](runbooks/create-an-agent) | select a usable profile, approve a full agent definition and verify invocation |
| [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph) | approve a graph definition, run its nodes and verify the session output |
| [runbooks/enable-collection-search](runbooks/enable-collection-search) | approve inline vector backfill, prove semantic hits and deliberately disable |
| [runbooks/ingest-a-knowledge-base](runbooks/ingest-a-knowledge-base) | store and import text, reread bodies and verify real retrieval |
| [runbooks/onboard-a-channel](runbooks/onboard-a-channel) | approve its source, bind incoming work and replies, prove real message delivery |
| [runbooks/wire-a-trigger](runbooks/wire-a-trigger) | approve a source, bind delivery, prove the worker answer and deliberate cleanup |
| [runbooks/configure-artifact-storage](runbooks/configure-artifact-storage) | probe a provider, select new writes and prove old/new bytes before cleanup |
| [runbooks/diagnose-and-repair](runbooks/diagnose-and-repair) | diagnose and repair an unexpected platform error: the facts and the evidence, a root cause or a stop, the verified fix with its record, the restart and health, the remote step per the stored preference |
| [runbooks/author-a-runbook](runbooks/author-a-runbook) | write a new runbook: choose the kind, write the block and body per the conventions, check the tools, red-team the draft, save it to the user's runbooks collection |
| [runbooks/adversarial-verification](runbooks/adversarial-verification) | red-team any work product: the claim ledger, a separate verifier that sees the claims, their evidence and the work itself, the evidence bar, at most 3 rounds |
| [runbooks/research-a-topic](runbooks/research-a-topic) | research a topic: frame the question, search and read the sources, verify the claims, write the report with the unresolved flagged |
| [runbooks/skill-harvester](runbooks/skill-harvester) | find skills, or harvest one from a link: map it to primer's documents, Python toolsets, MCP toolsets and secrets, and verify the mapping |

The set grows as documented workflows land; every runbook listed here carries the `runbook:` block the index renders, and a matching purpose-mapped row in the same PR.

## Related
- [purpose-map](purpose-map): "I want to do X" -> the page that says how.
- [reference/](reference): the exact, validating call for every tool a runbook cites.
- [not-agent-callable](not-agent-callable): the human steps a runbook names.
