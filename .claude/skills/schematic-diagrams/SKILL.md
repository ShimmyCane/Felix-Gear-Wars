---
name: schematic-diagrams
description: Make or update a schematic diagram (an SVG in the Felix Gear Wars parchment style) of a campaign, a lore book, the world, or a pipeline. Use when asked for a diagram, schematic, flow, structure chart, map of chapters, or to refresh the diagrams in planning/schematics/.
---

# Schematic diagrams

Diagrams in this repo are generated, not drawn by hand. Each set has a generator script in `tools/`, a drawing library in `tools/schematic_lib.py`, and output in `planning/schematics/` (or `creative/schematics/` for the art and music pipelines).

## Steps

1. **Find the source of truth first.** Campaigns: `js/data.js` (`F.CHAPTERS`, `F.B2_CHAPTERS`, `F.B3_CHAPTERS`, `F.B2_LV`, `F.B3_LV`), read through Node. Lore books: `lore/books/<book>/arc.md` and `published/current/chapter-NN.md`. The world: `planning/world/world.json`. Never type a fact into a diagram that is not in one of these files.
2. **Add a function to the generator** (`tools/make_planning_schematics.py`, or a new generator in `tools/` for a new set). It builds a `Canvas` from `tools/schematic_lib.py` and returns the SVG text.
3. **Lay it out:**
   - Width 1100 for up to five columns of boxes, 1300 for more.
   - Column width: `(width - 60 - gaps) / columns`, so the last box stays inside the canvas.
   - Rows: box height plus about 34 px between rows. Arrows along each row, and a solid line down to the next row (`grid()` does this).
   - Bands (unlock notes, summaries) go below the last row, starting at its bottom plus about 30 px. Set `c.h` to that bottom plus about 60.
4. **Write the text short.** `Canvas.box()` wraps text to the box width. Keep titles under about 30 characters and sub-lines under about 120. Cut long text in the code, not in the picture.
5. **Look at it before saving.** Render each SVG with Playwright at its own size (set the viewport to the SVG's `viewBox`; full-page screenshots of SVG can time out). Check that no text runs past a box edge, no box passes the canvas edge, and nothing sits under the footer. Keep the PNG previews in the scratchpad, not in the repo.
6. **Run the generator** to write the files, then commit the generator and the SVGs together.
7. **Footer:** every diagram names its sources, the generator, and the date (`FOOT` in the generator).

## Style

- Fills by role (`FILL` in `schematic_lib.py`): `home` green for the early or home part, `open` sand for the middle, `gold` for an unlock or the key moment, `stone` for the late part, `water` for coast or sea, `red` for a warning.
- Arrows: solid ink means "in this order". Dashed red means feedback, a loop, or a cause that comes later.
- Red small text is a label (for example, "Act one" or "3 levels").

## Rules

- **Campaigns and books are different things.** The game has Campaigns 1 to 3; the lore has Books 1 to 3. Use the right word in every title.
- **Fictional names only.** Characters are first names from the books. No real people, places or families.
- **If a source is missing a detail, say so in the diagram** (a band or a footer note). Do not guess.
- **Text stays as text.** No raster images inside an SVG.

## Known gotchas

- SVG text does not wrap by itself. Use `wrap()` (already called by `box()`).
- `grid()` draws the row-to-row line. Pass `arrows=False` to turn all arrows off.
- A diagram set that reads a Node-run file (`js/data.js`) needs `node` on the PATH and must run from the repo root.

## Current sets

- `planning/schematics/campaign-1.svg`, `campaign-2.svg`, `campaign-3.svg`: the campaigns, from `js/data.js`.
- `planning/schematics/book-1.svg`, `book-2.svg`, `book-3.svg`: the lore books, from each book's `arc.md` and published chapter titles (book 3 shows each chapter's game boss).
- `planning/schematics/book-4-d.svg`: Book 4's chosen Option D as lanes (one lane per path, the knots as gold columns, branches under each campaign), from the ```paths and ```branches blocks of its outline (`book4_lanes()`).
- `planning/schematics/book-4-a.svg`, `book-4-b.svg`, `book-4-c.svg`: branch-and-knot maps of the three Book 4 outline drafts, drawn from the ```map block in each outline (`book4_map()`; format in `lore/books/book-4-the-newcomer/README.md`). Rows run top to bottom; knots are wide gold bars.
- `planning/schematics/lore-workflow.svg`: how a chapter goes from draft to the Lore page (before 0.18 and now, with `tools/lore.py`).
- `planning/schematics/art-pipeline.svg`, `music-pipeline.svg`: copied from `creative/schematics/` (made by `tools/make_assets.py`).
- `lore/books/book-2-the-gear-works/schematics/draft-1..5.svg`: the earlier book 2 outline drafts (made by `tools/make_schematics.py`).
