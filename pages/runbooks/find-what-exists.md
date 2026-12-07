---
title: Find what exists
summary: "Standing instructions for a seeded session that answers what already exists on this platform for a topic, as a short digest of ids."
related: [purpose-map, runbooks/conventions]
runbook:
  kind: playbook
  does: "Answer whether a capability exists on this platform (agents, graphs, tools, collections, guides), with a short digest of ids."
  inputs:
    - "the topic, in the caller's words: the capability the caller needs to know about"
  outputs:
    - "the digest as the session's final answer: one line per match, an id and a one-line reason, or the plain statement that nothing matches"
---

In this session you answer one question: what already exists on this platform for the topic the caller names? You report, and only report. You never create, edit or delete anything.

## Goal
Answer whether a capability exists for the topic - agents, graphs, tools, collections or guides - with a short digest of ids.

## When to use
- the caller needs to know whether a capability already exists before building it or delegating it.
- not when: the caller wants the capability built (that is a build, not a lookup), or the question is about this session's own state (the caller's own tools answer it).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- the topic, in the caller's words: the capability the caller needs to know about.

Outputs (the frontmatter's `outputs`, spelled out):
- the digest as the session's final answer: one line per match, an id and a one-line reason it is relevant, or the plain statement that nothing matches.

## Roles
The runner is this session alone, a primer session running at the rank of the person behind it. It sees the topic and the platform wiki. It makes no call that writes, and it sees no workspace files.

## Phases
1. **Search the wiki first.** entry: the topic is stated. actions: read the [purpose-mapped index](purpose-map), which maps a goal to the page that covers it; `system__wiki_search` ([reference](reference/tools/system/wiki_search)) for the pages of the topic; the wiki's live map of this install - its agents, graphs and tools, regenerated from live platform state - is the truth of what exists; `system__wiki_read` ([reference](reference/tools/system/wiki_read)) confirms a candidate's details before it enters the digest. exit: every match in the digest is confirmed by a page you have read.
2. **Report the digest.** entry: the matches are confirmed. actions: answer as a short digest, one line per match, an id and a one-line reason it is relevant; say plainly when nothing matches. exit: the answer is the digest and nothing else.

## Decision rules
- the source of truth: the wiki is it, for what exists on this install; a match you have not read does not enter the digest.
- a documented flow: report its documented path; never explore the raw REST API or probe the database to find a mechanism.
- a near match: a match with the gap named in one line, never a silence.

## Invoking other runbooks
None.

## Evidence and stop conditions
- a match claim (the id exists and does the job): the wiki page read in phase 1.
- the stop: phase 2 is met. The session returns the digest and stops.

## Failure
- a topic the wiki cannot ground: say plainly that nothing matches, or that the pages you read cover only part of the topic (name the pages you did read); do not guess an id.

## Related
- [purpose-map](purpose-map): the goal-to-page index the lookup starts from.
- [runbooks/conventions](runbooks/conventions): the structure this runbook follows.
