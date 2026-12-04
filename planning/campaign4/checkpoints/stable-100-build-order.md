# Stable build: 100 people (free play, current rules)

Saved 4 Dec 2026 from the sweep `stable-100` (`planning/campaign4/pop-maps/stable-100.json`).

This replaces the older 100 checkpoint (`pop-100-build-order.md`), which was built under the rules before the 4 Dec changes.

## Result

- 11 of 12 games balanced (seeds 0 and 1, six valleys each), at 3421 to 4219 s. One game (seed 0, valley 0) was still short of wood at 4800 s.
- 100 people reached at a median of 59:59 (range 52:00 to 65:19).
- No manor is built by 100 people. The manor needs the herb garden, apothecary, butcher, chandlery, keep and school built, and remedy and soap made; in these runs that chain is not finished by 100 people.
- Cottages: 2 to 4 per valley, from about 42 minutes.

## Settings

- Rules: the current code on this branch (PR #85) (the 4 Dec rules: starting stock 20 wood, 20 stone, 50 food; hut 2+1, shack 4+2, cottage 8+4, manor 16+8; homes by phase, huts 2x from 25 people and 2x again from 50; shack needs milk, beer, sausages; cottage needs cheese and clothing; manor needs remedy, soap, a school and a keep; hunting capped at 2 lodges and fishing at 1 in free play; taverns for food capped at 2).
- Weights: the file defaults (`D.ASSIST.tune`): freeCarryShare 0.3, freeHomeSlack 2, idleHoard 100, parallel 3, idleChain 1.
- Sawmill target (`D.ASSIST.ratio.sawmill`): one sawmill, a second at 30 people, a third at 60; planks kept at 10. This was the change that made the stable builds; a sawmill every 20 people (the first try) cost too much wood and was dropped.
- Games: six valleys on seed 0 and six on seed 1, pinned (`C4_WORLD`, `C4_SEED`). Sweep tags: `stable-50c` (to 50) and `stable-100` (to 100). History rows are in `research/campaign4-pop-runs.json`; the charts in `planning/campaign4/pop-maps/`.

## Build list (median finish time, people, and how many runs built it by 100)

| # | Median time | People | Building | Built by 100 (median count) | Runs (of 12) |
|---|---|---|---|---|---|
| 1 | 0:00 | 5 | townhall | 1 | 12 |
| 2 | 0:21 | 5 | forester | 4 | 12 |
| 3 | 0:31 | 5 | sawmill | 1 | 12 |
| 4 | 2:37 | 5 | mason | 9 | 12 |
| 5 | 3:48 | 7 | house | 21 | 12 |
| 6 | 4:06 | 7 | barn | 1 | 12 |
| 7 | 5:02 | 7 | pasture | 1 | 12 |
| 8 | 6:12 | 7 | farm | 4 | 12 |
| 9 | 6:59 | 7 | sty | 1 | 12 |
| 10 | 16:08 | 27 | hunting | 2 | 12 |
| 11 | 17:15 | 30 | mill | 2 | 12 |
| 12 | 21:41 | 35 | fishery | 1 | 12 |
| 13 | 22:30 | 36 | bakery | 2 | 12 |
| 14 | 34:59 | 50 | cheesemaker | 1 | 12 |
| 15 | 35:30 | 52 | sheepfold | 1 | 12 |
| 16 | 36:15 | 52 | weaver | 1 | 12 |
| 17 | 36:41 | 53 | tailor | 1 | 12 |
| 18 | 37:18 | 54 | brewery | 1 | 12 |
| 19 | 38:04 | 54 | bar | 2 | 12 |
| 20 | 42:03 | 61 | cottage | 4 | 12 |
| 21 | 45:54 | 66 | store | 2 | 12 |
| 22 | 46:10 | 68 | school | 1 | 12 |
| 23 | 48:07 | 69 | shack | 2 | 6 |

Reached 100 people: median 59:59, range 52:00 to 65:19 (12 runs)


## Known limits

- Wood is the first shortage at 100 people (valley 0 on seed 0 never balanced).
- Food is thin: 4 farms, 2 mills and 2 bakeries at 100 people, against 1 food a day for each person.
- Masons: nine by 100 in the median run; more than the stone needs in most valleys.
- Shacks are built only in some valleys (0 to 3).
- The assist sees a shortage, not its cause. The planner described in the chat would be the fix.
