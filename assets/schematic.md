# Assets: schematic

Status: how every asset in the game is described, drawn and animated. It is written as a prompt: you (or the children) describe a thing in plain words, and the description becomes a spec. Nothing here is an image file. Every asset is a set of small coloured blocks (voxels) that the game draws in code.

- The starter set and each asset's animations: `assets/ASSETS.md` (generated).
- The inspector: `assets/inspector.html` (generated). Open it in a browser; it runs from a file.
- The specs: `assets/specs/*.json` (one per asset).
- Authoring: `tools/asset_starter.py` writes the starter specs. `tools/make_inspector.py` builds the inspector and `ASSETS.md`.

## 1. What an asset is

An asset is a small model that sits on **one cell** of the ground.

- **Footprint:** 10 × 10 voxels by default. An asset can have any footprint (`footprint` in its file): the viewer fits it to one cell, so a 20-voxel or 200-voxel bunny is the same bunny at a finer resolution. Above 24 voxels the viewer draws it at 24 (the grid is grouped into blocks), so a spin costs about the same at any size; a still picture is always cheap.
- **Variants:** `tools/asset_scale.py` writes each asset at 20 and 200 voxels into `assets/variants/`. The inspector's Size menu switches between them.
- **Height:** up to 12 voxels. A person is about 11, a house about 9, a tree about 11.
- **Coordinates:** `x` goes across (0 to 9), `y` goes from front to back, `z` goes up (0 is the ground).
- **Front:** at facing 0, the front is the low-`y` side (toward the top of the footprint). Each 90° turn moves the front one quarter round.

## 2. The prompt (fill this in for a new asset)

Copy this block into a new file or a note. The children can draw first, then fill it in with you.

```
Name:            (one or two words: "Bunny", "Lumberjack")
Kind:            worker | villager | soldier | archer | animal | plant | building | item | projectile
What it is:      (one sentence, in your words)
Shape:           (the big pieces, first: a round body, a box house, a tall tree)
Parts:           (each piece: what it is, its colour, where it sits)
                   e.g. "head: a ball, cream, on top of the body"
Tags:            (the groups that move together: body, head, armL, armR, legL, legR, tool, pack ...)
Moves:           (the animations it uses: idle, walk, run, chop ... see section 5)
Speed:           walk ___ , run ___ (cells a second)
When hit:        (what happens)
When attacked:   (what it does)
When it dies:    (how it falls, and whether it stays down)
When it flees:   (how it runs away)
When it shoots:  (what leaves it, and which way)
When it stores:  (how it picks up and puts down things)
```

### Example: a bunny, written the way a child might say it

```
Name:       Bunny
Kind:       animal
What it is: A small white bunny that hops.
Shape:      A round body, a round head, two long ears, a short tail.
Parts:      body: a white ball in the middle
            head: a white ball at the front, a little higher
            ears: two tall white boxes on top of the head, pink inside
            legs: two small white feet at the front and two at the back
            tail: a little pink ball at the back
Tags:       body, head, ears, legA, legB, tail
Moves:      idle (ears twitch), hop (crouch, spring, land), flee (hop fast), hit, die
Speed:      walk 1.0, run 2.2
When hit:   jumps back and the ears go flat.
When dies:  rolls onto its back and stays still.
When flees: hops fast and far.
```

## 3. How I turn a drawing into a spec

1. **Parts.** Each piece becomes a box (`box`: corners, far corner not included) or a ball (`ell`: centre and radii). Colours become `#rrggbb`.
2. **Tags.** Every part gets one tag. Parts that move together share a tag. A human uses `legL legR body head armL armR`; the tool in a hand uses `tool`; a pack on the back uses `pack`.
3. **Moves.** Each animation says how far each tag moves, one `[dx, dy, dz]` per frame (whole voxels). Animations from the library (section 5) are reused where they fit; a new movement is written as new offsets.
4. **Checks.** The generator checks that every box fits the footprint and that each animation has the right number of frames.
5. **Look.** Run the generator, open the inspector, and look at it from all four facings.

A drawing becomes a spec in a few minutes. The more exact the child's words about *which part moves*, the better it animates.

## 4. Viewing angles

- The camera is fixed. An asset can face one of four ways: facing 0, 1, 2 or 3. Each step is a quarter turn.
- Each facing is baked once and cached, so a turn costs nothing after the first time.
- A turn in the game (and in the inspector) is a **one-second cross-fade** between the old view and the new view. The inspector and the game both show it. It is not a continuous 3-D rotation: during the cross-fade you see both views ghosting. A smoother turn would need more baked angles (for example, eight at 45°), which costs more memory.
- When a moving asset walks, it turns to face where it walks. The game picks the facing whose front points most nearly the way it moves.

## 5. The animation library

Animations are shared. Each one moves some tags by whole voxels, frame by frame. `loop: yes` repeats; `loop: no` plays once and stays on its last frame (or returns to idle, unless it is `die`).

| Animation | Frames | Loops | Tags it moves | What it looks like |
|---|---|---|---|---|
| `idle` | 2 | yes | body, head | Stands and breathes: the body rises a little. |
| `walk` | 4 | yes | legL, legR, armL, armR, body, head, pack, tool | Legs swing forward and back, arms swing the other way, body bobs. |
| `run` | 4 | yes | legL, legR, armL, armR, body, head, pack, tool | Longer strides, arms pump, body rises and falls. |
| `carry` | 4 | yes | legL, legR, armL, armR (held forward), body, head, pack, tool | Walks holding a load in front. |
| `inspect` | 4 | yes | armR, tool, head | Lifts the tool, looks at it, lowers it. |
| `chop` | 4 | yes | armR, tool, body | Axe up over the head, down into the target, back. |
| `hammer` | 2 | yes | armR, tool | Taps down twice. |
| `mine` | 2 | yes | armR, tool | Pick swings up and down into rock. |
| `stock` | 3 | no | armL, armR, body | Bends to pick up a load or put it down. |
| `draw` | 4 | no | armR (string), armL and bow (bow arm) | Bow arm reaches forward; string arm pulls back to the chin. |
| `shoot` | 3 | no | armR, armL, bow | Lets go: the string arm snaps forward. An arrow leaves in the facing direction. |
| `hit` | 3 | no | body, head, armL, armR, tool | Staggers back one step; the asset flashes white. |
| `attack` | 4 | no | armR, tool, body, shield | Sword arm winds up, strikes forward, recovers. |
| `die` | 4 | no | body, head, armL, armR, tool, pack | Falls over and stays down. |
| `flee` | 4 | yes | like `run`, with the head up | Runs away fast. |

Animals and things use their own short lists (see `ASSETS.md`): a boar has `walk run flee attack hit die`; a bunny has `idle hop flee hit die`; a tree has `idle shake`; a mill has `idle work`.

## 6. Tags, parts and what they do

| Tag | Used by | Meaning |
|---|---|---|
| `body`, `head` | everything | the main body and head |
| `legL`, `legR` | people | the two legs, swing in walks |
| `armL`, `armR` | people | the two arms; `armR` is the hand with the tool |
| `tool` | people with a tool | follows `armR` (axe, pick, sword, cane, basket) |
| `bow` | archer | follows `armL` (the bow) |
| `shield` | soldier | follows `armL` |
| `pack` | people who carry things on the back | a quiver, a sack, a load |
| `legA`, `legB` | boar, bunny | the two pairs of legs for animals |
| `ears`, `tail` | bunny | ears twitch, tail sways |
| `trunk`, `crown` | tree | the trunk stays, the crown sways and shakes |
| `sails` | mill | the sails sway (a simple stand-in for turning) |

## 7. The starter set

Fifteen assets, listed in `ASSETS.md`:

- **People:** lumberjack (axe, carries logs), man (carries, stores, hammers), woman (carries a basket), older adult (grey hair, walking stick), child (smaller), archer (bow, shoots arrows), soldier (sword and shield, attacks).
- **Animals:** wild boar (charges, runs away), bunny (hops, flees).
- **Things:** tree (shakes when chopped), mill (turns its sails when it works), storage pile (crates and planks), log, plank (lumber), arrow.

The woodyard scene in the inspector chains them: the lumberjack chops the tree, carries three logs to the mill, the mill makes two planks from each log, and the man carries the planks to the storage pile.

## 8. Timing

- **Frames a second** is how fast an animation's frames change. A chop at 6 frames a second takes four frames to finish one swing cycle (about 0.7 s).
- **Game speed** (the Speed slider) scales all animation time and movement together.
- **Timed actions** in the woodyard (for example, the mill's 2 seconds per log) are set in the scene script, not in the asset.

## 9. What the system does not do (yet)

- **No bending.** Limbs move as whole blocks: they slide, they do not rotate. A shoulder swing is a slide up and down.
- **Four facings only.** Each facing is a quarter turn, not a smooth turn.
- **Whole voxels.** Movement is in steps of one voxel (about 1/10 of a cell). Very small movement is not possible.
- **Flat arrows.** An arrow flies along the ground; it does not arc.
- **No sound.** Sound effects follow the repo rule (Web Audio, synthesised).
- **No real physics.** Falls and hits are fixed animations, not forces.

## 10. Rules for the assets (the project rules, restated)

- No image files. Every asset is voxels drawn in code.
- Original characters and names. Drawn by the family, and interpreted here.
- First names only, if any. No personal details in the spec text.
- The drawing stays separate from the rules. An asset's speed and its tags are data; the game's rules come from `js/` and the scene scripts.

## 11. Test worlds, made for each asset

`tools/make_inspector.py` writes test worlds from each asset's own animations, grouped by asset in the Test world menu:

- **Standing still:** idle (and inspect, where the asset has it).
- **Free movement:** walks a square, turns at each corner, and runs a leg if it can run.
- **Fighting or working:** shoots (draw, shoot, the other runs off), attacks (runs in, strikes, the other is hit), or works on something (chop, hammer, mine, stock).
- **Falling:** is hit, falls, and stays down (where the asset has `die`).
- **Visiting:** a partner (a default for each asset, e.g. a child for a bunny) comes up, looks, and walks away.

Each world has captions, and it plays again after a few seconds. The partner for each asset is in `PARTNERS` in the generator.

## 12. Quality: low and high (no middle tier)

- **Low** uses each asset's own file: 10 voxels across one cell. This is the default on most devices.
- **High** uses the 20-voxel variant of every asset (`assets/variants/<id>@20.json`, made by `tools/asset_scale.py`), so the same asset is drawn with twice the detail everywhere.
- The Quality menu in the inspector switches between them. A device that can draw more (at least six processor cores and a retina screen) starts on High. This is a guess, not a measurement; change the menu to override.
- Above 24 voxels the viewer groups the voxels into blocks (see section 2), so the largest drawing is still cheap.
- Work clothes: see `assets/workwear.md`. Every job currently has a low-quality placeholder.

## 13. Focus and blur

- The Focus menu keeps a square of cells sharp at the centre of the world: 5 × 5, 7 × 7 (the default) or 9 × 9. Off makes everything sharp.
- Beyond that, things blur in steps. Each step is a bit softer and further out: the first step is half-resolution, then 0.3 and 0.18 of the sprite. The steps are every 1.5 cells beyond the sharp square (`BLUR_SCALES` and `blurLevelAt` in the template).
- The ground runs five cells past the world and fades into the background beyond the sharp square, so the edge of the world does not look cut off.
- Blur is a drawing effect only; it never changes the rules, the animation, or the timing.
