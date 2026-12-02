# Campaign 4: the AI assist brief

Status: written 2 Dec 2026. The assist (the "AI assist" button on `campaign4.html`) plays alongside the player, or for them, and should finish every chapter 1 to 3 level by itself. This brief is the standing instruction for the next round of work. A later session should start here, run the check, and fix the first stall in the list.

## The goal

- The assist plays with the player and for them: it places buildings, sets people to work, and says why (a beginner should learn from its messages).
- It handles tricky situations without a person correcting it: a goal that needs a building the valley does not have, a stall, a shortage of people or food.
- It must not overbuild. It adds one building at a time, when the stock can pay for it, and keeps stored items on hand.
- It keeps about 10 percent of the people free to carry stock (`CARRY_SHARE` in `js/c4-sim.js`).
- It pauses a workplace (and pulls its worker off) only when building work waits and no one is free, and only if the workplace's output is ample in stock. When the valley has stalled it may pause any workplace.
- It must not change the rules of the game, only the choices it makes.

## How to check it

    python3 -I tools/c4_assist_check.py           # chapters 1 to 3, one line per level
    node tools/c4_assist_check.js 2-2             # one level, as JSON
    python3 -I tools/c4_replay.py                 # the saved plans still replay the same (checks the optimiser's data)
    node tools/balance_sim.js all 10              # balance of the campaign 1 to 3 rules (must stay green)

A level passes when it finishes (the assist meets every goal). A stall is when no goal has progressed for 300 game seconds while a goal is unmet. The table shows where it stalled, the goals still unmet, and any site that is waiting for labour.

## The state at the time of writing

| Level | Result | Stalls on |
|---|---|---|
| 1-1 A hut | 7 s, 3 stars | none |
| 1-2 Forester, mason, hunter | 59 s, 3 stars | none |
| 1-3 The chain to bread | 788 s, 3 stars (par 1380) | none |
| 2-1 Sawmill, barn and storage | 821 s, 1 star (par 130) | sites waiting for labour: fishery, bakery, farm |
| 2-2 The chain to cheese | **stalled** | "Make 4 cheese" (the pasture is built, the cheese is not made) |
| 2-3 The chain to the tavern | 1061 s, 3 stars (par 1740) | sites waiting for labour: store, bakery |
| 3-1 Market and storage | 213 s, 2 stars (no saved plan) | none |
| 3-2 The chain to tools | **stalled** (no saved plan) | "Build a forge", "Make 4 tools" |
| 3-3 The chain to clothing | 1127 s, 1 star (no saved plan) | none, but slow (par 420 is too tight) |

Pars are still the first set (twice the best optimiser time). Do not change a par without saying why: the rule is in `research/campaign4-levels.md`.

## Known stale data

- The saved plan for 2-1 does not finish since 2-1 gained the objective "Build 2 shacks for the families". `python3 -I tools/c4_replay.py` shows it. Rerun `node tools/c4_optimize.js --chain 1-1,1-2,1-3,2-1,2-2,2-3 --budget 150 --seed 2 --write` (about 25 minutes) before relying on the saved plans for chapter 2.

## What to do, in this order

1. **2-2 cheese.** The cheesemaker has no milk, or its milk has not been carried in. Find out which: run the check with a trace of the cheesemaker's buffer and the pasture's output. The fix should be a general rule (carry output from the buildings that make it), not a 2-2 special case.
2. **Sites that wait for labour** (2-1, 2-3). A site is complete in materials but has no crew for a long time. The assist should pull a carrier, or pause a workplace, once a site has waited past a limit. Check that the balancer's pause and restart do not flap.
3. **3-2 forge and tools.** The forge needs ore, charcoal and planks (the tier 2 costs). Check that the mine and charcoal kiln are queued before the forge, and that the planks are made before the forge is queued.
4. **Stars.** 2-1, 3-3 and 2-3 finish with one or three stars. Once every level passes, report the stars and the time against par. Do not move pars to make a level look passed; say which par is too tight and why.

## Rules for this work

- Rules go in `js/c4-sim.js` and `js/c4-data.js` only. Drawing and the page (`js/c4-game.js`, `campaign4.html`) only show what the sim does.
- Every change to the sim: run `python3 -I tools/c4_assist_check.py`, then `python3 -I tools/c4_replay.py`, then `node tools/balance_sim.js all 10`. Record the table in the commit message.
- A change to the page: run the headless page check (the `headless-page-check` skill) before saying it works.
- Commit and push after each fix that passes. Work on branch `claude/epic-darwin-a1q5h2`.
- The saved plans (`C4WORLDS.plans`, `C4WORLDS.layouts` in `js/c4-worlds.js`) are the optimiser's output. Change them only with `tools/c4_optimize.js --write`, and say so.
- Keep to first names; no photos, school or location details (repo rules).

## Done when

- `python3 -I tools/c4_assist_check.py` shows every level in chapters 1 to 3 finishing, with no stall notes beyond the first 300 seconds.
- `python3 -I tools/c4_replay.py` and `node tools/balance_sim.js all 10` still pass.
- The page check passes for the AI assist on 1-1, 1-2, 2-2 and 3-2.
