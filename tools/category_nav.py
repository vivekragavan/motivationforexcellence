#!/usr/bin/env python3
"""Make the previous/next arrows at the bottom of each project page stay inside
the project's own category.

Usage: python3 tools/category_nav.py

The order is the order of the boxes on the category page (healthcare/,
education-training/, ...). The first project in a category has only a "next"
arrow, the last only a "previous" one. The arrow text is the box title.
Safe to re-run; rerun after adding, moving or renaming projects
(add_category.py, add_writeups.py, hand edits of box titles).
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = "/motivationforexcellence/"
CATEGORIES = ["healthcare", "education-training", "livelihood-enhancement",
              "womens-empowerment", "nurturing-excellence"]
BOX = re.compile(r'<h3 class="cmsmasters_project_title entry-title"><a href="' + re.escape(B) +
                 r'project/([^/"]+)/">([^<]*)</a>')
NAV = re.compile(r'<aside class="post_nav">.*?</aside>', re.S)


def arrow(kind, slug, title):
    rel = "prev" if kind == "prev" else "next"
    return (f'<span class="cmsmasters_{kind}_post post_nav_{kind}_arrow"><a href="{B}project/{slug}/" '
            f'rel="{rel}">{title}</a></span>')


def main():
    owner = {}
    for cat in CATEGORIES:
        boxes = BOX.findall((ROOT / cat / "index.html").read_text())
        assert boxes, cat
        for i, (slug, title) in enumerate(boxes):
            assert slug not in owner, f"{slug} is in both {owner[slug][0]} and {cat}"
            prev = boxes[i - 1] if i > 0 else None
            nxt = boxes[i + 1] if i + 1 < len(boxes) else None
            owner[slug] = (cat, prev, nxt)

    pages = sorted(p.name for p in (ROOT / "project").iterdir() if (p / "index.html").exists())
    missing = [p for p in pages if p not in owner]
    assert not missing, f"project pages in no category: {missing}"

    changed = 0
    for slug in pages:
        cat, prev, nxt = owner[slug]
        nav = '<aside class="post_nav">'
        if prev:
            nav += arrow("prev", *prev)
        if nxt:
            nav += arrow("next", *nxt)
        nav += "</aside>"
        path = ROOT / "project" / slug / "index.html"
        s = path.read_text()
        new, n = NAV.subn(lambda m: nav, s)
        assert n == 1, f"{slug}: {n} post_nav blocks"
        if new != s:
            path.write_text(new)
            changed += 1
        print(f"{cat:24} {slug:55} < {prev[0] if prev else '-':40} > {nxt[0] if nxt else '-'}")
    print(f"{changed} pages changed", file=sys.stderr)


if __name__ == "__main__":
    main()
