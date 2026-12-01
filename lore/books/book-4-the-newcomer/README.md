# Book 4: The Newcomer (written, published v001)

A choose-your-own-adventure book: one newcomer learns how the world of books 1 to 3 works, one choice at a time.
Decided so far: `research/book4-discussion.md` and `research/campaign4-book.md` (middle grade, branches that meet again at knots,
a small visible state, roles that teach being careful with what you have, Campaigns One to Four).

**Written** (1 December 2026): fifty pages in `drafts/` (draft 1, draft 3) and `published/current/` (chapter-01 to chapter-50, one
page each), with `bible.md`, `arc.md`, `speakers.json` and `reviews/`. Read it on the Lore page (lore.html#4-1).

**Chosen: Option D** (`outline-drafts/outline-d-one-life-many-trades.md`, diagram `planning/schematics/book-4-d.svg`): one life, many trades, a character sheet and alignment, fifty pages each ending in a choice, and a tracking plan (later) so the book grows where readers go. Built on A with the author's changes (1 December 2026).

The three directions it was chosen from, each with a branch-and-knot diagram:
- `outline-drafts/outline-a-the-long-life.md`: one life, from the Heart's first tick to the settled town (planning/schematics/book-4-a.svg)
- `outline-drafts/outline-b-four-lives.md`: four short lives, one in each campaign, linked by things left behind (book-4-b.svg)
- `outline-drafts/outline-c-the-town-desk.md`: the new keeper of the settled town, solving its problems through other people's memories (book-4-c.svg)

The diagrams are made from the `map` block in each outline by `tools/make_planning_schematics.py`.
Option D uses a ```pages block instead (`page | title | kind | target text (needs ...) {effects}; ...`), read by `tools/lore_cyoa.py` and drawn as a page tree by `book4_pages()`.
Map lines: `row | id | kind | label | targets` (kind: start, choice, scene, knot, end; a target starting with ~ is a dashed line:
a later return, a thing carried, or a choice to wait). `@act row | text` labels a row.
