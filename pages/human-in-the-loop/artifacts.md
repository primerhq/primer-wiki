---
title: "Artifacts"
summary: "Make a web page from files, publish it at an address of its own, and say who may open it."
order: 5
tools: [artifacts__create_artifact, artifacts__update_draft, artifacts__publish_artifact, artifacts__unpublish_artifact, artifacts__activate_version, artifacts__list_artifacts, artifacts__get_artifact, artifacts__set_artifact_access, artifacts__delete_artifact]
related: [human-in-the-loop/artifact-pages, human-in-the-loop/canvas, workspaces/stored-files]
---
## What it is
An artifact is a web page you make from files: a report, a dashboard, a small tool. It opens at `/a/<slug>` on this primer server, for the people you choose, long after the session has ended. It can call tools and run agents and graphs as the person who looks at it. How to write such a page is in [what an artifact page can do](human-in-the-loop/artifact-pages).

Use the [canvas](human-in-the-loop/canvas) instead for something the user answers in this session, and a [stored file](workspaces/stored-files) for a PDF, an image or any other single file.

## Concepts
- **Draft and versions.** Files go into the draft, which only people who may change the page can open. Publishing makes the draft the next version, which people see from then on. The newest 20 versions are kept, and the one people saw before the last publish.
- **A copy.** The page keeps its own copy of the files. Changing them later changes nothing until you update the draft.
- **Two addresses.** `preview_url` opens the draft, `url` the published version. Both are paths on this server: give them to the user as they are, for example as the markdown link `[Weekly sales](/a/weekly-sales)`.
- **The slug** is the end of the address. It comes from the title unless you choose one, and it is fixed once the page was published.
- **Whose it is.** The page belongs to the person you work for. It also belongs to the workspace it was made in:

| Who | Open it | Change and publish it | Share, make public, delete |
|---|---|---|---|
| an owner | yes | yes | yes |
| shared with as `full`, or `full` access to the workspace | yes | yes | no |
| shared with as `read`, or `read` access to the workspace | yes | no | no |

- **Visibility** says who else opens it: `restricted` nobody, `authenticated` everybody who is signed in, `public` anybody on the internet.
- **Going public needs a person.** You can only ask. The owner says yes on a card in the session or on the page's own view in the console, and until then the page stays as it is. New versions of a public page are public at once, also those of other people who may change it.
- **In the console** the user finds their pages under Platform, Artifacts. There they can do by hand all that the tools below do. Their profile lists the pages they allowed to use primer as them, and takes that back.
- **When the workspace is deleted** the page stays with its owner, and the people of the workspace lose it.

## How to
1. Write the page into a folder of the workspace, with an `index.html` that opens first. Use relative addresses for its other files.
2. Create the artifact, and name in `needs` every agent, graph, tool and collection the page uses.
3. Give the user `preview_url` and ask whether it is right. After changes to the files, update the draft.
4. Publish it and give them `url`.
5. Say who may open it, when the user wants others to see it.

## Tool calls
### Make a page
`source` is `disk` for files on the workspace's disk and `stored` for its stored files. `path` is a folder, or one HTML file. The page is made in the run's own workspace; from outside a session, pass `workspace_id`.

```json
{"tool": "artifacts__create_artifact", "arguments": {"source": "disk", "path": "out/sales", "title": "Weekly sales", "needs": [{"kind": "agent", "id": "sales-reporter"}]}}
```

Reference: [`artifacts__create_artifact`](reference/tools/artifacts/create_artifact)

### Take the files again
Replaces the whole draft. `needs` stays as it was when you leave it out; an empty list clears it.

```json
{"tool": "artifacts__update_draft", "arguments": {"artifact_id": "page-3f9a1c", "source": "disk", "path": "out/sales"}}
```

Reference: [`artifacts__update_draft`](reference/tools/artifacts/update_draft)

### Publish
Makes the draft the version people see, and answers its `url`.

```json
{"tool": "artifacts__publish_artifact", "arguments": {"artifact_id": "page-3f9a1c"}}
```

Reference: [`artifacts__publish_artifact`](reference/tools/artifacts/publish_artifact)

### Go back to an older version
Any number in `versions` can be the one people see, also after the page was unpublished.

```json
{"tool": "artifacts__activate_version", "arguments": {"artifact_id": "page-3f9a1c", "number": 1}}
```

Reference: [`artifacts__activate_version`](reference/tools/artifacts/activate_version)

### Say who may open it
Pass `visibility`, `people`, or both. `people` is the whole list by user id, so somebody you leave out loses access. Find the ids with `system__lookup_users`. When the answer has a `note`, tell the user that the page waits for their yes.

```json
{"tool": "artifacts__set_artifact_access", "arguments": {"artifact_id": "page-3f9a1c", "visibility": "restricted", "people": {"user-3f9a1c": "read"}}}
```

Reference: [`artifacts__set_artifact_access`](reference/tools/artifacts/set_artifact_access)

### Find a page
Lists the pages you may open, newest first. `workspace_id` keeps those made in one workspace. Pass `next_cursor` as `cursor` to go on.

```json
{"tool": "artifacts__list_artifacts", "arguments": {}}
```

Reference: [`artifacts__list_artifacts`](reference/tools/artifacts/list_artifacts)

### Read one page
Shows its addresses, draft, versions and visibility. `asks_public` is there while it waits for its owner.

```json
{"tool": "artifacts__get_artifact", "arguments": {"artifact_id": "page-3f9a1c"}}
```

Reference: [`artifacts__get_artifact`](reference/tools/artifacts/get_artifact)

### Take it away for now
Nobody can open the published page any more. Its draft and versions stay, and it comes back at the same address.

```json
{"tool": "artifacts__unpublish_artifact", "arguments": {"artifact_id": "page-3f9a1c"}}
```

Reference: [`artifacts__unpublish_artifact`](reference/tools/artifacts/unpublish_artifact)

### Delete
The page and all of its versions go. This cannot be undone.

```json
{"tool": "artifacts__delete_artifact", "arguments": {"artifact_id": "page-3f9a1c"}}
```

Reference: [`artifacts__delete_artifact`](reference/tools/artifacts/delete_artifact)

## Gotchas
- A `bad-request` on create or update names what is wrong: no HTML file, no `index.html` among several (pass `entry`), more than 2,000 files, or something in `needs` that is not there or not yours to use.
- Sharing the page does not share what it uses. Somebody who may open it still needs access to its agents, tools and collections.
- A page you may not open answers `not-found`, the same as one that does not exist.
- A link to `url` before the first publish opens nothing. Use `preview_url` until then.
- A public page shows its content to everybody, but what it does with tools and agents works only for people who are signed in.
- A page loads nothing from other sites, except scripts and styles from a few well-known ones. An admin adds more under System, Trusted sites.
- An admin whose primer is behind a proxy has to let the proxy pass `/a/` on.

## Related
[What an artifact page can do](human-in-the-loop/artifact-pages), [canvas](human-in-the-loop/canvas), [stored files](workspaces/stored-files).
