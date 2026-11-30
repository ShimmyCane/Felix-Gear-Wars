# Campaign 3: the squad map (design draft, not built yet)

Inspired by **Ground Control** (2000): real-time 3D squads, drop ships, and squads that gain experience.

Campaign 3 changes from a lane game to a small, real-time tactics game. Rules will live in `js/sim.js` and `js/data.js` when built.

## The idea in one paragraph
One map, seen from above, with strategic positions (bridges, hills, farms, a gate). You choose your squads before the battle,
the way a drop ship loads its squads. The battle runs in real time on a tick, and every unit moves at its own rigid speed, with
its own vision. You cannot build or merge, and you cannot make endless units. Squads that survive gain experience and promote.

## Core rules (proposed)
- **Map:** starts as one screen. Later campaigns (or sub-levels) can pan across four screens. Grid-free, but drawn on a faint grid
  so the position of each unit is easy to read.
- **Terrain:** rivers (fords slow, bridges speed), bluffs (high ground gives vision and range), forests and woods (block vision,
  give cover), buildings and cities (cover, and they can burn), farms (food, and they can be taken), mud (slows).
- **Time:** a fixed tick (for example, four ticks a second). Each unit moves a set distance per tick, so the speed is rigid and
  the player plans around it.
- **Vision and fog of war:** each unit sees a set radius, blocked by woods and buildings. The map is dark until seen.
- **Squads:** a squad has a type (infantry, archers, cavalry, engineers, artillery), a loadout (armament), and a number of members.
  The player picks the squads and their loadouts before each battle, from a limited budget.
- **Orders:** move, hold, attack, flank (move to a side), fall back, and ambush (hold in cover until an enemy passes).
- **AI squads:** each enemy squad has an approach: aggressive (charges), cautious (holds ground), flanking (goes round), and
  scouting (looks for the weak point). The AI reacts to what it can see.
- **Experience:** a squad that survives gains experience (kills, distance held, objectives taken). At set levels it promotes:
  better accuracy, damage, speed, or vision, and a new option in its loadout.
- **Carry-over:** squads that survive a battle carry into the next battle in the sequence, with their experience. Squads that are
  lost come back only when the campaign refreshes (for example, a new reinforcement wave).
- **Sequence:** a campaign is a chain of connected battles (see `research/tactics/chapters-8.md`). The campaign has 15 levels,
  each with sub-levels (smaller skirmishes that feed the next level).

## What it is not
- Not a builder. No buildings you place, no endless units, no resources to grind.
- Not big armies. A typical battle is a handful of squads on each side.

## Decisions to make
1. How many squads a player brings (for example, 4 to 6), and the budget that limits the choice.
2. How long one battle lasts (for example, 3 to 6 minutes of game time).
3. Whether the four-screen map is a later campaign or a single unlock.
4. The exact promotion ladder (levels, and what each one unlocks).
5. Whether the enemy also gets experience, and how it shows.
6. Camera: fixed overhead, or a tilted view with height (the bluffs need height to read).

## Link to the story
The eight book 3 chapters are the eight battles of the Horde's land (see `research/tactics/chapters-8.md`). The 15 levels
of the campaign are these eight battles, each with sub-levels: the approaches, the fights, and the held positions.
