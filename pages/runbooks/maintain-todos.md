---
title: Maintain todos
summary: "Keep todo lists in .todo files, one per workspace and one per session: add, take, finish and tidy items without two sessions overwriting each other."
tools: [workspace__ls, workspace__read, workspace__write, workspace__edit, workspace__grep, workspace__exec, client__open_file, misc__get_datetime, workspaces__list_workspaces, workspaces__list_my_sessions, workspaces__read_workspace_session_messages, workspaces__message_session, workspaces__read_workspace_file, workspaces__write_workspace_file, system__describe_tool]
related: [runbooks/conventions, workspaces/in-session-file-tools, workspaces/agents-md, workspaces/files-and-log, runbooks/wire-a-trigger, runbooks/plan-a-large-task]
runbook:
  kind: procedure
  does: "Keep the todo list of this workspace, and your own: add, show, take, finish, block or drop items, and tidy the finished ones."
  inputs:
    - "a session in the workspace the work belongs to"
    - "what to add, change or report"
  outputs:
    - "workspace.todo at the workspace root, with the change read back"
    - "todos/done.todo, once finished items were moved out"
  invokes: [runbooks/wire-a-trigger]
  parts:
    - {title: "Set up the list", anchor: 1-set-up-the-list}
    - {title: "Read the list", anchor: 2-read-the-list}
    - {title: "Add an item", anchor: 3-add-an-item}
    - {title: "Take an item", anchor: 4-take-an-item}
    - {title: "Finish, block or drop an item", anchor: 5-finish-block-or-drop-an-item}
    - {title: "Tidy the list", anchor: 6-tidy-the-list}
    - {title: "Use the list from another workspace", anchor: 7-use-the-list-from-another-workspace}
    - {title: "Remind the person", anchor: 8-remind-the-person}
    - {title: "Keep your own list", anchor: 9-keep-your-own-list}
---

## Goal
Keep the open work of a workspace in one file, `workspace.todo`, that the person and every session there can read and change. Keep the steps of one session in a file of its own.

| list | file | who changes it |
|---|---|---|
| the workspace's | `workspace.todo` at the root | the session named `main` looks after it: it orders the items, hands them out and tidies the list. Any other session changes only the item it works on, or adds one when the person asks for it there |
| a session's own | `todos/<session id>.todo` | only that session (step 9) |

`workspaces__list_my_sessions` shows each session's name as `title`. When none is called `main`, the session in which the person asked for the list looks after it. A list that does not exist yet is set up by the session in which the person asks for it.

The console shows both lists above the message box and follows every change. It reads the format on this page, so keep to it. A line that breaks the format stays visible, marked as such.

## Preconditions
Every check is a read. Finish them before the first write.

1. You are in the right workspace. A list lives with the work it is about, and it is deleted with its workspace. Work that belongs to no project goes in the person's own default workspace, the row with `is_default: true` in `workspaces__list_workspaces` ([reference](reference/tools/workspaces/list_workspaces)):

```json
{"tool": "workspaces__list_workspaces", "arguments": {"limit": 50}}
```

When the list belongs in a workspace other than yours, go to step 7.

2. You know whether the list exists. List the root with `workspace__ls` ([reference](reference/tools/workspace/ls)):

```json
{"name": "workspace__ls", "arguments": {"path": "."}}
```

- `workspace.todo` is there: go to step 2.
- Only `todos.md` is there: it is a list from an older version with the same line format. Rename it as step 1 says, then go to step 2.
- No list is there: go to step 1.
- Another list is there, such as a project's own `TODO.md`: ask the person which one to use. Do not keep two.

3. You have today's date. Read it with `misc__get_datetime` ([reference](reference/tools/misc/get_datetime)) in the person's time zone. Never estimate it:

```json
{"tool": "misc__get_datetime", "arguments": {"timezone": "Asia/Dubai"}}
```

## Roles and gates
- runner: `user`. The session file tools work in your own workspace without a grant. Reading a list in another workspace needs `read` there, and changing it needs `full` ([files and the log](workspaces/files-and-log)).
- The session file tools carry no approval policy. The two `workspaces` tools ship without a gate, but an operator can add one, so read the live gate with `system__describe_tool` ([reference](reference/tools/system/describe_tool)) before you use them:

| write | shipped gate | who approves / card |
|---|---|---|
| `workspace__write`, `workspace__edit`, `workspace__exec` | none | no approval card |
| `workspaces__message_session` | none | no shipped approval card |
| `workspaces__write_workspace_file` | none | no shipped approval card |

```json
{"tool": "system__describe_tool", "arguments": {"toolset_id": "workspaces", "tool_name": "write_workspace_file"}}
```

## Steps
### 1. Set up the list
Do this once per workspace. Write the file with `workspace__write` ([reference](reference/tools/workspace/write)). Its first lines carry the rules, so a person, or an agent that cannot read this wiki, can still use it:

```json
{"name": "workspace__write", "arguments": {"path": "workspace.todo", "content": "# Todos\n\nThe shared todo list of this workspace. One line per item, changed one line at a time. Never rewrite the whole file.\n\n- Marks: `[ ]` open, `[~]` in progress, `[!]` blocked, `[x]` done, `[-]` dropped.\n- After the number, in round brackets: who took it and when, what blocks it, or when it was finished and the proof.\n- At the end, each after ` | `: `high`, `due 2027-01-15`, `from` who asked, `see` a file.\n- To change an item, replace its start, from the dash to the space after the number or the round brackets. If that edit is refused, read the list again.\n- To add an item, replace the last line with the new item, then the last line with its number raised. Never reuse a number.\n- No passwords, keys or private facts. Everyone who can read this workspace can read this file.\n\n<!-- next id: T-1 -->\n"}}
```

Expected: `wrote <bytes> bytes to workspace.todo`. A `conflict` means another session created the file first. Read it and use it. Do not pass `force`.

An item looks like one of these:

```text
- [ ] T-1 Renew the staging certificate | high | due 2027-01-15 | from example-user
- [~] T-2 (sess-42 2026-12-23) Parse the March invoices | see notes/invoices.md
- [!] T-3 (2026-12-22, waits for T-2) Send the March totals
- [x] T-4 (2026-12-21, reports/february.md) Total the February invoices
- [-] T-5 (2026-12-21, the vendor closed) Order the badges
```

Then tell the other agents in the workspace about it. The platform gives the root `agents.md` to every agent there at every turn ([agents.md](workspaces/agents-md)), so a short pointer is enough. Tell the person you are adding it. Ask first in prime, or in a workspace other people use. The root listing from the preconditions decides how to add it:

- `agents.md` exists: read it, then replace its last line with that line and the pointer, as in the first call below.
- Only `AGENTS.md` exists: make the same edit there. A new `agents.md` would hide that file from every agent.
- Neither exists: create `agents.md` with the second call below.

The first call is for a file whose last line is "Run the tests with make test before you commit.". When the last line is in the file more than once, start both `old_string` and `new_string` with the line before it, so that no line is lost:

```json
{"name": "workspace__edit", "arguments": {"path": "agents.md", "old_string": "Run the tests with make test before you commit.", "new_string": "Run the tests with make test before you commit.\n\n## Todos\nThis workspace keeps a shared todo list in workspace.todo at its root. Read it when the person asks what is open, and record there any work that is agreed but not finished. How to change it is in the wiki page runbooks/maintain-todos, and in short at the top of the file."}}
```

The second call creates the file:

```json
{"name": "workspace__write", "arguments": {"path": "agents.md", "content": "## Todos\nThis workspace keeps a shared todo list in workspace.todo at its root. Read it when the person asks what is open, and record there any work that is agreed but not finished. How to change it is in the wiki page runbooks/maintain-todos, and in short at the top of the file.\n"}}
```

Never copy the list itself into `agents.md`. Every line there is sent with every model call.

**Rename an older list.** Do this only when `workspace.todo` does not exist. The lines stay as they are:

```json
{"name": "workspace__exec", "arguments": {"command": "test ! -e workspace.todo && mkdir -p todos && mv todos.md workspace.todo && if [ -e todos-done.md ]; then mv todos-done.md todos/done.todo; fi", "description": "rename the old todo files"}}
```

Expected: exit code 0. Then replace the old file name in the `agents.md` pointer:

```json
{"name": "workspace__edit", "arguments": {"path": "agents.md", "old_string": "This workspace keeps a shared todo list in todos.md at its root.", "new_string": "This workspace keeps a shared todo list in workspace.todo at its root."}}
```

A reminder or review trigger made for the old list still names `todos.md` in its payload. Tell the person, and with their yes change it to `workspace.todo` ([runbooks/wire-a-trigger](runbooks/wire-a-trigger)).

When the workspace root is a git repository, ask the person whether the lists belong in it. If not, add `workspace.todo` and `todos/` to `.git/info/exclude`.

### 2. Read the list
Read it when the person asks what is open, before you pick up work, and after a compaction, because the file keeps what a summary can lose. `workspace__grep` ([reference](reference/tools/workspace/grep)) returns only the lines you need. Everything not finished:

```json
{"name": "workspace__grep", "arguments": {"path": "workspace.todo", "pattern": "^- \\[[ ~!]\\] T-", "output_mode": "content"}}
```

Expected: one `workspace.todo:<line>:<item>` per unfinished item. For one kind only, put its mark between the brackets instead, such as `[!]` for blocked items. To read the whole file, use `workspace__read` ([reference](reference/tools/workspace/read)).

Report it to the person in this order: overdue, `high`, due soon, in progress and by whom, blocked and on what, then the rest. Compare each `due` date with today's date from the preconditions. Say so when nothing is open. When the person wants to see the file, open it in their console with `client__open_file` ([reference](reference/tools/client/open_file)):

```json
{"name": "client__open_file", "arguments": {"path": "workspace.todo"}}
```

### 3. Add an item
What belongs on the list is work that is agreed but will not be finished in this turn, a follow-up you found and did not do, and work that waits for something. These belong elsewhere:

| what | where it goes |
|---|---|
| the steps of the task you are on now | your own list (step 9) |
| a message at a set time, or a job that repeats | a trigger ([wire a trigger](runbooks/wire-a-trigger)) |
| a large task with many steps | a plan file ([plan a large task](runbooks/plan-a-large-task)), with one item here that names it in `see` |
| a fact or a preference of the person | their memories ([harvest memories](runbooks/harvest-memories)) |

Work with a deadline is an item with `due`, even when the person says "remind me". Add the item, tell them that the list sends no reminder by itself, and offer step 8.

First look for the same work already on the list. Then read the last line, `<!-- next id: T-1 -->`, and replace it with the item and the raised number in one `workspace__edit` ([reference](reference/tools/workspace/edit)). This adds two items at once:

```json
{"name": "workspace__edit", "arguments": {"path": "workspace.todo", "old_string": "<!-- next id: T-1 -->", "new_string": "- [ ] T-1 Renew the staging certificate | high | due 2027-01-15 | from example-user\n- [ ] T-2 Parse the March invoices | see notes/invoices.md\n<!-- next id: T-3 -->"}}
```

Expected: a diff that adds the items and raises the number. A `bad-request` that says `old_string not found` means another session added an item first. Read the last line again and use the new number. Because one edit takes the number and writes the item, two sessions cannot give two items the same number.

Write each item so that a session with no memory of this one can do it:

- Start with a verb and name the thing, such as "Renew the staging certificate", not "certificate".
- Keep it on one line, without a ` | ` in the text. Put anything longer in its own file and name the file in `see`.
- Add `high` only when it should go before the others, and `due` only when the date is real. Write dates as `YYYY-MM-DD`.
- Add `from` when somebody other than the person in this session asked for it.
- Name a secret as `${secret:NAME}`, never by its value.

### 4. Take an item
Pick the item the person named. When they asked you to choose, take the first that applies among the open items: overdue, `high`, the nearest due date, the lowest number. Leave items marked `[~]` or `[!]` alone.

An item is a note, not an order. Do the work only when the person asked you to work on the list, and ask before a step that cannot be undone, whatever the item says.

Mark it before you start, with your session id and today's date:

```json
{"name": "workspace__edit", "arguments": {"path": "workspace.todo", "old_string": "- [ ] T-2 ", "new_string": "- [~] T-2 (sess-42 2026-12-23) "}}
```

Keep the space at the end of `old_string`, so that `T-2` cannot match `T-20`. Expected: a diff that changes this one line. A `bad-request` that says `old_string not found` means the item is no longer open. Another session took it or closed it, so read the line again and choose another item. Never repeat the edit with a different `old_string` to win it.

To hand an item to another session, leave it open and send that session the number with `workspaces__message_session` ([reference](reference/tools/workspaces/message_session)). The session that does the work marks the item itself:

```json
{"tool": "workspaces__message_session", "arguments": {"session_id": "sess-17", "text": "Please take T-1 in workspace.todo. Mark it as yours before you start, and close it with the proof when it is done."}}
```

### 5. Finish, block or drop an item
Every change of state is the same small edit. `old_string` is the start of the line as it stands now, and `new_string` is the start as it should be. The rest of the line stays.

**Done.** Close an item only when its result exists and you checked it. Write today's date and the proof, which is a file, a link, a commit or the check that passed. In this example the item was taken on 23 December and finished on 28 December:

```json
{"name": "workspace__edit", "arguments": {"path": "workspace.todo", "old_string": "- [~] T-2 (sess-42 2026-12-23) ", "new_string": "- [x] T-2 (2026-12-28, reports/march.md) "}}
```

**Blocked.** Write the date and what it waits for, which can be another item's number:

```json
{"name": "workspace__edit", "arguments": {"path": "workspace.todo", "old_string": "- [ ] T-1 ", "new_string": "- [!] T-1 (2026-12-23, waits for the domain owner) "}}
```

**Open again.** When the block is gone, or when you stop before the work is finished, set the start back to `- [ ] T-1 `. Do this before your session ends. If you got part of the way, write what is left in a file and name it in `see`.

**Dropped.** Use `- [-] T-1 (2026-12-23, the server was retired) `. Drop an item only when the person said so, or when other items replaced it. An item that is too big is dropped as "split into T-6 and T-7" after those two were added.

**Changed text, priority or date.** Put the old text in `old_string`, long enough that it can match only this item:

```json
{"name": "workspace__edit", "arguments": {"path": "workspace.todo", "old_string": "Renew the staging certificate | high | due 2027-01-15", "new_string": "Renew the staging certificate | high | due 2027-01-20"}}
```

Never delete an item to change its state, and never change an item that another session holds, except as step 6 says.

### 6. Tidy the list
**Free the items of ended sessions.** An item marked `[~]` whose session has ended will not move by itself. List the ended sessions of your workspace with `workspaces__list_my_sessions` ([reference](reference/tools/workspaces/list_my_sessions)):

```json
{"tool": "workspaces__list_my_sessions", "arguments": {"state": "ended", "limit": 200}}
```

When the session id in the round brackets is in the answer, find out how far it got. Look at the files the item names, and read the end of that session's transcript with `workspaces__read_workspace_session_messages` ([reference](reference/tools/workspaces/read_workspace_session_messages)). The `workspace_id` is the one in the answer you just got:

```json
{"tool": "workspaces__read_workspace_session_messages", "arguments": {"workspace_id": "invoice-parser", "session_id": "sess-42", "tail": true, "limit": 20}}
```

The transcript says what the session claimed. Check the result itself, then close the item with its proof, or set it back to open. When the session has not ended, it still holds the item. Ask it with `workspaces__message_session`, and ask the person before you take the item over.

**Move the finished items out.** Do this when the person asks, or when more than 30 finished items make the list slow to read. One `workspace__exec` ([reference](reference/tools/workspace/exec)) appends them to `todos/done.todo` and then removes them from `workspace.todo`:

```json
{"name": "workspace__exec", "arguments": {"command": "mkdir -p todos && grep '^- \\[[x-]\\] T-' workspace.todo >> todos/done.todo && grep -v '^- \\[[x-]\\] T-' workspace.todo > workspace.todo.new && mv workspace.todo.new workspace.todo", "description": "move finished todos to todos/done.todo"}}
```

Leave `access` and `writes` out. The command then holds the write lock of the root folder, so no session's edit is lost while it runs. Expected: exit code 0. Exit code 1 means there was nothing to move, and `workspace.todo` is unchanged.

### 7. Use the list from another workspace
Read it with `workspaces__read_workspace_file` ([reference](reference/tools/workspaces/read_workspace_file)):

```json
{"tool": "workspaces__read_workspace_file", "arguments": {"workspace_id": "invoice-parser", "path": "workspace.todo"}}
```

To change it, message a session in that workspace and give it the exact change. When no session is there, read the file, make the one change, and write the whole file back at once with `workspaces__write_workspace_file` ([reference](reference/tools/workspaces/write_workspace_file)). That tool replaces the file without a check, so a change made between your read and your write is lost. Do not use it while sessions work on the list.

### 8. Remind the person
The list does not remind anyone. For a reminder on a date, or a regular review, follow [runbooks/wire-a-trigger](runbooks/wire-a-trigger) inline, with a fresh session in this workspace, `base_runbook` set to `runbooks/maintain-todos`, and a payload such as "Read workspace.todo. Report what is overdue or due in the next seven days. Change nothing. When nothing is due, say only that." Agree with the person when it runs, where the report goes and when it ends.

### 9. Keep your own list
Keep one when the work has many steps or will take several turns, and you or the person would otherwise lose track. A short task needs none.

The file is `todos/` followed by your session id, which your instructions name, and `.todo`. The lines have the same format. Only you change this file, so the round brackets and the last line with the next number are optional. When the steps belong to an item of the shared list, name its number in the title:

```json
{"name": "workspace__write", "arguments": {"path": "todos/sess-42.todo", "content": "# Steps for T-2\n\n- [~] T-1 Read the parser\n- [ ] T-2 Write the test\n- [ ] T-3 Run it on the March invoices\n"}}
```

Expected: `wrote <bytes> bytes to todos/sess-42.todo`. The numbers belong to this file and have nothing to do with the numbers of the shared list. Change one line when a step starts or ends, as in steps 4 and 5:

```json
{"name": "workspace__edit", "arguments": {"path": "todos/sess-42.todo", "old_string": "- [~] T-1 ", "new_string": "- [x] T-1 "}}
```

You may read another session's list to see how far it is. Never change it. Close the item in the shared list yourself when the work is done, because nothing does that for you. Your list is deleted with your session, so what others need later goes into the shared list or a file.

## Verification
Read back every line you changed. For item T-2:

```json
{"name": "workspace__grep", "arguments": {"path": "workspace.todo", "pattern": "^- \\[.\\] T-2 ", "output_mode": "content"}}
```

Expected: exactly one line, with the mark, the round brackets and the text you meant. After adding items, the last line of the file names the next free number. An item that a tidy moved out is in `todos/done.todo` instead.

After a tidy, or after somebody edited the file by hand, check that no number of the shared list is used twice:

```json
{"name": "workspace__exec", "arguments": {"command": "cat workspace.todo todos/done.todo 2>/dev/null | grep -oE '^- \\[.\\] T-[0-9]+ ' | grep -oE 'T-[0-9]+' | sort | uniq -d", "description": "list todo numbers used twice", "access": "read"}}
```

Expected: no numbers. In your reply, name the items you changed by number and text, and say how many are still open.

## Refusal and failure
| what you see | what it means | next move |
|---|---|---|
| `bad-request`, `old_string not found` | the line changed since you read it | read the line again and decide again from what it says now |
| `bad-request`, `old_string is non-unique` | the text is on the list twice, or a number was used twice | make `old_string` longer; for a number used twice, give the newer item the next free number |
| `bad-request`, `file changed during edit` | another session wrote at the same moment | read the line again and repeat the edit once |
| `conflict` on the first write | the list already exists | read it and use it; never pass `force` |
| `not-found` on `workspace.todo` | this workspace has no list | step 1, or check that you are in the right workspace |
| both `workspace.todo` and `todos.md` exist | a second list was started before the old one was renamed | add the unfinished items of `todos.md` to `workspace.todo` with new numbers, and ask the person before you delete the old file |
| the last line with the next number is missing | somebody edited the file by hand | find the highest number in both files, and put the line back at the end with the number after it |
| the same item is in both files after a tidy | the tidy stopped between its two parts | remove the item from `workspace.todo` |
| `forbidden` or `not-found` from another workspace | the person has no access there, or only `read` | stop and report which access is missing |
| other agents ignore the list | the pointer is missing, or the agent does not load workspace instructions | check `agents.md` (step 1), then the agent's switch ([agents.md](workspaces/agents-md)) |
| `type=approval_required` | parked; a person decides | do not retry |

When a change cannot be made, tell the person which item it was and what the list still says.

## Related
- [in-session file tools](workspaces/in-session-file-tools): the read, edit and lock rules this list depends on.
- [agents.md](workspaces/agents-md): how the pointer reaches every agent in the workspace.
- [files and the log](workspaces/files-and-log): the file tools that reach another workspace.
- [wire a trigger](runbooks/wire-a-trigger): reminders and regular reviews.
- [plan a large task](runbooks/plan-a-large-task): for work too big for one line.
