# Tavern patrons: seats, the full house, and people coming and going

Status: built. The drawing and its animations are in `tools/c4_hires_chain.py` (`build_tavern`, shown in Asset viewer v2). The rules are in `js/c4-data.js`
(`TAVERN`) and `js/c4-sim.js` (`barCapacity`, `barInfo`, `assignBarMeal`); the art only reads state (`js/c4-game.js` `barDrawInfo`, `js/c4-hires-art.js` `barOffs`).

## Two ways to see the same room

1. **The crowd (mass).** The tavern has a **capacity**: one per seat (tier 1 has 8 seats, tier 2 has 12, tier 3 has 16; `meta.capacity`).
   Seen from far away, or when many people come at once, the room is a fraction full and has a mood (quiet, busy, merry). The art shows it with
   the anims `seated` (a quiet evening), `service` (churn) and `merry` (every seat taken, tankards up, everyone cheering together).
2. **The individual.** Each guest is a person with a seat and a short life in the room. One guest can be followed from the door to the table and
   out again. A guest never takes a seat that someone has, so the two views always agree: the crowd is just the guests that are seated.

## What the art provides (so the game can drive any mix)

- `meta.seats`: `[{n, x, y, face}]`, the seat positions in voxels (80 across), `face` is +1 (looking toward +y) or -1. `meta.door`: `{x, y}`.
- Seated patrons: state tags `q<n>` (body and head), `q<n>l` (left arm), `q<n>r` (right arm and the tankard) for every seat n. A seat is empty
  when its three tags are hidden. Poses are offsets of those tags: `sit` (rest), `eat` (left arm to the mouth), `drink` (right arm and tankard
  lift), `cheer` (both arms up, body bobbing), `laugh` (body bobbing). Each seat has its own beat, so the room never moves in step.
- Walkers: tags `wA` (arriving) and `wB` (leaving), a standing patron that is slid along a route from the door to a seat (`route()` in the
  tool: down the yard, round the end of the table for a bench seat on the far side). Door: tag `door` (a leaf that slides aside) and `doorGlow`
  (the warm room behind it) are shown while someone passes.
- More than two people at once: the game draws the villager sprites it already has for walkers (they are separate actors); the two walker tags
  are only for the asset's own demo of comings and goings.

## The guest, as the sim holds it

Guests are anonymous: they are the villagers who walk in for a meal, and the art draws them in a fixed palette at the seats.

```
task barmeal: walk to the tavern -> sit (take the lowest free seat; the room may have filled on the way, then go away)
              -> stay D.TAVERN.stay seconds (eat and drink happened as they sat) -> stand and go
```

- **Capacity follows the tables.** A table seats four. The tavern starts with `baseTables` (2) and each stage adds `tablesPerStage` (1), so stage 1, 2, 3
  hold 8, 12, 16 guests. Guests on the way count against the room, so it is never over-booked (`barGuests(S, h).length >= barCapacity(h)`).
- **Stages.** The tavern can be upgraded like a production building (`upgrade`), and there is now an Upgrade button in the building panel for it
  and for the production buildings.
- **Mood.** From the seated count: quiet under a third, busy to 70%, merry from 70% (`D.TAVERN.merryAt`). A guest who leaves a merry room stays full
  `merryFull` seconds longer.
- **Drawing.** Low-res: a guest is inside while seated (not drawn). High-res (setting on, zoomed in): the seated guests are drawn at their seats
  by seat number, each on their own beat, cheering together when merry, and the door slides open when a guest is walking in within a few cells.
- The panel shows tables, seats taken and the mood.

## Still open

- Guests who are the villagers' own families, in their own clothes, instead of the fixed palette.
- A leaving walk (guests vanish from the seat and reappear walking home): today they are placed at the tavern when they get up.
