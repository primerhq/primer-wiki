---
title: Platform wiki
summary: Every platform feature an agent can use, and the exact tool calls for it.
---
Read [start-here](start-here) first: how to read this wiki and how to call tools.

Looking something up, in a few lines:

- a goal: the [purpose map](purpose-map) maps "I want to do X" to the page that says how, and the [runbooks](runbooks) carry the end-to-end flows, from specific platform procedures to generic playbooks.
- search or read: `system__wiki_search` finds a page from a phrase; `system__wiki_read` reads a page by path - and only the part needed: the section under a heading with `path#anchor`, a line window with `offset` and `limit`, or the matching lines with `pattern`.
- one part of a runbook: the generated Runbooks block below lists each runbook's parts as links (for example `runbooks/harvest-knowledge#find-skills`); reading one part is one read call.
- what the agents of this install made: knowledge and the skills harvested into it, runbooks and research live in each user's own collections - `knowledge-<username>`, `runbooks-<username>`, `research-<username>` - the running user's own and any other user's public ones, found with the knowledge collection tools.

`system__wiki_read` and `system__wiki_search` navigate the wiki by path or search; `system__call_tool` runs any tool by its `tool` scoped id.
The generated pages under [reference/tools](reference/tools) carry the exact, validating call for every tool; the live map under [this-install](this-install) names the agents, graphs, collections and providers of this install.
