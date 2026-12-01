# Campaign 4: todo log

Status: open items from the last review (30 Nov 2026). Each item says where it is, what is inconsistent, and the suggested fix. Nothing here is fixed yet unless marked done. Keep the list up to date; move an item to "Done" with the commit when it is fixed.

## Inconsistencies found in the review

1. **Gallery pictures break the "no image files" rule.** `assets/gallery/*.png` are image files. The project rules (CLAUDE.md) say no image files. The live viewer draws its icons in the browser, so the PNGs are not needed. *Fix:* delete `assets/gallery/*.png` and make `make_inspector.py` skip the gallery (or keep it as text-only output). Decide with the author first.
2. **The asset schematic still describes 200-voxel assets and a Size menu.** `assets/schematic.md` section 1 and the Variants line mention 200 voxels and "the inspector's Size menu". The 200 variants were removed; the menu is now Quality (Low 10, High 20). *Fix:* edit those lines.
3. **The asset schematic and the rendering note describe the old cross-fade turn.** `assets/schematic.md` section 4 (and step 5 of section 3) say a turn is a one-second cross-fade between four facings. The page now spins continuously (90 degrees a second) and turns eased by 90 degrees. `research/campaign4-rendering.md` sections 4 and 9 say the same. *Fix:* rewrite both sections to match the page; mark the rendering note's four-facing plan as superseded.
4. **The pipeline run order is not written down.** The asset tools must run in this order: `asset_starter.py` (stamps versions), `workwear.py`, `asset_scale.py`, `make_inspector.py`, `make_viewer.py`. The `asset_starter.py` docstring only mentions `make_inspector.py`. *Fix:* add a "Build order" section to `assets/schematic.md` and correct the docstring. Consider one `tools/build_assets.py` that runs all five.
5. **"Level" means two things.** The game's levels (the gear game's chapters) and the asset levels on the Campaign 4 page (Level 1 The people, and so on) share the word. The campaign page calls asset kinds "levels". *Fix:* rename the asset groups (for example "groups" or "families") or make the page say "asset group" in the level headings. Decide with the author.
6. **Work-clothes placeholder names may clash later.** Job ids (`miner`, `baker`, `builder` and so on) are plain words that a future character or building might also want. *Fix:* when the custom versions come, use a prefix (`job-miner`) or check the id list first.
7. **Two versions of the Campaign 4 plan's questions are open.** The plan (section 9) and the book (section 11) have questions that have never been answered. *Fix:* start `convo/` for Campaign 4 (the rules say never compact; start a new version) and put the questions there.
8. **The town prototype is not on the index page.** `settled-valley.html` is linked only from `campaign4.html`. *Decide:* link it from the Campaign 4 page only (as now) or also from the index.
9. **PR #14 is not merged on GitHub, but `main` has been merged into the branch.** The user said "merge went done", which reads as merged; GitHub says open. *Fix:* confirm with the author which one is meant, and say which state is true before any "merged" claim (see the lessons file).
10. **The quality default is a guess.** The viewer starts on High when the browser reports at least six cores and a retina screen. It has not been measured on an iPad. *Fix:* test on an iPad and set the rule from the result.
11. **Frame rate on an iPad is unmeasured.** The viewer, the spin and the 20-voxel High quality have only been timed in headless Chromium. *Fix:* device test (the same open item as the gear game).
12. **Campaign 4 docs still name Settlers II as the reference, with GameFAQs unread.** The round-two notes say GameFAQs is behind a bot challenge and was not read. *Fix:* leave a note in the notes, or read it with the author's help. (Open, not wrong.)
13. **The Book 4 idea exists in two places.** `research/books-4-5.md` (the old "Supply Roads" idea) and `research/campaign4-book.md` (the choose-your-own-adventure book) both say "Book 4". *Fix:* decide whether the old idea is retired. The discussion is recorded in `research/book4-discussion.md`.
14. **Some links in the research notes point to outside pages that may move.** The Settlers and Anno notes cite news and review pages by URL. *Fix:* keep them as sources; re-check if a link is needed for a decision.

## Open design questions (not inconsistencies)

- Length of the campaign and the number of levels per campaign (plan section 9, question 1).
- Whether the book's battles are played or only read (book section 11, question 2).
- Whether the book's last knot closes the book or leaves a door open (book section 11, question 7).
- The drop-in stories for ages 6 to 8: when to start and how short (book notes, a later track).
- How much hands-on management the town has (plan section 9, question 9).

## Done

- [x] Index page links to Campaign 4 (header and settings). `index.html`, 30 Nov 2026.
- [x] Campaign 4 settings link back to the home page. `campaign4.html`, 30 Nov 2026.
- [x] Headless check of index, Campaign 4 and the viewer: no page errors, no horizontal scroll at 390 px wide.

## Campaign 4 levels (added 30 Nov 2026, after the first playable build)

15. **Hauling is abstracted.** The valley's production (trees, quarry, barns, mills, bakery, sawmill) runs from the stockpile; builders walk out and back, but no cart walks from building to building. This does not match the "watch them carry" pillar for the levels. *Fix:* give each production building a worker and a carrier path, or show the carriers on the level screen as the town prototype does. Decide with the author.
16. **Two rule files, not the project's named files.** The project rule says rules go in `js/sim.js` and `js/data.js`. The Campaign 4 rules are in `js/c4-sim.js` and `js/c4-data.js`. *Decide:* keep the new names (and update the project rule), or fold them into the named files.
17. **The valley is small on a phone.** The eight-by-eight grid fits the width of a phone portrait screen at about 0.7 zoom. *Fix:* a landscape-first layout, or a smaller grid for early levels.
18. **Pars are untested by a person.** The bot finishes in 10 to 150 seconds against pars of 120 to 480. *Fix:* a play-test by the author, then tune the pars.
19. **Two copies of the voxel drawing.** `js/town.js` and `js/c4-art.js` both hold the same models and baking (the second is a copy, with the bakery and sawmill added). *Fix:* move the shared drawing into one file once Campaign 4 settles.
20. **The Campaign 4 page is hand-written now.** `tools/make_viewer.py` no longer writes `campaign4.html`. Its level list comes from `js/c4-data.js`. *Note:* if the levels change, edit the data, not the page.
21. **Goals and story text are English only, and written by hand.** No review yet by the author.
22. **Not tested on an iPad or with a real touch.** The tap-to-build and the tray are tested in headless Chromium at 390 px only.
23. **Unclear word "level".** On the Campaign 4 page, "Level 1: The people" (in the asset viewer) and the campaign levels (1-1 and so on) both use the word. See item 5.

## Done in the play round (30 Nov 2026)

- [x] Two-finger pinch zoom and one-finger pan on the play screen; mouse wheel and + and − zoom too. Tested in the browser (pan moves the view; pinch zooms, with limits 0.6 to 3.5).
- [x] Tap to build on an empty square, with the building chosen in the tray (the building still needs its materials, delivered by builders).
- [x] Villagers: tap a villager, then a tree, rock or workplace to put them to work; tap the villager again, or press "Put down the work", to free them. Workplaces make things only while staffed. Tested: every level is finished in the page with villagers assigned through the same calls.
- [x] The play screen fits the valley between the two panels; the tray is one scrollable row.
- [x] Level 3-3 fixed: bread feeds one loaf per three villagers, so one bakery can keep up.

## Done in the 1 Dec round (design feedback on play)

- [x] Deselect button in the play panel (shows while a villager is picked; "Nobody selected.").
- [x] Workplaces are 2 x 2 (barn, farm, mill, bakery, sawmill, store); houses stay 1 x 1. Taps place the square under the cursor as its top-left.
- [x] Farm (2 x 2) grows grain while a farmer works it; level 1 starts with house and farm.
- [x] Store: a second stockpile, buildable in chapters 2 and 3. Haulers take buffered output to the nearest store.
- [x] Delivery takes time: every walk costs 0.6 s a cell (`WORK.walk`), for builders, haulers and workers.
- [x] Each workplace keeps a buffer of up to 3 items for a hauler to take away.
- [x] Idle villagers haul first, then help build. Builders build. A villager on a job stays on it.
- [x] Trees take three cuts and rocks two; each phase is a separate trip. Depleted trees and rocks stay gone for the level.
- [x] A worker who finishes a tree or rock looks for another one within four cells.
- [x] Villagers walk while they carry, and the builders show walking and hammering.
- [x] Balance bot (`tools/c4_check.js`) finishes every level; times 10 to 148 s against pars of 120 to 480 s.

## Still open from the 1 Dec feedback

- Trees are one model: multi-trunk and taller growth per phase, and regrowth from trunks later on.
- Crop choice on the farm (one crop for now: grain).
- Large 2 x 2 home (houses are 1 x 1).
- Bakery milk input (only flour for now; the goals are unchanged).
- Workers animate inside 2 x 2 buildings (only walking and hammering are drawn).
- Assigned workers carry less efficiently (not yet: assigned workers do not haul).
- Map variety: placement is seeded per level, not a new random map each time.
- Regrowth and depletion memory across levels (depletion lasts for one level only).
- The 2 x 2 buildings still draw with their 1 x 1 models (placeholder art).
- Pars need a person to play (the bot is far under them).
