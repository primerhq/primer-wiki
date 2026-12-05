---
title: Author a runbook
summary: Choose the kind, write the block and body per the conventions, check the tools, red-team the draft, and save it to the user's runbooks collection.
tools: [system__wiki_read, system__describe_tool, system__ask_user, system__list_collections, system__create_collection, system__put_document, system__get_document_content, workspaces__message_session, workspace_ext__watch_files]
related: [purpose-map, runbooks/conventions, runbooks/adversarial-verification, knowledge/collections]
runbook:
  kind: playbook
  does: "I want a new runbook: choose the kind, write the block and body, check the tools, red-team the draft, save it to the user's runbooks collection"
  inputs:
    - "the goal the runbook serves, in the user's words"
    - "the kind, if the user names it (otherwise the decision rule chooses)"
  outputs:
    - "a saved runbook document in the running user's runbooks collection, with the page's frontmatter in the document, read back"
    - "the claim ledger, every claim verified or reported unresolved"
  invokes: [runbooks/adversarial-verification]
---

## Goal
Write a runbook this install's agents can run: the `runbook:` block and the body per [runbooks/conventions](runbooks/conventions), every cited tool checked, the draft red-teamed, saved to the running user's runbooks collection.

## When to use
- the user wants a documented workflow an agent will carry out: a repeated platform flow (a procedure) or an open-ended method (a playbook).
- not when: the task is a one-off (do it; a document for a one-off is the cost without the reuse), or a wiki runbook already covers the flow (read it; a fix to a wiki page goes to the wiki repository by a person, not to a user collection that shadows it).

## Inputs and outputs
Inputs (the frontmatter's `inputs`, spelled out):
- the goal the runbook serves, in the user's words: what the runner must achieve.
- the kind, if the user names it; otherwise the decision rule (below) chooses.

Outputs (the frontmatter's `outputs`, spelled out):
- a document in the running user's `runbooks-<username>` collection with the runbook's frontmatter in the document (the same `runbook:` block, the same body), read back.
- the claim ledger, every claim verified or reported unresolved.

## Roles
- the author: the session that writes the runbook. It sees the goal, the conventions, the draft, and the tool-check answers.
- the verifier: a separate session, a different agent or model when one is available. It sees the claim ledger, the evidence, and the work product itself (the draft, the saved document), never the author's reasoning or conversation (a verifier that shares the author's context verifies nothing).

## Phases
1. **Choose the kind.** entry: the goal is stated. actions: apply the decision rule (below); when it is still ambiguous, `system__ask_user` ([reference](reference/tools/system/ask_user)). exit: the kind is named (`procedure` or `playbook`).
2. **Write the block and the body.** entry: the kind is named. actions: read [runbooks/conventions](runbooks/conventions) inline with `system__wiki_read` ([reference](reference/tools/system/wiki_read)) and write against it: the `runbook:` block (kind, `does` at most 160 characters, `inputs`, `outputs`, `invokes`, `parts` where the body has named parts a reader reads alone) and the body in the section order of the kind. exit: a draft whose block matches the shape field by field and whose body has every section of the kind.
3. **Check every cited tool.** entry: the draft cites scoped tool ids. actions: `system__describe_tool` ([reference](reference/tools/system/describe_tool)) per cited id: the tool resolves, the runner's role may call it, and the live gate is what the draft's step says. exit: every cited id resolves; an admin-only tool inside a user-run flow carries the "Admin only" line.
4. **Dry-run a procedure's reads.** entry: the kind is `procedure`. actions: run the precondition checks and the Verification reads (reads only: no write before every precondition is verified) and record the actual answers. exit: every check answers as the draft's expected value says. A `playbook` draft skips this step and names its empirical check instead.
5. **Red-team the draft.** entry: the checks are recorded. actions: invoke adversarial verification (delegated, below) with the claims "a runner with these inputs reaches these outputs" and the evidence the checks produced. exit: every claim verified, or the round limit is hit and the rest is reported unresolved.
6. **Save it.** entry: the draft is verified. actions: the running user's `runbooks-<username>` collection - check it exists with `system__list_collections` ([reference](reference/tools/system/list_collections)) and create it with `system__create_collection` ([reference](reference/tools/system/create_collection)) only when it is missing, asking public or private with `system__ask_user` first (a create that answers `type=conflict` already exists) - written with `system__put_document` ([reference](reference/tools/system/put_document)) (the document's path is the runbook's slug, and the document carries the same frontmatter as the page, so it reads the same way a wiki page does), read back with `system__get_document_content` ([reference](reference/tools/system/get_document_content)). exit: the read-back equals the draft.
7. **Hand the upstream text over (the human step).** entry: the runbook is meant for every install. actions: the wiki itself changes only through the primer-wiki repository (no runtime writes): a person opens the pull request with the document's text. This step is the human step of the flow: the repository's surface is no agent tool's, and the runbook states how to hand the text over (the document path and its text) ([not-agent-callable](not-agent-callable)). exit: the handoff is stated, and the user knows the runbook is install-local until the pull request lands.

## Decision rules
- which kind: the flow has the exact scoped calls, the approval gates on the writes, and a verification read -> `procedure`; it is roles, phases and decision rules for open-ended work -> `playbook`.
- a cited tool that does not resolve: reword the step or drop the mechanism (a stale citation is a red suite, not a runbook typo); never cite a tool the platform lacks.
- when to stop: every claim verified, or the verification's round limit (its default, 3) is hit; the unresolved is reported as unresolved, never dropped.

## Invoking other runbooks
- [runbooks/adversarial-verification](runbooks/adversarial-verification) - delegated: the author starts a session whose instructions are "follow runbooks/adversarial-verification with these inputs" (the claim ledger's path, the round limit) and waits for its outputs with session messaging (`workspaces__message_session` ([reference](reference/tools/workspaces/message_session))) or a watched verdict file (`workspace_ext__watch_files` ([reference](reference/tools/workspace_ext/watch_files)))). Independence-sensitive steps are always delegated: the verifier never reads the author's reasoning.
- [runbooks/conventions](runbooks/conventions) is read inline as the structure reference; it is not invoked.

## Evidence and stop conditions
- a tool claim (it exists, the role may call it, the gate): the `system__describe_tool` answer for that id.
- a flow claim (the checks pass): the dry-run's actual read answers, recorded at run time.
- a done claim (the runbook is saved): the document read back with its frontmatter.
- the stop: the verification's round limit (3 by default, an input to that runbook); when it is hit, the unresolved claims are reported as unresolved.

## Failure
- a phase that cannot be met stops and reports: the phase is named, its pending claims stay in the ledger, nothing is dropped silently.
- a cited tool that does not resolve: reword or drop the step (the decision rule above), and say so in the report.
- an admin-only tool inside a user run: the "Admin only" line stands (ask an admin); the run does not steer the user into a refused call.
- the round limit is hit with claims unresolved: they are reported as unresolved, with the evidence that would change the verdict.

## Related
- [runbooks/conventions](runbooks/conventions): the structure reference the draft is written against.
- [runbooks/adversarial-verification](runbooks/adversarial-verification): the red teaming the draft passes.
- [knowledge/collections](knowledge/collections): where the saved runbook document lives.
- [purpose-map](purpose-map): the goal row this runbook serves.
