# Book 4: to do (version 8 plan, 1 December 2026)

Source: the 12 reader notes in `fgw_notes` (all on `lore book 4 v7`) and the author's decisions of 1 December 2026.
Published is v007. Version 8 is a pass over the same tree: **page ids, branches, roads and knots stay**; time, mood and the start change.

## Decisions (author)
- **Months, not years.** Every trade happens in the same season as Campaigns 1 to 3, over months. The reader never grows old; nobody ages them.
- **Knots lead into the campaigns.** At a knot you cross into that campaign's story, play its part, and come back to your trade.
- **Endings are a calling or a person, not a retirement.** "You found someone" (a friend, a partner or a true love is fine) or "you made this your life's calling". Most end "to be continued". No children, no pregnancy; a happy ending comes before that or skips it.
- **Same plots for every reader.** Sex changes pronouns and a few title words only (`{they}`-style variables), never the plot.
- **Page 1 has two parts:** the story, then a setup panel: name (recommended, editable), sex (recommended, editable), the six stats (10 points, 0 to 5 each), and one Randomize button that rolls all of it.
- **Four recommended names** (to be chosen with the author; two or more should read as any sex). The audio name bank is exactly these four.
- Audio: split each line that says the name into before / name / after, in that character's voice, and play them in order. A typed-in name is shown in the text, but the audio uses the character's stand-in word ("friend", "newcomer"). Narrator speaks to "you" and uses no name or pronoun for the reader.

## Notes, by page
- [ ] **1** (4-1, 5/5): sad, lost opening (dust, not knowing who you are, parents and siblings forgotten); tweak the narration voices.
- [ ] **1** (4-1, done in note, build still to do): settings button fixed in the lower right corner (it does not float now).
- [ ] **1** (4-1, back trail): the Back button must step back through the pages visited without losing the sheet or path.
- [ ] **4** (4-4): fewer "said / yelled / cried" tags; show a change of voice by who moves or turns.
- [ ] **11** (4-11, from the Flower Miller's branch): characters are too new at the knot. Add smaller early knots and spread character introductions over several phases.
- [ ] **11** (4-11): before a knot, check the reader has met one of its prerequisites; if not, send them to a catch-up chapter in the middle, not page 1.
- [ ] **60** (4-60, 2/5, chose "pay me wage"): 3 or 4 more steps to a real ending; pay off who has been leaking the money, and bring it back later.
- [ ] **60** (4-60): stubs that map the storyline so it can return.
- [ ] **95** (4-95, 4/5) and **176** (4-176, 4/5): more stubs to carry the story on.
- [ ] **46** (4-46, 5/5): trophy room at the end of the book and a celebration at the bottom of each ending page. First ending earned shows; the rest are faded with question marks; each trophy names the calling or bond (thief master, loyal servant, fair negotiator, wise brass worker). A publish hook re-checks trophies against the endings.
- [ ] **46** (4-46, 5/5): rewrite the old-age endings as above; this is why v8 exists.

## Work list
Progress (2 Dec 2026): the diagram review and the v8 map are in `v8-map.md`; stubs 197 to 215 are in `tree.md` (Bartle, Mab, the tank, four small knots, three catch-up seasons); plot lines of the endings and knot 11 are reworded. The full checker walk (`python3 -I tools/lore_cyoa.py tree`) was not finished: it ran over 10 minutes with the new pages, so `book.json`, `report.md` and `tree.html` are not regenerated yet.

1. [ ] Scan the 50 polished pages and the plan for age and life-end words (years, grown, grandchildren, retired, old age, died, wife, husband, married): about 82 hits across `published/current`, and the endings 39 to 46 in the plan. Add the scan to `tools/lore_check.py` as a warning.
2. [ ] Re-label the era letters in `cyoa_config.json` and `roads.md` (they read as years of a life) as seasons or months.
3. [ ] Rewrite the endings (life, small and early) in `tree.md` and the pages 39 to 46 for the new mood. Keep the ids.
4. [ ] Page 1: the setup panel (name, sex, stats, Randomize), the variables (`{name}`, `{they}`), and the lost opening.
5. [ ] Early knots, the knot gate and the catch-up chapter (plan in `tree.md`, then check with `python3 -I tools/lore_cyoa.py tree`).
6. [ ] Pages 60, 95 and 176: more steps and stubs.
7. [ ] Tag-light dialogue rule in `.claude/skills/write/SKILL.md` and `research/lessons_opus.md`; a speech-tag count in `tools/lore_check.py`.
8. [ ] Reader UI: lower-right settings button; back trail (`lore.html`); headless check at phone width.
9. [ ] Trophy room and the publish hook.
10. [ ] Name-bank audio: pick the four names, test chained clips from `file://`, fall back to base64 if the gap is audible; record with `tools/make_lore_voice.py`.
11. [ ] Publish v008 with `python3 -I tools/lore.py publish 4 "note"` (it archives v007).
