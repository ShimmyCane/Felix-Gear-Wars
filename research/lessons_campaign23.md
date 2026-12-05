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
