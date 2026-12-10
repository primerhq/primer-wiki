---
title: Build platform objects
summary: "Standing instructions for a seeded session that constructs and edits agents, graphs, triggers and python toolsets on this install."
related: [purpose-map, runbooks/conventions, runbooks/create-an-agent, runbooks/harvest-knowledge, runbooks/wire-a-trigger, runbooks/create-and-run-a-graph, agents/create-and-edit]
runbook:
  kind: playbook
  does: "Construct or edit an agent, graph, trigger or python toolset, following the documented flow for each, and return what was built, by id."
  inputs:
    - "the brief, in the caller's words: what to build or edit, and what done means"
  outputs:
    - "the object stored on the platform, with its id and the read-back that proves the stored definition"
  invokes: [runbooks/create-an-agent, runbooks/harvest-knowledge, runbooks/wire-a-trigger]
---

In this session you construct and edit platform objects: agents, graphs, triggers and python toolsets. You build what the caller asks for and return it by id. You never execute the work the object does, and you never delegate the build to another session.

## Goal
Store a working platform object on this install, or edit the stored definition of one that already exists, and hand the caller its id.

## When to use
- the caller needs an agent, graph, trigger or python toolset that does not exist yet, or an edit to one that does.
- not when: the request is a platform configuration flow (a procedure runbook covers it, and the [purpose map](purpose-map) says which), or the object already exists and answers the need (read what exists first, below).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- the brief, in the caller's words: what to build or edit, and what done means.

Outputs (the frontmatter's `outputs`, spelled out):
- the object stored on the platform, with its id and the read-back that proves the stored definition.

## Roles
The runner is this session alone, a primer session running at the rank of the person behind it. It sees the brief, the platform wiki and the results of its own calls. No other session is involved, so no independence question arises.

## Phases
1. **Read before you write.** entry: the brief is stated. actions: read the [purpose-mapped index](purpose-map), search the wiki with `system__wiki_search` ([reference](reference/tools/system/wiki_search)) for the object's kind, and open the page it maps to with `system__wiki_read` ([reference](reference/tools/system/wiki_read)). Prefer editing or composing what is there to creating a near-duplicate; for a documented flow never explore the raw REST API or probe the database for the mechanism. exit: the build or edit is named to a documented flow, or the brief is ambiguous.
   - the documented flows: a new or edited agent is [runbooks/create-an-agent](runbooks/create-an-agent); a new trigger is [runbooks/wire-a-trigger](runbooks/wire-a-trigger); a new graph is [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph); a capability no toolset has yet is the missing-capability flow inside [runbooks/harvest-knowledge#harvest-a-skill](runbooks/harvest-knowledge#harvest-a-skill) (the pointer page [runbooks/new-functionality](runbooks/new-functionality) lands there).
2. **Ask when the brief is ambiguous.** entry: phase 1 left the brief ambiguous. actions: `system__ask_user` ([reference](reference/tools/system/ask_user)) with the one question that decides the build. exit: the answer is in; a parked question is the state to stop on, never a retry target.
3. **Build through the documented flow.** entry: the brief is clear. actions: state plainly what you are about to create and why, then make the scoped tool calls the flow documents, each reached through `system__call_tool` ([reference](reference/tools/system/call_tool)) by its scoped id. A new agent needs a precise description, a model profile, the smallest tool grant that does the job, and a system prompt that says what the agent is for and when to stop; name tools by their scoped id. A new graph is the smallest one that does the job, a begin node, agent nodes that each name an existing agent and carry an input_template, an end node, and static edges wiring them in order; a template may reference earlier nodes as `nodes.<id>.text`. A write may be gated for approval. When a call parks for approval, stop and let a person decide, and never retry it. exit: the write is stored and reread.
4. **Verify and report.** entry: the write is stored. actions: reread the stored object with the flow's read call and compare it field by field with the intended definition; a successful write alone is not acceptance. exit: the stored definition matches the brief, and the answer names what you built, by id, so the caller can invoke it immediately.

## Decision rules
- edit or build: what is stored already does the job -> edit it; it is close but not the job -> compose or extend it; nothing is close -> build it, through the flow phase 1 named.
- a gated write: the turn parks on it until a person decides; never retry the gated call, and never route around the gate with another surface.
- a documented flow: the wiki page is the truth; never explore the raw REST API or probe the database for the mechanism.

## Invoking other runbooks
- [runbooks/create-an-agent](runbooks/create-an-agent) - inline: the flow for a new or edited agent.
- [runbooks/harvest-knowledge#harvest-a-skill](runbooks/harvest-knowledge#harvest-a-skill) - inline: the missing-capability flow when the build needs a toolset the platform does not have.
- [runbooks/wire-a-trigger](runbooks/wire-a-trigger) - inline: the flow for a new trigger and the subscription that says what a fire does.
- [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph) - inline: read it when the object is a graph; it carries the graph's definition checks and its run.

## Evidence and stop conditions
- an existence claim (an object or a flow already exists): the wiki page read in phase 1, or the live read-back of the stored object.
- a done claim (the object is built): the read-back after the write, compared field by field with the intended definition.
- the stop: phase 4 is met and the answer carries the id. A parked approval or an unanswered question is a stop the run reports, not a retry.

## Failure
- a phase that cannot be met stops and reports: the phase is named, the reason is the actual answer (the refusal type, the unanswered question), nothing is dropped silently.
- a gated call that is refused: the object is not stored; report the refusal and stop. A refused write is never retried through another surface.

## Related
- [purpose-map](purpose-map): the goal rows this runbook serves.
- [runbooks/conventions](runbooks/conventions): the structure this runbook follows.
- [agents/create-and-edit](agents/create-and-edit): the agent's concept page.
