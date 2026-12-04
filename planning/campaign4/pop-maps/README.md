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
| H50B-ratio | 6 (seeds 0-3, 24 games a setting) | building ratio scales, one at a time, to 50 people: forester x1.25 was best (2954 s to balanced) |
| H50B-combo | 6 (seeds 0-3) | forester x1.25 with mason x1.5, to 50 people: no gain on forester x1.25 alone (3038 s) |

Read a sweep as a table: `python3 -I tools/c4_pop_report.py <tag>`. The latest map is also `planning/campaign4/pop-race.html`.
