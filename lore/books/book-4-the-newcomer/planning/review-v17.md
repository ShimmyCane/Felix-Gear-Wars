# Book 4, version 17: review before polishing (2 December 2026)

Every page is now at least a draft: 452 drafts and 50 polished, 502 pages in all, about 97,000 words. This review asks one question: **is there
anything that would make polishing and narrative annotation wasteful or wrong?** Short answer: **no blocking problem**; a few things are worth
fixing first, and they are listed in the order I would do them.

## Checks that pass
| Check | Result |
|---|---|
| Loops (a choice back to a page the reader has passed) | none (`find_cycle`); one found and fixed earlier (page 184) |
| Every page reachable from page 1 | yes, 502 of 502 |
| Pages with no way on that are not endings | none |
| Choice pages with fewer than two choices | none |
| Continuity check (`tools/lore_check.py`) | 0 errors: pronouns, retired names, speaker fixes, published matches draft |
| Random headless readers on the Lore page (40) | none stuck, no errors, 28 different endings, 15.9 pages on average |
| Reader mix (20,000 sampled readers) | happy 58.3%, somewhat happy 20.2%, serious 9.6%, special 11.9% |
| Pages read per special ending | 22.4 on average, against 14.8 before (about 50% longer) |
| Arcs | redemption 70% of evil-road readers (target 50%), softened warriors 64% of warrior-road readers (target 67%) |

## Issues, from most to least important
1. **187 lines have no clear speaker** (`make_lore_voice.py --plan --guesses --book 4`). Most of the new pages use a bare quote or "says the
   hermit"; the narration tool guesses who speaks. This is exactly what the annotation step is for, but it is also the biggest piece of
   work: about 190 lines over roughly 150 pages. Plan for it as its own pass (`says Name` for named people, `speakers.json` fixes for the rest).
2. **The prose leans on "very" and a handful of stock phrases.** "Very" is 4.3 per 1,000 words; the continuity check flags "it is a very" (27),
   "a very long time" (11), "thing you have ever" (8) and "in a very small" (7). The 160 new pages share one voice. A polish pass should
   cut "very" by two thirds and vary the stock endings ("You could ... Or you could ..." closes nearly every page, by design, but the
   second sentence can differ).
3. **The twenty chains have the same shape.** Each side branch is: entry, rules or lesson, a decision, an item, then three more pages
   ("careful or clever", "a quiet hour", "a last step"). The *quiet hour* page in every branch is the same beat. This is fine as a pattern a
   reader meets once or twice, but a reader who walks two branches in a row (the special-ending route) meets it four times. Vary the quiet
   hour in at least half of the branches (a task, a visitor, a small crisis) before audio.
4. **Entry choices are placeholders.** "Follow the hidden thread: ..." and "Look into the strange old secret behind it all" appear on many hover
   pages; a page can show two or three of them. They are the first words a reader sees for each branch and should be rewritten page by page.
5. **Bridge pages are generic.** The ten "Long Walk" pages share a structure (a walk, a coin or tune in the pocket, an arrival). The second page
   of each pair now has a unique title; the walks could name the road they cross.
6. **The happy bucket is high (58% against 50%)** and somewhat happy low (20% against 25%). Redemption (70%) is above its target because many of
   the special endings on the evil roads are redemption twists. If this matters, tighten the needs on a few redemption doors, or tag a few
   of the evil-road specials as not redemption.
7. **Eight endings are almost never reached by a sampled reader:** 225, 229, 248, 276, 277, 295, 298, 348. They need two skills at once, or
   an item that few readers hold. They are not broken; they are rare by design. Decide which to loosen.
8. **There are 162 endings against the 150 set.** Twelve more than planned: the redemption and softening additions (see `endings.md`).
9. **The sheet shows the new items by name now** (the Lore page has readable names for the 20 branch items), but the reader sees them in draft
   mode only; outside draft mode items stay hidden. Worth a look when the narration is recorded.
10. **Narration is far behind.** Only the first 50 or so pages have current recordings; the other 450 need them after polish.

## Risks to watch, none blocking
- The old tree and charts schematics (version 6) are stale; use the roads and branches charts.
- The full road walk (`lore_cyoa.py tree`) cannot run on a book this size; the sampled report and the loop check stand in for it.
- Several pages carry up to about ten choices when a sheet meets all the needs (a few of the knots and hover pages). In the game, a shut choice
  is hidden, so a typical reader sees fewer; in draft mode all of them show.
- Page 1's name and sex panel works, but no page uses `{name}` or the pronoun variables yet, and the audio plan for names is not built.

## Suggested order for the next stage
1. Fix 6 and 7 (a tuning pass, one lever at a time, with the report).
2. Polish the prose: cut "very", vary the quiet hours, rewrite the entry choices and the bridge walks (issues 2 to 5).
3. Annotate speakers (issue 1) while polishing, page by page, so the narration tool does not guess.
4. Rebuild the report and the reading copy, then record.
