#!/usr/bin/env python3
"""Changed-page quality gates for APA pull requests.

Checks only the HTML files named on the command line (the PR workflow passes
the changed files), so legacy pages are not failed retroactively. Rules are
the owner's page standard: one title of at most 60 characters, one complete
meta description of 140-160 characters, one canonical, one H1, and every
JSON-LD block must parse.
"""
from __future__ import annotations

import json
import sys
from html.parser import HTMLParser
from pathlib import Path


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.titles: list[str] = []
        self.descriptions: list[str] = []
        self.canonicals: list[str] = []
        self.h1_count = 0
        self.json_ld: list[str] = []
        self._title: str | None = None
        self._ld: str | None = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._title = ""
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.descriptions.append((a.get("content") or "").strip())
        elif tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonicals.append((a.get("href") or "").strip())
        elif tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._ld = ""

    def handle_data(self, data):
        if self._title is not None:
            self._title += data
        if self._ld is not None:
            self._ld += data

    def handle_endtag(self, tag):
        if tag == "title" and self._title is not None:
            self.titles.append(" ".join(self._title.split()))
            self._title = None
        elif tag == "script" and self._ld is not None:
            self.json_ld.append(self._ld)
            self._ld = None


def check(path: Path) -> list[str]:
    page = Page()
    page.feed(path.read_text(encoding="utf-8", errors="replace"))
    problems = []
    if len(page.titles) != 1 or not page.titles[0]:
        problems.append(f"expected 1 title, found {len(page.titles)}")
    elif len(page.titles[0]) > 60:
        problems.append(f"title is {len(page.titles[0])} characters (max 60)")
    if len(page.descriptions) != 1 or not page.descriptions[0]:
        problems.append(f"expected 1 meta description, found {len(page.descriptions)}")
    elif not 140 <= len(page.descriptions[0]) <= 160:
        problems.append(
            f"meta description is {len(page.descriptions[0])} characters (need 140-160)"
        )
    if len(page.canonicals) != 1 or not page.canonicals[0].startswith("https://"):
        problems.append(f"expected 1 absolute canonical, found {page.canonicals}")
    if page.h1_count != 1:
        problems.append(f"expected 1 H1, found {page.h1_count}")
    for block in page.json_ld:
        try:
            json.loads(block)
        except json.JSONDecodeError as exc:
            problems.append(f"invalid JSON-LD: {exc}")
    return problems


def main(argv: list[str]) -> int:
    files = [Path(name) for name in argv if name.endswith(".html")]
    if not files:
        print("Quality gates: no changed HTML files to check.")
        return 0
    failed = 0
    for path in files:
        if not path.is_file():
            print(f"SKIP (deleted): {path}")
            continue
        problems = check(path)
        if problems:
            failed += 1
            for problem in problems:
                print(f"FAIL {path}: {problem}")
        else:
            print(f"OK {path}")
    print(f"Quality gates: {len(files) - failed}/{len(files)} changed pages passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
