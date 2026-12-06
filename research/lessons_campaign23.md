# Campaigns 2 and 3: balance lessons (harness rounds)

Made with `tools/b23_harness.js` (skill `train-ai-harness-c23`). Pages and JSON: `planning/campaign23/maps/`. No rules were changed in these rounds. Unit attack, defence and hit points are inherited from Campaign 1 and are not touched.

## What the code does (5 Dec)

- A unit building's level only shortens training (x1/(1+0.25 per level)). Units always leave a building at star level 1. In the chapters unit buildings stop at level 3.
- The Horde reaches star level 2 and 3 (x2.2, x4.6 stats) along the fun curve. Waves are sized by power, from the player's own strength times a ratio on the fun curve.
- The level ends at 7 minutes when the Horde fades, so "won" is not "fought well". Judge by stars and the share of lives lost.

## Round 1 (baseline, 3 seeds, all levels)

| book / policy | win | lives lost | stars | idle unit buildings |
|---|---|---|---|---|
| 2 balanced | 67% | 89% | 0.67 | 74% |
| 2 eco | 98% | 63% | 1.16 | 52% |
| 2 army | 32% | 92% | 0.37 | 77% |
| 3 balanced | 76% | 67% | 1.16 | 58% |
| 3 eco | 89% | 63% | 1.27 | 47% |
| 3 army | 43% | 81% | 0.71 | 79% |

- Campaign 2: the army on the field averages under one unit. Wins come from the fade.
- Idle buildings wait for **food** (e.g. 3 book 3 level 8.4: 3252 idle seconds for food, 0 for anything else), while gold sits unspent (700 to 1100).
- No policy gets 3 stars regularly (best average 1.3).

## Round 2 (one lever, 2 seeds, balanced and eco)

Expected: enemy stars capped helps most; farms x2 fixes idle buildings. Found:

- **Enemy stars capped at 1 made it worse** (book 2 balanced 58% to 15%). A wave is sized by power, so fewer stars means more, weaker units and the same total threat. Stars are not the cause.
- **Faster training (x0.7) made it worse** (book 2 balanced 58% to 5%). **Waves are sized from the player's strength, so a stronger army gets a bigger wave**: a buff that only makes the army stronger is partly cancelled.
- **Farms x2 helped book 2 most** (balanced 58% to 93%), so food supply is the book 2 bottleneck. In book 3 it did nothing for eco.
- All resources x1.5 and cost x0.6 cut idle time but did not raise wins for the simple policies.

## Round 3 (stars from building level, a what-if, policies smith and eco)

- One star per two building levels: no change. Buildings average level 2.9 in 7 minutes, so units never reach star 2.
- One star per level: book 3 power ratio doubled (0.24 to 0.49), but wins fell (80% to 72%): again the waves grew with the army.
- Book 2 army stays about 0.6 whatever the star rule: the economy never gets an army out.

## What this says

1. The harness cannot yet tell "too strong" from "too easy to starve". The simple policies are weak players. A real player does better, so these numbers are for comparing settings, not for the true win rate.
2. The wave-sizing rule (strength-following) mutes unit-side buffs. To make the player feel stronger, change what the waves follow (the ratio, `rLow`, `rPeak`, `rIdx`, the press tables), or make stronger units cost something the waves do not count.
3. Book 2 needs food first. Book 3's resource rate (x1.6) already helps.
4. Upgrades are too slow to matter inside 7 minutes (price x1.25, output x1.4 per level, and wood also feeds units). Stars from building level need either cheaper early upgrade levels or a faster first level.

## Next

Agree a target with Felix and Jimmy before changing a rule (for example: balanced policy 3 stars on half the levels, eco on most, army worse). Then test combinations: farms, early upgrade price, wave ratio together. Add a `--trace` run for the levels that fail.

## Target (Jimmy, 5 Dec)

Felix is a child and likes to click. **2 stars means he paid attention** (a clicker policy with no plan should get 2). **3 stars means he is developing a strategy** (the eco and balanced policies). Stars are 3 at 10% of lives lost or less, 2 at 40% or less. Increase farms; do not be stingy.

## Round 4 and 5 (clicker policy added)

- Farms x2 to x4: book 2 clicker 0.92 to 1.3 stars, then flat. Food idle fell from 92% and 98% to 0% and 2%; wood, runes and gold are the next idle causes. **Farms are now x3 in `js/data.js`** (the rule change of this round).
- All other resources up as well made **book 2 worse** (clicker 1.34 to 0.19 stars at x3). More income trains more units, a live army raises the wave (`playerPower`), and book 2's army still dies at once (average 1 unit).
- Waves x0.7 (press) with all resources x3 is the only lever that moved the stars: book 3 clicker 1.64, balanced 1.73, eco 1.82 (leaks 42%, 40%, 35%). Book 2 stayed near 1.0 to 1.3.
- `playerPower` counts each unit building at full potential output, whether or not it produces, and the `*_LEVEL_PRESS` tables were tuned against the old starved economy. Both are the next things to look at.

## Next

1. Book 2: why does a trained unit die at once (army 0.6 to 0.9)? Trace one level with `diagnose`, check where the units walk to and what the enemy is at that moment.
2. Wave sizing: count actual production, not building potential; re-tune the press tables (`tools/balance_tune.js`) for the new economy. Aim: clicker 2 stars, balanced and eco 3 stars, army-only worse.
3. Early upgrade price, so building level (and later stars) matters inside 7 minutes.

## Round 6 to 9: the wave retune (5 Dec) and the slider

**Rule changes made** (all in `js/data.js`, plus the settings page):
- Farms x3 (round 4).
- Wave size: `B2_MODE_PRESS` x0.5 (easy 0.67, medium 0.656, hard 0.927); `B3_MODE_PRESS` x0.43 (easy 0.335, medium 0.30, hard 0.454). The per-level tables are unchanged, so each level keeps its own shape.
- Settings: the old Challenge slider (60% to 140%) is now **Wave size, 10% to 120% of the tuned size**, in `index.html` and `campaign3.html`. A saved value outside the range is clamped. It multiplies every wave of every book, as Challenge did.

**Result (medium, 3 seeds, clicker policy = a child who just clicks):** book 2 2.03 stars, book 3 1.95 (was 0.92 and 1.08 at the start of the day). Win rate 100% for every policy. Hard mode: 1.93 and 1.87 (round 9), only a little harder than medium.

**What the sweep taught (wave size x1.0, x0.7, x0.5, x0.35, x0.25):**
1. Stars rise smoothly as waves shrink: book 2 clicker 1.34, 1.73, 2.00, 2.13, 2.19.
2. **No policy beats another by more than about 0.1 stars at any wave size.** Eco, balanced, army-only and the clicker finish together. The economy and the upgrades do not yet buy a better result, because the wave grows with the army (`playerPower`) and a trained unit dies fast. So the 3-star goal (some strategy) is **not met**: no policy gets 3 stars, even at x0.25.
3. About 17 to 20% of lives leak even at x0.25: they leak before any army exists (the first waves), and 3 stars needs 10% or less. Opening the first waves more gently, or a free starting squad, would fix that without changing strength.
4. The harness policies do not move fighters, choose lanes, use the hero or flank, so they are not the strategy the target talks about. A 3-star path may exist in play that the harness cannot see.

**Open items (not done):**
- Book 2: a trained unit dies at once (army about 1). Trace it.
- `playerPower` counts building potential, not production. Making waves follow strength less (a blend with a fixed per-level strength) is the way to let strategy pay. Test it in the harness first (a `tune` key), then move it to `js/sim.js`.
- Gentler first waves or a starting squad, to bring the 3-star floor under 10%.
- Earlier, cheaper upgrades, so building levels (and stars from building level) matter inside 7 minutes.
- Add lane and hero play to a harness policy so 3 stars can be tested.

## Round 10 to 12: the start of campaign 2 (6 Dec)

**Problem (reported):** "lots of issues starting out." The harness showed it: a clicker lost 43 to 52% of its lives on levels 1.1 to 1.3 (1 star), while chapters 2 and 3 cost it almost nothing. The early levels were the hardest, backwards.

**Cause (found in the trace of level 1.1):**
- Chapter 1 has no market (it unlocks in chapter 2), so gold came only from the trickle, 1 coin per 8 s. Every spearman and archer cost 5 gold, so training was capped near 1.5 units a minute while food (after farms x3) piled up unused (330 by minute 2).
- The first wave was launched at second 0, before any building stood.
- Units came out one at a time and walked alone into the Horde.

**Fixes (rules, `js/data.js` and `js/sim.js`):**
- Campaign 2 spearman and archer cost no gold (`F.TRAIN_BOOK[2]`).
- `F.START_GRACE = 30`: the first wave of books 2 and 3 waits 30 s.
- A rally line (`F.RALLY`, `P.rallyHold`): units gather and go together. **Off by default** (`min: 0`). On campaign 2 chapters 1 to 3 it added about 0.1 stars (2.62 to 2.76); it is not tested on book 3, so it stays off until it is.

**Result (round 11, book 2 chapters 1 to 3, 3 seeds, clicker):** 2.62 stars, 9% of lives lost. Round 12, all levels, 2 seeds: clicker 1.91 stars in both books, win 100%; levels 1.1 to 1.5 now give 2, 2, 2, 2.5, 2 stars.

**Still open:** late book 3 (chapters 7 to 10) and level 2.8.5 give a clicker 1 star; no policy reaches 3 stars anywhere (waves follow the army, and the first waves leak before an army exists). The earlier list stands: make waves follow strength less, test the rally on book 3, and add lane and hero play to a policy.

## Round 13: Jimmy's rules (6 Dec). Harness set aside, rules made directly

Jimmy felt the harness was not working and asked for rules instead:
- **Twice the unit cap for the player**: `F.ALLY_CAP_MUL = 2`. Per fighter 10 where the enemy has 5; the army 100 where the enemy has 50 (books 2 and 3).
- **Unit buildings to level 6, one star per level** (it was 3, and units always came out at star 1). The unit's star level is the building's level, so the campaign 1 star behaviours work with no new code: wait for the group (2), skills (3), fall back when hurt (4), heal (5), the crown and boss size (6). One upgrade price curve for all buildings (the old unit price was not monotone: level 2 cost more than level 3). The popup shows the stars.
- **Every book 2 level starts with a farm, a sawmill and a market** (`F.START_BUILDINGS`), free, on the first plots; the market now unlocks in chapter 1. The gold-free spearman and archer of round 11 are back to 5 gold, since gold now flows from the start.

**Check (round 13, 2 seeds, all levels):** clicker 2.11 stars in book 2 and 1.94 in book 3, win 100%, levels 1.1 to 1.5 at 2 to 2.5 stars. Still weak for a clicker: late book 3 (levels 3.8.1, 3.8.5, 3.9.x, 3.10.5). The harness policies do not show a payoff for the stars (smith, which upgrades unit buildings first, gets 2.03 against the clicker's 2.11), because waves still grow with the army and the policies never use the star behaviours on purpose. Whether the stars feel strong is a question for play, not for this harness.
