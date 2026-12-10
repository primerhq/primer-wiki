---
title: Runbook conventions
summary: "The runbook convention: the runbook frontmatter block, the procedure and playbook bodies, the admin-only line, and where an agent-made runbook lives."
related: [purpose-map, reference, not-agent-callable]
---
A runbook is a workflow an agent reads and carries out to achieve a task. The runbooks of this wiki span a spectrum: specific platform procedures (the exact scoped tool calls, the approval gates on the writes, the verification read) and generic playbooks (roles, phases, decision rules) that can drive open-ended work such as writing runbooks, red teaming, researching and harvesting skills. Every runbook page carries a `runbook:` block in its frontmatter, and the build turns those blocks into the Runbooks block of the wiki index. This page is the structure reference: every runbook follows it.

## The runbook block
Every runbook frontmatter carries a `runbook:` block:

```yaml
runbook:
  kind: procedure        # procedure (specific: exact calls, gates, verification) or playbook (generic: roles, phases)
  does: "one line, in the words a person uses to ask for it"
  inputs: ["what the runner must have or be given, one per item"]
  outputs: ["what exists when it is done, one per item"]
  invokes: [runbooks/adversarial-verification]   # runbooks it calls; may be empty
  parts:                                          # optional: named parts a reader can read alone
    - {title: "Find skills", anchor: find-skills}
    - {title: "Harvest a skill", anchor: harvest-a-skill}
```

- `kind`: `procedure` or `playbook`; the body follows the kind (the sections below).
- `does`: one line, at most 160 characters, the goal in the words a person uses to ask for it.
- `inputs` and `outputs`: lists of strings: what the runner must have or be given, and what exists when it is done.
- `invokes`: the runbooks the body tells the runner to follow (inline or delegated, below). May be empty. Every named runbook must exist and carry its own block; the build refuses a page that names a runbook it cannot find.
- `parts`: optional; the named parts a reader can read alone. A part's `anchor` is the anchor of one of the body's headings (the heading text, lowercased, every run of other characters one `-`, an empty result becomes `section`, a repeated heading takes a `-1`, `-2` suffix), so a reader reads one part with `system__wiki_read` on `path#anchor`.

The block is the index entry: the build lists every runbook with a block in the index's Runbooks block (the title, `does`, kind, inputs, outputs, invoked runbooks, and each part as a link to its anchor). Write it true: an entry that sends a reader to a whole long page when it needs one part, or that misstates the inputs, is a convention break.

## The procedure body
A procedure is a specific platform flow. Its sections, in this order:

- **Goal** - one line: what the flow accomplishes, in the user's words.
- **Preconditions** - the state the flow needs, each with the check that proves it (the read call and the expected answer), and what to do if the check fails (a pointer to the runbook or page that creates the missing state). A precondition check is a READ: no step may write before every precondition is verified.
- **Roles and gates** - `runner`: `user` or `admin` (from [start-here/roles-and-approvals](start-here/roles-and-approvals); admin = platform config). The page `audience` is the role of this runner. Then `gated steps`: for every write step, the gate that SHIPS on the tool (the live gate, read with `system__describe_tool` at run time - the wiki states what a fresh install ships, an operator can retune it): a row per gated step with the scoped tool, shipped gate (`required` | `policy` | `none`), who approves, what the approval card shows. The gate table is mandatory on every procedure that writes, and the re-read in Verification proves the live gate was the one the table named.
- **Steps** - numbered. Each step names the scoped tool with its reference link, a complete, validating JSON call body, and the expected result. A step that is gated says: the turn parks here until a person approves; do not retry the gated call. A step no agent tool reaches (a REST-only or human-only surface) names it under [not-agent-callable](not-agent-callable) and states that it is the human step of the flow.
- **Verification** - the exact read call and the expected value, plus a behavioral check where one exists. A procedure is done when its Verification reads the durable end state - not when a call answered 200.
- **Refusal and failure** - one row per error type the flow can produce: what it means, who may run the flow, and the next move (stop and report, check the named precondition, read the named page). `type=approval_required` is always "parked; a person decides; do not retry".
- **Related** - the concept page the procedure operationalizes, and the runbook that shares a precondition.

## The citation rule
- Every step cites the scoped tool id (the toolset id, then `__`, then the tool name) and links the tool's reference page: `` [`system__describe_tool`](reference/tools/system/describe_tool) ``.
- The citation resolves on the live reference layer: the house hygiene suite (tests/docs) fails a page that names a tool the built-in toolsets do not have, or an endpoint the live OpenAPI schema does not carry. A stale citation is a red suite, not a runbook typo.
- The JSON body in a step validates against the live schema as documented on the reference page; no placeholder values.
- Capability knowledge lives in the wiki, never in the agent prompts: a runbook names the mechanism; the prompts only teach how to find this page.

## The playbook body
A playbook is a generic workflow for open-ended work. Its sections, in this order:

- **Goal** - what the playbook accomplishes, in the user's words.
- **When to use** - the situations that call for it, and the situations that do not.
- **Inputs and outputs** - what the runner must have or be given, and what exists when it is done (the frontmatter's `inputs` and `outputs`, spelled out).
- **Roles** - each session or agent involved: what it sees, and what it must not see. Independence matters: a verifier that shares the producer's context verifies nothing.
- **Phases** - the phases in order. Each has its entry conditions, its actions, the tools it uses by scoped id, and its exit criteria. A phase without an exit criterion is a convention break: a reader must be able to tell when it is done.
- **Decision rules** - the named decisions (which source is enough, when to stop, what to escalate), each with the rule that decides it.
- **Invoking other runbooks** - the runbooks it calls, named explicitly, and the way: **inline** (the same agent reads the named part and follows it) or **delegated** (the agent starts a session whose instructions are "follow runbooks/X with these inputs", then waits for its outputs with session messaging or `watch_files`). Independence-sensitive steps (verification) are always delegated.
- **Evidence and stop conditions** - what counts as evidence for a claim of each kind, and the stop: a round limit (named, with its default) and what is reported when it is hit. Unresolved items are reported as unresolved, never dropped.
- **Failure** - what the playbook does when a phase cannot be met (stop and report, name the phase, never drop a pending item silently).
- **Related** - the concept pages and the runbooks that share its phases.

## Admin-only steps
A step, section or table that only an admin may carry out opens with the standard line:

> Admin only: a run below admin gets `forbidden` on these calls; ask an admin.

The page `audience` is the role of the runner; the line marks the steps inside a user-run flow that stop at an admin. The flow names the admin's runbook or page and says to ask an admin, rather than steering a user run into a refused call.

## Where a runbook's output lives
The runbooks of this wiki are global. What an agent produces by running one follows the access control of the user it runs for: one ordinary knowledge collection per user and kind - `knowledge-<username>` (the skills harvested there are items of the same collection, `kind: skill`), `runbooks-<username>`, `research-<username>` - owned by that user. When the runbook finds the user's collection missing, it asks the user whether it should be public (every user on the install can read it) or private, the default first (private for a user, public for an admin; a run that cannot ask takes the default), creates it with `system__create_collection`, opens it with `system__set_entity_access` when public, and then writes the document; the runbook states the document path scheme and the frontmatter it writes. A runbook an agent writes is meant for this install until a person proposes it upstream as a primer-wiki pull request; the wiki itself changes only through that repository (no runtime writes).

## The index and the purpose map
The build writes the Runbooks block of the wiki index from the `runbook:` blocks (one entry per runbook, never hand-edited, so it cannot drift from the frontmatter). What a runbook adds by hand, in the same PR that lands it: its row in the runbooks section index ([runbooks](runbooks)) and its goal row in the purpose map ([purpose-map](purpose-map)).

## Related
- [purpose-map](purpose-map): the goal-to-page index a runbook row lands in.
- [reference/](reference): the generated per-tool pages a citation links to.
- [not-agent-callable](not-agent-callable): the human steps a runbook names.
