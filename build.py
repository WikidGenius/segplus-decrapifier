#!/usr/bin/env python3
"""Builds the Chrome, Firefox and Safari packages into dist/.

    python3 build.py

Outputs:
  dist/chrome/                      unpacked Chrome extension (Load unpacked)
  dist/firefox/                     unpacked Firefox add-on
  dist/safari/                      folder for xcrun safari-web-extension-converter (see SAFARI.md)
  dist/JazzPlusRedo-Chrome.zip
  dist/JazzPlusRedo-Firefox.zip
"""
import json
import pathlib
import re
import shutil
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "extension"
DIST = HERE / "dist"
VERSION = (HERE / "VERSION").read_text().strip()

NAME = "JazzPlusRedo"
DESCRIPTION = (
    "Unofficial. A cleaner, smoother SEG+ / Jazz+ player: no chat or clutter, "
    "skip commercials and halftime, team records, From start / Live."
)
MATCHES = ["https://segplus.com/*", "https://www.segplus.com/*"]
PREVIEW_HOST = "https://archive-seg-or.kiswe.com/*"


KEYFRAME_SEL = re.compile(r"^\s*(from|to|[\d.]+%)(\s*,\s*(from|to|[\d.]+%))*\s*$")


def make_important(css: str) -> str:
    """Make every declaration !important so the site's own styles can't override it.
    Animation keyframes and @property rules can't take !important, so they're left alone."""
    def fix_block(m):
        selector = re.split(r"[{};]", css[:m.start()])[-1]
        selector = re.sub(r"/\*.*?\*/", "", selector, flags=re.S).strip()
        if KEYFRAME_SEL.match(selector) or selector.startswith("@property"):
            return m.group(0)
        parts = m.group(2).split(";")
        out = []
        for p in parts:
            if ":" in p and "!important" not in p and p.strip():
                p = p.rstrip() + " !important"
            out.append(p)
        return m.group(1) + ";".join(out) + "}"
    return re.sub(r"(\{)([^{}]*)\}", fix_block, css)


DEV_ONLY = re.compile(r"[ \t]*// <dev-only>.*?// </dev-only>[ \t]*\n", re.S)
FORBIDDEN = ("__segfixDebug", "__segfixCmd", "new Function", "atob(", "eval(")


def public_js() -> str:
    """content.js without the developer-only testing code. Refuses to build
    if anything that can run code sent from outside is still in there."""
    js = DEV_ONLY.sub("", (SRC / "content.js").read_text())
    left = [w for w in FORBIDDEN if w in js]
    if left or "<dev-only>" in js:
        raise SystemExit(f"Developer-only code is still in the public build: {left}")
    return js


def manifest(target: str) -> dict:
    firefox = target == "firefox"
    safari = target == "safari"
    m = {
        "manifest_version": 3,
        # Display name only: NAME and the dist folder/zip names stay
        # "JazzPlusRedo" so existing paths and installers keep working.
        "name": "SEG+ Decrapifier",
        "version": VERSION,
        "description": (
            "Unofficial. A cleaner, smoother SEG+ player: no chat or clutter, "
            "skip commercials and halftime, highlight replays during breaks, "
            "From start / Live."
        ),
        # SEG+'s preview pictures for replays live on its video server.
        "host_permissions": MATCHES + [PREVIEW_HOST],
        # Safari (like Firefox) gets a non-persistent background page, not a
        # service worker: a page has a real DOM canvas to fall back on, and iOS
        # is more reliable at waking it up.
        "background": {"scripts": ["slate-bg.js"]} if (firefox or safari) else {"service_worker": "slate-bg.js"},
        "content_scripts": [
            {"matches": MATCHES, "css": ["style.css"], "run_at": "document_start"},
            {"matches": MATCHES, "js": ["slate-relay.js"], "run_at": "document_start"},
            {"matches": MATCHES, "js": ["extras.js"], "run_at": "document_idle", "world": "MAIN"},
        ],
    }
    # Toolbar button: a small menu (what's on, straight into a live game, open SEG+).
    m["icons"] = {"48": "icon-48.png", "96": "icon-96.png", "128": "icon-128.png", "256": "icon-256.png"}
    m["action"] = {"default_title": "SEG+ Decrapifier", "default_popup": "popup.html"}
    # Safari tints its toolbar icon itself, so it gets a plain one-colour shape.
    m["action"]["default_icon"] = "toolbar-icon.svg" if safari else {"48": "icon-48.png", "96": "icon-96.png"}
    if safari:
        # Fallback for Safari versions that ignore "world": "MAIN" in the
        # manifest: main-loader.js adds extras.js to the page as a script tag
        # if it isn't already running.
        m["content_scripts"].append({"matches": MATCHES, "js": ["main-loader.js"], "run_at": "document_idle"})
        m["web_accessible_resources"] = [{"resources": ["extras.js"], "matches": MATCHES}]
    if firefox:
        m["browser_specific_settings"] = {"gecko": {
            "id": "jazzplusredo@unofficial",
            "strict_min_version": "128.0",
            "data_collection_permissions": {"required": ["none"]},
        }}
    return m


def build(target: str) -> pathlib.Path:
    out = DIST / target
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    (out / "style.css").write_text(make_important((SRC / "content.css").read_text()))
    head = "window.__segfixQuiet = true;\n"
    files = ["slate-bg.js", "slate-relay.js", "popup.html", "popup.js", "toolbar-icon.svg",
             "icon-48.png", "icon-96.png", "icon-128.png", "icon-256.png"]
    if target == "safari":
        # Tells main-loader.js that extras.js is already running in the page.
        head += 'document.documentElement.setAttribute("data-segfix-main", "1");\n'
        files.append("main-loader.js")
    (out / "extras.js").write_text(head + public_js())
    for f in files:
        shutil.copy(SRC / f, out / f)
    (out / "manifest.json").write_text(json.dumps(manifest(target), indent=2) + "\n")
    return out


def zip_dir(folder: pathlib.Path, zip_path: pathlib.Path, inner: str = "") -> None:
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file():
                z.write(f, (inner + "/" if inner else "") + str(f.relative_to(folder)))


def main():
    DIST.mkdir(exist_ok=True)
    chrome = build("chrome")
    firefox = build("firefox")
    build("safari")
    # Chrome zip unzips to a folder you pick with "Load unpacked".
    zip_dir(chrome, DIST / "JazzPlusRedo-Chrome.zip", inner="JazzPlusRedo")
    # Firefox zip has the add-on files at the top level (the installer unzips it).
    zip_dir(firefox, DIST / "JazzPlusRedo-Firefox.zip")
    print(f"Built v{VERSION}: dist/chrome, dist/firefox, dist/safari and both zips")


if __name__ == "__main__":
    main()
