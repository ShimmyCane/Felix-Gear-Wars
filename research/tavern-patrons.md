# Tavern patrons: seats, the full house, and people coming and going

Status: the drawing and its animations exist (`tools/c4_hires_chain.py`, `build_tavern`, shown in Asset viewer v2). The game does not drive them yet;
this note says how it will, so the rules and the art meet cleanly. Rules stay in `js/c4-sim.js` and `js/c4-data.js`; the art only reads state.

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

## The guest, as the sim should hold it (not built yet)

```
guest = { who, seat, state, t }
state: outside -> entering (walks to the door) -> walking_in (door to the seat) -> sitting_down
       -> eating | drinking | laughing (cycle, a beat each) -> merry (when the room is more than ~70% full: cheer)
       -> standing_up -> walking_out -> gone
```

- Arrival: a villager who wants a meal takes the nearest free seat or waits at the door (no seat, no entry; that is the capacity).
- Leaving: when the meal and the beer are finished, or the tavern closes in the evening. Seats free one at a time.
- The room mood comes from occupancy: under a third quiet, over two thirds merry. Merry lifts happiness a little (a number in `c4-data.js`).
- Hi-res rendering: the game builds the pose from `guests` (seat tags plus a walker per walking guest). Low-res keeps its simple drawing;
  the crowd can be shown there as a count over the door.

## Not decided yet

- Whether patrons are the same villagers that work elsewhere (their own clothes) or anonymous guests in a fixed palette (the art uses a fixed palette).
- Whether the tavern's capacity rises with its tier (the art says 8, 12, 16) or stays one number.
