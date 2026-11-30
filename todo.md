# Felix Gear Wars — todo

## Review notes (Supabase `fgw_notes`, reviewed 2026-11-30: 22 notes, 13 open)
Checked against the code. Nothing in the table was changed; mark a note `done` in the table once it is played and confirmed.
- [ ] **Heart ticks only turn gears** (c1l1, 0.2.0): built in `sim.js` (gears fill on each quarter-turn tick). Play-test, then mark done.
- [ ] **Army limit** (c1l2 wave 13, 0.2.0): the player cap is `F.armyCap` per unit kind; enemies use `maxEnemy`, which is only set to match in free-for-all. Campaign enemies are capped at `F.MAX_UNITS`, not the player's cap. Decide: match enemy cap to yours, and show the army size on the HUD.
- [ ] **Gears stop at 8 units** (c1l2 wave 3, 0.2.0): the per-kind caps are the likely cause. Reproduce the level in the bot before changing anything.
- [ ] **Shuriken hits fortresses and towers** (c6l3, 0.12.0): `updateProj` in `sim.js` damages enemy structures in the shuriken's path. Note asks it not to. Rule change: `sim.js`.
- [ ] **Endless: enemies hit for 100 to 200** (b2free wave 11, 0.12.0): the enemy power rises faster than the player's buildings. Balance pass with `tools/balance_book2.py`.
- [ ] **Endless: buildings level too fast, two stars is too much** (b2free wave 13, 0.12.0): the resource upgrade multiplies 1.4 per level with no cap, so the late game outpaces the enemy. Tune the upgrade curve (`F.TRAIN_BOOK`/`balance.md`); unit buildings still stop at level 3 (note asks for infinite upgrades).
- [ ] **Endless: buy more buildings** (b2free wave 17, 0.12.0): after one of each resource building, offer a queen or champion building, and allow more copies of a unit building. Not built.
- [ ] **Endless: pan to the right side** (b2free wave 7, 0.12.0): battlefield pan is drag-only (`game.js`). Add an edge scroll or a mini-map jump.
- [ ] **Book 2 too difficult** (c6l3 wave 13, 0.12.0): compare to book 1; re-tune press numbers in book 2.
- [ ] **Gold trickle and kill rewards** (b2c1l1 wave 5 and 7, 0.9.1): both built in 0.10.0 (base trickle with a settings slider; kills pay more by level). Confirm in play, then mark done.
- [ ] **Fun curve** (c1l1 wave 7, c1l2 wave 1 and 13): the reset is per level, not per play. Cooldown idea (15 minutes, take-a-break boss and card) is not built.
- [ ] **Fireball from mages or Moz** as a counter to the catapult (free-for-all wave 177): not built.

## Next (after Jimmy plays it)
- [ ] Play-test the review changes: tray multipliers (1X from chapter 3, 2X from chapter 4, 4X from chapter 6, priced 15/40/110/300), 8x chain cap, five-target splash, castle stones from chapter 2, enemy gears training up the hill, refresh at 5 + 5 per five gears, fun curve hidden behind ⚙️ (Fun curve).
- [ ] Answer `convo v0.6.md` (fun curve, prices, champions, castle strength).
- [ ] Answer `convo v0.5.md` (which fighter is each culture's star, a bigger look for the star, the pace of a spearman gear, culture enemies).
- [ ] Elephant for the Indian tank, chariot for the Egyptian knight, horses off for the Aztecs.
- [ ] Answer `convo v0.4.md` (champion wait, castle strength, tower rebuild).
- [ ] Push the late game harder (the bot still wins chapters 6 to 8 with no leaks).
- [ ] Device test on iPad: touch drag, pinch, sound, battery, speed on long battles.
- [x] Read the first notes from ⚙️ (`/review-notes-and-update`). Reviewed 2026-11-30; see "Review notes" above.
- [ ] Apply `supabase/001_fgw_notes.sql` when Jimmy asks (test first), then record it in `04 AI/Supabase/brief.md`.
- [ ] Tune from real play: heart period, tick counts, wave sizes (`research/balance.md` lists the knobs).

## Ideas
- [ ] Voices for the Rust King and other characters (a cast, as in Adventure).
- [ ] Real chariot for the Egyptian knight; a cannon for the Japanese siege unit.
- [ ] Per-style music tint.
- [ ] Gear that links lanes; two hearts on late levels.
- [ ] More specials (frost, healing banner).
- [ ] Per-style music tint (different mode per art style).
- [ ] Hand-made levels for later chapters instead of generated layouts.
- [ ] Tap-and-hold a fighter or gear for a full card (counters shown as pictures).
- [ ] `/summarize-code` page once the code settles.
