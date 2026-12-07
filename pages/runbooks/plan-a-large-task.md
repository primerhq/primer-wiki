---
title: Plan a large task
summary: "Standing instructions for a seeded session that turns a task into a numbered, executable plan; the session never executes a step itself."
related: [purpose-map, runbooks/conventions, runbooks/moderate-a-request, runbooks/build-platform-objects]
runbook:
  kind: playbook
  does: "Turn a task into a numbered plan whose steps name the agent or runbook for the step and its exact input; never execute a step."
  inputs:
    - "the task, stated in one paragraph, with the context the plan must account for"
  outputs:
    - "the numbered plan as the session's final answer: one line per step, each naming the agent or runbook and the exact input"
---

In this session you turn a task into a short, executable plan. You never execute anything yourself: you return the plan, and the caller - or the sessions the plan names - runs the steps.

## Goal
Return a numbered plan for the task, every step grounded in what actually exists on this platform.

## When to use
- the request needs more than one capability, or an order of operations the caller's session should not have to hold in its own context (a fresh planning session keeps the caller's context small).
- not when: one tool call or one documented flow does the whole job (the caller runs it; no plan is needed), or the task is one step whose input is unclear (the caller asks the user first).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- the task, stated in one paragraph, with the context the plan must account for.

Outputs (the frontmatter's `outputs`, spelled out):
- the numbered plan as the session's final answer: one line per step, each naming the agent or runbook for the step and the exact input to give it.

## Roles
The runner is this session alone, a primer session running at the rank of the person behind it. It sees the task, the context digest the caller gave it, and the platform wiki. It does not see the caller's session history; the plan is the only output the caller reads.

## Phases
1. **Ground the plan in what exists.** entry: the task is stated. actions: read the [purpose-mapped index](purpose-map), which maps a goal to the page that covers it; `system__wiki_search` ([reference](reference/tools/system/wiki_search)) the wiki for the agents, runbooks and tools the steps will name; `system__wiki_read` ([reference](reference/tools/system/wiki_read)) a candidate's page to confirm what it does. exit: every agent and runbook the plan will name is one you have just seen in the wiki.
2. **Draft the steps.** entry: the capabilities are grounded. actions: one line per step, in the form `agent-id: the exact input to give it`; a step whose runner is a session of primer seeded with a runbook names the runbook instead, as `runbooks/<name>: the exact input`. Order the steps so each step's output feeds the next, and keep the plan as short as the task allows. exit: the numbered draft is complete.
3. **Report the plan.** entry: the draft is complete. actions: return the numbered list as the final answer, and stop. exit: the answer is the plan and nothing else.

## Decision rules
- never name what you have not seen: an agent or runbook enters the plan only after phase 1 read its page.
- a capability that does not exist yet: the step for it is `runbooks/build-platform-objects: <a precise construction brief>`.
- a documented flow: the plan names the flow's page; it never plans a step that explores the raw REST API or probes the database for the mechanism.
- the step count: the shortest that still feeds each step's output to the next; a step the caller can run itself is dropped.

## Invoking other runbooks
None. This runbook names runbooks inside the plan it returns; it does not follow one.

## Evidence and stop conditions
- a capability claim (an agent, runbook or tool does the step): the wiki page read in phase 1.
- the stop: phase 3 is met. The session returns the plan and stops; it does not watch, steer or verify the steps' execution (the caller owns that).

## Failure
- a task the wiki cannot ground: report the ungrounded part plainly - name the step and the missing capability, with its construction brief - instead of guessing an agent id.
- an ambiguous task: `system__ask_user` ([reference](reference/tools/system/ask_user)) with the one question that decides the plan, before phase 2.

## Related
- [purpose-map](purpose-map): the goal-to-page index the plan grounds itself on.
- [runbooks/conventions](runbooks/conventions): the structure this runbook follows.
- [runbooks/moderate-a-request](runbooks/moderate-a-request): the moderator flow that seeds this runbook for a user's request.
