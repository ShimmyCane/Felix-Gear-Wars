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
