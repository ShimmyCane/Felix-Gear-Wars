# tools/cyoa: plan, map and audit a choose-your-own-adventure

Portable: copy this folder into any repo. Python 3.8+, no packages; the HTML page needs no server or libraries (works from `file://`).
Read `LESSONS.md` before you start a book.

| File | What it does |
|---|---|
| `cyoa_lib.py` | The engine: load a plan (markdown or JSON), the reader's sheet (needs and effects), walk every road, the wording rubric, simulate readers, audit, lay out the map, write the analysis |
| `cyoa_html.py` | Writes one HTML page from `book.json` and `analysis.json`: the tree (click, search, heat map, zoom), charts, endings, audit |
| `cyoa.py` | The command line (below) |

## Version 2 (2 December 2026)
Version 1 walks every road, which is exact but too slow once a book has many knots. **Version 2** adds roads, alignment and ending
buckets, and checks them by **sampling readers** (a few seconds): `python3 -I cyoa.py v2 PLAN.md --config CONFIG.json`. The config gets
`"version": 2`, `roads`, `buckets`, `ending_target` and `meta` (a sidecar of page id to road and bucket); see `cyoa_v2.py`. Version 1's
commands and plan format are unchanged. Book 4: `python3 -I tools/lore_cyoa.py v2` writes `planning/report-v2.md`.

## Commands
```
python3 -I cyoa.py new mybook.md                                       # a starter plan and config
python3 -I cyoa.py build mybook.md --config mybook_config.json --out dir   # book.json, analysis.json, tree.html, report.md
python3 -I cyoa.py audit mybook.md --config mybook_config.json         # exit 1 on failures (use it in tests or CI)
python3 -I cyoa.py sim   mybook.md --readers 20000                     # quick: where readers end up, for tuning wording
python3 -I cyoa.py json  mybook.md book.json  /  md book.json          # convert between the markdown plan and JSON
python3 -I cyoa.py html  book.json analysis.json tree.html             # only the page, from the JSON files
```

## The plan (markdown)
A fenced block (```tree) with one page per line: `id | title | kind | status | plot | choices`.
- **id:** a number, never reused or renumbered (recordings, links and tracking hang on it).
- **kind:** `start`, `page`, `knot` (a place where roads meet again), `end:life`, `end:early`, `end:trap`, `end:small` (any `end:` name works).
- **status:** `written` or `stub` (a title, plot and choices; the text comes later).
- **choices:** `target text (needs ...) {effects}`, separated by `;`.
  - needs: `skill 2`, `good 1` (axes from the config), `item:map`; `and` binds tighter than `or`: `ledger 1 and coins 5 or forge 3`.
  - effects: `skill+1`, `coins-2`, `evil+1`, `item:map`; a bare word such as `trap` is a tag (a setback marker) and changes nothing.

The short form `id | title | kind | choices` also loads (status written, no plot).

## The config (JSON)
`stats`, `skills`, `start` (the sheet on page 1), `cap` (the most any number can reach), `axes` (words like `good`/`evil` mapped to one
sheet key and a direction), `full_endings` (kinds that count as finishing; every reader at a knot should have one open or a road that
goes on), `targets` (choices per page, endings and kinds, the longest road, the length of a full life, the cap on any one ending's share,
when a decision is dull, when a trap is too obvious), `pulls` (the rubric: name, weight, regular expression), `momentum`.

## What the audit checks
- **Fails:** a choice to a missing page; an ending with choices; a choice page with fewer than two choices; no start; a page nobody can
  reach; a choice nobody can ever take (its needs are never met).
- **Warns:** readers who reach a knot with no full ending and no road on; a decision one choice wins by more than the `favourite` share;
  a trap that looks too obvious; an ending above the `max_share`; a road longer than `longest`; too few or too many endings.
- **Counts:** pages (written, stubs), choices per page, endings by kind, every road a reader can walk, their lengths, sheets explored.

## The rubric
A choice scores 1, plus each pull its wording shows (once each): curiosity 1.0, reward 0.8, danger 0.7, doing right 0.8, staying safe
0.5; at a knot, +`momentum` for a road that goes on. Readers are predicted to pick the open choices in proportion to their scores.
It is a guess from wording, not a fact: when real readers are tracked, use their choices instead.

## Using it from another tool
```python
import cyoa_lib as L
book = L.load('tree.md', config='config.json')
a = L.audit(book)                      # dict: fail, warn, info, roads, lens, prob, dist, kinds, longest, endings, ...
pos = L.layout(book)                   # {page: {col, row, stage, knot_column}}
visits, picks, ends = L.simulate(book, 5000)
L.save(book, 'book.json'); L.save_analysis(book, a, 'analysis.json')
```
Felix Gear Wars uses it through `tools/lore_cyoa.py tree` (book 4) and `tools/make_planning_schematics.py` (the SVG diagrams read the same JSON).

## Road codes
Every road has a name made of letters and numbers: `A03020202B04C010301D02EF10G01H07I0102`.
- **Letters are eras** of the reader's life, in order (the config's `periods`: a letter, a name, and the pages that open the era; other
  pages take the latest era of the pages that lead to them). With no periods, each act and each knot is a letter.
- **Two digits follow for each choice made in that era:** the choice's place on its page (01, 02, ...). A busy era has several pairs
  (`C010301`: three choices); **a bare letter is an era slept through** (`D02EF10`: nothing chosen in era E).
- **A code decodes to exactly one road** from the start page (`cyoa.py road`, or paste it into tree.html). Keep it true as the book grows:
  add new choices at the end of a page, never reorder them, and never move a page to an earlier era (the audit warns if a choice goes
  back in time).
- `cyoa.py roads` lists typical codes per ending from simulated readers; `cyoa.py eras` lists the pages in each era; the report and the
  endings table in tree.html show a typical road for each ending.
- Uses: a reader's road at the end of the book (to share, or to compare with a friend), the tracking table (one code per reading
  instead of one row per choice), a bug report ("on road A0201C03 page 64 says the wrong thing"), and tests (a code that must keep
  reaching the same ending).

## Status and editing
Every page has a **status**: `blank` (other pages lead here; it does not exist yet), `sketch` (a few sentences), `outline` (beginning,
middle, resolution and hook), `draft` (written in full), `polished` (ready for audio). A choice to a number with no line makes a blank
page; the audit counts roads that end there as unfinished. The map can colour the tree by status (`Colour by status`), borders show it
too, and the charts count pages by status.

Edit the tree with commands, not by hand; each one rewrites the plan, runs a quick check, and records **creative flags** (what a writer
must look at because of the edit) in `flags.json` beside the plan:
```
python3 -I cyoa.py insert tree.md --config cfg.json --after 51 --choice "Follow the smoke" --title "The Smoke" --plot "..." [--choices "9 Call out; 6 Hide"]
python3 -I cyoa.py cull tree.md 135 --to 38 --config cfg.json      # the number goes into the config's "retired" list
python3 -I cyoa.py retarget tree.md 5 2 56                          # page 5, choice 2, now to page 56
python3 -I cyoa.py status tree.md 52 draft
python3 -I cyoa.py flags tree.md   /   done tree.md 3
```
New pages get the next free number; retired numbers are refused. In a repo, wrap these so the page files follow the tree (Felix Gear
Wars: `tools/lore_cyoa.py edit ...` then `sync`).

## Reading through the map
`tree.html` has **Read as a reader**: choose your starting stats (or **Randomize slightly**, up or down by the config's `start_jitter`),
begin at page 1, and read through the map. Each choice applies its effects to your sheet; only the choices your sheet allows are shown
(a checkbox shows the others, greyed, with what they need). Beside your sheet is what simulated readers have when they reach the same
page: the average and the usual range (10th to 90th percentile). Simulated readers start with jittered stats too, so the ranges show
real variety. Your road code builds as you go; **Back one step** and **Start again** do what they say.

## Characters, items and balance
- **Character creation:** `start_points` (Book 4: 10) spent on the stats, each 0 to `start_max` (5). The reader makes a character on
  page 1; simulated readers build their own (an even spread, a focused one with some stats at 0, or a random one); the audit walks from
  each of `audit_starts` (Book 4: even, fighter, scholar, rogue) in parallel and merges the results.
- **Things carried:** `item:x` gives one, `lose:x` takes it away (spent, broken, stolen). `item_bonus` lets a thing count towards a need
  (`{"spear": {"spear": 1}}`: a spear in your pack is one more point of spear).
- **Balance targets** (`targets`): `points_per_choice` (net stat and skill points per ordinary choice; Book 4: 1 to 2, losses count
  against), `item_share` (how often a choice gives a thing), `end_stats` (the six stats added up at the end of a life, for the readers who
  build most). The audit reports each, and warns about any gate that almost no reader who gets there can pass.
