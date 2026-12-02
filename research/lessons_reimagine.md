# Lessons: reimagining the Campaign 4 art (2026-12)

What the 4x redraw of every Campaign 4 building, the trees, rock, animals and villagers, the atmosphere and the staffing taught. Companion to
`.claude/skills/reimagine-asset/SKILL.md` (the method) and `research/reimagine-queue.md` (what was done, in which batch).

## How the work was run

- **Batches of five, in a fixed loop**: draw, check it yourself in headless Chromium, publish one self-contained review page, stop, write back after "Approve",
  then the next batch. Six batches covered about thirty buildings; the user approved each in one word. Keeping the loop identical made approvals cheap.
- **Late in the work the user dropped the loop** ("no more batches, no more artifacts, just build them all and merge"). When the user has approved a whole kind
  of work and the look is settled, stop asking: build the rest, check it yourself, merge. Keep reviewing only what is new in kind.
- **Keep a queue file** (`research/reimagine-queue.md`) updated after every write-back. It survived a context reset when the transcript did not.
- **Read the old design first.** Every building already had a prompt, a layout and moving parts in `tools/make_building_art.py`; the redraw follows them, and the
  expanded prompt is written next to the original.
- **Ask when a drawing implies a rule.** A farm of sixteen plots, tiers, and "staffed properly" are rules. Footprints and tiers are in `js/c4-data.js` and
  `js/c4-sim.js`; draw first, ask, then change, then re-run `node tools/c4_check.js` against main's table.

## Drawing at 40 voxels to the cell

- **Voxels are kept per tag**: parts of one tag overwrite each other, different tags may share a voxel, the later part wins. Overlapping poses silently lost
  voxels until the page and the game both kept one voxel per tag.
- **Turning and growing things are pose tags** (`sail0..5`, `gear0..3`, `wheel0..5`, `arm0..3`, `bees0..3`, glow `A/B/C`, smoke ages), hidden below the ground
  unless the frame shows them. The viewer cannot rotate a tag. A state tag not named in a frame is hidden for you.
- **Colour names are strict.** An unknown name used to render blue; `col()` now raises. Add every new colour to `PAL` (and watch for names that already exist:
  a duplicate `ROLE` key in `js/c4-art.js` silently wins).
- **Contrast beats detail.** Cream on cream, loaves on wood, white sails on a pale sky, blue cloth on blue water all vanish. Check each against its background.
- **Look from above.** A top board hides what is under it (put loaves on top); a tall pole on the front corner hides the building; a bed of wheat taller than
  it is wide looks wrong; keep carts and hoists out of the sail plane.
- **Face the right way.** People and animals face +y. A worker at a machine behind them needs a half turn (`face=-1` in `tools/c4_hires_staff.py`); put the
  lit and busy side on +y.
- **A deck crosses the water.** The first bridge ran along the river. Draw a crossing across the thing it crosses.
- **Roofs hide interiors.** An open front under a big roof hides a loom or a hearth from the default angle; draw the working thing in the yard, or open the roof.
- **Scale everything to the villager** (about 22 voxels tall). The user's first note on the farm was density: figures as tall as a cell were too big.
- **Women work every trade; pregnancy stays subtle** (a small bump, a flared dress, trade hats). Guests in the tavern are anonymous. Both were user corrections.
- **Pastoral pace**: animations run at 0.4 of the drawn rate from the sim clock, skip frames at 4x and 8x, and follow the sim's state where there is one (farm beds,
  tavern seats). Do not add your own clock.

## Skins and rigs

- A different body or gait is its own rig (deer, boar, cow, sheep, dog, chicken); the same body in other clothes is a skin (villagers by role and sex).
  Say how you sorted them. Do not stretch one animal into another.
- A role with no wardrobe entry falls back to plain clothes. When the work reached the butcher, chandler, shepherd, weaver and barkeep, the table in
  `js/c4-art.js` had no entry for them. Check every `role:` in `js/c4-data.js` against `ROLE` and `HAT_OF`.

## Tiers, staff and rules

- **Production buildings (`every`) get three tiers** (capacity or a second worker per stage); one-off buildings (school, keep, market, trading post, bridge,
  homes below cottage) get one. Draw each tier on the one before it, with the same footprint.
- **Two kinds of "worker"**: a production building makes something; a *post* (`post: true`: school, keep, market, tavern) has no production but its effect
  runs only while someone is on it. `needsWorker(def)` in `js/c4-sim.js` is the one test; every place that asked `every || farm` now asks it.
- **Staff in the picture are for review only.** In the game the sim's villagers walk to the building and work, drawn as villagers, so a drawn worker would
  stand beside the real one. The staff are state tags (`s1_`, `s2_`...) used by a `staff` animation; `write_game_data` strips them.
- **Making a rule bind has a cost**: the same 9 levels stayed unfinished, but two levels ended with fewer people for the bot. Say so.

## Reviewing

- **One self-contained HTML page per round**, published as a single file. The multi-file viewer artifact stopped opening; the single-file bundle (`--bundle`) never did.
- **Screenshot every tier and several frames** and look at them. Set a sensible zoom per group (`zoom` in the group table) or the thing is cropped.
- In the page the hash is read **once at load**: open a fresh page for each screenshot, or drive it with `C4.set({...})`.

## Writing it into the game

- `--lowres --game`, then `python3 tools/make_building_art.py`; a building with no entry in `make_building_art.py` (sheepfold, weaver were missing) gets no low-res
  replacement until you add a stub design, a `BUILDINGS` tuple and a `DETAIL` entry.
- **Hi-res sprites bake asynchronously**: the first `C4HI.sprite` call returns null and the low-res is drawn. Small things (trees, rock, crate, caravan) are in
  `SMALL` and bake at once. A test must call twice with a wait between.
- **Things that are not buildings need a hook** in `js/c4-game.js`: the rock and the trees, the stockpile crate, rubble (2x2 only), the caravan.
- Every write-back: version line in `VERSIONS` and in `campaign4.html`, `node tools/c4_check.js` identical to main, the sprites bake, the page loads with the
  setting on and off with no errors.
- **Atmosphere is drawing only** (`js/c4-atmos.js`): clouds and their ground shadows, bird flocks, sun-following shadows with High-resolution buildings.
  Everything follows `S.t`; shadows come from the abstract sun's position and vanish at night; clouds fade as you zoom in; one Settings toggle.
- The moving market caravan needed only the market's position added to the sim's caravan record (it affects no rule).

## Mistakes worth not repeating

- `open(p, 'w').write(open(p).read().replace(...))` **truncates the file before it reads it**. It emptied `campaign4.html` once and a balance check "passed"
  because it never reads the page. Read first, then write; use `sed -i` for one-line edits.
- A local `var birds = []` inside a factory shadowed the function `birds` (hoisting) and broke the draw call.
- Regex clean-ups of `if False else None` inside loops produced an IndentationError; edit by hand.
- `git add -A` during a conflicted merge stages the conflict markers. Regenerate generated files, then grep for `<<<<<<<` before committing.
- After a squash merge the old branch has diverged history. Restart the branch from main; if a push is rejected, `git merge -s ours FETCH_HEAD` and push normally
  (a force-push was refused). Conflicts in `js/c4-data.js` come from other work on main: keep their fields and add yours.
- Test harnesses cost more time than the art: levels are named like `'4-1'`, the map centre is about (31, 32), a placed building is a site until built, and
  `C4GAME.focus` is relative to the screen. `C4GAME.centreOn(x, y, zoom)` and stepping `C4SIM.step(S, 0.05)` in a loop are what worked.
- The summary of a long job lies by omission: write the queue and the lessons as you go, not at the end.
