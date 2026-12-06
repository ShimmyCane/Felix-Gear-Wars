---
name: train-ai-harness-c23
description: Test and tune the balance of Campaign 2 (the Gear Works) and Campaign 3 (the Lanes) in Felix Gear Wars with a harness that does not play for a person - it runs every level with fixed policies, records why a level was won or lost (enemy star level, army size, idle buildings and what they waited for, power ratio per wave), and tries one setting at a time (resource speed, training speed and price, building upgrades, stars from building level) before anything goes into the rules. Use when asked to train, test, balance, score or tune campaign 2 or 3, to find why the opponents are too strong, to compare resource, upgrade or unit-purchase settings, or to try star levels for buildings. Campaigns 2 and 3 only (js/data.js, js/sim.js, tools/b23_*). Campaign 4 free play has its own skill (train-ai-harness).
---

# Train the harness: Campaigns 2 and 3

The harness is a measuring stick, not a player. It runs a level with a fixed policy and a pinned seed, so a result can be repeated, and it writes down what happened. The first job is to understand; the second is to change a number; the third, only after a plan, is to change a rule.

Unit attack, defence and hit points come from Campaign 1 and are **not** tuned here. The dials are: how fast the resource buildings make food, wood, runes and gold; how fast and how dear units are to train; how buildings upgrade; and (as a what-if) whether a building's level gives its units stars.

## Where things live

- `tools/b23_harness.js`: the harness. `economy` (the money side on paper), `diagnose` (one level, traced), `sweep` (variants over every level, with a chart page and JSON). `tools/b23_page.js` builds the page.
- Rules it reads, never edits: `js/data.js` (`F.B2_BUILDINGS`, `F.B3_BUILDINGS`, `F.TRAIN_BOOK` costs and seconds, `F.RES_GROWTH`, `F.RES_COST_GROWTH`, `F.B3_RES_RATE`, `F.enemyLevel`, `F.SM`, `*_MODE_PRESS`, `*_LEVEL_PRESS`) and `js/sim.js` (`b2Tick`, `b2Train`, `b2Upgrade`, `makeWave`).
- Outputs in `planning/campaign23/`: `maps/<tag>.html` (the page), `maps/<tag>.json` (every run), `maps/<tag>.variants.json` (the settings tried), `variants/` (variant lists to reuse). Findings go in `research/lessons_campaign23.md`.
- Scratch variant lists and probes go in the scratchpad, not the repo.

## What the game does (checked in the code, 5 Dec)

- (6 Dec) A unit building goes up to **level 6**, and each level is one **star**: a unit leaves its building at star level = the building's level (`b2Tick`), so the Campaign 1 star behaviours switch on by themselves. The building level also shortens training: seconds / (1 + 0.25 x (level - 1)). One price curve for every building (`F.b2UpgradeCost`).
- The player's cap of each fighter and the army are **twice the enemy's** (`F.ALLY_CAP_MUL`). Every book 2 level starts with a farm, a sawmill and a market (`F.START_BUILDINGS`); book 3 comes prebuilt. The first wave waits `F.START_GRACE` (30 s). A rally line (`F.RALLY`) is off by default.
- Resource buildings upgrade without a limit: output x1.4 a level, price x1.25 (endless: x1.25 and x1.4). Book 3 multiplies resource output by `B3_RES_RATE` (1.6) and its buildings come up from the start.
- The Horde trains along the fun curve (`F.enemyLevel`): level 1, then level 2 once the curve passes 0.6, level 3 near the peak from level index 12. Star multipliers `F.SM = 1, 2.2, 4.6, 9.4, 19.5, 41`. Waves are sized by power (sum of `unitPower x SM`), so a level-3 wave is a few very strong units.
- The level ends at the fade time (7 minutes): the Horde loses heart. So a "win" can come with almost every life lost. Use **stars** (3 = at most 10% of lives lost) and the leak share, not only the win rate.

## What every run records

- Result: status, leaks and lives, seconds, stars.
- Army: average and peak on the field, trained count, **power ratio** (your power / wave power at each launch, averaged).
- **Wave log**: for each wave, its time, size, enemy star level, power, your power, your allies, and the leaks it caused.
- **Idle buildings**: share of unit-building seconds with an empty queue, and what the cheapest unit was short of (`food`, `wood`, `gold`, `runes`), or `ready` (the policy did not queue) or `full` (waiting for army room).
- Trace every 15 s (with `--trace`): army, your power, enemy power on the field, coins, food, wood, runes, average resource and unit building level, lives.

## Policies (fixed ways of playing)

`balanced` (the bot of `tools/bot2.js`: resources first, two units queued), `eco` (leans on resource upgrades, spends all gold), `army` (never upgrades a resource building), `rush` (queues six, upgrades nothing). A good balance has `balanced` and `eco` winning with stars, and `army` and `rush` clearly worse (economy matters) but not hopeless. A level that only the `eco` policy can finish is a warning: it needs a knowledge a child will not have.

## The loop

1. **Understand first.** `node tools/b23_harness.js economy --book 3 --ch 8` (income, upgrade price, payback, how many farms one unit building eats). `node tools/b23_harness.js diagnose --level 8.4 --book 3 --policy balanced` (wave by wave). Read the cause before choosing a dial: idle buildings and what they wait for, the enemy star level, gold that piles up unspent, a stalled army.
2. **Baseline.** `node tools/b23_harness.js sweep --variants planning/campaign23/variants/baseline.json --tag rNN-baseline --seeds 3 --trace --note "..."` (about 2 minutes, two books in parallel). Run long sweeps in the background and wait for the finish notice; never poll with sleeps.
3. **One lever at a time.** A variant is `{ "name", "tune", "res": {rate, farm|sawmill|mine|market, b3, growth, costGrowth}, "train": {time, cost, units: {spearman: {time}}}, "press", "trickleSec", "queue", "enemyLevelMax", "whatIf": {unitCap, starEvery, speedPerLevel} }`. Say what you expect before running; report what happened, bad results too. A change of under about 0.05 in the win rate or 0.1 in the stars is noise at 3 seeds.
4. **Combine** only after the single levers are understood; combinations hide each other, so test them together.
5. **Decide the plan** with the user before touching `js/data.js` or `js/sim.js`. `whatIf` rules (a different training speed per level, a custom unit-building cap) are in-memory patches in the harness; if kept, they move into `js/sim.js` and `js/data.js` and the harness patch is deleted.
6. **Record.** The sweep writes `<tag>.html`, `<tag>.json`, `<tag>.variants.json`. Add the finding to `research/lessons_campaign23.md`. Check the page in headless Chromium (no page errors, the JSON panel lists every run, the selectors redraw).

## Rules for the work

- Pin the seed (the harness uses 100, 101, ...) and compare variants on the same levels, policies and seeds.
- Never change a unit's attack, defence or hit points here. If a lever seems to need that, report it and ask.
- Rules live in `js/sim.js` and `js/data.js` only (the balance tools read them). Drawing never changes rules.
- After a rule change, run `node tools/balance_sim.js all 5` and `node tools/bot2.js levels 3` too, so Campaign 1 and the old bot still hold.
- Public repo: first names only, no model names in commit messages. Commit and push to the working branch; open a draft PR; merge only when asked.
