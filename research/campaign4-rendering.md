# Campaign Four: rendering approach (sprite stacking on Canvas 2D, no 3D engine)

Status: research and a proposed approach, not built. Companion to `research/campaign4-plan.md` and `research/campaign4-book.md`.

Goal (from the user): a calm, peaceful builder for children. The player moves buildings around and watches the world grow: builders walk in, gather materials, and build the building up. The view is isometric and can turn 90° at a time, so it reads as 3-D. Creatures and people have their own animations, buildings "breathe" while the game runs, and the whole thing stays light on assets and computing. No Three.js: it is too heavy for this.

## 1. What the reference repo is

Source: [ShimmyCane/Paper-Airplanes-x-A-10-Warthog](https://github.com/ShimmyCane/Paper-Airplanes-x-A-10-Warthog), read at commit `2c23bfd` (shallow clone, read only). It is a TypeScript and Canvas 2D flight game, not a builder. Its own rules say: "No image files. Every object is a voxel model … drawn by sprite stacking (`src/voxel.ts`); the land and sky are painted per pixel in `src/render.ts`."

Relevant files: `src/voxel.ts` (voxel models, baking, stacking, cache), `src/render.ts` (the world, ground, LOD, lighting), `src/assets/models.ts` (the models), and `04 AI/lessons.md` (the performance notes).

## 2. What is valuable for us

**a. Sprite stacking is the 3-D trick, and it is light.** Each object is a small grid of voxels. It is baked once into horizontal slices, one small canvas per layer. Drawing is a loop over the slices from bottom to top, each offset a little, which reads as a solid 3-D object from any direction. (`voxel.ts`: `bake()`, `Voxels`, `Model`.)

**b. Slices make building progress free.** Because a stack is drawn bottom-up, a building under construction is just "draw the first k slices". Scaffold height, a wall going up, a roof going on: all are the same baked model, cut at a height. This is the best single idea for "watch them build it up".

**c. Finished stacks are cached.** `drawModelCached` keys a finished stack (model, tint, facing) and reuses it, with a capped size (`CACHE_MAX = 320`) and least-recently-used eviction. The notes say the cache halved a dense forest.

**d. Light baked in, tint cached by light key.** Shading is baked into each slice (top faces bright, sides darker, lower layers darker). A tint pass produces a new set only when the light changes, and the key is quantised so the cache survives a slow sun. For us, a daylight or season tint works the same way.

**e. Far things get cheaper.** Ground beyond a distance is painted every other pixel (`FAR_LOD`), and the brief notes a `halfGround` option for slow devices. Small or far objects are drawn as dots.

**f. Performance lessons worth keeping** (`04 AI/lessons.md`):
- Size the cache to the view; a cache smaller than the view makes near and far cells evict each other every frame.
- Reuse fixed-size canvases from a pool and cap new cache entries per frame. A cache that creates canvases every frame slowed normal play.
- A single frame's timing lies; the canvas defers its drawing. Time many frames and force a flush at the end.
- Profile both a stress case and normal play.
- Game time tied to frame time runs slow when frames are slow; cap the step.

**g. Measured cost (headless Chromium, not an iPad).** About 11 to 13 ms a frame for the flight scene. The iPad frame rate is **not verified** in the repo's own notes (headless was about 15 to 23 fps after a weather pass).

## 3. What not to take

- The per-pixel ray-cast ground. Good for a flight view over a huge map; for a builder, paint the ground as tiles instead (below).
- The flight, weapons and weather code. Not relevant.
- Any code copied as is. The repo's rule says to re-make ideas, and our project rule says the same.

## 4. Proposed approach for Campaign Four

**Projection.** A 2:1 isometric grid (tile shape is a diamond, twice as wide as tall). The world is stored on a square grid of cells. The camera turns in 90° steps: four facings. Each turn rotates the cell coordinates and the draw order; nothing is recomputed in 3-D.

**Objects (houses, mills, bakeries, trees, animals, people).** Each is a voxel model. Bake it once for each of the four facings (a 90° turn is a re-bake, not a rotation at run time). A model is a few hundred voxels at most. Stacks are cached by (model, facing, frame, tint).

**Animation, cheaply.**
- **Walk and work (people, animals):** 2 to 4 baked frames per facing (leg lift, arm swing, a bob). Frames are baked once and cycled by a timer. No per-frame voxel work.
- **Breathing (buildings):** either two baked frames (roof one voxel higher) or a cheap scale at draw time (`drawImage` at 101 to 103% height). The scale costs almost nothing and needs no extra bake; use it first.
- **Construction:** draw the first k slices of the building's stack, where k grows as materials arrive. Builders walk in, carry the materials (a sprite on the back, from the same baked person), and the stack grows.

**Ground.** Paint the terrain as tiles into an offscreen canvas per chunk (for example 8×8 tiles). Redraw a chunk only when its tiles change (a path laid, a field planted). The chunk canvas is then drawn in one call per frame. This is the main saving: the ground costs almost nothing per frame.

**Draw order.** Sort objects by their cell (x + y) for each facing, as classic isometric games do; within a cell, by height. Cached stacks are drawn in that order.

**Budget.** Estimate for a town of 60 buildings and 40 people (to be measured, not promised):
- A model of about 16×16×12 voxels with 16×16-pixel slices, at a few pixels per voxel on screen.
- About 1 KB per slice, about 12 KB per stack, four facings and 3 to 4 walk frames: a few MB of canvases. Check on an iPad before committing.
- Per-frame work: one chunk blit for the ground, one cached stack per visible object, plus frame-cycling for people.

**Pool and caps.** Reuse canvases from a pool, cap how many new stacks are baked per frame (spread the work over frames), and keep the cache sized to the visible area.

**Light and season.** One tint per season or time of day, applied the same way as the repo's tint cache (a new set of canvases only when the tint changes), not per frame.

## 5. Risks and checks

- **Pixel size on an iPad.** Stacks at 3 to 4 pixels per voxel can look soft on a retina screen. Test early (milestone M2 of the plan).
- **Re-baking on turn.** Four facings for every model is more memory than one. If it is too much, bake the front and side only and flip for the back, and check the look.
- **Animation read.** Two or three frames per walk may look stiff to a child. Watch it on the iPad before adding frames.
- **Sorting bugs.** Tall buildings and people walking between them need careful sort keys. Test with a stress scene.
- **Not measured yet.** No frame-rate number for this approach exists. The first prototype (one cell block, six buildings, twenty people) is the test.

## 6. Next step (if you want it)

A small prototype, not in the game yet:
1. One iso ground chunk, three buildings, four facings, a turn button.
2. One builder who walks in, picks up materials and grows a building one slice at a time.
3. Breathing (scale) on buildings and a two-frame walk on people.
4. Timing on the iPad (or a headless check with a note that it is not an iPad).

It stays in its own page so the existing game is not touched. Rules stay in `js/sim.js` and `js/data.js`; drawing stays in the drawing code.

## 7. Notes on the rules

- Our project rule is "No image files". Sprites here are baked in code from voxel models, like the reference repo does. Nothing is loaded from disk.
- Our project rule is "Web Audio only" for sound; nothing in this note changes that.
- The reference repo is public; this note uses ideas, not its code.

## 8. Prototype built (separate page)

Built as its own page, so the other campaigns do not load it: `settled-valley.html` with `js/town.js`. `index.html` is unchanged.

What it does now:
- An isometric 12×12 grid with a 2:1 projection and four 90° turns (buttons).
- Three voxel buildings (house, mill, barn), a stockpile crate, two builders, and trees. Each model is baked per facing into canvas layers, cached on first use.
- Tap a square to place the selected building. Builders walk to the stockpile, carry one wood or stone at a time, and bring it to the site. The building grows one layer at a time while they work.
- Finished buildings breathe (a 1.2% scale at draw time). Builders walk with a two-frame cycle and carry a stone when loaded.
- No image files. The page has no three.js.

Checked headless (Chromium, 1024×700 at 2× device pixels): no page errors; a house and a barn finished in about 60 seconds of game time; the view turns correctly; about 53 to 87 fps in headless, not on an iPad.

Open items found in the test:
- **No stone source.** The page starts with 6 stone, and the mill sites stalled when it ran out. A quarry (or a visible "waiting for stone" sign) is needed before the build is fun.
- **Tap on a tree** does nothing. That is correct, but a small "not here" flash would help a child.
- **Not measured on an iPad.** The layer cache is lazy, so memory grows with the number of distinct (model, facing, layer) combinations. Check it there.
- **Turn is instant.** A short animated turn would read better.

## 9. Turns, mining and work (prototype update)

- **Turn transition:** a 90° turn takes one second. The old view fades out while the new view fades in on a smooth curve. This is a cross-fade between two baked views, not a true rotation: during the second, you can see both views ghosting. A true continuous turn would need more baked angles (for example eight, at 45°) or a per-frame re-bake, and each costs memory and time. The GIF shows the cross-fade honestly.
- **Mining:** a rock outcrop next to the stockpile. A builder with no build job and too little stone walks to the rock, picks for two seconds (two pick frames), then carries one stone back to the crate.
- **Hammering:** a builder at a site hammers for 1.2 seconds per delivered load (two hammer frames), then the layer grows.
- **Carrying:** a stone on the back while walking with a stone, and wood or stone carried as the load.
- **Breathing:** every building breathes (a 1.2% scale), including sites under construction.
- **Capture:** `js/town.js` exposes `C4.setManual` and `C4.step` so the page can be driven frame by frame. The GIF (`research/campaign4-prototype-turn.gif`, 720×450, 4 seconds at 20 frames per second) was made from headless Chromium screenshots with ffmpeg.
