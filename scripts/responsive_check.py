#!/usr/bin/env python3
"""Render every page at phone, tablet, and desktop widths and fail on layout problems.

Requires: pip install playwright pillow && python -m playwright install chromium
Serves the repo on a local port, so it tests exactly what is in the branch.

Fails when a page:
  - scrolls horizontally (content wider than the screen)
  - shows a broken image (loaded with zero width)
  - logs a JavaScript error
  - is missing the footer social links
Also fails if any file in assets/images will not decode.

Screenshots are written to ./screenshots/ (uploaded as a build artifact in CI).
"""
from __future__ import annotations

import asyncio
import functools
import http.server
import pathlib
import sys
import threading

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
PORT = 8765
SIZES = {"phone": (390, 844), "tablet": (820, 1180), "desktop": (1440, 900)}


def serve() -> http.server.ThreadingHTTPServer:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):  # keep CI output readable
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def run(executable: str | None) -> int:
    OUT.mkdir(exist_ok=True)
    pages = sorted(p.name for p in ROOT.glob("*.html"))
    problems: list[str] = []
    async with async_playwright() as p:
        kwargs = {"args": ["--no-sandbox"]}
        if executable:
            kwargs["executable_path"] = executable
        browser = await p.chromium.launch(**kwargs)
        # Every image file must fully decode. A truncated upload looks fine in git and
        # browsers may show part of it, so use a strict decoder for raster images.
        from PIL import Image  # pip install pillow
        for f in sorted((ROOT / "assets/images").iterdir()):
            if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                try:
                    with Image.open(f) as im:
                        im.load()
                except Exception as exc:  # noqa: BLE001
                    problems.append(f"{f.relative_to(ROOT)}: image file is damaged ({exc})")
        page = await browser.new_page()
        await page.goto(f"http://127.0.0.1:{PORT}/404.html")
        for f in sorted((ROOT / "assets/images").glob("*.svg")):
            ok = await page.evaluate(
                """src => new Promise(r => { const i = new Image(); i.onload = () => r(i.naturalWidth > 0);
                       i.onerror = () => r(false); i.src = src; })""",
                "/" + str(f.relative_to(ROOT)),
            )
            if not ok:
                problems.append(f"{f.relative_to(ROOT)}: SVG will not display")
        await page.close()
        for size, (w, h) in SIZES.items():
            ctx = await browser.new_context(viewport={"width": w, "height": h})
            for name in pages:
                page = await ctx.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
                await page.goto(f"http://127.0.0.1:{PORT}/{name}", wait_until="load")
                await page.wait_for_timeout(300)
                if await page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"):
                    problems.append(f"{name} @ {size}: horizontal scrolling (content wider than screen)")
                broken = await page.evaluate(
                    "[...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))"
                )
                for src in broken:
                    problems.append(f"{name} @ {size}: broken image {src}")
                for e in errors:
                    problems.append(f"{name} @ {size}: JavaScript error: {e}")
                if await page.locator("footer a.social-link").count() < 2:
                    problems.append(f"{name} @ {size}: footer social links missing")
                await page.screenshot(path=str(OUT / f"{name[:-5]}-{size}.png"), full_page=True)
                await page.close()
            await ctx.close()
        await browser.close()
    if problems:
        print(f"FAILED: {len(problems)} problem(s)")
        for pr in problems:
            print("  -", pr)
        return 1
    print(f"OK: {len(pages)} pages x {len(SIZES)} screen sizes rendered cleanly")
    return 0


if __name__ == "__main__":
    exe = sys.argv[1] if len(sys.argv) > 1 else None
    server = serve()
    try:
        sys.exit(asyncio.run(run(exe)))
    finally:
        server.shutdown()
