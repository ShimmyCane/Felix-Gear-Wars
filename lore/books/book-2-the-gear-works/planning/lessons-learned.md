# Book 2: lessons learned

How the Book 2 revision went (v003, 12,090 words, to v004, 9,293), done by agents in phases with the lead checking and committing between them. Read with Book 1's `lessons-learned.md`.

## What worked

1. **A brief before any writing.** `brief.md` held the targets, the lessons from Book 1, the cross-book facts and the rules for agents. Every new instruction from the author (the learning goals, the Book 4 previews, giving as investing, trade, the grow-cut-grow cycle, the raised length) went into the brief the same hour, so later agents started from it.
2. **Two readers before the plan.** The spark notes (the book) and the cross-book check (the series) found different faults: no antagonist in chapter 1 and one wound repeated by every captain; and Tomas, Wend, the two kings and the timeline across the books.
3. **One detailed plan, then parallel writers.** The bones' "shared facts" section was a contract. Three writers drafting at once produced chapters that joined with few breaks, and the hand-off notes caught the rest.
4. **Grow, cut hard, grow again.** Full scenes (11,382), a 29% cut (8,125), then only what the cut showed was missing (9,248). The cut found 15 seams and the "cut but missed" list made the second grow precise.
5. **Reading passes with one eye each.** Story, lessons, sound. Each found things the others did not.
6. **Per-revision targets in the book's own config** (`review-config.json`, with `by_dir`). The tool never had to change between passes.
7. **The food sum as a lesson.** Making the numbers add up on the page forced the logistics, giving and trade goals into real scenes.

## What went wrong

1. **The plan changed under a running agent.** The author's goals arrived while the bones agent was writing and contradicted one of its instructions (keep mechanics out). Messages to the running agent fixed it, but the learning goals should have been asked for first. *Next time:* ask what the book is for (what it should teach, what it must set up) before phase 1.
2. **Usage limits stopped agents mid-task** three times. Their files were saved; resuming them worked. *Next time:* commit often (the stop hook forced this) and resume rather than restart.
3. **Word targets were missed upward every pass** (5,891 against 5,500; 8,125 against 7,500; 9,248 against 9,000). Each time the agent kept beats it judged necessary. *Next time:* give each pass a "must cut" list as well as a "must keep" list.
4. **The polished folder was committed half-done** by a stop-hook snapshot, which confused the next agent briefly. Harmless, but snapshots should be labelled as in progress (they were).
5. **The narration is now out of step.** Publishing text only leaves the old recordings playing on the Lore page under the new text (by design of `make_lore.py`). Hush and the trader have no voice in `tools/lore_voices.json` yet.

## Still open

- Record Book 2 again (`python3 -I tools/lore.py record 2 --model <dir>`), after adding voices for Hush and the trader and reading the 54 guessed speakers (`python3 -I tools/lore.py voices 2`).
- Update `bible.md`, `arc.md`, `lore/books/OVERARCHING.md` and `lore/cast.md` to the new Book 2 (Hush; the Battlemage King as a neighbour; the cut captains; Ada Odell; Tomas from the bakery). The proposed edits are in `spark-notes/cross-book-continuity.md`.
- Book 3 needs to introduce the Bell Keeper itself (Book 2 no longer does), and to name the Marshal over the mountains.
- Juno has little of her own after chapter 2 (polish review); left for a later pass.
