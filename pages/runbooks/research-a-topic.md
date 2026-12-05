---
title: Research a topic
summary: "Research a topic end to end: frame it, search and read the sources, verify the claims adversarially, and save the report with its sources."
tools: [system__ask_user, web__web_search, web__web_fetch, system__create_collection, system__create_document, system__put_document, system__get_document_content, system__list_documents, system__describe_tool, workspaces__create_workspace_session, workspaces__get_workspace_session]
related: [runbooks/conventions, runbooks/adversarial-verification, web, knowledge/collections]
runbook:
  kind: playbook
  does: "Research this topic: find and read the sources, verify the claims against them, and write the report from what survived, with the unresolved flagged."
  inputs:
    - "the question, and what an answer must contain (the frame)"
    - "the round limit for the verification, when a different one is wanted (default 3)"
  outputs:
    - "the report, written from the verified claims with the unresolved ones flagged, saved in the running user's research collection with its sources"
    - "the claim ledger with every claim's final status, saved beside it"
  invokes: [runbooks/adversarial-verification]
---
## Goal
Answer a research question from sources, not from the model's own knowledge: every claim in the answer is checked against its sources by a verifier that never saw the search, and the report says exactly what was verified and what was not.

## When to use
- Use it when the answer must rest on citable sources: a topic survey, a comparison, a "what is the state of X" question, or anything the caller will quote or act on.
- Do not use it for a question whose answer is this install's own state (the wiki answers those) or for a one-off fact the caller does not need to cite.

## Inputs and outputs
Inputs (the frontmatter's `inputs`): the question and the frame - what an answer must contain; the round limit for the verification, when the caller wants a different one (default 3 - an input of the verification loop).
Outputs (the frontmatter's `outputs`): the report, written from the verified claims with the unresolved ones flagged, saved in the running user's research collection with its sources; the claim ledger with every claim's final status, saved beside it.

## Roles
- **The researcher** - the session that runs this playbook (the running user's agent). It sees the question, the sources it searches and reads, the ledger, and the verifier's verdicts. It writes the report from the verified claims only.
- **The verifier** - a separate session that follows [runbooks/adversarial-verification](runbooks/adversarial-verification) (delegated, below). A different agent or model when one is available. It sees only the claim ledger and the evidence it names; it never sees this session's search or reasoning.
- **The running user** - owns the research collection the outputs land in, and decides public or private when the collection is created. The runner is a user-role agent: every tool this playbook uses carries the user role.

## Phases
### Phase 1: Frame the question
- entry: the question is asked.
- actions: state the question, what an answer must contain (the claims it must cover), and any constraint the caller set (sources to exclude, a date range). When the question is ambiguous, ask with `system__ask_user` ([reference](reference/tools/system/ask_user)) before searching.
- exit: the frame is stated: the question, the required claims, the constraints.

### Phase 2: Find and read the sources
- entry: the frame.
- actions: search broad, then deep, with `web__web_search` ([reference](reference/tools/web/web_search)): the broad passes map the topic in the caller's terms; the deep passes target each claim the frame names. A query that returned nothing is refined once, then dropped - not looped. Read the candidates with `web__web_fetch` ([reference](reference/tools/web/web_fetch)); a search snippet is a pointer, not a source: a source is usable only after the fetch returns its text.
- exit: a source list covering the claims the frame needs, each read (its text fetched) and carried with its URL and the retrieval date.

### Phase 3: Write the claim ledger
- entry: the sources are read.
- actions: extract the claims the answer will rest on, one row per claim: its id, the claim, its evidence (the quoted source with URL and retrieval date, a primary one where it exists), its status `proposed`. Two independent sources per claim the answer rests on - the research evidence bar, stated in [runbooks/adversarial-verification](runbooks/adversarial-verification). Write the ledger to the running user's research collection: create the collection with `system__create_collection` ([reference](reference/tools/system/create_collection)) when it is missing - id `research-<username>`, asked public or private first, per the convention's output rule - and the ledger as a document with `system__create_document` / `system__put_document` ([reference](reference/tools/system/create_document)). Read the live gate of the writes with `system__describe_tool` ([reference](reference/tools/system/describe_tool)) before the first write.
- exit: the ledger reads back (`system__get_document_content` ([reference](reference/tools/system/get_document_content))) with a row per claim, each carrying its citations.

### Phase 4: Verify the claims
- entry: the ledger exists.
- actions: invoke [runbooks/adversarial-verification](runbooks/adversarial-verification), delegated: verification is independence-sensitive, so the verifier never shares this session's context. Start the verifier session with `workspaces__create_workspace_session` ([reference](reference/tools/workspaces/create_workspace_session)) in a workspace the running user may create sessions in; its instructions are "follow runbooks/adversarial-verification as the verifier with these inputs: the claim ledger at <document>, the work kind research, the round limit <N>". Wait for the final ledger: the verifier writes the statuses back into the ledger document (`system__put_document` ([reference](reference/tools/system/put_document))); per rejection, revise the claim or its evidence, or withdraw it, until the ledger is final.
- exit: every claim is `verified`, `rejected` or `unresolved` (the round limit hit reports the rest as `unresolved`, never dropped).

### Phase 5: Write the report and save it
- entry: the final ledger.
- actions: write the report from the verified claims only; the unresolved claims are flagged in their own section, never stated as fact and never dropped. Every claim carries its citation (URL, retrieval date). Save the report and the ledger in the running user's research collection (`system__create_document` / `system__put_document`), the report naming the ledger document and its sources.
- exit: `system__list_documents` ([reference](reference/tools/system/list_documents)) shows the report and the ledger, and the report reads back with its citations and its flagged unresolved section.

## Decision rules
- **Broad then deep**: the broad passes map the topic; the deep passes target each claim the frame names. A zero-hit query is refined once, then dropped.
- **What is a source**: text `web__web_fetch` returned, with its URL and the retrieval date. A snippet is not a source, and the model's own knowledge is not a source.
- **Two independent sources** per claim the answer rests on, a primary one where it exists (the bar of [runbooks/adversarial-verification](runbooks/adversarial-verification)); a claim that cannot meet the bar is reported as `unresolved`, never filled from the model's own knowledge.
- **When to ask the user**: the frame is ambiguous (Phase 1), and public or private when the research collection is created (Phase 3).
- **What is reported**: verified claims as fact, everything else flagged as unresolved.

## Invoking other runbooks
- [runbooks/adversarial-verification](runbooks/adversarial-verification): **delegated**. Verification is independence-sensitive (the verifier must not share this session's context), so it is always delegated: the verifier session's instructions are "follow runbooks/adversarial-verification as the verifier with these inputs: the claim ledger at <document>, the work kind research, the round limit <N>", and the runner waits for the final ledger.

## Evidence and stop conditions
The evidence bar (research): at least two independent sources per claim the answer rests on, a primary one where it exists, quoted with URL and retrieval date, or an empirical check the verifier runs.
The stop: the verification round limit (an input, default 3) - the claims still open at the limit are reported as `unresolved`. A required claim with no usable source after the deep passes is reported as `unresolved` too, with the queries that found nothing; it is never filled from the model's own knowledge.

## Failure
- **The web tools are refused or expose nothing** (`type=forbidden`, or the toolset missing from the install): stop and report that the research cannot be sourced on this install; do not fall back to the model's own knowledge.
- **The verification cannot run** (the verifier session cannot be started): write the report marked unverified - its claims are the producer's, not verified ones - and say why.
- **The save is refused** (`type=forbidden` on the collection write): name the missing access and report the report's text in the reply so it is not lost; the collection row is not created by a different surface.

## Related
- [runbooks/conventions](runbooks/conventions): the structure this playbook follows.
- [runbooks/adversarial-verification](runbooks/adversarial-verification): the verification this playbook delegates to.
- [web](web): the web tools the source passes use.
- [knowledge/collections](knowledge/collections): the collection the outputs land in.
