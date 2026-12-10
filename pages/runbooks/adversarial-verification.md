---
title: Adversarial verification
summary: "Red-team any work product: the claim ledger, a separate verifier that sees the claims, their evidence and the work itself, the evidence bar, at most 3 rounds."
tools: [system__describe_tool, system__list_agents, system__get_agent, workspaces__get_workspace, workspaces__write_workspace_file, workspaces__read_workspace_file, workspaces__create_workspace_session, workspaces__get_workspace_session, workspaces__message_session, workspaces__read_workspace_session_messages, system__create_document, system__put_document, system__get_document_content]
related: [runbooks/conventions, runbooks/research-a-topic, sessions/start-a-session]
runbook:
  kind: playbook
  does: "Red-team this work product: every claim checked against its evidence by a verifier that never saw how it was made, at most 3 rounds."
  inputs:
    - "the work to verify (a research finding, an implementation, a test run, a plan, a hypothesis about a dataset)"
    - "the claims it asserts, or the work itself to extract them from"
    - "the round limit, when a different one is wanted (default 3)"
  outputs:
    - "the claim ledger with every claim's final status (verified, rejected or unresolved) and the verifier's reasons"
    - "the rejections, each naming the evidence that would change the verdict, reported to the producer"
---
## Goal
Verify a work product the way a hostile reader would: every claim it asserts is checked against its evidence by a verifier that never saw how the work was made, so the verdict rests on the evidence, not on the producer's confidence.

## When to use
- Use it for a work product a decision will rest on: a research finding, an implementation before it ships, a test run before its result is reported, or a plan before it is executed.
- Use it for a hypothesis about a dataset (does X rise when Y rises): the verifier backtests the claim on data it collects itself, rather than reading the producer's evidence.
- Do not use it for work with no checkable claims (a style preference, a summary the caller does not act on): there is nothing to verify, and the verifier would invent claims.
- Do not use it as a second opinion on the producer's reasoning: the verifier never sees that reasoning; it sees the claims and the evidence.

## Inputs and outputs
Inputs (the frontmatter's `inputs`): the work to verify; the claims it asserts, or the work itself from which Phase 1 extracts them; the round limit, when the caller wants a different one (default 3 - an input of the loop, not of this page).
Outputs (the frontmatter's `outputs`): the claim ledger with every claim's final status - `verified`, `rejected` or `unresolved` - and the verifier's reason per claim; the rejections, each naming the evidence that would change the verdict, reported to the producer.

## Roles
- **The producer** - the session that made the work (or the session running this playbook for it). It sees the work, the claims, the ledger and the verifier's verdicts. It may revise claims and evidence between rounds; it never edits a verifier's status or reason, never retries a parked approval, and never runs the verifier inside its own session.
- **The verifier** - a separate session, a different agent or model when one is available on the install. It sees the claim ledger, the evidence the ledger names, and the work product itself - the code, the test setup, the outputs it must run or read. It must never see the producer's reasoning or conversation: the producer's session, its search, its messages: a verifier that shares the producer's context verifies nothing. When no other agent is available, the verifier is a separate session of the same agent, and the report says so.
- **The runner** - the session that orchestrates: it writes the ledger, starts the verifier, sends the rounds and reports the result. The runner is a user-role agent: every tool this playbook uses carries the user role, so a run below admin is refused by none of them.

## Phases
### Phase 1: Prepare the claim ledger
- entry: the work is named and readable by the runner.
- actions: extract the claims the work asserts (or take the caller's claim list), one row per claim: its id, the claim, its evidence (the quoted source with URL and retrieval date, the empirical check that establishes it, or, for a hypothesis about a dataset, the data and the backtest the verifier will run on it), its status (`proposed`) and the verifier's reason (empty until marked). When the caller has not already written the ledger (the runbooks that delegate this one have), write it as a document of the work: a file at `verification/<work-slug>-ledger.md` in the work's workspace with `workspaces__write_workspace_file` ([reference](reference/tools/workspaces/write_workspace_file)), or a document at the path `<work-slug>-ledger` in the work's collection with `system__create_document` / `system__put_document` ([reference](reference/tools/system/create_document)) when the work has no workspace. Read the live gate of the writes with `system__describe_tool` ([reference](reference/tools/system/describe_tool)) before the first write.
- exit: the ledger reads back (`workspaces__read_workspace_file` ([reference](reference/tools/workspaces/read_workspace_file)), or `system__get_document_content` ([reference](reference/tools/system/get_document_content)) for a collection document) with a row for every claim the work asserts, each carrying its evidence.

### Phase 2: Start the verifier session
- entry: the ledger exists and the runner may read it.
- actions: choose the workspace the verifier session runs in: the work's workspace when the work has one, otherwise a workspace the running user may create sessions in (the caller names it; a runbook for one is [runbooks/manage-a-workspace](runbooks/manage-a-workspace)) - read it with `workspaces__get_workspace` ([reference](reference/tools/workspaces/get_workspace)) before starting. Choose the verifier's agent with `system__list_agents` ([reference](reference/tools/system/list_agents)) and `system__get_agent` ([reference](reference/tools/system/get_agent)): a different agent or model when one is available, otherwise the runner's own agent in a separate session. Start the session with `workspaces__create_workspace_session` ([reference](reference/tools/workspaces/create_workspace_session)); the chosen agent is the call's `binding` (`kind: agent`, the agent's id, and `profile_id` - the same agent on a different model - when the choice is a model rather than an agent):

```json
{
  "workspace_id": "<the workspace chosen above>",
  "binding": {
    "kind": "agent",
    "agent_id": "<the chosen agent's id>",
    "profile_id": "<the model's profile id, omitted for the agent's own model>"
  },
  "initial_instructions": "follow runbooks/adversarial-verification as the verifier with these inputs: the claim ledger at <path>, the work kind, the round limit. Read the ledger, the evidence it names, and the work product itself; never read the producer's session, its search or its reasoning."
}
```
- exit: `workspaces__get_workspace_session` ([reference](reference/tools/workspaces/get_workspace_session)) reads the session running with the named agent and the stated instructions.

### Phase 3: Run the rounds
- entry: the verifier session is running.
- actions: for each round up to the limit, the runner sends the round with `workspaces__message_session` ([reference](reference/tools/workspaces/message_session)): "verify round N: mark every claim against the evidence bar for <work kind>; write each claim's status and reason back into the ledger; name the evidence that would change a rejection." The verifier marks each claim - `verified` when its evidence meets the bar (below), `rejected` with its reason and the evidence that would change the verdict - and writes the statuses back into the ledger (a workspace file: `workspaces__write_workspace_file`; a collection document: `system__put_document` ([reference](reference/tools/system/put_document))). The runner reads the ledger back and, per rejection, revises the claim or its evidence (back to `proposed` for the next round) or withdraws the claim (its row stays in the ledger, named as withdrawn in the report). The two talk by session messaging: the runner sends with `workspaces__message_session` and reads the verifier's replies with `workspaces__read_workspace_session_messages` ([reference](reference/tools/workspaces/read_workspace_session_messages)) - the channel this playbook names.
- exit: every claim is `verified`, `rejected` or `unresolved`, or the round limit is hit (the runner then marks the rest `unresolved` in the ledger; they are reported as `unresolved`, never dropped).

### Phase 4: Report
- entry: the loop is done.
- actions: report the final ledger: every claim's final status, the verifier's reasons, and per rejection the evidence that would change the verdict. The claims still `unresolved` at the limit are reported as unresolved, never dropped and never restated as verified.
- exit: the report is delivered to the caller (or saved where the caller named).

## Decision rules
- **Which session verifies**: a different agent or model when one is available (`system__list_agents`); otherwise a separate session of the same agent, and the report says the verifier shared the producer's agent.
- **What counts as a round**: one pass of mark, report, revise. A parked approval is not a round: the turn waits for the person, and the round does not advance.
- **What the producer may not do**: edit the verifier's statuses or reasons, steer the verdict by adding claims mid-round, or run the verification inside the producer's session.
- **What is reported**: the final ledger, whole - verified, rejected and unresolved alike.

## Invoking other runbooks
None. This is the runbook the others delegate to: verification is independence-sensitive and is always delegated, so [runbooks/research-a-topic](runbooks/research-a-topic) invokes this one delegated, from its own session.

## Evidence and stop conditions
The evidence bar, per work kind:
- **research**: at least two independent sources, a primary one where it exists, quoted with URL and retrieval date, or an empirical check the verifier runs.
- **implementation**: tests the verifier writes or runs, and their results.
- **testing**: an independent reproduction.
- **a hypothesis about a dataset**: the backtest the verifier runs on data it collects itself, without reading the producer's evidence or data path; the report names the data, the method and the numbers.
The stop: the round limit, an input (default 3). When it is hit, the report carries the claims still open as `unresolved` with their last reasons; unresolved is reported, never dropped.

## Failure
- **No checkable claims** (the work asserts nothing falsifiable): stop and report that there is nothing to verify; do not invent claims to verify.
- **The verifier cannot be started** (no usable agent, profile or workspace): stop, name what is missing, and report the work as unverified; do not self-verify in the producer's session.
- **The verifier is silent in a round**: one retry of the round message; if it still answers nothing, stop and report the open claims as `unresolved`, naming the verifier failure.
- **A write is refused** (`type=forbidden`): name the missing access and stop; do not reroute the ledger through a surface the verifier cannot read.

## Related
- [runbooks/conventions](runbooks/conventions): the structure this playbook follows.
- [runbooks/research-a-topic](runbooks/research-a-topic): the runbook that invokes this one (delegated).
- [sessions/start-a-session](sessions/start-a-session): the session the verifier runs in.
