---
name: train-ai-harness
description: Train and tune the Campaign 4 AI assist on free play (chapter 7) in Felix Gear Wars - race the free play valleys to 100 people with a balance score, find why a run is slow, search the free-play weights, and record the results as a chart page with its JSON data, so the chapter objectives can be set from the best run. Use when asked to train, tune, optimise or score the Campaign 4 assist or harness in free play, to make the free play race faster, or to compare free-play settings. Campaign 4 free play only (js/c4-*.js, tools/c4_pop_*). Chapter levels are not tuned here.
---

# Train the AI harness: free play (Campaign 4, chapter 7)

The assist is rules plus a few dozen weights, not a neural net. In free play it races to 100 people and holds a balanced valley (wood 30, stone 30, planks 10, one food per person, for five minutes). This skill trains that race only. The chapter levels are left alone: their goal lists will be re-set later from the best free-play run (see "Hand-off to the chapter objectives"). The sim is deterministic for a pinned valley and seed, so every result can be repeated.

Read `research/lessons_campaign4.md` (the free play section, "Tuning and the free play race") before starting. Its nine lessons are the checklist.

## Where things live

- Rules: `js/c4-sim.js` and `js/c4-data.js` only (drawing never changes rules). Free-play weights are `D.ASSIST.tune` keys with the `free` prefix (`freeCarryShare`, `freeHomeSlack`) plus `idleHoard`, `parallel`, `idleChain`. Chapter weights (`carryShare` 0.15, `homeSlack` 1) must stay separate from them.
- Free play tools: `tools/c4_pop_check.js` (one game), `tools/c4_pop_sweep.js` (many variants in parallel, with a chart page and JSON), `tools/c4_pop_report.py` (grouped results), `tools/c4_pop_map.js` (the chart page builder).
- Outputs, in `planning/campaign4/pop-maps/`: `<tag>.html` (the chart page), `<tag>.json` (every run with its 30 s traces), `<tag>.variants.json` (the settings tried). Compact rows for every sweep: `research/campaign4-pop-runs.json`.
- Scratch files (variant lists you are still testing, probes) go in the scratchpad, not the repo.

## What every round records

Every run records, and every round keeps, these data so they can be looked at later:

- **Stock and people over time**, every 30 s in the round file (`pop-maps/<tag>.json`, `traces`): wood, stone, planks, food, people, balance score. In the history (`research/campaign4-pop-runs.json`) every 5 minutes (`series`).
- **The build order**: `buildOrder` (each building, the game second it first appears, the people then, and its count) and `milestones` (the first time 25, 50, 75 and 100 people are reached).
- **The settings**: `tune`, `changed` (only the weights that differ from the file defaults), `note`, `world`, `seed`, and `vsControl` (time to 100 and score against the round's control in the same valley).

A round is not recorded until these are in its files. Run the sweep with `--tag` and `--note`, and copy its variants file to `pop-maps/<tag>.variants.json`.

## The chart pages and their JSON

Every sweep writes a self-contained page (no server, open from `file://`):

- the runs table (click a row to map it), the balance score and population over time for every run, and the health map (3D and heat grid);
- a **Training data (JSON)** panel: the settings (`tune`, `scale`) and results of every run, without the traces, as text. It is read from the same data as the charts, so the panel and the charts cannot disagree;
- a **Download the full JSON** button, which saves `training-results.json` with the traces too.

The **genealogy page** (`pop-maps/genealogy.html`, built by `node tools/c4_genealogy_chart.js` from every round) has the same data with options to look at it closely:

- a **Settings** list: untick any setting to hide it from the bars and the table;
- the **mean time to 100 people** bars, and the table of changed weights;
- for one setting (the picker), tick the **valleys** and the **series** (wood, stone, planks, food, people, balance score) to show. Each series has its own chart over time, with each valley as a line;
- the **population and resources chart** (two axes): population on the left axis, and wood, stone, planks and food on the right axis, all over time. Each valley is a thin line and the solid line is the mean of the ticked valleys. Use it to see whether a resource runs short when the population grows. Tick or untick series to change its lines.

Rebuild the genealogy page after every round, and check it in headless Chromium (no page errors; the toggles hide what they should).

Check a page after changing the builder: `node -e` to rebuild it from a saved `<tag>.json`, then load it in headless Chromium and confirm no page errors and that the JSON panel lists every run. (The map builder is `tools/c4_pop_map.js(variants, maxSeconds, made)`.)

## The loop

1. **Pin and baseline.** Write a variants file for the settings to compare (the current defaults first, always). Run it over all six valleys with a tag: `node tools/c4_pop_sweep.js --variants $SCRATCH/v.json --tag <tag> --max 4200` (add `--out` to write the page elsewhere first). Read it with `python3 -I tools/c4_pop_report.py <tag>`: mean and worst time to 100 people, and how many valleys were balanced.
2. **Find the cause before a weight.** Trace one slow valley: `node tools/c4_pop_check.js 4200 --trace --json` with `C4_WORLD` pinned. Look for idle people with nothing to do, stock hoarded while another resource is short, one building at a time, a site waiting for builders. Fix a rule if it is a bug, a weight only if it is a balance.
3. **Search the free-play weights.** Change one thing at a time, or try a named combination. A variant is `{ "name": "setting | v3", "tune": {...}, "scale": {"forester": 2}, "world": 3, "seed": 2 }`. Judge by the mean and worst case over all six valleys, and by "balanced 6/6". A gain under about 0.02 in the balance score, or a few minutes on one valley, is noise. Combinations can hide each other: test them together, not only one at a time.
4. **Confirm.** A free-play setting is kept only if it wins on all six valleys with the same seed. Check that no chapter weight changed (`D.ASSIST.tune` keys without the `free` prefix). Chapter levels are not run in this skill.
5. **Record.** Save the sweep's page and JSON to `planning/campaign4/pop-maps/<tag>.html` and `<tag>.json`, the variants to `<tag>.variants.json`, the compact rows with `--tag`, and a short entry in `research/lessons_campaign4.md`. Add a row to `pop-maps/README.md`.

## Hand-off to the chapter objectives

The aim of this training is a free-play run that reaches 100 people fast and stays balanced. Its build order becomes the chapter goals, later, in a separate round:

- `node tools/c4_pop_check.js 4200 --json` gives `firsts`: when each building first appears and how many people there are then. `planning/campaign4/free-play-build-order.md` holds the latest.
- The chapter goal lists are `goals` in `js/c4-data.js` (one per level, with `t: 'built'` or `t: 'made'`). Re-setting them is a later step, done only when asked, and it changes the rules data, so it goes through the same balance check as any rule change.
- Do not tune a chapter to match a goal list. Set the goals from the free-play build order, then check the levels once at that point.

## Rules for the work

- Change one thing at a time; say what you expect before you run it, and report what happened, bad results too (a table of before and after, per valley).
- Pin the valley (`C4_WORLD`, 0 to 5) and seed (`C4_SEED`) before comparing. Never compare variants on different valleys: one valley jumps around (hoard 150, 300 and 600 gave 38, 52 and 48 minutes).
- Long sweeps run in the background and are waited on with a Monitor that ends when the output is complete. Never poll with sleeps. A restart kills foreground runs.
- Public repo: first names only, no model names in commit messages. Commit and push to the working branch; open a draft PR; merge only when asked.

## The 100 to 200 race (the next training)

The next race starts from the 100-people state and runs to 200 people, then needs five minutes of balance after 200 (`--pop 200 --max 4800` or `6000`). Its start point is the checkpoint: `planning/campaign4/checkpoints/pop-100-build-order.md` (the build order to 100, twelve runs over two seeds).

- **Start point:** the race starts at about 18:00 game time, with the 100-people build in place (the user's plan). In the data, 100 people is reached at a median of 15:08 on seed 0 and 16:36 to 16:55 across the two seeds, so 18:00 is a few houses later than the typical 100-people state. Record the start time and the population used in every 100-to-200 round.
- **What gets built from 100 to 200** (the control setting, six valleys, seed 0, round 10; medians): houses 17 (from 15:18, at about 108 people, to about 27:51 at 200), then in some valleys hunting lodges (6 by 25:33 in 2 of 6 valleys), fishing (5 by 25:37, 2 of 6), a forester (2, 2 of 6), a mason (1, 2 of 6) and a store (1, 2 of 6). No cheese maker, cottage or manor is built in this window.
- **Median times:** 100 people at 15:08 and 200 people at 27:46 (the control's own times, `R10-pop200-round10`).
- **Food and housing** are the limits to watch: the food low point and the house count decide whether the population grows. Check the food series and the house count at every 100-to-200 round, not only the time.

## Free play defaults (4 Dec)

Current free-play weights: `freeCarryShare` 0.3, `freeHomeSlack` 2, `idleHoard` 100, `parallel` 3, `idleChain` 1. Mean 18:11 to 100 people over six valleys, balanced 6/6, score 95 (sweep `D-combos-6-valleys`). This is the baseline to beat; it is the first variant of every new sweep.
