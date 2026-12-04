# Parked ideas

Not built. Kept here so they aren't lost.

## SEG+ home page
- Hide the "Welcome to SEG+" support chat bubble and the cookie settings pill.
- A "Tonight" strip at the top: the live or next Mammoth and Jazz game, one tap into the player.
- Dark home page to match the player.

## Highlights
- Big hits and great saves: ESPN stamps every hit (about 35 a game) and every save (about 50) but marks none as notable, so there is nothing to pick them by.

## Devices
- iPad and iPhone install (iOS target in Xcode, Developer Mode, allow segplus.com and archive-seg-or.kiswe.com, turn off any extension that forces Apple's native player on segplus.com).

## Known gaps (not built)
- Safari recordings: commercial breaks come from play-by-play estimates, not the exact slate detection used elsewhere. The slate reader only recognises the DASH (.mpd) address and Safari plays the HLS (.m3u8) one. Teaching it the HLS address would make skipping exact on recordings.
- content.css has grown by appended override blocks (Apple pass, glass tiers, cards, chooser). It works, but the same selectors are restated several times. Worth folding into one pass per component.
- Timing offsets are one measurement each: 8.7s on a live stream, 1.8s on a Safari recording.

## Jazz broadcasts
- The Jazz broadcast's score bug sits bottom left (the Mammoth one is top left). The pinned Score bug and Stats overlays are switched off on Jazz games until that position is measured and three-digit scores are fitted. Needs a straight-on photo or screenshot of a Jazz game with the whole picture in view.

## Salt Lake City Stars, and naming the modes by sport
- The Stars (G League) are on SEG+ too. Treat their games like Jazz games.
- Rename the two behaviours "basketball mode" and "hockey mode" instead of tying them to the Jazz and the Mammoth, so the Stars (and anything else SEG+ adds) pick the right one by sport.
- To check first: whether ESPN carries play-by-play for G League games. Highlights, stats and timing all come from that feed, so without it a Stars game would get the player features (skip, start chooser) but no highlights or stats.
- The toolbar menu and "Utah tonight" only list the Mammoth and the Jazz today.
