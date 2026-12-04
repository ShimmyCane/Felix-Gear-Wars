# How we revise a lore book (the playbook)

Drawn from Book 1 (`book-1-the-waking-heart/planning/lessons-learned.md`) and Book 2 (`book-2-the-gear-works/planning/lessons-learned.md`). Start every book's revision here.

## Before anything is read or written

1. **Ask the author what the book is for.** What it should teach, what it must set up for the next books, what it must preview (Book 2 previews Book 4's choices), and the target length. In Book 2 these arrived mid-pass and had to be sent to running agents.
2. **Write `planning/brief.md`** in the book's folder: audience, current length, targets per pass, the author's goals, the lessons below, the cross-book facts, the rules for agents, and the phase plan. Every new instruction from the author goes into the brief the same hour.
3. **Set targets once, per pass,** in `planning/review-config.json` (`targets` for the final, `by_dir` for each pass). Check with `python3 -I tools/review_book1.py --book N --dir <folder>` and `node tools/review_book1.js` (the two must match).

## The phases (agents do the work; the lead checks and commits between phases)

| Phase | What | Output |
|---|---|---|
| 1. Read | Spark notes on the live text (chapter by chapter, then the whole book) and a cross-book continuity check, in parallel | `spark-notes/book-N-spark-notes.md`, `spark-notes/cross-book-continuity.md` |
| 2. Bones | The decisions, the spine in one line, the antagonist, the stakes chain, the cast for the length, shared facts (a contract for parallel writers), a chapter plan, goals and previews tables, the hero's journey | `spark-notes/bones.md`, `spark-notes/<hero>-hero-journey.md` |
| 3. Short version | Parallel writers by chapter range, then one agent makes one voice, checks every seam, and picks the word spine | `revision-1/`, `word-schedule.json` |
| 4. Full scenes | An expansion plan, then parallel writers grow every scene past the final length | `revision-2/` |
| 5. Hard cut | Seams first, then scene by scene: every line must earn its place; a "cut but missed" list | `revision-3/` |
| 6. Flesh out | Grow back only what the cut showed was missing | `revision-4/` |
| 7. Reading passes | Three straight reads, each with one eye (story; lessons; sound read aloud), editing after each | `spark-notes/reading-passes.md` |
| 8. Polish | Line by line to the published format; a whole-book review as a child and as a parent reading aloud; clean up | `polished/`, `spark-notes/polish-review.md` |
| 9. Publish | Copy `polished/` to `drafts/chapter-NN-draft-3.md`; `python3 -I tools/lore.py publish N "note"` archives the old version and rebuilds the Lore page; fix `speakers.json`; check the page headless | `published/current/` |

Each pass is its own folder, so any earlier version can be gone back to. Writing is fluid: grow, cut hard, grow again, and read the whole book before every pass.

## Story rules that held in both books

- **Name the antagonist, their want and where the threat comes from in chapter 1,** and check every chapter moves toward or away from them.
- **The hero's want, flaw, wound, obstacle and change on one line each** before drafting. Show the flaw early, a real failure in the middle, the change on the page.
- **One scene, one want per chapter.** No two characters share a wound.
- **Every game mechanic is a story event** with a reason, never a tutorial line. When the author wants mechanics taught, the characters discover them.
- **Numbers must add up on the page** (Book 2's food sum). The sum is the lesson.
- **Pay off every plant; cut every plant that is not paid off.** A hand-off note from each writer lists what the others must plant or echo.
- **Choose the word spine after the short draft,** from words the text already uses. Gloss at most eight words.
- **Vary chapter endings on purpose.** At most one or two far-off hooks, and a repeated device (Book 2's ledger line) only where it changes something.
- **"very" is a signal, never a target.** A person judges each use.
- **Match the canon of the other books** (`lore/books/OVERARCHING.md`), and propose fixes to it rather than contradict it.

## Working rules

- **Agents write only the files their task names,** in the book's `planning/` folder; they never edit `published/`, the bible, the arc, other books or the tools, and never commit.
- **Give each pass a "must keep" and a "must cut" list.** In Book 2 every pass came in over its target because agents kept beats they judged necessary.
- **Commit after every phase and every hand-back** (the stop hook enforces it), with in-progress snapshots labelled as such.
- **If an agent stops on a usage limit,** its files are saved: resume it with a message rather than starting a new one.
- **Publishing text without recording** leaves the old narration playing under the new text on the Lore page (by design of `tools/make_lore.py`). Say so to the author, and list the voices and speaker fixes the next recording needs.
- **Public repo:** first names only; no photos, school or location details.
