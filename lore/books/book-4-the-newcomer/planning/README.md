# Book 4: planning (framework, version 2)

The whole book as a framework: every page written or planned, checked and drawn before the next pages are written.

| File | What it is | Made by |
|---|---|---|
| `targets.md` | The targets: roads, branches, endings, choices per page, the rubric | by hand (agreed with the author, 1 December 2026) |
| `roads.md` | The plot of each road: every trade's life through the four acts, its branches, traps and endings | by hand |
| `tree.md` | Every page: title, kind, status, one-line plot, choices with needs and effects | by hand (the source) |
| `cyoa_config.json` | The sheet (stats, skills, start), the axes, the targets, for the tools | by hand |
| `book.json`, `analysis.json` | The tree and its numbers as JSON | `python3 -I tools/lore_cyoa.py tree` |
| `tree.html` | The interactive map: click a page, search, heat map, charts, endings, audit | the same command |
| `report.md` | The numbers as a table | the same command |

Diagrams: `planning/schematics/book-4-tree.svg` and `book-4-charts.svg` (`python3 tools/make_planning_schematics.py`, from the JSON).
The tools are portable: `tools/cyoa/` (README and LESSONS there).

Pages 1 to 50 are written and published (version 1, `outline-drafts/outline-d-one-life-many-trades.md` is its plan). In version 2
some of their choices go to new pages; when they are next published, each gets a small text edit to lead into its new roads.
