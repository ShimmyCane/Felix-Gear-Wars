# Felix Gear Wars — todo

## Screen time: later (not built)
- [ ] **Screen time linked to achievements.** Felix earns minutes of play by a habit, a deliverable or an achievement (the timer is the way to show it). Planned for a few years, or sooner if screen time gets out of hand. Not built: the limit is a fixed rule for now.
- [ ] **Two rests overlap.** The old play-cap break (`F.BREAK.cap`, 15 minutes in a row, then a 15 minute rest) and the weekend session rest (`F.SCREEN.rest`) can both apply. Decide whether to keep both, after a week of use.
- [ ] **Tune after a week.** Check the weekday 10 minutes, the weekend rest (15 minutes) and the start pace (×2) with Felix's play.
- [ ] **Campaign 4 and the grown-up pace.** Campaign 4 reads the pace from the same setting, but its own settings page has no screen time panel; the grown-up code is set from the home page.

## Review notes (Supabase `fgw_notes`; reviewed 2026-12-06, built in 0.19.8 and campaign 4 0.3.16)
The table is not changed by the build (the owner marks notes done after play). 60 notes read: 42 were already done; 18 were open (campaigns 2, 3 and 4).
- [x] **No market on level one** (campaign 2, 1·1): book 2 starts with farm, sawmill and market (5 to 6 Dec build).
- [x] **Coins on the end screen with fractions** (campaign 2, 1·2): whole numbers.
- [x] **Unit building upgrades double each merge** (campaign 2, 1·2): `F.unitUpgradeCost` in `js/data.js`.
- [x] **"10 of five spearman"** (campaign 2, 1·2): the HUD army cap and the gear MAX label use the player's doubled cap (`P.allyCap`, `P.armyCap`).
- [x] **Endless round starts at speed ×1, with a five second timer; the star calls it sooner** (endless, wave ~5): `F.ENDLESS_ROUND_WAIT`.
- [ ] **Campaign 2 testing with other resources** (endless): the balance harness still tests gold only. Not done.
- [x] **Base trickle for every resource** (endless): food, wood and runes tick with the gold (`F.TRICKLE_RES`).
- [x] **Sawmill and mine grow faster at high levels** (endless, wave 32): output 1.6 times a level from level 4 (`F.resGrowth`).
- [x] **Campaign 3 lanes** (level 1 wave 8, and endless wave 5): a lane row above the tray picks the lane of the next unit (middle by default), and gives that lane Attack or Defend. The note's "Arby's" is read as "armies".
- [x] **Campaign 4 free play (7-1), 9 notes**: fish is its own food, not sausage meat (`fish` in `c4-sim.js`); the market keeps one of each material per coin; from 100 people the upgrades come first and no new huts or shacks are built; cottages and manors cluster; with many free adults the wood and stone workplaces are built and the foresters harvest; a refused building says what is missing and who makes it.
- [ ] **Wild animals in the woods** (7-1): the count now follows the trees, but no animal is drawn yet, so a game animal cannot be seen to share a square with a tree. Needs a drawing pass first.

## Review notes (Supabase `fgw_notes`; reviewed 2026-11-30, built in 0.13.0)
The table is not changed by the build. Mark a note `done` in the table once it is played and confirmed.
- [x] **Heart ticks only turn gears** (c1l1): gears fill on each quarter-turn tick (`sim.js`). Confirmed by test.
- [x] **Army limit / Horde limit** (c1l2 wave 13): campaign enemies use the same army limit as yours; the HUD shows `Army n/cap · Horde n/cap`.
- [x] **Gears stop at 8 units** (c1l2 wave 3): not reproduced. The only limits are per-kind caps and the champion cap (8); a capped gear waits, the others keep filling. Test: the bot never passes the army cap.
- [x] **Shuriken hits fortresses and towers** (c6l3): the shuriken only hits fighters now.
- [x] **Endless: enemies hit for 100 to 200** (b2free wave 11): the Horde ramps over the first 30 endless waves. Endless bot run loses at about the same time as before (~12 min); needs a play-test.
- [x] **Endless: buildings level too fast** (b2free wave 13): endless resource buildings grow 1.25 times a level, with the price 1.4 times. Campaign unchanged.
- [x] **Endless: buy more buildings** (b2free wave 17): the endless tray offers missing buildings first; then a queen's hall (trains the elite twice as fast) and extra unit buildings. Queen's hall is endless-only.
- [x] **Endless: pan to the right side** (b2free wave 7): pan buttons beside the minimap; minimap and pan now work in books 2 and 3.
- [ ] **Book 2 too difficult** (c6l3 wave 13): campaign balance unchanged by this build. The bot still flags chapters 3 and 10 as hard and 6, 9, 14 and 15 as easy. Needs a play-test pass, then press numbers.
- [ ] **Gold trickle and kill rewards** (b2c1l1 waves 5 and 7): built in 0.10.0 and confirmed by test. Mark done in the table after play.
- [ ] **Fun curve / 15 minute break** (c1l1 wave 7, c1l2 waves 1 and 13): built as a play-time break (10 minutes of play makes the next level tougher; losing it asks for a 15 minute break). Tune the numbers in `F.BREAK` after play.
- [x] **Fireball from mages as a counter to the catapult** (free-for-all wave 177): a mage's fireball rains on an enemy catapult within 600, at a cost of 35% of its health.

## Notes from the Books page (1 Dec 2026)
Story and narration (to do, written in `research/lessons_narrative.md`):
- [ ] Book 4, page 1 (5/5): tweak the narration voices a little more; add a little dust in the air, a child's view of not knowing who you are or what matters, and a sad beginning (lost, parents and siblings forgotten).
- [ ] Book 4, page 4: too many "said" lines. Show a change of voice by who is talking (a turn, a movement), and keep the author's voice around the words without tags like "she yelled, she cried".

- [ ] Book 4, page 60 (22:49, 2/5): the book jumps off after "pay me wage"; add three or four more steps for a satisfying resolution; who is leaking the money.
- [x] Book 4, page 46 (23:07, 5/5): an endings showcase with a celebration at the bottom of the page, a trophy room (seen ones first, unseen faded with question marks), and a short line per trophy. Built in 0.19.6. Publishing hook is in `research/lessons_narrative.md`.
- [ ] Book 4, page 46 (23:17, 5/5): most endings end in old age and death; make many end healthy, romantic and happy, into adulthood. The book can end without a final ending. Large timeline change: archive book 4 as the next version and start a new one.
- [ ] Book 4, page 11 (22:52, no rating): too many characters at once; introduce the world's characters in small steps over several phases.
- [ ] Book 4, page 1 and 4: narration and voice notes (above).

Stubs (done: logged here and marked done in the family table):
- [x] Book 4, page 60 (22:50, 2/5): stubs that map out the storyline, so it can come back later.
- [x] Book 4, page 95 (23:01, 4/5): more stubs here to flesh out the story.
- [x] Book 4, page 176 (23:01, 4/5): the story should continue here; do some stub work.

## Lore (`lore/`, drafts for review)
- [ ] Pick a lore draft (`lore/drafts/draft-a.md` one Heart, three commanders; `draft-b.md` three clocks), or mix them. Then rewrite `lore/outline.md`.
- [ ] Decide the open questions at the end of `lore/outline.md`.
- [ ] Review the chapter books (`lore/books/`): bibles, beat sheets, chapter 1 of each. Then the remaining chapters are drafted.

## Next (after Jimmy plays it)
- [ ] Book 3: play-test the prebuilt set (no placement). The bot cannot flank, so its book 3 numbers are a floor.
- [ ] Play-test the review changes: tray multipliers (1X from chapter 3, 2X from chapter 4, 4X from chapter 6, priced 15/40/110/300), 8x chain cap, five-target splash, castle stones from chapter 2, enemy gears training up the hill, refresh at 5 + 5 per five gears, fun curve hidden behind ⚙️ (Fun curve).
- [ ] Play-test 0.13.0: queen's hall and endless tray, endless Horde ramp, play-time break, mage rain, pan buttons on the minimap.
- [ ] Answer `convo v0.6.md` (fun curve, prices, champions, castle strength).
- [ ] Answer `convo v0.5.md` (which fighter is each culture's star, a bigger look for the star, the pace of a spearman gear, culture enemies).
- [ ] Elephant for the Indian tank, chariot for the Egyptian knight, horses off for the Aztecs.
- [ ] Answer `convo v0.4.md` (champion wait, castle strength, tower rebuild).
- [ ] Push the late game harder (the bot still wins chapters 6 to 8 with no leaks).
- [ ] Device test on iPad: touch drag, pinch, sound, battery, speed on long battles.
- [x] Read the first notes from ⚙️ (`/review-notes-and-update`). Reviewed 2026-11-30; see "Review notes" above.
- [ ] Apply `supabase/001_fgw_notes.sql` when Jimmy asks (test first), then record it in `04 AI/Supabase/brief.md`.
- [ ] Record the narration again (en-gb, a voice per character): `python3 -I tools/audio_status.py` lists what is left.
- [ ] Tune from real play: heart period, tick counts, wave sizes (`research/balance.md` lists the knobs).

## Ideas
- [x] Voices for the Rust King and other characters (a cast, as in Adventure). Done in 0.18.0: `tools/lore_voices.json`.
- [ ] Real chariot for the Egyptian knight; a cannon for the Japanese siege unit.
- [ ] Per-style music tint.
- [ ] Gear that links lanes; two hearts on late levels.
- [ ] More specials (frost, healing banner).
- [ ] Per-style music tint (different mode per art style).
- [ ] Hand-made levels for later chapters instead of generated layouts.
- [ ] Tap-and-hold a fighter or gear for a full card (counters shown as pictures).
- [ ] `/summarize-code` page once the code settles.
