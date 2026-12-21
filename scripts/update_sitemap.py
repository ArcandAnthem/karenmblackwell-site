#!/usr/bin/env python3
"""Refresh <lastmod> in sitemap.xml.

Usage:
  python3 scripts/update_sitemap.py            # pages changed vs. origin/main get today's date
  python3 scripts/update_sitemap.py --all      # every page gets today's date
  python3 scripts/update_sitemap.py page.html  # only the named pages get today's date

Run it before committing any change to a page's content. A page whose shared
stylesheet or script changed but whose own text did not can keep its old date.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://karenmblackwell.com"


def changed_pages() -> set[str]:
    try:
        out = subprocess.run(
            ["git", "diff", "--name-only", "origin/main", "--", "*.html"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
    except subprocess.CalledProcessError:
        return set()
    return {line.strip() for line in out.splitlines() if line.strip()}


def main(argv: list[str]) -> int:
    today = dt.date.today().isoformat()
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text(encoding="utf-8")

    if "--all" in argv:
        targets = None
    elif argv:
        targets = set(argv)
    else:
        targets = changed_pages()

    def repl(m: re.Match) -> str:
        loc, old = m.group(1), m.group(2)
        page = loc.replace(SITE, "").lstrip("/") or "index.html"
        if targets is None or page in targets:
            return m.group(0).replace(f"<lastmod>{old}</lastmod>", f"<lastmod>{today}</lastmod>")
        return m.group(0)

    new = re.sub(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", repl, text)
    sitemap.write_text(new, encoding="utf-8")
    print("sitemap.xml updated" if new != text else "sitemap.xml already current")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
