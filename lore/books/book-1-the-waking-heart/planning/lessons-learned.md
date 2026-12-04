# Book 1: lessons learned

What the revision passes taught, in the order they happened, and what to do differently for the 5,000-word version and for Books 2 to 4. Written so the next pass starts from these, not from memory.

## What went wrong, and what it cost

1. **The first draft was far too long.** The live text (v3) is about 8,160 words for a read-aloud book for ages 5 to 8. Most of the cutting after that was work that should have been done before drafting.
   *Next time:* set the word budget per chapter before writing (for example, 450 words per chapter, 5,000 total) and check the budget at each chapter, not at the end.

2. **The word spine was designed before the text was cut.** Twenty-two words, scheduled chapter by chapter, with callbacks at fixed distances. When the chapters were cut, most callbacks disappeared, and the check reported 17 problems. I had to rebuild the spine around the nine words that survived.
   *Next time:* choose the spine after the first full draft, from the words that appear naturally. Keep the callback rule loose enough that a cut does not break the schedule.

3. **The brief said 5 to 8 taught words; the book taught about 18 by gloss.** Narrator glosses ("a tick is...", "a gear is...") made the book sound like a glossary.
   *Next time:* gloss at most eight words, and let context teach the rest. Put glosses in speech where possible.

4. **The King was introduced in the last chapter.** The whole journey pointed toward a character the reader had never met. The Horde had no source, and the road had no direction. This was the most serious structural fault, and it was not visible until a reader said it felt weird.
   *Next time:* name the antagonist, their want, and where the threat comes from in chapter 1. Then check that every chapter moves toward or away from that person.

5. **The game leaked into the book.** Rising gear prices, the crown gear, eight cultures, and the pegboard came straight from the game. They did no work in the story, and the pegboard had to be taken out and then brought back with a reason.
   *Next time:* every mechanic in the book needs a story reason, not just a game reason. The test: if the game mechanic were removed, would the scene still make sense?

6. **The Horde had no reason to return.** Once the King rested, the waves after him had no explanation. The overarching cause (scouts from over the mountains, using the King's name) was found late, when the user asked for it.
   *Next time:* write the whole-story map (`lore/books/OVERARCHING.md`) before Book 1's chapter outline, not after.

7. **Ivo's arc was late.** Ivo asks good questions throughout, but the flaw (wants to be the only Keeper) appeared only in chapter 8. The hero's journey had to be built backwards from the ending.
   *Next time:* write the want, flaw, obstacle, and change of the hero on one line each, before the first chapter.

8. **Chapter endings became a tic.** Almost every chapter ended on a faraway sound. It worked for two or three chapters and became a pattern by the tenth.
   *Next time:* vary the endings on purpose. Allow at most one or two far-off hooks in a book.

9. **Targets moved while the tools stayed fixed.** The chapter word targets in `tools/review_book1.py` and `.js` were changed three times (600–700, then 400–650, then 200–350), and the Node and Python versions were kept in step each time. This works, but the target should be decided once and written in the brief.
   *Next time:* put the target in the book's brief and read it from there.

10. **Commits were late and sometimes forgotten.** The stop hook caught uncommitted work several times, including the regenerated review CSV.
    *Next time:* commit after each chapter change, and regenerate the review CSV in the same commit.

## What worked

- **The review tool.** Word count, long sentences, "very", and the word spine were checked the same way every time. It caught real problems (a callback in the wrong chapter, a word not in its taught chapter) and it stayed honest about being a signal, not a verdict.
- **Cutting as a method.** Each cut pass asked what the chapter is for and kept only that. The three-thousand-word draft kept every scene that carried the spine.
- **The spark notes.** The chapter-by-chapter read gave specific fixes (the ambiguous "his boots", the doubled "glow", Nell's wording of the rule) that were easy to check.
- **Asking "what does this scene do?"** Several changes came from asking this of a single scene (Brassback's shields, the blanket, the bell). Each answer removed a line or gave it a job.
- **Scenes built on one want.** The best chapters (the Pike Lord counting, the Thief's clap, Fogblade's "What would you like?", the King's "would you want to do it alone?") each have one character asking for one thing. Keep that shape.

## Standing decisions to keep

- Ten numbered chapters plus an epilogue. The epilogue carries the setup for Book 2.
- Read-aloud first: short sentences, one scene per chapter, a golden-rule question in most chapters.
- The nine spine words (tick, gear, count, rust, mend, still, doze, glow, hush), unless the 5,000-word draft needs more.
- The game is not the book. Game mechanics come in only where the story needs them.

## Before the 5,000-word version

- Restore from the cut list in `bones-revision-2.md`, one scene at a time, checking the review tool after each.
- Give Ivo's wound back in chapter 1 ("Nobody ever hears the wheel") and pay it off in the epilogue.
- Decide whether the race (chapter 6) is comedy or tied to the rust.
- Give the epilogue's waves a face in the text: one captain from over the mountains who does not answer to the Throne.
- Settle the conflicts listed in `lore/books/OVERARCHING.md` before Book 2 is drafted.
