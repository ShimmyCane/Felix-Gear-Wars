---
name: reimagine-asset
description: Reimagine one or more Felix Gear Wars assets at four times the resolution (40 voxels to the cell). Reads the asset's prompt, expands it, draws it in detail with tiers and animations, shows it for review, and once approved writes back a 10-voxel version that replaces the old low-res one, plus the hi-res data the game shows when zoomed right in. Use when asked to reimagine, redraw, upgrade, make hi-res or rescale an asset by name (farm, mill, bakery, a tree, a villager, an animal, a rock ...), or to scale the visual density of assets.
argument-hint: <asset names, e.g. "farm mill bakery" or "trees rock villagers deer rabbit">
---

# Reimagine asset

`/reimagine-asset farm mill bakery` (any asset names). Do the assets one group at a time; report at the end.

The machinery is in `tools/make_c4_hires.py` (builders, the registry, `--lowres`, `--game`), `tools/c4_hires_lib.py` (Spec, Raster, shapes), `tools/c4_hires_creatures.py` (trees, rock, deer, rabbit, villagers: the small things),
`tools/c4_hires_page.py` + `.html` (the review page), `js/c4-hires-art.js` (the game's hi-res renderer) and `js/c4-hires-data.js` (generated).
Read `tools/make_c4_hires.py` first: `build_farm`, `build_windmill` and `build_bakery` are the worked examples, `REGISTRY` is where an asset is listed.

## 1. Find the asset and its prompt

- Resolve each name to a game id (`REGISTRY`, `ALIASES`; buildings are in `assets/specs/campaign4-buildings.json`, animals in
  `assets/specs/campaign4-items.json`, people and trees in `js/c4-art.js`). Unknown name: stop and ask what it is. Do not invent a game rule.
- Read its `prompt`, `design` (layout, outdoors, moving parts) and animation plan. Read how the game uses it (`b.stage` 1 to 3 for production
  buildings, the plots of a farm, the pose of a villager) so the tiers and animations match something the game can show.

## 2. Expand the prompt

Write the expanded prompt next to the original in `PROMPTS` in `tools/make_c4_hires.py`: materials and colours, proportions, what is on each
face, the yard and props, what is added at each tier (each tier keeps the footprint and adds to the one before), what moves. Original
art only: our own names, drawn in code, no living artist's style, no image files.

## 3. Draw it at 40 voxels to the cell

Write a builder (`build_<asset>(tier)` returning a `Spec`) and add it to `REGISTRY`, `DISPLAY`, `TIER_NAMES`, `GAME_ANIMS`.

- Size: 80 across for a two-by-two building, 40 for one cell. Things that are small in the world are small here: a villager is about 22
  voxels tall, a tree about 24 to 30 (this is the "half size" rule: the old figures were as tall as a cell). Height up to about 100.
- The +y face is the lit one. Put doors, sails, glow and signs on +y.
- Use `Raster` for round, patterned or textured things (stone courses, shingles, bricks, lattice) and `sp.box/ell/disc` for big flats. Give the
  masonry three tones and mortar lines; ground with grass tufts and pebbles. Keep colours apart: cream on cream and bread on wood vanish.
- Animations slide a tag by whole voxels per frame. The viewer cannot turn a tag, so turning things are poses (`sail0` .. `sail5`) and
  growing or glowing things are **state tags** (hidden below the ground unless a frame shows them). `Spec.anim(name, frames, fps, text, fn)`.
  Give every asset `idle` and its working animation, and name the animation the game plays in `GAME_ANIMS`.
- **Pace.** The game feels pastoral. Draw animations at a rate that looks right in the viewer, and let the game slow them: `js/c4-hires-art.js` plays
  them at `PACE` (0.4) of the drawn rate at normal speed, from the sim clock (`S.t`, so pause stops them and 8x speeds them up), and at 4x and 8x it skips
  frames (`stride`) so the art is not redrawn more often than it needs to be. Do not add a faster clock of your own. Things that follow the game's work
  (a farm's crops, a tavern's guests) are not looped animations at all: they are poses taken from the sim's state, changing only when the state does.
  The farm: each plot is four beds and every change (sown, low green, tall green, ripe, cut) sweeps across them one bed after another (`FARM_SWEEP`).
- Lessons already paid for: parts of one tag overwrite each other but different tags may share a voxel (the page and the game keep one voxel
  per tag; the later part wins); a top board hides what is under it when seen from above (put loaves on top); keep hoists and carts out of
  the sail plane; a bed of wheat taller than it is wide looks wrong, keep crops low; do not stand a tall pole on the corner nearest the camera.

## Families: skins and rigs

There will be many trees, animals and villagers. Before drawing, sort the names you were given into **rigs** (one drawing and one set of
animations) and **skins** (the same rig in other colours or with parts switched on and off). Say how you sorted them in the review.

| Kind | Treat as | Example |
|---|---|---|
| Same body, same moves, other clothes or colours | **skins of one rig** | villagers by role, sex and child (one man, one woman, one child model; the role picks the colours, apron, hat and tool); sheep and goats; brown, white and spotted cows |
| Same plan, different outline | **one rig family, a builder for each shape** with a shared animation set | trees: round, pine, birch, bush all have `idle`, `sway`, `shake` |
| A different body or gait | **its own rig**, its own animations | deer (graze, bound), boar (charge, root), cow (graze, chew), sheep (graze, huddle), dog (trot, sit, wag), chicken (peck, flap, scratch), rabbit (hop) |

- A rig is one builder in `tools/c4_hires_creatures.py` (`build_deer`, `build_rabbit`). Two animals may share a helper (a four-legged body)
  but not a drawing: do not stretch a deer into a cow. A skin is a parameter of the builder (`build_person(role, sex, kid)`, `build_tree(kind)`),
  and in the game the skin is a colour table resolved when the sprite is drawn (see `slotColours` in `js/c4-hires-art.js`), so a new skin costs
  no new data.
- Name assets `<rig>` or `<rig>-<skin>` (`deer`, `cow`, `cow-spotted`, `tree-pine`, `villager-baker`). Register each rig in `REGISTRY` and the
  review page group it belongs to in `PAGE_GROUPS`; list a rig's skins as the variants of its group.
- Every rig gets `idle` and the animations its game behaviour needs; name them the way the game will ask for them (`work`, `walk`, `flee`).
- Low-res: a skin is generated from its rig. A rig that comes out under about six boxes at half size keeps its old low-res model (see rabbit).
- Do the whole family in one pass so the sizes agree: a villager about 25 voxels tall, a deer about 20 at the shoulder, a cow bigger than a deer,
  a dog smaller, a chicken about 8. Check them side by side on the review page.

## 4. Check it, then show it and STOP

1. `python3 tools/make_c4_hires.py <names>` (builds specs in `assets/hires/`, the prompts file, and `assets/viewer/index.html`).
2. Look at it in headless Chromium (the `headless-page-check` skill): open `assets/viewer/index.html#b=<id>&tier=<n>&anim=<name>&play=0`,
   screenshot every tier and several frames of every animation, and read the pictures. No page errors. Fix what looks wrong.
3. For a review that you send on its own, make a self-contained page with only this round's assets: `python3 tools/make_c4_hires.py --bundle assets/viewer/review-<name>.html --groups <tab keys> --title "..."`, and publish that single file (it needs nothing else). The full viewer, `assets/viewer/index.html` with its `assets/viewer/data/*.js` (one file per asset, loaded when the asset is called, so the page stays small) as an artifact (call the artifacts `guide` first; publish from the file; republish the same slug when
   you change it) and give the user the link. **Wait for approval.** Do not write anything back to the game before it.

## 5. After approval: write it back

1. `python3 tools/make_c4_hires.py <names> --lowres --game`
   - `--lowres` makes the 10-voxel version by 4x4x4 downsampling (thin parts count more, colours are named from the palette) into
     `assets/specs/campaign4-lowres.json`; then `python3 tools/make_building_art.py` swaps those boxes in for the old low-res ones.
     Things that are already tiny at 10 voxels (villagers) keep their own 10-voxel model and are drawn at the new scale instead.
   - `--game` writes `js/c4-hires-data.js`, loaded only when the setting **High-resolution buildings** is on. It is shown when the player is
     zoomed to 0.9 or more, and the zoom limit rises from 1 to 3 while the setting is on (`js/c4-game.js`, `HI_ZOOM`, `HI_MAX_ZOOM`).
2. Look at the game with `GW`-style headless driving (`C4GAME.startLevel`, `focus`, `setZoom`): the low-res at normal zoom, the hi-res zoomed in,
   with the setting on and off, no page errors. `node tools/c4_check.js` still has to give the same table (art never changes rules).
3. Add a line to `VERSIONS` in `js/c4-data.js` and the version in `campaign4.html`; mention new files in `SKILLS_SCHEMATIC.md`.
4. Rules are not art: if the new drawing implies a rule (a farm with sixteen plots, a building tier), say so and ask. Do not change `js/c4-sim.js`.
5. Commit on the working branch, push, open or update the draft PR.

- **Footprints and tiers are rules.** A building's footprint (`size`, `w`, `h`) and what a tier adds (room in a home, a table in the tavern) are in `js/c4-data.js` and `js/c4-sim.js`. Draw first and ask; change them only when the user agrees, then check `node tools/c4_check.js` against `main`'s table.

## 6. Report

Name each asset, its tiers and animations, the files changed, the review link, and anything left for a decision.
