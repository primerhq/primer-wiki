---
title: "User entry point"
summary: "Where a user starts: sessions, workspaces, collections, finding tools and the core kit."
order: 6
related: [start-here/the-core-kit, sessions, workspaces, knowledge/collections, toolsets/list-and-describe-tools]
---

## What it is

The wiki entry point the Primer prompt names for every non-admin run (the no-identity fallback reads it too). It is a short map, not a page of facts: each route below lands on the page that owns the detail, and the generated pages under `reference/` stay authoritative for the live schemas.

## Concepts

- Sessions are the runs of agents and graphs inside a workspace: [sessions](sessions) is the section index; starting, observing and controlling a session live there.
- Workspaces hold the files and the git state a session works on: [workspaces](workspaces); the prime workspace is the install's default (`workspaces/prime`).
- Collections hold documents and their search index: [collections](knowledge/collections).
- Finding tools: `system__search_tools` from a few words, then `system__describe_tool` before the call: [list and describe tools](toolsets/list-and-describe-tools).
- The core kit is the five tools every seeded agent carries: [the core kit](start-here/the-core-kit).
- The working principles Primer's prompt carries (what to claim, how confident to be, what counts as evidence, and acting for the person), in long form with a worked example for each rule: [working principles](start-here/working-principles).

## Common runbooks

The runbooks a user run follows, each with its steps and its checks; the wiki marks what needs an admin inside them:

- Plan a large task (the spec, the steps, each step's check): [runbooks/plan-a-large-task](runbooks/plan-a-large-task).
- Research a topic (frame, sources, verified claims, the report): [runbooks/research-a-topic](runbooks/research-a-topic).
- Adversarial verification (the claim ledger, the separate verifier, the evidence bar): [runbooks/adversarial-verification](runbooks/adversarial-verification).
- Create an agent (the profile, the grants, the invocation, the evaluation): [runbooks/create-an-agent](runbooks/create-an-agent).
- Create and run a graph (the definition, the run, the session output): [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph).
- Write a Python tool: [toolsets/python-toolsets](toolsets/python-toolsets), built through [runbooks/build-platform-objects](runbooks/build-platform-objects).
- Author a runbook (the block, the body, the red-team, the save): [runbooks/author-a-runbook](runbooks/author-a-runbook).
- Ingest a knowledge base (the store, the import, the retrieval): [runbooks/ingest-a-knowledge-base](runbooks/ingest-a-knowledge-base).
- Harvest knowledge and skills (the sessions, the link, the items with their evidence): [runbooks/harvest-knowledge](runbooks/harvest-knowledge).
- Harvest memories (the private collection, consulted before acting): [runbooks/harvest-memories](runbooks/harvest-memories).
- Find what exists (the short digest of ids for a topic): [runbooks/find-what-exists](runbooks/find-what-exists).
- Collaboration patterns (agents working together): [collaboration](collaboration).
- Diagnose and repair an unexpected platform error: [runbooks/diagnose-and-repair](runbooks/diagnose-and-repair) - this one needs an admin; a run that is not an admin reports the error with its evidence and says the runbook needs an admin.
- Use a browser (find or create the kept workspace, install once, the loop, logins without a password on the line, a bot-wall fallback): [runbooks/use-a-browser](runbooks/use-a-browser).
- Maintain todos (one shared list per workspace and one per session; add, show, take and finish items): [runbooks/maintain-todos](runbooks/maintain-todos).

The full set is in [runbooks](runbooks).

## Gotchas

- A wiki path is a slug path (`sessions`), not the file's `.md` and not a URL.
- This page routes; the limits, error types and worked calls live on the linked pages and the generated `reference/` pages.

## Related

[the core kit](start-here/the-core-kit), [sessions](sessions), [workspaces](workspaces), [collections](knowledge/collections), [list and describe tools](toolsets/list-and-describe-tools), [working principles](start-here/working-principles).
