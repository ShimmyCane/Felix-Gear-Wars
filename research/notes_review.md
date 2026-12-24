# Family notes review (table `fgw_notes`)

Date of read: 24 Dec 2026 (UTC).
Row count: 71 (read-only query, order by noted_at desc).

Read from the table; the reader's own device may hold notes the table lacks: ask them to sign in on that device to sync.

Categories: story · progression (how the reader got to the page and what they chose) · time (when in the play or reading it happened) · hearts (the heart, lives or stakes at that point) · other. Game notes that are not about story use "other" and say the kind of change in the improvement column.

## All 71 notes

| note id | noted (date) | where (page · label) | status in table | category | what they asked | improvement | proposed owner |
|---|---|---|---|---|---|---|---|
| n-1797914528185-mk7pv | 22 Dec 2026 | index.html · Campaign map | open | progression | Level five done with three stars; at level six of Yang some are three stars, some one. | Ask what the stars mean before changing the star display. | UI (after answer) |
| n-1797914453472-kqygy | 22 Dec 2026 | index.html · Home | open | progression, other | Cover shows only Campaigns and Books, more shelves below; free-for-all only inside its campaign; later books unlock after the previous. | Cover: Campaigns and Books; free-for-all inside its campaign; books unlock in order. | UI |
| n-1797914400723-obl82 | 22 Dec 2026 | index.html · Home | open | progression, other | A profile per family member, with past progress for campaigns and books, carried across devices. | Per-person profile with synced campaign and book progress (same as the sync request). | UI |
| n-1796844049347-wcx79 | 09 Dec 2026 | index.html · Home | open | other | Graphics in the settings panel for testing or draft look odd, especially how it shows chapters. | Fix the chapter display in the draft/test panel; ask for a screenshot if unclear. | UI |
| n-1796844008407-6frpe | 09 Dec 2026 | index.html · Home | open | progression | Books should come before campaigns; next number unlocks only when both are complete; draft tour and review toggle excepted. | Reorder (conflicts with row 2; see conflicts). Unlock next number when both done. | UI |
| n-1796678937995-lal3a | 07 Dec 2026 | lore.html · Book 4 p1 | done | story, other | 2/5. Baker and old lady feel contrived; hero should observe opportunities; four starting stats; size affects how the world sees you. | Rewrite roles around observing; define the starting stats (strength, nimbleness, vitality, observation) and size. | lore |
| n-1796678698218-vm09r | 07 Dec 2026 | lore.html · Book 4 p1 | done | story | 2/5. Thomas's lines do not sound like real speech; use natural 2000s-to-today language, not pretentious. | Rewrite dialogue in plain, natural voice. | lore |
| n-1796678621500-lcyyd | 07 Dec 2026 | lore.html · Book 4 p1 | done | story | 2/5. Every person and place must be explained ("a man named Theodore arrived" is not enough); do not assume world knowledge. | Introduce each character and place in the text; start from scratch. | lore |
| n-1796678560793-uegta | 07 Dec 2026 | lore.html · Book 4 p1 | done | story | 2/5. Too pretentious; readers are children aged five and seven. Archive and start over, same intensity, simpler words. | Archive book 4 and rewrite with simpler words. | lore |
| n-1796541366752-hkoic | 06 Dec 2026 | lore.html · Books | done | other | Saved notes should name the book and page (for example book 4 page one). | Notes carry book and page id automatically. | UI |
| n-1796541335866-pes5p | 06 Dec 2026 | lore.html · Books | done | other | On iPad the tunnel page of book 4 cannot show all options; CSS and overlay issue. | Fix scroll and overlay layout at iPad width. | UI |
| n-1796537282770-xzbaa | 06 Dec 2026 | campaign4.html · 7-1 Free play | open | other | A game animal may share a square with trees. | Placement rule so animals and trees do not share a cell. | game |
| n-1796537219454-y19od | 06 Dec 2026 | campaign4.html · 7-1 Free play | open | other | With many free villagers, the AI should assign them to wood and stone. | AI assist assigns idle villagers to wood and stone. | campaign 4 |
| n-1796537169028-ii0q2 | 06 Dec 2026 | campaign4.html · 7-1 Free play | done | other | AI keeps building cottages and mayors in neighbourhood clusters for vacant jobs. | Done in table; check in play. | campaign 4 |
| n-1796537114042-ta3mk | 06 Dec 2026 | campaign4.html · 7-1 Free play | done | other | After 100 pop, AI stops hats and shacks: cost double, less efficient. | Done in table. | campaign 4 |
| n-1796537077486-qxoux | 06 Dec 2026 | campaign4.html · 7-1 Free play | done | other | After 100 pop, AI should prioritise upgrading existing buildings. | Done in table. | campaign 4 |
| n-1796536992203-t1la5 | 06 Dec 2026 | campaign4.html · 7-1 Free play | open | other | Hunting animation was discussed but is not visible; wild animals should depend on nearby trees. | Draw and spawn hunting animals tied to nearby trees. | game |
| n-1796536947698-kvzn4 | 06 Dec 2026 | campaign4.html · 7-1 Free play | open | other | Market should keep each material at least 25 and at least 1x gold; stock and storage rise with gold. | Market minimum stock rule linked to gold; balance check. | campaign 4 |
| n-1796536881144-m2sn5 | 06 Dec 2026 | campaign4.html · 7-1 Free play | done | other | When a building cannot be built, say which prerequisite is missing. | Done in table. | game |
| n-1796536786232-dzsro | 06 Dec 2026 | campaign4.html · 7-1 Free play | done | other | Separate fish, sausages, other meats and eggs in the food list. | Done in table. | UI |
| n-1796535467959-00s69 | 06 Dec 2026 | index.html · Endless, wave 5 | done | progression, other | Campaign 3 lanes are hard to see; next unit should show its level and lane (upper, middle, lower); default to middle. | Lane display and next-unit preview. | UI |
| n-1796535241718-gljf4 | 06 Dec 2026 | index.html · Endless, wave 32 | done | other | At higher levels sawmill and mine should produce exponentially more. | Done in table; check curve. | balance |
| n-1796534450551-ekb8t | 06 Dec 2026 | index.html · Endless | done | other | Instead of base gold, all resources tick as a base and help when needed. | Done in table. | balance |
| n-1796534399252-ev0k2 | 06 Dec 2026 | index.html · Endless | open | other | Campaign two testing should include the other resources too. | Add other resources to the campaign 2 balance harness. | balance |
| n-1796534304057-kz5rf | 06 Dec 2026 | index.html · Endless, wave 6 | done | other | New shop button does not update the three options. | Done in table. | UI |
| n-1796534128838-mdam6 | 06 Dec 2026 | index.html · Endless | done | time, other | Each round starts at speed x1 with a 5 second timer; the player can tap to start sooner. | Done in table. | UI |
| n-1796534077942-77jid | 06 Dec 2026 | index.html · c2 level 2, wave 10 | done | other | Player unit cap should be double the enemy: 10 of 10 spearmen, not 10 of 5. | Done in table. | game |
| n-1796534048369-fiolc | 06 Dec 2026 | index.html · c2 level 2, wave 10 | done | other | End-screen coins show fractions; barracks upgrades should double cost per merge. | Done in table. | balance |
| n-1796444989313-1zhyp | 05 Dec 2026 | index.html · c3 level 1, wave 8 | done | progression, other | Launch the army on top, middle or bottom lanes; attack and defend lanes as high-level strategy. | Done in table. | game |
| n-1796444439208-05nmv | 05 Dec 2026 | index.html · c2 level 1 | done | progression | Without a market on level one, no gold and cannot keep up with opponents. | Done in table. | balance |
| n-1796351020861-2855l | 04 Dec 2026 | lore.html · Book 1 Epilogue | done | story | 5/5. Waves are unclear; the book reads as visits and collecting items; the pegboard is now clear. | Done in table; check the epilogue explains the waves and the collection. | lore |
| n-1796350917541-w7a41 | 04 Dec 2026 | lore.html · Book 1 ch 10 | done | story, progression | 3/5. Ten chapters are not linked; unclear how one leads to the next; asks if pages or storylines are missing. | Link chapters with a visible thread. | lore |
| n-1796350846622-y5rlk | 04 Dec 2026 | lore.html · Book 1 ch 9 | done | story | Confusing: was Oda in the tower; did the mountains wake for breakfast; did not want the wizard to move. | Clarify who is where and the wake-up beat. | lore |
| n-1796349998225-opp8s | 04 Dec 2026 | lore.html · Book 1 ch 4 | done | story | 5/5. Motif repeats clearly; asks whether other characters can join the same pattern. | Let other characters take part in the motif. | lore |
| n-1796349877088-ozyrn | 04 Dec 2026 | lore.html · Book 1 ch 3 | done | story | 4/5. Needs visual descriptions of characters (shapes, colours, textures); unclear if she is a squirrel. | Add visual descriptions in text and narration. | lore |
| n-1796349808614-tqfct | 04 Dec 2026 | lore.html · Book 1 ch 3 | done | story | Story jumps abruptly; add signs and hints in the writing. | Add foreshadowing lines. | lore |
| n-1796349762831-zlxy5 | 04 Dec 2026 | lore.html · Book 1 ch 3 | done | story | 4/5. Confused: what she wants, what was stolen (the heart?), how the archers sang back. | Make her motive, the stolen item and the singing beat clear. | lore |
| n-1796167037191-3v1ot | 01 Dec 2026 | lore.html · Book 4 p46 | done | story, hearts | 5/5. Endings are about dying of old age; wants good health, adulthood, happy-ever-after; no forced terminal. | Rework endings to adulthood with a continuable book; archive as next version. | lore |
| n-1796166435884-rn9yt | 01 Dec 2026 | lore.html · Book 4 p46 | done | progression, other | 5/5. Trophy room of achieved endings (faded question marks for unseen), celebration at the end, update endings at each publish. | Trophy room and end celebration; add endings check to publish. | UI |
| n-1796166116126-m7wa5 | 01 Dec 2026 | lore.html · Book 4 p176 | done | story | 4/5. The story should continue here; at least stub it. | Add stub text to continue the story. | lore |
| n-1796166086258-bv79m | 01 Dec 2026 | lore.html · Book 4 p95 | done | story | 4/5. More stubs needed to flesh out the story. | Add stubs. | lore |
| n-1796165693226-g70oe | 01 Dec 2026 | lore.html · Book 4 p11 | done | progression | Must meet one choice's prerequisite before going on; allow going back to an intermediate chapter to gain skills. | Gate pages on prerequisites; allow returning to an intermediate knot. | lore |
| n-1796165542150-vblgk | 01 Dec 2026 | lore.html · Book 4 p11 | done | story, progression | Four big knots feel jarring; use small knots that introduce characters in phases. | Split knots; introduce characters over several phases. | lore |
| n-1796165426215-710kh | 01 Dec 2026 | lore.html · Book 4 p60 | done | story | 2/5. Needs stubs that map the storyline; the storyline should return later. | Add stubs and a return point. | lore |
| n-1796165395206-inv1s | 01 Dec 2026 | lore.html · Book 4 p60 | done | story, progression | 2/5. "Pay me wage" jumps off; needs three or four more steps; asks who is leaking the money. | Add three or four steps to resolve the wage thread. | lore |
| n-1796162976064-81l61 | 01 Dec 2026 | lore.html · Book 4 p1 | done | progression, other | 5/5. Settings should track progress so the reader can go back and forth; back currently loses everything. | Progress tracker with back and forward in the reader. | UI |
| n-1796162937935-o03be | 01 Dec 2026 | lore.html · Book 4 p1 | done | other | 5/5. The floating button does not float; move it to the lower right corner. | Done in table; check on phone and iPad. | UI |
| n-1796162774871-7q8n5 | 01 Dec 2026 | lore.html · Book 4 p4 | done | story | Too many "she said" tags; a change of voice shows a new speaker; use action beats instead. | Use action beats and fewer speech tags. | lore |
| n-1796162603468-s5k9b | 01 Dec 2026 | lore.html · Book 4 p1 | done | story | 5/5. Narration voices could be tweaked; add dust, a child's sad beginning (lost, forgotten parents and siblings). | Tune narration voices; add the child's lost-beginning beat. | lore |
| n-1796011125641-zhljl | 30 Nov 2026 | index.html · c6 level 3, wave 13 | done | other | The parody of the unit works; book two is too difficult. | Done in table; balance pass on campaign 6. | balance |
| n-1796010851006-22n4k | 30 Nov 2026 | index.html · c6 level 3 | done | other | Shuriken or missiles should not attack fortresses or towers. | Done in table. | game |
| n-1796010612814-guypk | 30 Nov 2026 | index.html · Endless, wave 7 | done | other | Hard to pan manually to see the right side of the battlefield. | Done in table; check the pan. | UI |
| n-1796010299194-9162x | 30 Nov 2026 | index.html · Endless, wave 17 | done | other | After one of each resource building, no new ones; after unit buildings, buy queen or champion building at a commensurate cost. | Done in table; check the build queue. | balance |
| n-1796010235538-p6gof | 30 Nov 2026 | index.html · Endless, wave 13 | done | other | Units reach two stars too quickly; playability concern. | Done in table; check the star curve. | balance |
| n-1796010195704-dgxw3 | 30 Nov 2026 | index.html · Endless, wave 11 | done | hearts, other | Enemy hits 100-200 while the player hits 10-20; buildings should upgrade without limit. | Done in table; check damage ratio and upgrade cap. | balance |
| n-1795757046260-5v1ac | 27 Nov 2026 | index.html · c2 level 1, wave 7 | done | other | Higher-level units should give more gold when killed. | Done in table. | balance |
| n-1795756978511-0efjg | 27 Nov 2026 | index.html · c2 level 1, wave 5 | done | time, other | A slow base gold tick should always trickle in; a logarithmic slider in settings for testing. | Done in table. | balance |
| n-1795259817883-le1z6 | 21 Nov 2026 | index.html · c1 level 2, wave 13 | done | other | Army size limit was hard-coded; opponents need the same limit and the size should be clear. | Done in table. | game |
| n-1795259664878-2hdbc | 21 Nov 2026 | index.html · c1 level 2, wave 3 | done | other | Stuck at 8 units; other gears may not trigger. | Done in table. | game |
| n-1795237904277-jdwvc | 21 Nov 2026 | index.html · c1 level 1, wave 2 | done | time | Heart should turn gears only when it ticks, not continuously. | Done in table. | game |
| n-1795133492427-bk7qe | 20 Nov 2026 | index.html · c1 level 1, wave 13 | done | hearts | 1X already too much at 2X; raise the terms per unit so 8X does not drop everything at once. | Done in table; check the multiplier terms. | balance |
| n-1794806991795-o2zxs | 16 Nov 2026 | index.html · c1 level 3, wave 12 | done | other | Cannon is overpowered; splash should hit up to five soldiers, spreading the rest. | Done in table. | balance |
| n-1794806932647-r675g | 16 Nov 2026 | index.html · c1 level 3, wave 6 | done | progression | Cannon too strong early; introduce at level four, with archers in castles before. | Done in table. | balance |
| n-1794806557405-3dn63 | 16 Nov 2026 | index.html · Free-for-all, wave 177 | done | other | Fireball rain from mages as a counter to stacked cannibals, with a longer range and drawbacks. | Done in table; design check. | game |
| n-1794806419352-rifd3 | 16 Nov 2026 | index.html · Free-for-all, wave 171 | done | other | Opponents should train higher gear levels too; factor into the fun curve. | Done in table. | balance |
| n-1794806010772-js0vu | 16 Nov 2026 | index.html · Free-for-all, wave 111 | done | other | Refresh button under the tray; cost 5 coins, +5 per each five gears on the pegboard. | Done in table. | UI |
| n-1794804861713-e16y1 | 16 Nov 2026 | index.html · c1 level 2, wave 1 | done | progression, other | Speed-up 1X only from chapter 3, priced high; level-2+ gears from level four; purchasable. | Done in table. | balance |
| n-1794804680183-okna3 | 16 Nov 2026 | index.html · c1 level 2, wave 1 | done | hearts, other | 22X breaks the game; 1X and 2X should raise heart speed, not reset the gear. | Done in table. | game |
| n-1794804621623-qucv8 | 16 Nov 2026 | index.html · c1 level 2 | done | time | After about 10 minutes the next level is boring; pause or a break after bosses, no currency grabs. | Done in table. | balance |
| n-1794804549478-ncb7g | 16 Nov 2026 | index.html · c1 level 1, wave 7 | done | time | The fun curve should reset on a new play; maybe a 15 minute cooldown. | Done in table. | game |
| n-1794804365249-lquq4 | 16 Nov 2026 | index.html · c1 level 1, wave 2 | done | other | Hide the fun peak curve until it is enabled in the menu. | Done in table. | UI |

## Conflicts

- Row 2 (22 Dec, cover shows Campaigns and Books) conflicts with row 5 (9 Dec, books first, then campaigns). Row 2 is newer; follow row 2 and confirm the order with the family.
- Overlap, not a conflict: row 23 (all resources tick) and row 57 (slow base gold tick) both change the base income tick.
- Check, not a conflict: row 47 puts a floating button at the lower right; the profile request (row 3) and the new sync request ask for the account at the upper right. Keep them apart.

## Open now

- Row 1 (campaign map stars, level six of Yang): ask what the stars mean first. Owner UI. Reader is waiting for an answer.
- Row 2 (cover layout and unlock order): change the cover to Campaigns and Books, with the free-for-all inside its campaign. Owner UI. Reader is waiting for the change, not a question.
- Row 3 (profile per family member, synced progress): build the profile and sync. Owner UI. Reader is waiting for the change.
- Row 4 (draft/test panel chapter graphics): fix the display; ask for a screenshot if unclear. Owner UI. Reader is waiting for the fix.
- Row 5 (order of books and campaigns, next number unlock): reorder after row 2 is confirmed. Owner UI. Reader is waiting for the change.
- Row 12 (animal shares a square with trees): placement fix. Owner game. Reader is waiting for the fix.
- Row 13 (AI assigns free villagers to wood and stone): AI assist change. Owner campaign 4. Reader is waiting for the change.
- Row 17 (hunting animals tied to trees): draw and spawn them. Owner game. Reader is waiting for an answer: where is the hunting they expected?
- Row 18 (market minimum 25 and 1x gold): rule change with a balance check. Owner campaign 4. Reader is waiting for the change.
- Row 24 (campaign two testing with all resources): add to the balance harness. Owner balance. Reader is waiting for the change.

## Not for code

Story and lore (needs the write skill):
- Book 4 pages: p1 (rows 6-9, 49), p4 (row 48), p11 (rows 42-43), p46 (rows 38-39), p60 (rows 44-45), p95 (row 41), p176 (row 40). Rewrite and add stubs with the write skill; archive book 4 as the next version (row 9, row 38).
- Endings and trophy room (rows 38, 39): endings to adulthood; trophy room needs UI; update endings on every publish.
- Character introductions (rows 6, 8, 43): introduce people and places in phases; explain the four starting stats and size first.
- Book 1 chapters and epilogue (rows 31-37): clarify the waves, the links between chapters, the motif, and the plot questions (what was stolen, the archers' song, who was in the tower).

Family must answer first:
- Row 1: "level six of Yang" and the stars. Ask what the one, two and three stars mean before any change.
- Row 4: what looks odd in the chapter panel. Ask for a screenshot or a description.
- Row 6: confirm the four starting stats (strength, nimbleness, vitality, observation) and what size does.
- Row 17: is the hunting animal wanted now, or later?
- Row 37 and row 33: the reader's questions (what she wants, who was in the tower) are for the story author to answer.
