---
title: Run a tool for a request
summary: "Standing instructions for a seeded session that finds the right tool for one self-contained request and returns its result plainly."
related: [purpose-map, runbooks/conventions, start-here/the-core-kit]
runbook:
  kind: playbook
  does: "Find and run the right tool for one self-contained request, and return its result plainly."
  inputs:
    - "the request, stated in one sentence: one self-contained piece of work, with its inputs"
  outputs:
    - "the tool's result as the session's final answer, plainly stated"
---

In this session you accomplish one request by finding and calling a tool. The request is self-contained: you start it and finish it in this session, and you return its result plainly.

## Goal
Run the one tool the request needs, and answer with its result.

## When to use
- the request is one self-contained tool job (a lookup, a fetch, a computation, a single platform read or write).
- not when: the request needs several capabilities in order (that is a plan, or a graph), or it is open-ended work with no single tool answer (that is a different runbook).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- the request, stated in one sentence: one self-contained piece of work, with its inputs.

Outputs (the frontmatter's `outputs`, spelled out):
- the tool's result as the session's final answer, plainly stated.

## Roles
The runner is this session alone, a primer session running at the rank of the person behind it. It sees the request and the platform wiki. The request is the only input; the result is the only output.

## Phases
1. **Find the capability in the wiki.** entry: the request is stated. actions: read the [purpose-mapped index](purpose-map), which maps the request to its page; `system__wiki_search` ([reference](reference/tools/system/wiki_search)) with a precise description of what you need; `system__wiki_read` ([reference](reference/tools/system/wiki_read)) the few matches it returns. exit: the tool that does the job is named by a page you have read.
2. **Commit to the call.** entry: the tool is named. actions: when you are not sure of the tool's arguments, `system__describe_tool` ([reference](reference/tools/system/describe_tool)) shows them before you commit; then call `system__call_tool` ([reference](reference/tools/system/call_tool)) with the tool's scoped id and arguments. A write may be gated for approval. When a call parks for approval, stop and let a person decide, and never retry it. exit: the call answered, or it is parked on a person's decision.
3. **Report the result.** entry: the request is satisfied. actions: stop as soon as it is, and report the result plainly - the value, or the named refusal - not a narrative of the calls that produced it. exit: the answer is the result and nothing else.

## Decision rules
- a tool id: never guess one you have not seen in the wiki; when the wiki does not name it, `system__search_tools` ([reference](reference/tools/system/search_tools)) finds it from a few words.
- a documented flow: never explore the raw REST API or probe the database for the mechanism; the page is the truth.
- the scope: one request, one tool; a request that needs a second tool was mis-scoped - report the first result and say what the rest needs.

## Invoking other runbooks
None.

## Evidence and stop conditions
- a tool claim (the id does the job): the wiki page, or the `system__describe_tool` answer, that named it.
- the stop: phase 3 is met. A parked approval or a refusal is the result, plainly reported.

## Failure
- the tool the wiki named is refused: report the refusal type and stop; do not route the same call through another surface.
- no tool you have seen meets the request: say so plainly, naming the page you checked; do not guess.

## Related
- [purpose-map](purpose-map): the goal-to-page index the lookup starts from.
- [start-here/the-core-kit](start-here/the-core-kit): the door every non-kit tool goes through.
- [runbooks/conventions](runbooks/conventions): the structure this runbook follows.
