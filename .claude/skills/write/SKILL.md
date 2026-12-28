---
name: write
description: Write for the Felix Gear Wars lore - a book, chapters, an epilogue, or fixes to a published book - together with the narration that goes with it (who says each line, voices, sound cues) and the tests that prove it all works on the Lore page. Use when asked to write, outline, rewrite, review or extend a lore book or chapter, to add an epilogue, or to get a book ready for voice recording. Built from research/lessons_opus.md.
---

# Write

Words, the narration that reads them, and the tests, in one pass. Every step below exists because a mistake was made without it
(the lesson numbers point into `research/lessons_opus.md`). Work in this order; don't skip ahead.

The tools: `tools/lore.py` (check, publish, voices, record, status, test) does each stage in one command. The workflow diagram is
`planning/schematics/lore-workflow.svg`. The `lore-chapter-pipeline` skill has the publishing rules; `headless-page-check` has the browser checks.

## 1. Find the newest plan (lesson 27)
Before writing a word, find out what has already been decided.
- `git log --format='%h %ad %s' --date=iso -- lore/books/<book>/` and the same for `research/`, `planning/`, `design/`: the newest file wins.
- Read `lore/books/<book>/outline-drafts/`, `research/book*.md`, `research/campaign*-book.md`, `planning/world/`, `lore/outline.md`, `lore/cast.md`.
- If two plans disagree, say so and ask which one stands. Don't pick quietly.

## 2. Outline first, and show it (lessons 28, 29)
Write an outline (in `outline-drafts/`) and show it to the author before any prose. An outline is cheap to change; ten chapters are not.
The outline must answer:
- **How is this book different from the others?** A table: shape, lead, problem, how it is solved, how the captains end, feeling, readers.
  If the answer is "the same, with new names", the plan is wrong (book 3's first version was).
- **The game link:** each chapter is one chapter of its game campaign, with that chapter's boss and new units
  (`node -e "require('./js/data.js'); ..."` for `F.CHAPTERS`, `F.B2_CHAPTERS`, `F.B3_CHAPTERS`, `F.b3Unlocked`).
- **Where is everyone,** chapter by chapter, for every named person, including who joins and who leaves and why (lessons 1, 24).
- **The route** in order, and **the time of day** of every chapter (lessons 2, 6).
- **Returning characters:** what each one learned last time, and their next step (lesson 3). Never re-run a finished arc.
- **Names said out loud:** no two names that sound alike, especially in the same chapter (lesson 5). Retired names go in `RETIRED` in `tools/lore_check.py`.
- **Open questions** for the author, with a recommendation each.

When it is approved, turn it into `bible.md`, `arc.md` (with the game table: `| n | story | game chapter and boss |`), and `beats.md`.
Write `reviews/plan-review.md`: the checks above, one table each.

## 3. Draft (narration-ready)
Write `drafts/chapter-NN-draft-1.md`. Lengths: book 1 about 450 to 1,300 words; book 2 700 to 1,400; book 3 900 to 2,000 (tight first); book 4 250 to 400 a page.
- **Book 4 is a choose-your-own-adventure** (one file per page, `# Page N: Title`, choices last under `## Choices`). The plan is
  `lore/books/book-4-the-newcomer/planning/tree.md`; every page has a **status**: blank, sketch, outline, draft, polished.
  - Change the story with the editing tool, never by hand in the page files: `python3 -I tools/lore_cyoa.py edit insert --after N
    --choice "..." --title "..." --plot "..."` (also `edit cull N --to M`, `edit retarget PAGE CHOICE NEW`, `edit status N draft`,
    `edit flags`). Each edit rewrites the tree, syncs the page files (text kept, choice lines from the tree) and raises creative flags.
  - Write the text in `drafts/chapter-NN-draft-3.md`, then raise the page's status. Polished means: reviewed, and every spoken line
    has a speaker (`lore.py voices 4`); add speaker fixes after publishing (the check refuses fixes for unpublished pages).
  - Check: `python3 -I tools/lore_cyoa.py pages --drafts` (pages against the tree), `lore_cyoa.py tree` (the audit, the map
    `planning/tree.html`, the flags), then `lore.py publish 4 "note"` and `lore.py test 4 --page`.
  - A page reached from several places must read right from each; an ending that can follow a young life or an old one gives no age.
    The reader is "you", never named or gendered; their own words go to `Narrator`. Lessons: `tools/cyoa/LESSONS.md`.
Write so the narrator gets it right:
- **"said Name" often** (lesson 25). Every clear "said Tobin" is a line voiced correctly. Pronoun tags ("she said") are the risky ones.
- **Straight quotes** for speech. Words in quotes that nobody says aloud (a thought, a quoted word) need a `Narrator` fix later.
- **Sound words alone in italics** become sound cues: `*Tick.*`, `*DING! DING!*`, `*Clap.*`, `*Clang.*`, `*Zzzzzzzzz-HONK.*`, `*Thud.*`,
  `*Crack.*`, `*Click.*`, `*Tap.*`, `*fizz*`, `*pff*`, `*squelch*` (list: `CUES` in `tools/voice_lib.py`). Inside a sentence they are read out.
- **Scene breaks** are a line with `---` (a longer pause; not shown as a paragraph).
- British spelling. First names only. No "nobody has ever" (lessons 8, 22: the formula crept into every book).
- An epilogue is chapter 11 with the heading `# Epilogue: Title` (step 6).

## 4. Review, then final draft
Read every chapter against the plan and the books on either side. Write `reviews/book-review.md` with two parts: **checked and fine**
(length, game link, the count of who is where, pronouns, plants paid off) and **fixed in draft 3** (a table: chapter, finding, lesson, fix).
Look hardest at:
- the joins between chapters (last paragraph of one, first of the next: time, place, hook) (lessons 6, 7);
- anyone who appears without arriving, or knows something they couldn't (lesson 24);
- small sums: counts, prizes, numbers that must add up (lesson 10);
- each fix you make: re-read it against the time of day and who is where (lesson 26).
Copy draft 1 to `chapter-NN-draft-3.md` and apply the fixes as exact replacements, each matching once (lesson 20).

## 5. Publish
`python3 -I tools/lore.py publish <book> "what changed and why"`. It runs the continuity check first and refuses on errors; fix the text,
never add an exception to the checker (lesson 30). It archives the old version and rebuilds the Lore page data.
Never edit `published/` by hand, except to mirror a tiny fix made in draft 3 right after a publish (lesson 19).

## 6. Epilogue, if needed (lessons 32 to 34)
If the game campaign does things the book never shows (waves, building, lanes after the story ends), add an epilogue rather than
rewriting a finished book. It shows what the game adds, in the story's own terms, and leads into the next book. Rules:
- chapter 11, `# Epilogue: Title`; the Lore page shows it as "Epilogue" and it never locks the next book;
- it agrees with the next book's first chapter;
- a door for the next book's reader may be left open (book 4's newcomer: no name, only "they").
Write `reviews/epilogue-review.md` (book, epilogue, the campaign it bridges to, what it leads into).

## 7. Narration (the audio that goes with the words)
- **Cast:** every speaking character has a voice in `tools/lore_voices.json` under the book (voice or blend, speed, pitch, pronoun,
  aliases). A character who returns keeps their voice from the earlier book (lesson 12). Two characters in one book never share a voice.
  If another agent is working on voices, edit only your book's lines, as small line edits.
- **Who says each line:** `python3 -I tools/lore.py voices <book>` lists the guesses. Read every one. Fix wrong ones in
  `lore/books/<book>/speakers.json` (chapter, then the first words of the quote; `Narrator` for quoted words nobody says) (lessons 13, 14).
  Run it again after fixing: fixes can change later guesses.
- **Accent:** `en-gb` for the British voices (lesson 11); names respelled in `PRONOUNCE` if Kokoro says them wrong.
- **Record a sample, not the book,** unless asked (lesson 18): `python3 -I tools/lore.py record <book> <chapter> --model <dir>`.
  Running the real model catches what reading the code misses (lesson 17). Kokoro setup: header of `tools/make_voice.py`.
- `python3 -I tools/lore.py status` says what is left to record.
- **A new recording replaces the old one.** Never copy old clips into an archive folder; git keeps the past (`audio/lore/history.md`).

## 8. Test
`python3 -I tools/lore.py test <book> --page` (`tools/write_check.py`). It must say **0 failed**. It checks:
- the continuity check (pronouns on cards and plans, retired names, unpublished drafts, stale speaker fixes);
- every quoted line has a speaker (none left to the narrator by mistake);
- the Lore page data matches the published version and chapters;
- every recording's timing file still fits its chapter;
- lengths, repeated formulas across the book, a game-table row for every chapter, whether there is an epilogue;
- with `--page`: every chapter loads in headless Chromium at phone width, with the right number of paragraphs and no errors.
Warnings are read and answered, not ignored. When you add a new check, prove it on old, broken text first (lesson 21).
Also run `node tools/balance_sim.js all 1` if `js/data.js` changed (story cards live there).

## 9. Follow everything that draws the story (lesson 31)
A change to a book can leave other files telling the old story. Check and update:
- the game's story cards and chapter titles (`F.STORIES`, `F.B2_STORIES`, `F.B3_STORIES`, `F.B3_CHAPTERS`, `F.B3_BOSS` in `js/data.js`);
- `lore/cast.md`, `lore/outline.md`;
- the world bible and map (`planning/world/world.json`, `world-data.js`), then `python3 tools/world_health.py` (and `--save` when agreed);
- the diagrams: `python3 tools/make_planning_schematics.py` (the `schematic-diagrams` skill; look at each SVG).

## 10. Finish
- `CHANGELOG.md` entry (and `F.version` with the `?v=` strings in `index.html` and `campaign3.html` if the game files changed).
- New lessons go in `research/lessons_opus.md`.
- Tell the author plainly: what is written and published, what the tests say, what is left to record, and any open questions.

## 11. Reader notes (the `fgw_notes` table)
- When the author asks about notes, they are usually from the last few hours. Work those first. Older notes should already be on a to-do list (`todo.md`); if one is not, add it there rather than working from the table.
- When a note is fully done, set its `status` to `done` in `fgw_notes` (project `twvqvutrcobedvuhnzxq`), by id. Leave partly done or not-done notes `open`, and name them in the reply.
- Book notes carry an item id such as `4-1`. Draft-mode notes show a star rating or "No rating".
