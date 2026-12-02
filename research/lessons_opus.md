# Lessons learned (Opus): the story review and the narration rebuild

From the session of 2026-11-30 (PR #18): a review of the chapter books 1 to 3, fixes to every inconsistency found, and a new
narration setup (a voice per character, sound cues, music on the Lore page). Short, so the next session reads it.

## Stories

1. **A review that checks plants and payoffs can still miss people in two places.** Book 2's own book review passed, yet Sela
   stayed at the mill in chapter 1 and worked the forge in chapter 5, and Anselm rang the Works bell and the Crossing bell.
   For each chapter, ask "where is everyone?" (who is on the wagon, who stayed home), not only "is the plant paid off?".
2. **When a chapter moves a place, check the route.** The night forge was "by the crossing", two chapters before the wagon
   reaches the Crossing. Keep the route order (valley, marsh, Bramley Cross, pines, Crossing, Bronze Hall, pass, Keep) in view.
3. **A recurring character must remember the last book.** The Whistle Thief and Wend made up in book 1 and then had the same
   quarrel in book 2 as if it never happened. The Rust King's book 3 plan repeated his book 1 ending. Before writing a
   returning character, read what they already learned, and give them a new step.
4. **The game cards are written apart from the books, so they drift.** Four cards had the wrong pronoun (the Whistle Thief,
   Fogblade, Captain Clatter, the Bronze Warden), and the Battlemage Keep was in three places. The cast list is the truth;
   `tools/lore_check.py` now checks the cards against it.
5. **Say names out loud.** Wend and Wren are one letter apart, both archers, both from the Whistling Wood. Read aloud, or by
   the narrator, they are the same person. The book 3 archer is now Ada (the girl at the well in book 2).
6. **The joins between chapters are where time slips.** Chapter 8 ended at night and chapter 9 had "stars peeping through the
   morning" and a blue sky. Check the last paragraph of a chapter and the first of the next together.
7. **A hook must point at the next captain's own thing.** "Something made of smoke" led into Fogblade's fog (smoke is the Ash
   Wizard's), and "a shiny shadow lying in the grass" led into Clatter, who is standing and shouting.
8. **Watch for a formula.** "Nobody has ever ___ me before" solved nine captains in book 1, and all five book 2 captains turned
   out to be lonely. Vary the need, or let the first kind act fail.
9. **When a book changes the plan, change the outline too.** The outline said the Heart goes from the meadow to the Works;
   book 2 had it leave the Works for the Keep with no reason given. Now the valley floods and the Works moves to the Keep,
   and `lore/outline.md` and the book 2 bible say so.
10. **Small sums matter to children.** "They counted to twenty... 'Thirty,' said the Pike Lord." Three prizes promised, one
    given. A careful reader of six notices.

## Narration

11. **Check that the accent setting matches the voice.** `bm_fable` is a British voice, and both scripts asked Kokoro for American
    English (`en-us`). Use `en-gb` for the `bm_`/`bf_` voices (`tools/voice_lib.py`, `LANG`).
12. **A cast designed to be told apart needs more than one voice.** `cast.md` gives every captain a voice; the audio had one.
    `tools/lore_voices.json` now holds a voice for each character (blends and pitch allowed); a returning character keeps theirs.
13. **Working out who speaks gets most lines right from the text, but not all.** "said Oda" and "Nell asked" are easy.
    "she said" is the hard case in book 2, which has many women: look at who the paragraph, then the paragraph before, is about,
    before guessing from turn order. The rest go in `lore/books/<book>/speakers.json` (chapter, first words of the quote).
    Always check with `python3 -I tools/make_lore_voice.py --plan --guesses --book N` before recording.
14. **Speaker fixes keyed by words go stale when the words change.** `tools/lore_check.py` reports a fix that no longer matches a line.
15. **A "has it changed?" check must cover everything the output depends on.** The old chapter stamp held only the text, so
    a new voice or speed never re-recorded. The hash now covers text, cast, respellings, speaker fixes and the tool version.
16. **Don't send sound words to the voice.** `*Zzzzzzzzz-HONK.*` and `*DING! DING! DING!*` come out garbled. The voice leaves a gap,
    and the Lore page plays a synthesized sound there (`js/audio.js`, `s_` sounds), which keeps the "synthesis only" rule.
17. **Run the real model before calling a voice tool done.** Installing Kokoro in the scratchpad (a few minutes) caught a missing
    import in `make_voice.py` that reading the code had missed. A chapter takes about two minutes to record.
18. **When the person says they will record, record one sample only.** Book 1 chapter 1 was recorded to prove the setup; the rest
    was left for them, and `tools/audio_status.py` lists what is still to do.

## Working method

19. **Edit the final draft, then publish.** The published chapters are copies of `drafts/chapter-NN-draft-3.md`;
    `tools/publish_lore.py` archives the old version. A tiny fix right after a publish can go into both files to keep the version.
20. **Exact replacements, each matching once, make many text edits safe.** More than a hundred edits went through a small
    script that refuses any edit whose old text is missing or appears twice. Book 2 is hard-wrapped, so copy its line breaks exactly.
21. **Prove a checker on the old text.** `lore_check.py` was run on the text before the fixes (it must find the bugs) and on the
    fixed text (it must find nothing). Where it flagged a line that a person would also misread ("Ivo counts with him"),
    the line was reworded rather than the checker taught an exception.
22. **Changing a story card changes its recording.** Card text feeds the narration hash, so every card edit means re-recording
    that card. The balance tool does not read the text, so it is unaffected.

## Book 3 (written after the review)

23. **Review the plan before writing a word.** The book 3 plan had two pairs of sound-alike names (Hal and Harl, Osk and Osric), a
    captain order that did not match the game, no reason for the journey, and captains who vanished after their chapter. All of that
    was cheaper to fix in the plan (`reviews/plan-review.md`) than it would have been in ten chapters.
24. **Fill in a "where is everyone" table for the whole book**, not only for the main cast. In draft 1, Teodor said "I want to see what
    happens next" and then disappeared, and Hal knew something only Brask could have told him while Brask was with the squad.
25. **Write "said Name" more than you think you need.** Every clear "said Tobin" is a line the narrator gets right. Lines spoken from the
    dark, by a captain with three voices, or quoted in a character's thoughts still need `speakers.json` (`Narrator` for the last kind).
26. **A fix can bring its own slip.** The fix for Hal's line said the Iron Captain passed "this afternoon"; she had left the day before.
    Re-read each fix against the time of day.

## Book 3, second time: The Gate War

27. **Find the newest plan before writing.** The first book 3 was written from the oldest plan in the folder (`arc.md` and `beats.md`).
    Three outline drafts, the tactics research and a world bible came after it. Read `git log` on the plan files, and check
    `outline-drafts/`, `research/` and `planning/` before calling a plan the plan.
28. **Each book should do something different.** Book 3 at first had the same shape as books 1 and 2: a grumpy captain each chapter, won
    by kindness. The plan review now asks how a book differs from the others (shape, lead, problem, how it is solved, captains, feeling).
29. **Show the outline before writing the book.** An outline is cheap to change. The author added people coming and going, and
    trainees, to the outline; that would have meant rewriting ten chapters after the fact.
30. **The checker guards its own rules.** `lore.py publish` refused to publish because the bible named the retired names while
    explaining the rule. Reword; don't add an exception.
31. **When you touch a world, follow every file that draws it.** The world bible and the animated map still said six squads a turn,
    an angry Battlemage King and 21 months of war; the book says four, a friend, and two weeks.

## Epilogues

32. **When the game and the book tell different stories, say so in the story.** An epilogue that shows what the game adds (waves, the
    pegboard, building the Works, the lanes after the truce) is cheaper and kinder than rewriting a finished book to match a game.
33. **Check what a new kind of page does to old readers.** A new chapter would have locked Book 2 for anyone who had read all of Book 1
    before the epilogue existed. The page now treats the epilogue as a bonus, not a lock.
34. **Leave a door for the next book's reader.** Book 4's newcomer is met in book 1's epilogue with no name and only "they", so the
    reader can step into the part.

## A choose-your-own-adventure (book 4)

35. **Draw what the reader can do, not what the writer planned.** Lanes of "paths" looked as if a reader could jump from soldier to
    wizard. A page tree (every page a box, every choice an arrow) shows the real rule: you move a step or two from where you are.
36. **Walk every reader through the plan before writing.** A checker that explores every reachable sheet found old soldiers who reached
    the last knot with only an early ending open. Two small number changes fixed it; finding it in written pages would have cost a rewrite.
37. **A page with many ways in must be true for each.** "You come home to the Keep" is wrong for a reader who marched a rusted army on
    the Stone Gate. Read each shared page as each road arriving.
38. **Copy the choices from the plan; never type them twice.** The page bodies are written by hand; the choice lines come from the plan
    by script, so the book and its checker cannot drift apart.
39. **Unnamed speakers can't be voiced.** "The woman with the scar" said four lines; the narration tool cannot find her. Name speaking
    parts (Sergeant Thorne), or fix each line in speakers.json; and give two speakers' identical first words different openings.

40. **The framework lessons travel with the tool.** Planning a 160-page tree taught 23 more lessons (roads not pages, gates, every knot,
    the wording rubric and its false words, momentum, small endings that hog readers, layout by act, diagrams from JSON). They are in
    `tools/cyoa/LESSONS.md`, so they go with the tools into other repos.
41. **A speaker fix for an unpublished page is refused before publishing.** The continuity check rejects fixes for pages that are not
    published yet, so publish first, then add the fix (the check is right: a fix for a page nobody can read is stale).
42. **Name the tools and skills you build, in one place.** `SKILLS_SCHEMATIC.md` shows every skill, the tools it runs and what they
    make, so the next writer (or agent) can find the right one instead of building it again.

## Tools made from these lessons

- **The `write` skill** (`.claude/skills/write/SKILL.md`): every lesson above as steps, from finding the newest plan to recording.
- `tools/write_check.py` (`lore.py test N --page`): one test of a book end to end. It covers continuity, a speaker for every line, the Lore page
  data against what is published, timing files against the text, lengths, repeated formulas, the game table, the epilogue, and a headless
  load of every chapter at phone width. It was proved on planted faults (a missing speaker, stale page data, a broken page).

- `tools/cyoa/` (portable: copy it into any repo): `cyoa.py build | audit | sim | json | md | html | new`; the engine `cyoa_lib.py`
  (load, sheet, roads, rubric, simulate, audit, layout) and `cyoa_html.py` (an interactive map page made from the JSON files).
- `tools/lore_cyoa.py`: walks every reader through a choose-your-own-adventure plan (and the written pages): unreachable pages,
  choices nobody can take, readers stranded at a knot, pages that differ from the plan.
- `tools/lore_check.py`: pronouns on cards and plan lines, retired names, unpublished drafts, stale speaker fixes; warnings for
  repeated phrases, night/day mix-ups and guessed speakers. Run it before publishing or recording.
- `tools/audio_status.py`: which chapters and cards need recording again, and the commands to do it. No model needed.
- `tools/make_lore_voice.py --plan --guesses`: who says each line, before spending time on a recording.

## Narration versions and book 4 (session of 2026-12-01, PR #20)

11. **Re-recording is a test.** Recording books 1 and 2 again from the published text gave byte-identical MP3s, which proved
    the existing narration already matched the text. Before recording, check the text stamps; after a merge, check them again.
12. **A merge can delete the stamps.** Main removed the `.src` stamp files that a branch had added, so every chapter looked out of
    date. Run `tools/audio_status.py` after every merge, before recording.
13. **Version the narration like the text.** Keep each set in `audio/lore/archive/vNNN/` with an entry in `archive/history.md`:
    v001 the first set, v002 books 1 to 3 with the epilogues, v003 book 4. The live files are always the latest version.
14. **Record only pages that have a narrative.** A page's status in `planning/book.json` says how far it has come. Record
    `draft` and `polished` pages (106 in book 4). Sketches are a plot line (16 to 61 words), so they wait until written.
15. **Long recordings need bounded polling.** Book 4 took about 100 seconds a page, so run the recorder in the background and check
    with a bounded loop on `pgrep`. A bare `sleep` over the limit is blocked, and a killed wait does not stop the recorder.
16. **Merge main before any recording.** The narration tool and the page tree both moved on main, so a recording made on an old
    branch would have used the wrong tool and text.

## Reading the notes from the Books pages (draft mode, 2 Dec 2026)
- **Draft notes are database notes.** The page ratings and draft notes (the stars and "No rating" lines) live in the same notes store as the game's notes and go to the family table `fgw_notes` when signed in. Lesson: a note saved on a page only reaches the table if its save path calls the family push. The Books page's draft save did not, so notes written after signing in stayed on the device until the next sign-in. Fixed in 0.19.4: draft saves push when signed in.
- **Read every note against these categories:** story, progression history (how the reader got to this page and what they had chosen), time (when in the play or reading it happened), hearts (the heart and the lives or stakes at that point), and any other comment. Give each one its own line in the review so none is dropped.
- **Check the table, not the device, before saying "nothing new".** A device can hold notes the table does not have yet. Ask the reader to sign in on that device, then read the table again.
- **Book 4 comments carry the page id** (`item` like `4-1`) and the version (`lore book 4 v7`). Filter on those, and also on the label, so a page with an old id still shows.

## Book 4, versions 8 to 15: a road-based choose-your-own-adventure (2 Dec 2026)
Full list: `lore/books/book-4-the-newcomer/planning/lessons-learned.md`. The ones that apply to any branching book:
- **Check for loops directly.** An exact road walk becomes too slow as knots multiply; a back-link to a page the reader has passed shipped for four versions. `cyoa_v2.find_cycle` and the `LOOP:` warning now catch it.
- **Sample, don't enumerate, once the book is big.** Version 2 of the cyoa tool samples readers (seconds) and keeps the exact walk for small books.
- **Design rare endings with a funnel.** Every step with an exit multiplies the chance of leaving; chain pages should have no exits, and the share and the length have to be planned together.
- **Reserve ids in one place** and check new ids against it.
- **Write documents with the Write tool**, not an unquoted heredoc (backticks run as commands).
- **Check new character names** against RETIRED, the cast and the voices file.
- **Search `speakers.json` for a page's number** after rewriting the page.
