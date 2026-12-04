# Safari port notes (Jeff's fork additions, Nov 20, 2026)

Built on top of upstream JazzPlusRedo (MIT): spoiler shield, hockey goal
markers on the seek bar, catch-up mode, "Utah games" other-games overlay,
break stat overlay, break highlight replay, per-team theming (Mammoth
mountain blue / salt white, Jazz purple / white), Liquid Glass panel restyle.

## Build the extension folder
Run build.py (chrome target). Output is the extension folder: manifest.json,
extras.js, slate-bg.js, slate-relay.js, style.css.

## Install on iPad / iPhone (needs a Mac)
1. Get the built extension folder onto the Mac.
2. xcrun safari-web-extension-converter <extension-folder>
3. Open the Xcode project, set signing team to your personal (free) team.
4. Run to iPad (primary) and iPhone.
5. On device: Settings > Safari > Extensions, enable it, allow on segplus.com.
6. Free provisioning certs expire every 7 days; re-run from Xcode to renew.

Caveat: slate detection (auto commercial skip) uses OffscreenCanvas +
createImageBitmap in the background script; Safari support there is the one
uncertain piece. Core features should work regardless.
