# primer-wiki

The hand-written pages of the [primer](https://github.com/primerhq/primer) platform wiki: the documentation primer's
agents read at run time, and the first thing an agent connected over MCP is pointed at.

## How primer uses this repository

- **In the image.** Primer's build clones this repository's `main` and copies `pages/` into `docs/wiki`, so an image
  carries the wiki and boots without network.
- **In a running install.** The wiki lives in the `system` collection, a read-only git-backed collection whose source
  is this repository. It is seeded from the bundled copy at first boot; an admin can then press Fetch now, set a refresh
  period, or make it writable and push edits back as a pull request.
- **Generated pages.** Primer writes the tool reference (`reference/`) and the live view of the install
  (`this-install/`) at boot. Those trees are not in this repository, and a sync or push never touches them.

## Writing a page

Pages live under `pages/`, one Markdown file each, with YAML frontmatter:

```yaml
---
title: "Calling tools"
summary: "One sentence that says what the page answers."
audience: admin        # optional: user (the default) or admin
order: 3               # optional: position within its section
related: [start-here/errors, toolsets/list-and-describe-tools]
tools: [system__describe_tool]
---
```

Links between pages use the page's path under `pages/` without `.md` (`[errors](start-here/errors)`); a section's
landing page is its `index.md`. A file whose name starts with `_` is an authoring template, not a page.

## Checks

`scripts/check_wiki.py` runs on every push and pull request: every page has a `title` and a `summary`, `audience` is
`user` or `admin`, and every `related` entry and link resolves to a page here, a generated page, or an external URL.
Run it locally with `uv run --with pyyaml python scripts/check_wiki.py`.

Primer's own CI checks the deeper rules (pages name real tools and routes, the planned page set) against this
repository's `main`, so a change that renames a tool lands here and in primer together.
