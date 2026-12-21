#!/usr/bin/env python3
"""Static quality checks for karenmblackwell.com.

Runs with the Python standard library only, so it works the same on a laptop,
in a Claude session, and in GitHub Actions.

Checks:
  - every page has <title>, meta description, canonical, Open Graph tags, one <h1>
  - every <img> has an alt attribute
  - every local href/src points to a file that exists
  - every public page is in sitemap.xml and every sitemap URL maps to a page
  - sitemap lastmod values are valid dates and not in the future
  - JSON-LD blocks parse as JSON
  - no page loads brand.css or main.js twice
  - main.js does not inject page content
  - every icon in site.webmanifest exists

Exit code 1 if any check fails.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://karenmblackwell.com"
NOINDEX_PAGES = {"404.html"}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._in_title = False
        self.meta: dict[str, str] = {}
        self.links: list[dict[str, str]] = []
        self.refs: list[str] = []
        self.imgs_missing_alt: list[str] = []
        self.h1_count = 0
        self.jsonld: list[str] = []
        self._in_jsonld = False
        self._buf = ""

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link":
            self.links.append(a)
        elif tag == "img" and "alt" not in a:
            self.imgs_missing_alt.append(a.get("src", "?"))
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld, self._buf = True, ""
        for attr in ("href", "src"):
            if attr in a:
                self.refs.append(a[attr])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append(self._buf)

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._buf += data


def local_path(ref: str) -> pathlib.Path | None:
    if re.match(r"^(https?:|mailto:|tel:|//|#|data:|javascript:)", ref):
        return None
    clean = ref.split("#")[0].split("?")[0]
    if not clean:
        return None
    target = ROOT / clean.lstrip("/")
    if clean in ("/", ""):
        target = ROOT / "index.html"
    return target


def main() -> int:
    errors: list[str] = []
    pages = sorted(p for p in ROOT.glob("*.html"))

    for page in pages:
        p = PageParser()
        p.feed(page.read_text(encoding="utf-8"))
        name = page.name
        if not p.title.strip():
            errors.append(f"{name}: missing <title>")
        if not p.meta.get("description"):
            errors.append(f"{name}: missing meta description")
        for og in ("og:title", "og:description", "og:url", "og:image"):
            if not p.meta.get(og):
                errors.append(f"{name}: missing {og}")
        if name not in NOINDEX_PAGES and not any(l.get("rel") == "canonical" for l in p.links):
            errors.append(f"{name}: missing canonical link")
        if p.h1_count != 1:
            errors.append(f"{name}: expected exactly one <h1>, found {p.h1_count}")
        for src in p.imgs_missing_alt:
            errors.append(f"{name}: <img src={src!r}> has no alt attribute")
        for ref in p.refs:
            target = local_path(ref)
            if target is not None and not target.exists():
                errors.append(f"{name}: broken local reference {ref!r}")
        for block in p.jsonld:
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{name}: JSON-LD does not parse ({exc})")
        text = page.read_text(encoding="utf-8")
        if "insertAdjacentHTML" in text or "innerHTML" in text:
            errors.append(f"{name}: inline script injects HTML; put content in the page instead")
        for asset in ("brand.css", "main.js"):
            if text.count(asset) > 1:
                errors.append(f"{name}: {asset} referenced more than once")

    # Shared assets must use one cache-busting version everywhere, so a phone
    # never mixes a new page with an old cached stylesheet or script.
    versions: dict[str, set[str]] = {}
    for page in pages:
        for asset, ver in re.findall(r"/assets/(css/styles\.css|css/brand\.css|js/main\.js)\?v=([\w-]+)", page.read_text(encoding="utf-8")):
            versions.setdefault(asset, set()).add(ver)
    for asset, vers in versions.items():
        if len(vers) > 1:
            errors.append(f"{asset}: pages use different versions {sorted(vers)}; bump them together")
    for page in pages:
        text = page.read_text(encoding="utf-8")
        for asset in ("styles.css", "brand.css", "main.js"):
            if asset not in text:
                errors.append(f"{page.name}: does not load {asset}")

    js = (ROOT / "assets/js/main.js").read_text(encoding="utf-8")
    for pattern in ("insertAdjacentHTML", ".innerHTML", "replaceChildren("):
        if pattern in js:
            errors.append(f"main.js: uses {pattern}; content belongs in the HTML, not injected by script")

    # Every file in the web manifest must exist
    manifest = json.loads((ROOT / "site.webmanifest").read_text(encoding="utf-8"))
    for icon in manifest.get("icons", []):
        target = local_path(icon["src"])
        if target is not None and not target.exists():
            errors.append(f"site.webmanifest: icon {icon['src']} does not exist")

    # Sitemap
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(ROOT / "sitemap.xml")
    sitemap_pages = set()
    today = dt.date.today()
    for url in tree.findall("s:url", ns):
        loc = url.findtext("s:loc", default="", namespaces=ns)
        lastmod = url.findtext("s:lastmod", default="", namespaces=ns)
        path = loc.replace(SITE, "").lstrip("/") or "index.html"
        sitemap_pages.add(path)
        if not (ROOT / path).exists():
            errors.append(f"sitemap.xml: {loc} has no matching file")
        try:
            d = dt.date.fromisoformat(lastmod)
            if d > today + dt.timedelta(days=1):
                errors.append(f"sitemap.xml: {loc} lastmod {lastmod} is in the future")
        except ValueError:
            errors.append(f"sitemap.xml: {loc} has invalid lastmod {lastmod!r}")
    for page in pages:
        if page.name not in NOINDEX_PAGES and page.name not in sitemap_pages:
            errors.append(f"sitemap.xml: {page.name} is missing from the sitemap")

    if errors:
        print(f"FAILED: {len(errors)} problem(s)")
        for e in errors:
            print("  -", e)
        return 1
    print(f"OK: {len(pages)} pages and sitemap passed all checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
