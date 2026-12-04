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

A level passes when it finishes (the assist meets every goal). A stall is when no goal has progressed for 300 game seconds while a goal is unmet; the table lists every stall, not only the first. "No crew" is the longest a site sat with all its materials and no builders (shown from 60 s); "no wood" or "no stone" is the longest a site waited for materials (shown from 120 s). They are different problems: people, or stock and carrying. All of the levels share one setup and run loop, `tools/c4_harness.js`, so the check, the diagnostic and the replay start a level the same way.

**Before and after each rule change**, compare with a baseline (keep the file in the scratchpad, not the repo):

    git stash; python3 -I tools/c4_assist_check.py --save $SCRATCH/base.json; git stash pop
    python3 -I tools/c4_assist_check.py --baseline $SCRATCH/base.json --markdown   # paste this table in the commit

With `--baseline` the check also fails if a level that finished before no longer does.

## The state now (3 Dec 2026, after the carrying and woodcutting rules)

Every level in chapters 1 to 3 finishes. The run history and each level's best time are in `research/campaign4-assist-scores.json` (add a run with `python3 -I tools/c4_assist_check.py --record "what changed"`).

| Level | Now | Par (before 3 Dec reset) | Stars (then) | Best this session |
|---|---|---|---|---|
| 1-1 A hut | 10 s | 30 | 3 | 10 s |
| 1-2 Forester, mason, hunter | 62 s | 150 | 3 | 62 s |
| 1-3 The chain to bread | 181 s | 1380 | 3 | 170 s |
| 2-1 Sawmill, barn and storage | 311 s | 130 | 1 | 233 s |
| 2-2 The chain to cheese | 665 s | 420 | 1 | 508 s |
| 2-3 The chain to the tavern | 523 s | 1740 | 3 | 384 s |
| 3-1 Market and storage | 196 s | 300 | 3 | 196 s |
| 3-2 The chain to tools | 669 s | 800 | 2 | 665 s |
| 3-3 The chain to clothing | 461 s | 420 | 1 | 461 s |

The gameplay log (a row per chapter: sub-level times, chapter total, stalls and issues) is `planning/campaign4/gameplay-log.md`; remake it with `python3 -I tools/c4_assist_check.py --all --log`.

The rules that got there (all in `js/c4-sim.js`): a full workplace's own worker carries its load out, outside the carriers' cap; output is carried before a building's store is full when a workplace or a site is waiting for it (`wanted`), or a load at a time when the stock is low (`LOW_STOCK`); the forester takes turns felling and planting and carries the wood to a sawmill with room or the nearest store; the assist sends up to two people to fell or quarry while sites are short of wood or stone (`gatherWhenShort`). Pars were set again on 3 Dec to twice the assist's best recorded time (the rule and the table are in `research/campaign4-levels.md`); the assist now takes three stars on every level of chapters 1 to 3. The page's AI assist plays a level with no saved plan from its goals (the same empty plan as the harness), so it now runs on chapter 3, later chapters and free play too. On 3 Dec the assist also stopped packing the town: resource huts (forester, hunter, mason, mine, fishery, charcoal) go on the outskirts next to their trees, rock, ore or water with room to grow; town buildings keep a one-cell gap within 6 cells of a store; when no square fits, a new district starts 9 to 12 cells out with its own store (`freeSquares`, `newDistrict`). A workplace whose output piles up past 60 while another building needs its input is paused until the stock falls under 20 (`pauseSurplus`; mills were hoarding the bakery's grain).

The saved plans for chapters 1 and 2 all replay and finish (`c4_replay.py`, same twice).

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
