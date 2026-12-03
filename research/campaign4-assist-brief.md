# Campaign 4: the AI assist brief

Status: written 2 Dec 2026; the checks and the state table updated 3 Dec 2026. The assist (the "AI assist" button on `campaign4.html`) plays alongside the player, or for them, and should finish every chapter 1 to 3 level by itself. This brief is the standing instruction for the next round of work. A later session should start here, run the check, and fix the first stall in the list.

## The goal

- The assist plays with the player and for them: it places buildings, sets people to work, and says why (a beginner should learn from its messages).
- It handles tricky situations without a person correcting it: a goal that needs a building the valley does not have, a stall, a shortage of people or food.
- It must not overbuild. It adds one building at a time, when the stock can pay for it, and keeps stored items on hand.
- It keeps about 10 percent of the people free to carry stock (`CARRY_SHARE` in `js/c4-sim.js`).
- It pauses a workplace (and pulls its worker off) only when building work waits and no one is free, and only if the workplace's output is ample in stock. When the valley has stalled it may pause any workplace.
- It must not change the rules of the game, only the choices it makes.

## How to check it

    python3 -I tools/c4_assist_check.py           # chapters 1 to 3, one line per level, the levels side by side (about 1 minute)
    python3 -I tools/c4_assist_check.py 2-2 3-2   # only these levels
    node tools/c4_assist_diag.js 2-2 --workplaces # why one level stalls: goals, stock, sites, stalls, the longest site wait
    python3 -I tools/c4_replay.py                 # the saved plans still replay the same (checks the optimiser's data)
    node tools/c4_api_check.js                    # every SIM.x and D.x the page and tools use is exported
    node tools/balance_sim.js all 10              # balance of the campaign 1 to 3 rules (must stay green)
    bash tools/check_all.sh --full                # all of the above with the generators

A level passes when it finishes (the assist meets every goal). A stall is when no goal has progressed for 300 game seconds while a goal is unmet; the table lists every stall, not only the first. "Longest site wait" is the longest a site sat with labour to do and no crew (shown from 60 s). All of the levels share one setup and run loop, `tools/c4_harness.js`, so the check, the diagnostic and the replay start a level the same way.

**Before and after each rule change**, compare with a baseline (keep the file in the scratchpad, not the repo):

    git stash; python3 -I tools/c4_assist_check.py --save $SCRATCH/base.json; git stash pop
    python3 -I tools/c4_assist_check.py --baseline $SCRATCH/base.json --markdown   # paste this table in the commit

With `--baseline` the check also fails if a level that finished before no longer does.

## The state now (3 Dec 2026)

Measured after the export fix in `js/c4-sim.js` (see the lessons). The table at the first writing (2 Dec) was better on 2-1, 3-1 and 3-3; the rules have moved since.

| Level | Result | Stalls on |
|---|---|---|
| 1-1 A hut | 10 s, 3 stars | none |
| 1-2 Forester, mason, hunter | 63 s, 3 stars | none |
| 1-3 The chain to bread | 1068 s, 2 stars (par 1380) | a stall at 530 s; a mill site waited 922 s for a crew |
| 2-1 Sawmill, barn and storage | **stalled** | "Build a sawmill", "Build 2 shacks"; the shack and sawmill sites have no crew |
| 2-2 The chain to cheese | **stalled** | "Build a pasture", "Make 4 cheese"; the pasture site waited 956 s |
| 2-3 The chain to the tavern | 1367 s, 2 stars (par 1740) | a mason site never got a crew (1367 s) |
| 3-1 Market and storage | 674 s, 1 star (par 300, no saved plan) | a stall at 318 s |
| 3-2 The chain to tools | **stalled** (no saved plan) | "Make 4 tools"; a farm site waited 1392 s |
| 3-3 The chain to clothing | **stalled** (no saved plan) | "Make 4 clothing" |

Pars are still the first set (twice the best optimiser time). Do not change a par without saying why: the rule is in `research/campaign4-levels.md`.

The saved plans for chapters 1 and 2 all replay and finish (`c4_replay.py`, same twice); 2-1's plan, once stale, finishes again in 238 s.

The long site waits on nearly every level point at one cause, so step 2 below may now come first.

## What to do, in this order

1. **2-2 cheese.** The cheesemaker has no milk, or its milk has not been carried in. Find out which: run the check with a trace of the cheesemaker's buffer and the pasture's output. The fix should be a general rule (carry output from the buildings that make it), not a 2-2 special case.
2. **Sites that wait for labour** (2-1, 2-3). A site is complete in materials but has no crew for a long time. The assist should pull a carrier, or pause a workplace, once a site has waited past a limit. Check that the balancer's pause and restart do not flap.
3. **3-2 forge and tools.** The forge needs ore, charcoal and planks (the tier 2 costs). Check that the mine and charcoal kiln are queued before the forge, and that the planks are made before the forge is queued.
4. **Stars.** 2-1, 3-3 and 2-3 finish with one or three stars. Once every level passes, report the stars and the time against par. Do not move pars to make a level look passed; say which par is too tight and why.

## Rules for this work

- Rules go in `js/c4-sim.js` and `js/c4-data.js` only. Drawing and the page (`js/c4-game.js`, `campaign4.html`) only show what the sim does.
- Every change to the sim: run `python3 -I tools/c4_assist_check.py --baseline <file> --markdown` (baseline saved from the unchanged code), then `python3 -I tools/c4_replay.py`, then `node tools/balance_sim.js all 10`. Record the table in the commit message.
- A new tool for these levels starts its levels with `tools/c4_harness.js`, not a copy of the setup.
- A change to the page: run the headless page check (the `headless-page-check` skill) before saying it works.
- Commit and push after each fix that passes. Work on the branch the session names.
- The saved plans (`C4WORLDS.plans`, `C4WORLDS.layouts` in `js/c4-worlds.js`) are the optimiser's output. Change them only with `tools/c4_optimize.js --write`, and say so.
- Keep to first names; no photos, school or location details (repo rules).

## Done when

- `python3 -I tools/c4_assist_check.py` shows every level in chapters 1 to 3 finishing, with no stall notes beyond the first 300 seconds.
- `python3 -I tools/c4_replay.py` and `node tools/balance_sim.js all 10` still pass.
- The page check passes for the AI assist on 1-1, 1-2, 2-2 and 3-2.
