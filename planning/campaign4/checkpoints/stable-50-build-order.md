# Stable build: 50 people (free play, current rules)

Saved 4 Dec 2026 from the sweep `stable-50c` (`planning/campaign4/pop-maps/stable-50c.json`).

"Stable" here means the balance holds for five minutes after the target: wood 30, stone 30, planks 10, and one food per person.

## Result

- 12 of 12 games balanced (seeds 0 and 1, six valleys each), at 2492 to 3512 s.
- 50 people reached at a median of 33:59 (range 28:00 to 37:00).
- Shortfalls after 50 people: a few samples in the worst valleys, mostly wood (see the chart).

## Settings

- Rules: the current code on this branch (PR #85) (the 4 Dec rules: starting stock 20 wood, 20 stone, 50 food; hut 2+1, shack 4+2, cottage 8+4, manor 16+8; homes by phase, huts 2x from 25 people and 2x again from 50; shack needs milk, beer, sausages; cottage needs cheese and clothing; manor needs remedy, soap, a school and a keep; hunting capped at 2 lodges and fishing at 1 in free play; taverns for food capped at 2).
- Weights: the file defaults (`D.ASSIST.tune`): freeCarryShare 0.3, freeHomeSlack 2, idleHoard 100, parallel 3, idleChain 1.
- Sawmill target (`D.ASSIST.ratio.sawmill`): one sawmill, a second at 30 people, a third at 60; planks kept at 10. This was the change that made the stable builds; a sawmill every 20 people (the first try) cost too much wood and was dropped.
- Games: six valleys on seed 0 and six on seed 1, pinned (`C4_WORLD`, `C4_SEED`). Sweep tags: `stable-50c` (to 50) and `stable-100` (to 100). History rows are in `research/campaign4-pop-runs.json`; the charts in `planning/campaign4/pop-maps/`.

## Build list (median finish time, people, and how many runs built it by 50)

The counts for buildings after 50 people are 0 because they finish later; the row still shows when they first appeared.

| # | Median time | People | Building | Built by 50 (median count) | Runs (of 12) |
|---|---|---|---|---|---|
| 1 | 0:00 | 5 | townhall | 1 | 12 |
| 2 | 0:21 | 5 | forester | 4 | 12 |
| 3 | 0:31 | 5 | sawmill | 1 | 12 |
| 4 | 2:37 | 5 | mason | 4 | 12 |
| 5 | 3:48 | 7 | house | 13 | 12 |
| 6 | 4:06 | 7 | barn | 1 | 12 |
| 7 | 5:02 | 7 | pasture | 1 | 12 |
| 8 | 6:12 | 7 | farm | 3 | 12 |
| 9 | 6:59 | 7 | sty | 1 | 12 |
| 10 | 16:08 | 27 | hunting | 2 | 12 |
| 11 | 17:15 | 30 | mill | 2 | 12 |
| 12 | 21:41 | 35 | fishery | 1 | 12 |
| 13 | 22:30 | 36 | bakery | 2 | 12 |
| 14 | 34:59 | 50 | cheesemaker | 0 | 12 |
| 15 | 35:30 | 52 | sheepfold | 0 | 12 |
| 16 | 36:15 | 52 | weaver | 0 | 12 |
| 17 | 36:41 | 53 | tailor | 0 | 12 |
| 18 | 37:18 | 54 | brewery | 0 | 12 |
| 19 | 38:03 | 54 | bar | 0 | 11 |
| 20 | 38:35 | 57 | shack | 0 | 3 |
| 21 | 40:41 | 59 | cottage | 0 | 11 |
| 22 | 44:23 | 62 | store | 0 | 7 |
| 23 | 44:31 | 62 | school | 0 | 7 |

Reached 50 people: median 33:59, range 28:00 to 37:00 (12 runs)


## What was tried

- The same rules with no sawmill target (`stable-50`): 9 of 12 balanced, 50 reached at 21 to 29 minutes. Three runs were short of planks at the end, so they did not balance by 3600 s.
- A sawmill every 20 people (`stable-50b`): only 6 of 12 balanced. The planks cost wood, and wood was then short, so the 50 was reached later (28 to 37 minutes).
- A second sawmill at 30 people (`stable-50c`, this build): 12 of 12 balanced, 50 reached about five minutes later than the first try.

## Known limits

- Food is thin: 3 to 4 farms, 2 mills and 2 bakeries by 50 people.
- Hunting (2) and fishing (1) are capped; the food must come from farms.
- No cottage, shack or manor is built before 50 people, and no tavern beyond two.
- The assist does not see a shortage's cause: it adds a sawmill when planks are short, and does not check whether wood is the real bottleneck. This is what the next step (a shortage planner in the assist) is for.
