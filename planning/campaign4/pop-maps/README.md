# Free play race maps and training data

One map (`.html`, open in a browser, no server) and one data file (`.json`, with every 30 s trace) for each sweep, named by its tag in `research/campaign4-pop-runs.json`. `.variants.json` is the list of settings that sweep tried (`node tools/c4_pop_sweep.js --variants <file> --tag <tag>` plays it again).

| Tag | Valleys | What it tried |
|---|---|---|
| 2-parallel | random (not comparable) | buildings at once, homes ahead, market |
| A-chain-and-richness | random (not comparable) | idle chain, hoard limits |
| A0-chain-richness-world0 | 1 (valley 0) | the same on a pinned valley |
| B-robust-6-valleys | 6 | the chain and hoard settings over every valley |
| C-dimensions-3-valleys | 3 | homes ahead, hoard, carriers, market timing, hut reach, district size |
| D-combos-6-valleys | 6 | combinations of the winners: the free play defaults (18:11 to 100 people) |

Read a sweep as a table: `python3 -I tools/c4_pop_report.py <tag>`. The latest map is also `planning/campaign4/pop-race.html`.
