"""Light checks for the primer wiki: frontmatter and links.

Every page needs a non-empty `title` and `summary`; `audience`, when set, is `user` or `admin`. Every `related`
entry and every body link names a page in this repository (`<slug>.md` or `<slug>/index.md`), a page primer
generates at boot (`reference/...`, `this-install/...`), or an external URL. Primer's own CI checks the deeper
rules (pages name real tools and routes) against this repository's `main`.

Usage: python scripts/check_wiki.py [PAGES]   (PAGES defaults to this repository's pages/ directory)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

GENERATED = ("reference/", "this-install/")
EXTERNAL = re.compile(r"^(https?:|mailto:|#)")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^(```|~~~)")


def pages(root: Path) -> list[Path]:
    # The same rule primer's wiki build reads pages by: a `_`-prefixed file (an authoring template) and anything
    # under a dot-directory are not pages.
    def is_page(p: Path) -> bool:
        parts = p.relative_to(root).parts
        return not (parts[-1].startswith("_") or any(x.startswith(".") for x in parts))
    return sorted(p for p in root.rglob("*.md") if is_page(p))


def slug_exists(root: Path, slug: str) -> bool:
    slug = slug.split("#", 1)[0].strip("/")
    if slug.endswith(".md"):
        slug = slug[:-3]
    if not slug or slug.startswith(GENERATED) or slug in {"reference", "this-install"}:
        return True
    return (root / f"{slug}.md").is_file() or (root / slug / "index.md").is_file()


def body_links(body: str) -> list[str]:
    out, fenced = [], False
    for line in body.splitlines():
        if FENCE.match(line.strip()):
            fenced = not fenced
            continue
        if not fenced:
            out.extend(LINK.findall(re.sub(r"`[^`]*`", "", line)))
    return out


def check(root: Path) -> list[str]:
    problems: list[str] = []
    for page in pages(root):
        rel = page.relative_to(root).as_posix()
        text = page.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            problems.append(f"{rel}: no frontmatter")
            continue
        try:
            meta = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as exc:
            problems.append(f"{rel}: frontmatter is not YAML ({exc.__class__.__name__})")
            continue
        for key in ("title", "summary"):
            if not isinstance(meta.get(key), str) or not meta[key].strip():
                problems.append(f"{rel}: missing or empty `{key}`")
        if "audience" in meta and meta["audience"] not in ("user", "admin"):
            problems.append(f"{rel}: audience must be user or admin, not {meta['audience']!r}")
        for slug in meta.get("related") or []:
            if not slug_exists(root, str(slug)):
                problems.append(f"{rel}: related page not found: {slug}")
        for target in body_links(text[m.end():]):
            if EXTERNAL.match(target) or slug_exists(root, target):
                continue
            problems.append(f"{rel}: link target not found: {target}")
    return problems


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "pages")
    found = pages(root)
    problems = check(root)
    for line in problems:
        print(line)
    print(f"{len(found)} pages, {len(problems)} problems")
    return 1 if problems or not found else 0


if __name__ == "__main__":
    sys.exit(main())
