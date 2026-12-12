# Book 4: diagrams (saved 2 December 2026, version 15)

Copies of the schematics in `planning/schematics/` (the repo-root planning folder), kept here beside the plan they draw.

| File | Shows | Made by |
|---|---|---|
| `book-4-roads.svg` / `.png` | The ten major roads by act, side branches, and endings by bucket | `python3 -I tools/make_roads_schematic.py` |
| `book-4-branches.svg` / `.png` | How side branches work, how roads cross today, and the 13 proposed minor knots | `python3 -I tools/make_branch_chart.py` |
| `book-4-a.svg`, `-b`, `-c`, `-d` | The four outlines Option D was chosen from (D is the chosen one) | `python3 tools/make_planning_schematics.py` |
| `book-4-tree.svg`, `-status.svg`, `-charts.svg` | The 185-page framework of version 6 (old: they need the full walk, which is too slow now; use the roads and branches charts) | the same |

To refresh the copies: run the two tools, then `cp planning/schematics/book-4-*.svg lore/books/book-4-the-newcomer/planning/diagrams/`.
