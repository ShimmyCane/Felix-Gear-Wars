---
name: train-ai-harness
description: Train and tune the Campaign 4 AI assist (the harness that plays the levels with no player) in Felix Gear Wars - find why a level stalls, fix the rules or the assist's weights, search weights by playing the levels, race the free play valley to 100 people with a balance score, and record what got better. Use when asked to improve, tune, train, debug or score the Campaign 4 assist or harness, to make a level finish faster, or to compare settings of the assist. Campaign 4 only (js/c4-*.js, tools/c4_*).
---

# Train the AI harness (Campaign 4)

The assist is rules plus a few dozen weights, not a neural net. "Training" here means: play the real levels, score the result, change one thing, keep it only if the score improves across levels. The sim is deterministic, so every result can be repeated. Read `research/campaign4-assist-brief.md` and `research/lessons_campaign4.md` first.

## Where things live

- Rules: `js/c4-sim.js` and `js/c4-data.js` only (drawing never changes rules). The assist's weights are `D.ASSIST.tune` and the resource-hut table `D.ASSIST.ratio` in `js/c4-data.js`; `js/c4-sim.js` reads them when it loads.
- Harness: `tools/c4_harness.js` (one level setup and run loop). `C4_TUNE` and `C4_RATIO` (JSON in the environment) replace weights before the rules load, so a run can try other values without editing a file.
- Keep scratch files, baselines and tuner outputs in the scratchpad, not the repo.

## The loop

1. **Baseline.** `python3 -I tools/c4_assist_check.py --all` (all 15 levels, about 2.5 minutes, several at once). Add `--save $SCRATCH/base.json` to compare later with `--baseline`. Chapters 1 to 3 alone: leave out `--all`.
2. **Find the stall.** `node tools/c4_assist_diag.js <level> [seconds]` shows each goal, stock, buildings, open sites, the queue and the last stall notes. A trace every minute (people, free hands, stock, open sites) shows where time goes. Typical causes, all met before:
   - a goal building that cannot be placed yet (its `needs`) holding up the queue;
   - a site with materials in stock and nobody carrying (the carrier cap used up);
   - a plan that never lists what a building needs first (a cottage needs cheese and cloth, a manor needs a school);
   - stale site claims after loading a saved layout; a hut put too far from the town.
3. **Fix the rule** if it is a bug (check `node tools/c4_api_check.js` after any export change). Fix a **weight** if it is a balance: add it to `D.ASSIST.tune` with a comment, default to the old behaviour so results do not move until you choose.
4. **Search weights.** `node tools/c4_tune.js [--levels a,b] [--all] [--sweeps 1] [--out file]`. Score = assist time over par, averaged (a level that does not finish counts as three pars); coordinate steps, keeps a change only if it improves by 0.01. It changes no repo file: read the output and edit `js/c4-data.js` yourself. A pass takes tens of minutes; run it in the background and watch for kept steps.
5. **Check the others.** After applying weights, run the full `--all` check: a setting tuned on chapters 4 and 5 once made chapters 1 to 3 slower. Train on every level, or keep the rest as a guard, and accept a change only if the total improves and nothing stops finishing.
6. **Record.** Chapters 1 to 3, a plain run: `python3 -I tools/c4_assist_check.py --record "what changed"` (best times in `research/campaign4-assist-scores.json`). Then `--all --log` rewrites `planning/campaign4/gameplay-log.md` (a row per chapter: sub-level times, chapter total, stalls and issues). Pars follow the rule in `research/campaign4-levels.md` (twice the assist's best, rounded up to 10 s).

## The free play race (chapter 7)

How fast the assist reaches 100 people and holds wood 30, stone 30, planks 10 and one food per person for five minutes.

- `node tools/c4_pop_check.js [maxSeconds] [--trace] [--json]` runs one game. The balance score is the mean health of wood, stone, planks, food and homes (0 to 1 each: low when short, 1 from enough to six times enough, falling again when hoarded).
- `node tools/c4_pop_sweep.js --variants file.json --out $SCRATCH/map.html --max 3300 --tag name` plays variants in parallel and writes the map page (3D time x resource x health, heat grid, score and population lines) and, with `--tag`, a compact row per run in `research/campaign4-pop-runs.json`. A variant is `{ "name": "setting | v3", "tune": {...}, "scale": {"forester": 2}, "world": 3, "seed": 2 }`.
- `python3 -I tools/c4_pop_report.py <tag>` groups a sweep by the name before ` | ` and shows how often a setting reached 100 and its mean and worst time across valleys.
- **Pin the valley.** Free play picks one of six valleys with `Math.random`; `C4_WORLD` (0 to 5, the sweep's `world`) pins it. Never compare variants on different valleys. Judge a setting by mean and worst case over all six: one valley jumps around (hoard 150, 300 and 600 gave 38, 52 and 48 minutes).
- Copy a finished map worth keeping to `planning/campaign4/pop-race.html` (and its `.json`).

## Rules for the work

- Change one thing at a time; say what you expect before you run it, and report what happened, bad results too (a table of before and after per level).
- Do not widen the search with more weights than the runs can tell apart: with fifteen levels and noisy runs, a gain under about 0.02 in score is noise.
- Run long jobs in the background and wait for them to report; never poll with sleeps. A restart kills foreground runs.
- Public repo: first names only, no model names in commit messages. Commit and push to the working branch; open a draft PR; merge only when asked.

## Free play defaults (4 Dec)
Current free-play-only weights: `freeCarryShare` 0.3, `freeHomeSlack` 2, `idleHoard` 100, `parallel` 3, `idleChain` 1 (mean 18:11 to 100 people over six valleys, balanced 6/6, score 95). Chapter levels keep `carryShare` 0.15 and `homeSlack` 1. Always confirm a free-play change on all six valleys (`--tag`, then `c4_pop_report.py`) and run `c4_assist_check.py --all`.

## After every training round
1. Save the data: the sweep map and data go to `planning/campaign4/pop-maps/<tag>.html/.json` (and the variants list as `<tag>.variants.json`); the compact rows go in with `--tag`.
2. Write what you learned in `research/lessons_campaign4.md` (the nine lessons there are the checklist: pin valley and seed, six valleys decide, combine settings, find the cause before a weight, keep free play and levels apart, score as well as speed).
3. For the build order of a run: `node tools/c4_pop_check.js 4200 --json` has `firsts` (when each building first appears and the people then); `planning/campaign4/free-play-build-order.md` is the latest.
4. Chapter goals come from free play, not from tuning on the chapter levels.
