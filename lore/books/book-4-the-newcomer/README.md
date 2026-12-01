# Book 4: the newcomer (outline stage)

A choose-your-own-adventure book: one newcomer learns how the world of books 1 to 3 works, one choice at a time.
Decided so far: `research/book4-discussion.md` and `research/campaign4-book.md` (middle grade, branches that meet again at knots,
a small visible state, roles that teach being careful with what you have, Campaigns One to Four).

**Chosen: Option D** (`outline-drafts/outline-d-one-life-many-trades.md`, diagram `planning/schematics/book-4-d.svg`): one life, many trades, a character sheet and alignment, ten paths that reach the end and twenty branches, and a tracking plan so the book grows where readers go. Built on A with the author's changes (1 December 2026).

The three directions it was chosen from, each with a branch-and-knot diagram:
- `outline-drafts/outline-a-the-long-life.md`: one life, from the Heart's first tick to the settled town (planning/schematics/book-4-a.svg)
- `outline-drafts/outline-b-four-lives.md`: four short lives, one in each campaign, linked by things left behind (book-4-b.svg)
- `outline-drafts/outline-c-the-town-desk.md`: the new keeper of the settled town, solving its problems through other people's memories (book-4-c.svg)

The diagrams are made from the `map` block in each outline by `tools/make_planning_schematics.py`.
Option D uses two other blocks: ```paths (`id | name | alignment | campaign one | two | three | four | ending`) and ```branches (`path | campaign 1-4 | exit, loop, or reinvent Pn | label`), drawn as lanes by `book4_lanes()`.
Map lines: `row | id | kind | label | targets` (kind: start, choice, scene, knot, end; a target starting with ~ is a dashed line:
a later return, a thing carried, or a choice to wait). `@act row | text` labels a row.
