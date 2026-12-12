# Book 4: planning (framework, version 2)

The whole book as a framework: every page written or planned, checked and drawn before the next pages are written.

| File | What it is | Made by |
|---|---|---|
| `targets.md` | The targets: roads, branches, endings, choices per page, the rubric | by hand (agreed with the author, 1 December 2026) |
| `roads.md` | The plot of each road: every trade's life through the four acts, its branches, traps and endings | by hand |
| `tree.md` | Every page: title, kind, status, one-line plot, choices with needs and effects | by hand (the source) |
| `cyoa_config.json` | The sheet (stats, skills, start), the axes, the targets, and the **eras** (the letters of road codes) | by hand |
| `book.json`, `analysis.json` | The tree and its numbers as JSON | `python3 -I tools/lore_cyoa.py tree` |
| `tree.html` | The interactive map: click a page, search, heat map, charts, endings, audit | the same command |
| `book-4-map.html` | Every page and every page turn in one map: hover a page to read it, click it for its road from the start, a note box per page (the Lore page's notes), and the checks (flags, dead ends, loops, routes between knots, the storyline review). Linked from the Lore page's settings | Rebuilt by `.github/workflows/book4-map.yml` on each push that changes the book, the plan or the map tools (also `python3 -I tools/make_book4_map.py` by hand) |
| `book-4-review.md` | The storyline review of all 522 pages against the plan and the text: 167 findings (break, promise, choppy, thin), the patterns to fix first, and what was checked by hand | Written by hand from `book-4-review.json` |
| `book-4-review.json` | The same findings as data (page, severity, issue, fix). The map reads it to show a flag on each page | Read by `tools/make_book4_map.py` |
| `report.md` | The numbers as a table | the same command |

**Version 8 (2 December 2026):**
| File | What it is |
|---|---|
| `todo.md` | The reader notes of 1 December and the work list for v8 |
| `v8-map.md` | What the diagram keeps and drops, the new stubs (197 to 215) and the timeline in months |
| `endings.md` | The 150-ending plan (75 happy and young, 37 suboptimal, 15 serious, 23 special) and the 102 new ending stubs |
| `endings-v8.json` | Those 102 stubs as data (the story editor loads them, unlinked) |
| `road-outlines.md` | Each of the ten roads written out act by act, with its forks, endings, crossings, and two side-branch outlines (reserved ids 340 and up; nothing wired yet) |
| `major-roads.md` | The ten major roads: three good, three neutral, three evil, one dancer, each with a dimension |
| `story-editor.html` | The map you can edit in the browser (move, add, delete, link, colour by road); `python3 -I tools/make_story_editor.py` rebuilds it from `tree.md`. Export JSON, then `python3 -I tools/cyoa/cyoa.py md story-map.json` gives a ```tree block for `tree.md` |
| `story-meta.json`, `report-v2.md` | **CYOA version 2** (the engine in `tools/cyoa/`): the road and ending bucket of every ending, and the sampled report of readers by bucket and road, with alignment checks. `python3 -I tools/lore_cyoa.py v2` runs it in seconds (version 1's full walk is `lore_cyoa.py tree`) |
| `schematics/book-4-roads.svg` (in `planning/schematics/`) | The ten roads by act, with side branches and endings by bucket. `python3 -I tools/make_roads_schematic.py` (no walk; reads tree.md and story-meta.json) |
| `../reading-copy/book-4-reading-copy.html` | Every page in one file, choices as links. `python3 -I tools/make_reading_copy.py` (run after publishing) |
| `branch-chart.md` and `schematics/book-4-branches.svg` | How branches work, the crossing counts between roads, and 13 proposed minor knots (shared stretches where roads meet). `python3 -I tools/make_branch_chart.py` |
| `lessons-learned.md` | What went wrong and what worked in versions 8 to 15, with the fixes and the process to keep |
| `diagrams/` | Copies of the Book 4 schematics (roads and branches as SVG and PNG, plus the older ones) with a README |
| `review-v17.md` | The review before polishing: what passes, the issues in order, and the suggested order of work |
| `../archive/` | Saved copies of the generated HTML pages (taste of the story, reading copy, story editor, roads, branches), shown in the Lore page's settings under Archive. `python3 -I tools/make_archive.py` |
| `review-passes.md`, `review-metrics.md`, `review-metrics.csv`, `review-tracker.csv` | The five review passes (age, completeness, writing, themes, joy), the numbers from `python3 -I tools/review_pass.py`, and a page-by-page tracker |
| `screenshots/` | Headless screenshots of the editor |

Diagrams: `planning/schematics/book-4-tree.svg` and `book-4-charts.svg` (`python3 tools/make_planning_schematics.py`, from the JSON).
**Road codes** name every road: letters for the eras of the life (A youth in the meadow, B the Heart leaves, C the Works years,
D the long road, E the new Keep, F the gate opens, G the Gate War, H the truce, I the settled valley, J the second voice), two digits
for each choice. A bare letter is an era slept through. Paste one into `tree.html`, or `python3 -I tools/cyoa/cyoa.py road planning/tree.md CODE --config planning/cyoa_config.json`.

The tools are portable: `tools/cyoa/` (README and LESSONS there).

Pages 1 to 50 are written and published (version 1, `outline-drafts/outline-d-one-life-many-trades.md` is its plan). In version 2
some of their choices go to new pages; when they are next published, each gets a small text edit to lead into its new roads.
