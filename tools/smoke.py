#!/usr/bin/env python3
"""Load the built Safari script on a stand-in SEG+ page and report any errors.

Usage: python3 build.py && python3 tools/smoke.py
Needs Playwright and Chrome. Exits 1 if the script throws or the toolbar is missing.
"""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = (ROOT / "dist/safari/extras.js").read_text()
CSS = (ROOT / "dist/safari/style.css").read_text()
PAGE = ('<html><head><style>' + CSS + '</style></head><body><div id="primaryViewer"><div><div class="nav-pip-selector"></div></div>'
        '<div id="videoPlayer"><video></video><div class="player-controls"><div class="left-side"></div></div></div></div></body></html>')
WANT = {"segfix-tools", "segfix-catchupbtn", "segfix-statsbtn", "segfix-ovmenu", "segfix-settings"}

async def run(path, want):
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page()
        async def serve(route):
            if "segplus.com" in route.request.url: await route.fulfill(status=200, content_type="text/html", body=PAGE)
            else: await route.abort()
        await pg.route("**/*", serve)
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("https://www.segplus.com" + path)
        await pg.add_script_tag(content=JS)
        await pg.wait_for_timeout(6000)
        ids = set(await pg.evaluate("[...document.querySelectorAll('[id^=segfix-]')].map(e=>e.id)"))
        await b.close()
    missing = sorted(want - ids)
    print(path, "| errors:", errs, "| missing:", missing)
    return not errs and not missing

ok = asyncio.run(run("/video/abc/VVRBSF9KQVpa", WANT)) & asyncio.run(run("/#segfix-open-jazz-Bucks", set()))
sys.exit(0 if ok else 1)
