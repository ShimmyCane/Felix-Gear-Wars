---
name: headless-page-check
description: Check a page of the Felix Gear Wars repo in a headless browser before calling it done - page errors, the content that should show, layout at phone width, and the game driven through its test hooks. Use after changing any HTML, CSS or JS page (index.html, campaign3.html, lore.html, planning/world/world-map.html) or any SVG diagram, and before saying a page works.
---

# Headless page check

A page is not done until a browser has loaded it. Run this check after each change.

## Setup

- Use Playwright with the pre-installed Chromium: `require('playwright')` works from any directory; call `chromium.launch()` with no options. Do not run `playwright install`.
- Put scripts in the scratchpad, not the repo. Run them with `NODE_PATH=$(npm root -g) node <script>`.
- Open pages with `file://` URLs. The repo has no server.

## The checks

1. **No page errors.** Listen for `pageerror` and print every error. An empty list is the pass.
2. **The right content shows.** Count or read the elements the change is about (for example, the chapter cards, the `h2` headings, the audio element's `src`).
3. **Phone width.** Use a 390 by 844 viewport. Check there is no horizontal scroll: `document.documentElement.scrollWidth <= window.innerWidth`.
4. **Behaviour.** Drive the page through its hooks rather than pixel clicks where possible:
   - Game: `GW.test.showStory(globalThis.FGW.b3Config(ch, lv, {}))`, then click `#storyPlay`, then `GW.test.screen()` should be `'play'`. `GW.test.cfg()` and `GW.test.sim()` report state.
   - World map: `window.WM.go(month)` jumps to a month.
   - Lore page: set `localStorage` before load to open locked books; use `#book-chapter` hashes.
5. **Look at it.** Take a screenshot and read the PNG. For a SVG, set the viewport to the SVG's `viewBox` size first. Use `deviceScaleFactor: 2` for a picture a person will see, and 1 for one only you check.
6. **Storage.** Set and read `localStorage` inside try/catch in the page if the test needs it; a test may run where storage is blocked.

## Gotchas found in this repo

- A page's global is `globalThis.FGW` (not `F`) inside `page.evaluate`.
- `page.fill` on a range input does not fire `input`; call `dispatchEvent('input')` after it.
- A `load` before a setting is saved shows the old state. Save the setting, then reload.
- Clicking a button that is `hidden` fails silently in some checks; check visibility first.
- A test snapshot file must sort after the real one when the tool picks the latest by name.

## Report

Say what was checked, the page errors (or none), and anything not checked (for example, a real phone or a real browser's audio). Never say "it works" for something that was only read in code.
