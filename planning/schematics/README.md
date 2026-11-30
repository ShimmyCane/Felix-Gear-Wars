# Schematics

Diagrams of the campaigns, the lore books, and the pipelines. Made by the generators in `tools/` (see the `schematic-diagrams` skill in `.claude/skills/`).

- `campaign-1.svg`, `campaign-2.svg`, `campaign-3.svg`: the three campaigns and their unlock rules, from `js/data.js`.
- `book-1.svg`, `book-2.svg`, `book-3.svg`: the three lore books. Book 3 is a swimlane of the three roads and the Horde, by chapter.
- `art-pipeline.svg`, `music-pipeline.svg`: how art and music assets are made, from the world bible.

Rebuild after a change: `python3 tools/make_planning_schematics.py` (and `python3 tools/make_assets.py` first if the pipeline diagrams changed).
