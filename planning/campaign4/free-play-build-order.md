# Free play build order, and chapter goals worked back from it (proposal)

From six free-play valleys with the 4 Dec assist defaults (mean 18:11 to 100 people; 980 s to 1229 s in these runs, reaching 100 at 16:20 to 20:29). Median game second when each building first appears, and the people living then. Made with `tools/c4_pop_check.js` (`firsts` in `--json`). Nothing here is built into the game yet.

| Order | Building | 1st at | People then | Also |
|---|---|---|---|---|
| 1 | Town hall | 0 s | 5 | |
| 2 | House | 8 s | 7 | 2nd 28 s, 3rd 65 s, 5th 128 s |
| 3 | Farm | 20 s | 7 | |
| 4 | Mill | 37 s | 9 | |
| 5 | Bakery | 46 s | 9 | bread chain done by one minute |
| 6 | Sawmill, barn, pasture | 65 to 89 s | 11 | |
| 7 | Store | 98 s | 11 | 2nd at 839 s |
| 8 | Hunting lodge | 228 s | 26 | 5 by 431 s |
| 9 | Forester | 268 s | 32 | 3 of 6 valleys; 4 more by 463 s |
| 10 | Fishery | 294 s | 32 | 5 by 465 s |
| 11 | Bar | 639 s | 57 | |
| 12 | School | 762 s | 66 | |
| 13 | Brewery | 773 s | 67 | |
| 14 | Mason | 823 s | 56 | only 2 of 6 valleys need one |
| 15 | Sheepfold, weaver | 829, 876 s | 67, 80 | |

What it shows: the bread chain and the wood chain come first, together, in the first 100 seconds, with homes keeping ahead of the people. Raw-material huts (hunting, forester, fishery) wait until about 25 to 30 people. The social buildings (bar, school) and cloth wait until about 60 people, and the market is not needed at all to reach 100.

## Proposed chapter goals (worked backwards)
Each chapter teaches one step of that order, and its goal is the state free play is in at that point. Numbers are the free-play values; give a level a margin (about 1.5 times the time) so a person can play it.

| Chapter | Teach | Goal (free-play state) |
|---|---|---|
| 1 | hut, forester, mason, hunter, the bread chain | bread chain running, 9 people, by 60 s of assist play |
| 2 | sawmill, barn, store, cheese, tavern | wood and planks stocked, 11 people, 3 homes, store built |
| 3 | market, tools, clothing | 26 people, hunting and fishery running |
| 4 | cottages | homes ahead of people: room for people + 2 at all times |
| 5 | school, remedies, manors | 60 people, school and bar built, food at least 1.5 per person |
| 6 to 7 | free play | 100 people and the balance held (wood 30, stone 30, planks 10, food at least the people) for five minutes |

Open question for Felix and Jimmy: should the level goals be shown as a short checklist on the level (the milestones above), with the stars given for beating the free-play pace?

## The full build order to 100 people (best setting, round 7)

Recorded by `tools/c4_pop_sweep.js` (round 7, tag `R7-genealogy-round7`, control row: carriers 0.36, hoard 70, six valleys, seed 0). Each building is the median game second it first appears over the six valleys, with the people living then and how many of it were built by the moment the valley reached 100 people. The valley range is in the round 7 page's JSON.

Population milestones (median game time, first reached in the trace; range in brackets):

| People | Median | Range |
|---|---|---|
| 25 | 3:35 | 3:04 to 7:10 |
| 50 | 7:56 | 7:10 to 12:16 |
| 75 | 11:31 | 11:16 to 16:25 |
| 100 | 15:08 | 13:49 to 19:02 |

| # | Time | People then | Building | Built by 100 people | Valleys |
|---|---|---|---|---|---|
| 1 | 0:00 | 5 | Town hall | 1 | 6/6 |
| 2 | 0:08 | 7 | House | 28 | 6/6 |
| 3 | 0:20 | 7 | Farm (grain) | 1 | 6/6 |
| 4 | 0:37 | 9 | Mill | 1 | 6/6 |
| 5 | 0:46 | 9 | Bakery | 1 | 6/6 |
| 6 | 1:04 | 10 | Sawmill (planks) | 1 | 6/6 |
| 7 | 1:19 | 11 | Barn (feed) | 1 | 6/6 |
| 8 | 1:29 | 11 | Pasture (milk) | 1 | 6/6 |
| 9 | 1:38 | 11 | Store | 1 | 6/6 |
| 10 | 4:40 | 35 | Fishery | 6 | 6/6 |
| 11 | 4:41 | 35 | Hunting lodge | 6 | 6/6 |
| 12 | 7:32 | 39 | Forester | 3 | 4/6 |
| 13 | 8:55 | 59 | School | 1 | 6/6 |
| 14 | 9:07 | 63 | Brewery | 1 | 6/6 |
| 15 | 9:15 | 63 | Sheepfold (wool) | 1 | 6/6 |
| 16 | 9:46 | 66 | Bar | 2 | 6/6 |
| 17 | 10:27 | 70 | Weaver (cloth) | 1 | 6/6 |
| 18 | 10:31 | 55 | Mason | 1 | 2/6 |

Notes: the first nine steps are single economy buildings that bring the valley to about 11 people by 1:40; houses keep pace throughout. Fishing and hunting come in together at about 4:40, and the forester is late (about 7:30) because the starting wood lasts. The mason appears in only two valleys, so it is not a fixed step. This is the setting's own behaviour, not a proven optimum, and the times include the assist's waiting.

## Full build list, the control setting (carriers 0.36, hoard 70), two seeds

Twelve runs: six valleys on seed 0 (round 7, `R7-genealogy-round7`) and six on seed 1 (round 9, `R9-genealogy-round9-seed1`). Median game time, the people living at that moment, and how many runs had it. Every run reached 100 people (each run's own time: median 16:36, range 13:37 to 20:21).

Population milestones (median): 25 people at 3:34, 50 at 8:41, 75 at 13:48, 100 at 16:55.

| # | Time | People | Building | Built by 100 people | Runs (of 12) |
|---|---|---|---|---|---|
| 1 | 0:00 | 5 | Town hall | 1 | 12 |
| 2 | 0:08 | 7 | House 1 | | 12 |
| 3 | 0:20 | 7 | Farm (grain) | 1 | 12 |
| 4 | 0:28 | 9 | House 2 | | 12 |
| 5 | 0:37 | 9 | Mill | 1 | 12 |
| 6 | 0:46 | 9 | Bakery | 1 | 12 |
| 7 | 1:02 | 9 | Sawmill (planks) | 1 | 12 |
| 8 | 1:06 | 11 | House 3 | | 12 |
| 9 | 1:21 | 11 | Barn (feed) | 1 | 12 |
| 10 | 1:24 | 11 | Pasture (milk) | 1 | 12 |
| 11 | 1:39 | 11 | Store | 1 | 12 |
| 12 | 1:59 to 2:46 | 13 to 23 | Houses 4 to 9 | | 12 |
| 13 | 3:07 | 25 | House 10 | | 12 |
| 14 | 6:09 | 29 | House 11 | | 12 |
| 15 | 6:14 | 31 | House 12 | | 12 |
| 16 | 6:19 | 33 | House 13 | | 12 |
| 17 | 6:34 | 36 | Hunting lodge | 6 | 12 |
| 18 | 6:48 | 36 | Fishery | 6 | 12 |
| 19 | 7:42 | 38 | Forester | 2 | 5 |
| 20 | 8:12 | 46 | House 14 | | 12 |
| 21 | 9:43 | 51 | House 15 | | 12 |
| 22 | 9:51 | 57 | House 16 | | 12 |
| 23 | 10:04 | 42 | Mason | 2 | 3 |
| 24 | 11:12 | 67 | Bar | 2 | 12 |
| 25 | 11:37 | 68 | School | 1 | 12 |
| 26 | 11:46 | 69 | Brewery | 1 | 12 |
| 27 | 11:58 | 69 | Sheepfold (wool) | 1 | 12 |
| 28 | 12:18 | 62 | House 17 | | 12 |
| 29 | 12:26 | 68 | House 18 | | 12 |
| 30 | 12:29 | 77 | Weaver (cloth) | 1 | 12 |
| 31 | 12:38 | 73 | House 19 | | 12 |
| 32 | 14:51 | 80 | House 20 | | 12 |
| 33 | 15:00 | 82 | House 21 | | 12 |
| 34 | 15:08 | 85 | House 22 | | 12 |
| 35 | 15:52 | 90 | House 23 | | 12 |
| 36 | 15:54 | 93 | House 24 | | 12 |
| 37 | 16:16 | 96 | House 25 | | 12 |
| 38 | 18:15 | 103 | House 26 (past 100) | | 12 |
| 39 | 18:27 | 106 | House 27 | | 12 |
| 40 | 19:22 | 111 | House 28 | | 12 |
| 41 | 20:26 | 118 | House 29 | | 12 |

Houses 30 and later appear in fewer runs (the longest run had 40 houses); I have not checked why. The house times are medians, so they are not in step order across runs.

Notes: houses keep ahead of the people, so the population passes 100 only after houses 25 and 26. Houses 1 to 25 were all built before 100 people in every run; the forester and mason are optional steps, and no building type appears after the weaver before 100 people in these runs.
