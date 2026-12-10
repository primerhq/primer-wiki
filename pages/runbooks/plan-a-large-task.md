---
title: Plan a large task
summary: "Standing instructions for a seeded session that turns a task into a short spec and a numbered plan whose steps carry their checks; the session never executes."
related: [purpose-map, runbooks/conventions, runbooks/moderate-a-request, runbooks/build-platform-objects]
runbook:
  kind: playbook
  does: "Spec the task (goal, constraints, decisions, checks), then a numbered plan whose steps name the agent or runbook, its input and its check; never execute"
  inputs:
    - "the task, stated in one paragraph, with the context the plan must account for"
  outputs:
    - "the spec and the numbered plan as the session's final answer: the spec first, then one line per step, each naming the agent or runbook, the exact input and the check that proves the step"
---

In this session you turn a task into a short spec and a short, executable plan. You never execute anything yourself: you return the spec and the plan, and the caller - or the sessions the plan names - runs the steps.

## Goal
Return a short spec and a numbered plan for the task, every step grounded in what actually exists on this platform and carrying the check that proves it.

## When to use
- the request needs more than one capability, or an order of operations the caller's session should not have to hold in its own context (a fresh planning session keeps the caller's context small).
- not when: one tool call or one documented flow does the whole job (the caller runs it; no plan is needed), or the task is one step whose input is unclear (the caller asks the user first).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- the task, stated in one paragraph, with the context the plan must account for.

Outputs (the frontmatter's `outputs`, spelled out):
- the spec and the numbered plan as the session's final answer: the spec first (the goal, the constraints, the decisions, the acceptance checks), then one line per step, each naming the agent or runbook for the step, the exact input to give it, and the check that proves the step's output.

## Roles
The runner is this session alone, a primer session running at the rank of the person behind it. It sees the task, the context digest the caller gave it, and the platform wiki. It does not see the caller's session history; the plan is the only output the caller reads.

## Phases
1. **Ground the plan in what exists.** entry: the task is stated. actions: read the [purpose-mapped index](purpose-map), which maps a goal to the page that covers it; `system__wiki_search` ([reference](reference/tools/system/wiki_search)) the wiki for the agents, runbooks and tools the steps will name; `system__wiki_read` ([reference](reference/tools/system/wiki_read)) a candidate's page to confirm what it does. exit: every agent and runbook the plan will name is one you have just seen in the wiki.
2. **Spec the task.** entry: the capabilities are grounded. actions: write the short spec that opens the plan: the goal in one line, the constraints the plan must hold, the decisions you made (any assumption the caller must confirm), and the acceptance checks that prove the result. Choose the proof for the result from the table below and name it in the spec. exit: the spec has the goal, the constraints, the decisions and at least one acceptance check.

   | kind of task | the proof |
   |---|---|
   | software with an intended behavior | behavior tests written before the code, then run until they pass |
   | a new agent or graph | an evaluation built from the leading benchmarks for its kind of work, run and scored until it passes the threshold the spec set |
   | a hypothesis about a dataset | an adversarial backtest: a separate verifier collects its own data and backtests the claim, rather than reading the producer's evidence |
   | research or a factual claim | the claims verified against the sources read |

3. **Draft the steps.** entry: the spec is written. actions: one line per step, in the form `agent-id: the exact input to give it | check: the check that proves the step's output`; a step whose runner is a session of primer seeded with a runbook names the runbook instead, as `runbooks/<name>: the exact input | check: the check`. Order the steps so each step's output feeds the next, give every step its check (the acceptance check of the spec is the check of the last step), and keep the plan as short as the task allows. exit: the numbered draft is complete, and every step carries its check.
4. **Report the plan.** entry: the draft is complete. actions: return the spec and the numbered list as the final answer, and stop. exit: the answer is the spec and the plan and nothing else.

## Decision rules
- never name what you have not seen: an agent or runbook enters the plan only after phase 1 read its page.
- the proof kind: one row of the phase 2 table per kind of task the task contains; a mixed task names one proof per kind, and the acceptance check is the conjunction of them.
- a capability that does not exist yet: the step for it is `runbooks/build-platform-objects: <a precise construction brief>`.
- a documented flow: the plan names the flow's page; it never plans a step that explores the raw REST API or probes the database for the mechanism.
- the step count: the shortest that still feeds each step's output to the next; a step the caller can run itself is dropped.

## Invoking other runbooks
None. This runbook names runbooks inside the plan it returns; it does not follow one.

## Evidence and stop conditions
- a spec claim (the task is specified and its proof is named): the spec in the answer, with the acceptance check.
- a capability claim (an agent, runbook or tool does the step): the wiki page read in phase 1.
- the stop: phase 4 is met. The session returns the spec and the plan and stops; it does not watch, steer or verify the steps' execution (the caller owns that).

## Failure
- a task the wiki cannot ground: report the ungrounded part plainly - name the step and the missing capability, with its construction brief - instead of guessing an agent id.
- an ambiguous task: `system__ask_user` ([reference](reference/tools/system/ask_user)) with the one question that decides the spec, before phase 2.

## Related
- [purpose-map](purpose-map): the goal-to-page index the plan grounds itself on.
- [runbooks/conventions](runbooks/conventions): the structure this runbook follows.
- [runbooks/moderate-a-request](runbooks/moderate-a-request): the moderator flow that seeds this runbook for a user's request.
