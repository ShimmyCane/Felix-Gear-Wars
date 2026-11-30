# The living world

The world is a set of things that change a little with each chapter and each new piece of art or music.

- `world.json`: the bible. Regions, factions, viewpoints, creatures, motivations (each with its beats per chapter) and events (with causes). Keep ids stable.
- `world-data.js`: the map timeline (armies, enemies, portals, fog, battles). The health check reads it.
- `health-report.md`: made by `python3 tools/world_health.py`. It scores the world: coverage (is everything in the story?), plays out (does each motivation move through time?), consequence (do events have causes, and does everything get touched?), map agreement (does the map match the bible?), and changes since the last snapshot.
- `history/`: dated snapshots of the bible. Run `python3 tools/world_health.py --save` when a change is agreed, so the next report can show what changed.
- `events.md`: the event options (refugees, allied companies, quarrels, resource-rich regions, setbacks).

Run the check after any change to the bible or the map: `python3 tools/world_health.py`.
