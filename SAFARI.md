# Safari port notes (Jeff's fork additions, Nov 20, 2026)

Built on top of upstream JazzPlusRedo (MIT): spoiler shield, hockey goal
markers on the seek bar, catch-up mode, "Utah games" other-games overlay,
break stat overlay, break highlight replay, per-team theming (Mammoth
mountain blue / salt white, Jazz purple / white), Liquid Glass panel restyle.

## Build the extension folder
    python3 build.py

Use dist/safari for Safari (not dist/chrome). It has the same files plus two
Safari-only differences:
- The background helper runs as a non-persistent background page instead of a
  service worker, so it can fall back to a normal canvas.
- main-loader.js adds extras.js to the page itself if Safari ignores
  "world": "MAIN" in the manifest.

## Install on iPad / iPhone (needs a Mac with Xcode)
1. Clone the repo on the Mac and run python3 build.py.
2. xcrun safari-web-extension-converter dist/safari --app-name "SEG Decrapifier"
   (one project with a Mac target and an iOS target; run the Mac one first)
3. In Xcode, select each target (app and extension), Signing & Capabilities,
   set Team to your personal (free) team. Change the bundle identifier if
   Xcode says it's taken.
4. Run to iPad (primary) and iPhone. First run on a device: Settings > General >
   VPN & Device Management, trust your developer certificate. Developer Mode
   has to be on (Settings > Privacy & Security).
5. On device: Settings > Safari > Extensions, enable it, and allow BOTH
   segplus.com and archive-seg-or.kiswe.com. The second one is where the
   preview pictures for commercial detection come from. Without it the
   extension still works but the accurate commercial skip is off.
6. Free provisioning certs expire every 7 days; re-run from Xcode to renew.

## Test on a game replay
- Chat hidden, quality menu present, commercials skipped.
- If commercial skip is off after about a minute of playback, slate detection
  failed. It now fails cleanly (nothing is saved, the other break sources take
  over, it retries every 2 minutes). Connect the device to the Mac and use
  Safari > Develop > [device] to inspect the extension's background page.

## Not tested yet (Dec 3, 2026)
The Safari build has only been built and syntax-checked on Linux. Nothing here
has run in Safari yet.

The Apple-native restyle (end of extension/content.css) was checked against
stand-in markup in headless Chrome only: Mammoth, Jazz and default themes, a
phone-sized screen, Reduce Transparency and Increase Contrast. Things to look
at first on the real site:
- The 96px line the overlays sit on (--ap-floor) assumes it clears SEG+'s
  control bar.
- Fullscreen has to be the page's own (their player's button), not Apple's
  native video player, or none of the overlays show. Turn off any extension
  that forces the native player on segplus.com.
- The control bar restyle (white progress bar, neutral scrim) changes values
  on selectors that target SEG+'s own markup.
