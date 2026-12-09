---
title: Find skills, and harvest one from a link
summary: "Find a skill for a need, or harvest one from a link: the candidate list, the mapping to primer's documents, toolsets and secrets, and the saved document."
tools: [web__web_search, web__web_fetch, system__list_collection_documents, system__list_collections, system__find_documents, system__search_tools, system__describe_tool, system__ask_user, system__create_toolset, system__list_toolsets, system__get_toolset_auth_status, system__create_secret, workspaces__create_workspace_session, crud__create_python_toolset, crud__update_python_toolset_source, crud__list_python_tools, system__update_agent, system__create_collection, system__put_document, system__get_document_content, workspaces__message_session, workspace_ext__watch_files, mcp__update_exposure]
related: [purpose-map, toolsets/mcp-toolsets, toolsets/python-toolsets, secrets, knowledge/collections, runbooks/conventions, runbooks/new-functionality]
runbook:
  kind: playbook
  does: "Find a skill, or harvest one from a link: map it to primer's documents, Python toolsets, MCP toolsets and secrets, and verify the mapping"
  inputs:
    - "Find skills: the need - what the skill must make possible, in the user's words"
    - "Harvest a skill: a link to the skill (a repository, a page, a SKILL.md)"
  outputs:
    - "Find skills: the candidate list, one row per candidate (fit, licence, maintenance, dependencies, the gap)"
    - "Harvest a skill: one saved document per skill in the running user's skills collection, read back, verified, with its gap list"
  invokes: [runbooks/adversarial-verification]
  parts:
    - {title: "Find skills", anchor: find-skills}
    - {title: "Harvest a skill", anchor: harvest-a-skill}
---

## Goal
Give the install a skill it does not have yet: find the candidates for a stated need, or harvest one from a link - read it, map every instruction and capability to primer (documents, Python toolsets, MCP toolsets, secrets), rewrite it in primer's tool ids, and save it to the running user's skills collection.

## When to use
- Find skills: the user needs a capability, and a ready-made skill may already do it (before anything is built or integrated).
- Harvest a skill: the user gives a link to a skill and wants it usable on this install.
- not when: the need is a platform configuration flow (a procedure runbook covers it), or it is a one-off script (write it directly, do not harvest a package around it).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- Find skills: the need - what the skill must make possible, in the user's words.
- Harvest a skill: a link to the skill (a repository, a page, a `SKILL.md`).

Outputs (the frontmatter's `outputs`, spelled out):
- Find skills: the candidate list (one row per candidate: name, source link, licence, fit verdict, dependencies, the gap), saved as a document in `skills-<username>` (one document per search), so a later harvest and any public reader can find it.
- Harvest a skill: one document per skill in the running user's `skills-<username>` collection, with its frontmatter (name, source URL, harvested at, licence, the tools and toolsets it uses), read back, its mapping verified, and its gap list present.

## Roles
- the harvester: the session that reads the skill and builds the mapping. It sees the skill and its files, primer's tool catalogue, and the saved document.
- the verifier: a separate session, a different agent or model when one is available. It sees only the claim ledger and the evidence (the skill's files, the tool-check answers, the empirical check results), never the harvester's reasoning.
- the admin: carries the toolset registration calls where the tool requires it (the "Admin only" line inside the "Harvest a skill" part).

## Phases
The playbook has two parts, each a phase a reader can read alone; each part's anchor is declared in the frontmatter's `parts`.

### Find skills
Entry: the need is stated.
1. **Search where skills live.** actions: `web__web_search` ([reference](reference/tools/web/web_search)) for the capability (queries shaped as "the capability + skill", "SKILL.md", "MCP server", "open source"), and `web__web_fetch` ([reference](reference/tools/web/web_fetch)) to open a candidate; the running user's own `skills-<username>` collection and any public one (`system__list_collection_documents` ([reference](reference/tools/system/list_collection_documents)), `system__find_documents` ([reference](reference/tools/system/find_documents))) - a skill already harvested on this install is the first candidate. exit: a shortlist of candidates with source links.
2. **Read each candidate.** actions: `web__web_fetch` the candidate's `SKILL.md` (or README) and the files it references; note what it depends on. exit: every shortlisted candidate is read with its file inventory, or it is dropped with the reason (an unreadable source is a row in the list, not a silent skip).
3. **Score the candidates.** actions: score each on fit to the need (does it do the stated job, not a near-miss), licence (may it be copied and adapted into this install), maintenance (recent activity, a reachable source), and what it depends on (scripts, external services, credentials). exit: a verdict per candidate.
4. **Produce the candidate list.** actions: one row per candidate - name, source link, licence, fit verdict, dependencies, the gap (what it cannot do); save the list as a document in `skills-<username>` - check it exists with `system__list_collections` ([reference](reference/tools/system/list_collections)), create it with `system__create_collection` ([reference](reference/tools/system/create_collection)) only when it is missing, asking public or private with `system__ask_user` ([reference](reference/tools/system/ask_user)) first - with frontmatter (the topic, the date, the queries used). exit: the list is saved and read back, or returned to the user who is choosing now.

### Harvest a skill
Entry: a link to the skill is given.
1. **Read the skill and every file it references.** actions: `web__web_fetch` the link and each file it names (a file that already lives in a workspace is read as a workspace file). exit: the complete inventory - instructions, scripts, MCP server references, credential references; a missing referenced file is a reported gap, never a silent skip.
2. **Map each instruction and capability to primer.** actions: `system__search_tools` ([reference](reference/tools/system/search_tools)) for what primer has where the skill needs a capability, then `system__describe_tool` ([reference](reference/tools/system/describe_tool)) per scoped id it finds (it resolves, the role may call it, the live gate is what the mapping says). The mapping: instructions (how to do the work) to a document (the harvested body, step 4); scripts (code that runs) to a Python toolset; MCP servers to an MCP toolset; credentials to secrets (`system__create_secret` ([reference](reference/tools/system/create_secret)), referenced as `${secret:NAME}` in the rewritten instructions, never the plaintext); the rest - a capability primer cannot reach, a REST-only or human-only surface - to the gap list. exit: every instruction and capability is mapped or gapped.
3. **Run the absorbed new-functionality flow for a missing capability.** When the mapping finds a capability primer does not have, the flow checks `system__list_toolsets` ([reference](reference/tools/system/list_toolsets)) lists the construction toolsets (`web`, `system` and `crud` - a missing one, the `crud` toolset especially, is a reported gap, not a silent skip), runs web search first, then the user check, and then one of two alternatives - not a sequence: integrate what the search found (3), or delegate to a build session when nothing sufficient exists (4). The former [runbooks/new-functionality](runbooks/new-functionality) flow, now this part:
   1. `web__web_search` for a free open-source API or MCP server that provides the capability.
   2. Check with the user via `system__ask_user` ([reference](reference/tools/system/ask_user)): what the candidate is, what it costs (a free open-source endpoint), what wiring would take. The user decides; do not integrate on a guess.
   3. Integrate via the MCP path - when the user accepted a candidate in 2: `system__create_toolset` ([reference](reference/tools/system/create_toolset)) (the provider is `mcp` only; the server's wire format is the `transport` in its config, `http` or `sse`; [toolsets/mcp-toolsets](toolsets/mcp-toolsets)), then `system__get_toolset_auth_status` ([reference](reference/tools/system/get_toolset_auth_status)): a server that needs a sign-in stops at the human browser step (named, never an exploration target; [not-agent-callable](not-agent-callable)). Where the MCP exposure allowlist must open the server, the route tool `mcp__update_exposure` ([reference](reference/tools/mcp/update_exposure)) performs the write (`PUT /v1/mcp_exposure`, admin floor): the endpoint refuses bearer origins, so the call runs only from a signed-in session - an API-token origin, direct or through a route tool the token initiated, is a 403 (`mcp_exposure_cookie_only`).
   4. Delegate to a build session - only when 1 found nothing sufficient (3 and 4 are alternatives, not a sequence): `workspaces__create_workspace_session` ([reference](reference/tools/workspaces/create_workspace_session)) in your own workspace. The create seeds the session with the build runbook: the agent binding is `primer`, the `base_runbook` argument is `runbooks/build-platform-objects`, and the precise brief (the capability, the toolset id, the python source) is `initial_instructions`. The arguments are:

   ```json
   {"tool": "workspaces__create_workspace_session", "arguments": {"workspace_id": "<your workspace id>", "binding": {"kind": "agent", "agent_id": "primer"}, "name": "Harvest the skill", "base_runbook": "runbooks/build-platform-objects", "initial_instructions": "<the capability, the toolset id, the python source>", "autonomous": true}}
   ```

   The build session registers the python toolset with `crud__create_python_toolset` ([reference](reference/tools/crud/create_python_toolset)) (or `crud__update_python_toolset_source` ([reference](reference/tools/crud/update_python_toolset_source)) to change the source after) and lists what it wrote with `crud__list_python_tools` ([reference](reference/tools/crud/list_python_tools)); [toolsets/python-toolsets](toolsets/python-toolsets).

   > Admin only: a run below admin gets `forbidden` on these calls; ask an admin.

   The admin-only calls inside this step: `system__create_toolset` for a host-code body (the shipped gate is `policy`; the Rego `HOST_CODE_TOOLSET_POLICY` gates python and stdio-MCP bodies, and an http, sse or internal body passes with no gate; the approver is admin only), the build session's crud writes (admin tools, the shipped gate `required`), and `mcp__update_exposure` where the allowlist must open the server. A toolset is install-wide, whoever registers it. exit: the missing capability resolves through `system__describe_tool` and `system__list_toolsets` lists the new toolset, or the user declines and it is a row in the gap list.
4. **Rewrite the instructions to name primer's tool ids.** actions: every step of the harvested instructions names the scoped tool id it will call; the source skill's tooling vocabulary is replaced with primer's. exit: a step with no primer tool is in the gap list; none was dropped.
5. **Grant the new tools.** actions: `system__update_agent` ([reference](reference/tools/system/update_agent)) adds the new toolset's scoped ids to the consuming agent's `tools` list (the turn parks here until a person approves the gated call; do not retry it). exit: the agent's row carries the new scoped ids.
6. **Save it in the running user's skills collection.** actions: `skills-<username>` - check it exists with `system__list_collections` ([reference](reference/tools/system/list_collections)) and create it with `system__create_collection` ([reference](reference/tools/system/create_collection)) only when it is missing, asking public or private with `system__ask_user` first (a create that answers `type=conflict` already exists); one document per skill with `system__put_document` ([reference](reference/tools/system/put_document)) (the document's path is the skill's name as a slug - lowercased, every run of characters outside `[a-z0-9]` one dash, so it matches `[a-z0-9-]`; the body is the rewritten instructions; the frontmatter is):

   ```yaml
   name: the skill's name
   source_url: the skill's source link
   harvested_at: the date the harvest ran
   licence: the licence the skill carries
   tools: [the scoped tool ids the instructions call]
   toolsets: [the toolset ids it uses]
   ```

   read back with `system__get_document_content` ([reference](reference/tools/system/get_document_content)). exit: the read-back equals the document.
7. **Verify the mapping (delegated).** actions: invoke [runbooks/adversarial-verification](runbooks/adversarial-verification) (delegated, per this page's Invoking section) with the claims "the mapped tools do what the skill needs": the verifier runs the empirical checks (a real call of each mapped tool, the result read) and reads the saved document. exit: every claim verified, or the round limit is hit and the rest is reported unresolved.

## Decision rules
- which source is enough: a skill whose `SKILL.md` and its files are all readable, and whose licence allows adaptation into this install; a source with missing files is a candidate with a gap row, not a refusal.
- a missing capability: web search for a free open-source API or MCP server first, the user check, then the MCP integration when a candidate is accepted or the build session delegation when nothing sufficient exists - alternatives, not a sequence (cheaper before dearer; the user decides before anything is integrated).
- when to stop: every claim verified, or the verification's round limit (3 by default, an input to that runbook) is hit; the gap list and the unresolved claims are reported as they are, never dropped.

## Invoking other runbooks
- [runbooks/adversarial-verification](runbooks/adversarial-verification) - delegated, in the "Harvest a skill" part: the harvester starts a session whose instructions are "follow runbooks/adversarial-verification with these inputs" (the claim ledger's path, the round limit) and waits for its outputs with session messaging (`workspaces__message_session` ([reference](reference/tools/workspaces/message_session))) or a watched verdict file (`workspace_ext__watch_files` ([reference](reference/tools/workspace_ext/watch_files)))). Verification is always delegated: the verifier never reads the harvester's reasoning.
- the absorbed new-functionality flow lives inside the "Harvest a skill" part (its step 3); the page that used to carry it, [runbooks/new-functionality](runbooks/new-functionality), is now a pointer to this part.

## Evidence and stop conditions
- a fit claim (the skill does the stated job): the skill's own files, read back with their content.
- a mapping claim (the mapped tool does what the skill needs): the empirical check - a real call of the tool and its result, run by the verifier.
- a saved claim (the document is in the collection): the document read back with its frontmatter.
- the stop: the verification's round limit (3 by default); when it is hit, the unresolved claims and the gap list are reported as unresolved.

## Failure
- a phase that cannot be met stops and reports: the phase is named, its pending items stay (a gap row, a claim), nothing is dropped silently.
- a file the skill references is missing or unreadable: a gap row with the file named; the rest of the harvest proceeds.
- the user declines a missing-capability candidate: the capability is a row in the gap list; nothing is integrated on a guess.
- a registration call refuses (`forbidden` on a host-code body, or an admin tool below admin): the "Admin only" line stands; the run asks an admin and reports, it does not retry the refused call.
- a `type=validation-error` on a toolset body: the named field is missing or wrong against the provider's schema; read the reference page for the provider shape and retry with the corrected body.
- a `type=not-found` on the new tool after the grant: the grant did not land; re-read the agent row and check the scoped id spelling (toolset id, double underscore, tool name).
- a gated call parks (`type=approval_required`): a person decides; do not retry.

## Related
- [runbooks/new-functionality](runbooks/new-functionality): the pointer to this part's absorbed flow.
- [toolsets/mcp-toolsets](toolsets/mcp-toolsets): the MCP server shapes and the sign-in flow.
- [toolsets/python-toolsets](toolsets/python-toolsets): the python toolset construction.
- [secrets](secrets): the write-only values the harvested instructions reference.
- [knowledge/collections](knowledge/collections): where the harvested documents live.
- [purpose-map](purpose-map): the goal rows this runbook serves.
