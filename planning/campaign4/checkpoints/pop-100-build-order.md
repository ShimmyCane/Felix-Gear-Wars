# Checkpoint: the 100-people build order (free play)

Saved as a checkpoint on 4 Dec 2026, from the commit that closes round 9 (`e4f746a`) and the build list commit (`74b7ea5`).

- Setting: carriers 0.36 (`freeCarryShare`), hoard 70 (`idleHoard`), home slack 2, parallel 3, idle chain 1. All other weights at the file defaults.
- Data: 12 runs (six valleys on seed 0 in round 7, six on seed 1 in round 9). Every run reached 100 people.
- The times are game times when a building is finished (`firsts` counts finished buildings, not sites).
- What it is: the baseline for the 100 to 200 training. It is what the assist does on this setting, not a proven optimum.
- Known limits: the forester and mason are not in every run; no cheese maker, shack, cottage or manor is built by 100 people; food is thin around 10 minutes (lowest stock about 119 in one valley).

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
