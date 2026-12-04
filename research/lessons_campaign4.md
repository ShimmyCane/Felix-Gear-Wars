# Campaign 4 (The Settled Valley): lessons learned

Written after the build-out of the valley: the town rules, the walking model, the dispatcher, the bar and panel, saves, the balance bot, and the population rules. Each lesson says what happened and what to do next time.

## Git and branches

- **Fetch before you branch.** A local `main` that was not fast-forwarded after squash merges sent work onto an old base. Run `git fetch` and fast-forward `main` before every new branch.
- **Squash merges leave old branches behind.** A branch that was squash-merged is not an ancestor of `main`, so the next push looks like a rewrite. Restart from `main` under a new name rather than force-pushing, and say so in the PR.
- **Fetch again right before you branch.** A branch made from a `main` fetched before the last squash merge had a conflict in the first merge attempt. Fetch in the same command as the branch, and check `mergeable` before asking for a merge.
- **Check content, not commit ancestry, when judging a branch.** After squash merges, `git merge-base --is-ancestor` and commit counts say a merged branch is unmerged. Compare the added lines with `main` instead. A check that searched for lines with their leading `+` found nothing, so every branch looked unmerged until the check was fixed. Test a check on a line you know is present before trusting it.
- **Stacking several unmerged branches is costly.** Six small branches all touched `js/c4-sim.js`. Merging them at the end meant hand-resolving conflicts in the export list, the save functions and the data constants. Merge small PRs as you go.
- **Keep commits to one idea.** The footprint, storage and population changes each touched the same data constants. Separate commits made the conflicts easy to read.

## Testing

- **Test gestures with real touch input.** A synthetic `pointerdown` on the canvas passed, but a real second finger on the tray or a panel did nothing, because the handlers only listened on the canvas. Use the DevTools touch protocol for twist and pinch tests.
- **Test save and load as a round trip.** A finished save loaded with every goal shown as not done, and the valley froze with no result screen. Anything a save derives (goal ticks, completion, schedules) must be recomputed on load.
- **Add a test hook for anything a tap cannot reach.** A worker stands on every workplace, so the building panel could not be opened by tapping. `C4GAME.selectBuilding` made the buttons testable.
- **Keep browser runs short.** Advancing the sim 40,000 times blocked the shell for minutes. Use `advance(2)` in loops of a few thousand, or background the long ones.
- **Check the balance bot against a baseline.** Small rule changes moved many levels between finished and not finished, and the bot is noisy. Run it on the unchanged code with `git stash` first, then change one rule at a time.
- **Check a geometry change at a fixed point.** For the rotation about the centre cell, the test reads where that cell sits on screen after each quarter turn (it stayed at zero drift) and where the angle is partway through. Probes like these catch a pivot that is off by half a cell, which a visual check can miss.
- **Stop polling loops when the condition is met.** The sapling checks advanced the sim in small steps and stopped once a sapling appeared, which kept each run short. Break on the event you are waiting for.
- **Respect a request to pause testing.** When the owner paused larger testing, smoke checks in the browser were enough, and the bot was left alone until asked.

## Rules and data

- **Rules belong in `js/c4-sim.js` and `js/c4-data.js`.** The decoration and the random valleys are data or drawing only, which keeps the rules readable and the balance tool honest.
- **"Blocked" needs one definition.** Trees, rocks and ore had different meanings for "in the way", and a felled tree or a quarried rock kept its cell blocked. Define an open cell once (`isStump`) and use it in placement, walls, walking and demolition.
- **Changing a helper's signature needs every caller.** `freeArea` gained a height argument, and a caller that passed only a width silently checked nothing. When a signature grows, search every call site and give the new argument a default.
- **Grep every use before you change a shape.** Moving from square to rectangular footprints touched about forty places (sizes, occupancy loops, walls, sprites, drawing). Replace them all in one pass and check with a search for leftover `size` uses.
- **Turn art with the map.** Building sprites stayed fixed while the valley turned, so the first rotated footprint looked wrong. Sprites use the same quarter turn as the map and take width and height.
- **Define a transform once and derive its inverse from it.** `toWorld` is the same rotation as `toView` with the negated angle, so taps and drawing cannot disagree. One function serves drawing, taps and the sprite pose, so they cannot disagree about the angle.
- **Animate the angle, snap the sprites.** The valley's places turn smoothly through a continuous angle, while each sprite keeps the nearest of its four poses and changes at the halfway point. Sprite poses cannot turn continuously, so this is the trade-off to state when a request asks for smooth rotation.
- **Keep an old default when a field is added.** Saves from before a change must still load. Give new fields a fallback (for example, a footprint falls back to its square size).

## Design

- **Ask the question with the options.** "Prospect" meant three different things, and a multiple-choice question settled it in one reply. Ask early when a word can mean more than one mechanic.
- **Say which reading you took.** "Load capacity" and "specialist" were interpreted as carry values and the expert bonuses. Stating that let the owner correct it before merging.
- **Ask before you act on a word that can mean two things.** "High risk to low" was read as the high-resolution drawings switching off, and the reading was stated in the reply. "Merge" did not say which PRs, so the question was asked, and the owner named #47 and #55 before they were merged.
- **Name the trade-off in the PR.** The owner-fetch rule was tested in three forms. Only the narrow one kept the bot's results close to the baseline, and the PR says which one shipped.

## Process

- **Split chained shell commands.** A chain that ended in a push was blocked by the permission check and left a half-done state. Run the commit, the push and the PR as separate steps.
- **A refused action is not a reason to try another route.** The classifier refused a merge, and the work stopped there and was reported. The merge went through after the user confirmed. A proxy that refuses remote branch deletion is a limit to report, not to work around: list the branches for the owner to delete on GitHub.
- **Confirm the state after a refusal.** After a blocked push, check whether the commit landed and where HEAD is before doing anything else.
- **Write scratch tests outside the repo.** The test scripts stayed in the scratchpad, so the repo only holds the game, the data and the tools.

## The harness (3 Dec 2026)

Written after a review of the assist check, the diagnostic, the replay and the balance bot. Lessons that repeat one above say so.

- **A syntax check is not a load check.** A comment added at the end of the export line in `js/c4-sim.js` swallowed `costOf`, `census`, `speedOf`, `happiness` and `requests`. `node --check` passed, because it was still valid code, but `tools/c4_check.js` crashed and the page's census line would have thrown. `tools/c4_api_check.js` now checks that every `SIM.x` and `D.x` the page, tools and tests use is exported, and `check_all.sh` runs it. Never end a line of code with a comment that something else may later be appended to.
- **A check that fails for two reasons hides one of them.** The balance bot exited 1 both when a level was not finished (a known balance gap) and when it crashed. The gap made the round red every time, so the crash looked like more of the same. `check_all.sh` now reads the bot's last line: a missing summary is a crash and stops the round, while an unfinished level is reported. Keep exit 1 for "the game is not there yet" and 2 for "the check broke".
- **One setup, not four copies.** The assist check, the diagnostic, the replay and the free-play check each had their own copy of "start this level from its saved layout". They now share `tools/c4_harness.js`. The refactor was checked by running the old tool and the new one and comparing the tables line by line (they matched). (Repeats "Define a transform once".)
- **Test the check on a known failure first.** The API check was run on the old code (with the fix stashed), and it found the lost export in all three places that use it before it was trusted. (Repeats "Test a check on a line you know is present".)
- **Independent levels run side by side.** The assist check ran nine levels one after another for two minutes. One Node process per level, four at once, takes 52 seconds with the same results. A check that is quick gets run. (Repeats "Keep browser runs short".)
- **Report the whole story, not the first stall.** The old table showed only the first stall and the sites stuck at the end. The new one lists every stall and the longest any site waited with no crew. It showed that a site waits for many minutes on nearly every level (the mason on 2-3 for the whole level), which points at one cause rather than nine.
- **A baseline belongs in the check, not in memory.** `--save` and `--baseline` turn "run it on the unchanged code first" into one command, and the diff fails the check when a level that used to finish stops finishing. `--markdown` gives the table for the commit message. (Repeats "Check the balance bot against a baseline".)
- **Stale tests teach people to ignore red.** `tests/test_campaign4_balance.py` has 8 rule tests that fail because they assert numbers the rules have since changed (starting villagers, pars, farm size, carry load, and more), and 4 balance tests that fail on the open gaps. While the bot crashed, the whole balance class errored out, so nobody saw the difference. Rewrite those tests to check the rule, not the number. (Repeats "A test that expects a fixed number breaks" in `campaign4-lessons.md`.)
- **A brief's state table goes stale.** The assist brief's table from 2 Dec no longer matched the code a day later (2-1, 3-1 and 3-3 had got worse, and the "stale" 2-1 plan replays and finishes again). Date the table, and re-measure it before working from it.

## The stalls (3 Dec 2026)

- **Look at the buffers before the rules.** Four stalls had one cause: output stayed in its building until the store was full, so the stock showed none while the pasture held 29 milk and the kiln 7 charcoal. Consumers only fetch from the stock. Carrying output when someone waits for it fixed two levels outright.
- **Split a measure until it points at one thing.** "Site waiting" mixed sites short of builders with sites short of stone. Split, it showed the waits were stock, which led to the woodcutting rule.
- **The owner's rule beat the tuning.** "A full workplace's worker takes the load out" and "the forester fells, plants and carries" each moved more levels than any number would have.
- **Judge an experiment on the totals and keep the reverted ones in the record.** Leaving low-stock loads to carriers looked better on 2-1 and 2-3 but cost 3-3 350 seconds. The scores file keeps it as run 6, marked reverted.
- **Keep the score history in the repo.** `research/campaign4-assist-scores.json` holds every recorded run and each level's best, so a later session can see what helped without rerunning it.

## Turning the valley (3 Dec 2026)

- **A square hides an off-centre anchor.** Sprites were anchored at the footprint's far corner in x and its centre in y. For a square footprint that is the centre, so every check passed; a 1x2 hut (forester, mason, hunting lodge, fishery, shack, mine) swung half a cell side to side at each quarter turn, like a planet spinning while it orbits. The anchor is now the footprint's centre, `(SX - SY) / 2` cells' worth from the corner, in both the low-res and the hi-res sprites. Test a geometry rule on a non-square case. (Repeats "Check a geometry change at a fixed point".)
- **Measure a sprite against its anchor, not a screenshot.** Drawing each pose at a known anchor and finding the middle of its pixels gave -18/+14/-15/+17 px before and within 2 px after; screenshots of the turning valley could not show it, because the camera turns about the stockpile.

## Next time

1. Fast-forward `main` before each branch, and keep PRs small.
2. Add the touch-input and save-round-trip tests to the headless checks. *(Still open.)*
3. Run the balance bot and the assist check before and after each rule change: `c4_assist_check.py --save` on the unchanged code, then `--baseline … --markdown`, and put the table in the PR.
4. Before judging a branch, compare its added lines with `main` and test the comparison on a known line first.
5. Make rotation and other view changes with one transform and a probe at a fixed point.
6. Run `bash tools/check_all.sh` before every commit, and `--full` after a change to the sim. A red round must mean something new: if a known gap keeps it red, report the gap separately.
7. A new Campaign 4 tool starts its levels with `tools/c4_harness.js`.
8. After a change to the assist or the sim, record the run: `c4_assist_check.py --record "what changed"`.
9. Keep this file current: add a line when a lesson repeats.

## Spreading the town (3 Dec)

- Placing every building at the nearest free square made a tight block that looked wrong and left resource huts without trees to work. Score squares by purpose instead: huts by the resource around them and away from the town, town buildings by distance to a hub with a gap.
- Spreading out costs walking time. Districts 9 to 12 cells out (not 15+) kept 2-3 close to its old time; the rest of the loss was mills hoarding grain, fixed by pausing a surplus maker whose input another building wants.
- Run `canPlace` only on the top-ranked squares: scoring is cheap, the placement check is not.
- The building panel shows only the chain around the tapped building (who makes its output, who else uses its inputs); the full tree stays behind a "Full chain" fold.

## Tuning and the free play race (4 Dec)

- Searching weights by playing the levels (`c4_tune.js`) beat hand tuning on chapters 4 and 5 (score 1.186 to 0.910 in one pass), but it trained on those levels only and chapters 1-3 got slower: put every level in the training set and keep the others as a guard.
- Free play picks one of six valleys with `Math.random`, so runs differ for no visible reason. Pin the valley (`C4_WORLD`) before comparing anything, and judge a setting by its mean and worst case over all six, not one run.
- Results jump a lot with small changes (hoard 150 gave 38 minutes to 100 people, 300 gave 52, 600 gave 48): a single valley cannot pick a winner.
- The free-play "unemployed" rule added raw huts (forester, mason, hunting, fishery) for every three idle adults: about 45 huts and 1000+ wood by 100 people. Idle hands belong in a production chain once the raw stock is hoarded (`idleChain`).
- The assist built one thing at a time, so a rich valley grew slowly: several buildings at once (`parallel` 2 or 3) reached 100 people sooner; four was too many for the builders.
- A market is a tier 3 building: a check that went through the tier rules never allowed it, so no run built one.
- Saved layouts must drop a site's claims on load: nobody is carrying afterwards, and a stale claim hid a site's missing wood for a whole level (the 2-3 mason wait).

### Free play defaults, the combined sweep (4 Dec)
- Settings that help alone can hide each other: homes-ahead 2 plus hoard 100 was slower (33:02) than hoard 100 alone (28:27), yet adding carriers 0.3 to both gave 18:11. Test combinations, over all six valleys.
- A weight that wins in free play can hurt the chapter levels (carriers 0.3 slowed 2-2 and 2-3 by ~2x). Give free play its own keys (`freeCarryShare`, `freeHomeSlack`) and run `c4_assist_check.py --all` before keeping them.

### Lessons learned, the whole free play training (4 Dec)
1. **Pin everything before comparing.** The valley (`C4_WORLD`), the seed (`C4_SEED`) and the settings. Two sweeps ran on random valleys and had to be marked not comparable.
2. **One valley cannot pick a winner; three can hint; six decide.** Mean and worst case over all six valleys, plus "balanced 6/6", were the test. Sweep C's best on 3 valleys (homes 2, 29:23) was only third on 6.
3. **Combine, don't just add.** Two good settings together were worse than one; three together were the best by a long way (18:11 against 39:38). Run the combinations.
4. **Look for the cause of a stall before a weight.** Every real gain came from a rule found by watching a run: 45 idle-hands huts, stale site claims, one-at-a-time building, a tier check that never allowed the market. The tuner then polished.
5. **Keep free play and the levels apart.** A weight for one can hurt the other (carriers 0.3 doubled 2-2 and 2-3). Give free play its own keys, and run `c4_assist_check.py --all` after every change.
6. **Measure the score, not only the speed.** Time to 100 people alone rewards hoarding; the balance score (health of wood, stone, planks, food, homes) and "held five minutes" kept the fast runs honest (score 95 at 18:11).
7. **Save the data and the map each time.** `planning/campaign4/pop-maps/` has every sweep; `research/campaign4-pop-runs.json` has the compact rows. The build order came from re-running the winner with `firsts` (when each building first appears), not from guessing.
8. **Long runs: background them.** Checks of every level take minutes; run them with `setsid nohup` and watch with a Monitor, or a worker restart loses them.
9. **Free play is the reference; chapters follow it.** The chapter goals proposal (`planning/campaign4/free-play-build-order.md`) is worked back from the best free-play run.

## Free play, 100 people: checkpoint and lessons (4 Dec, rounds 1 to 9)

- **A gain has to hold on a second seed.** Hut reach 10 looked 7 s faster on seed 0 (rounds 7 and 8), and on seed 1 it was identical in all six valleys (round 9). Seed 0 alone picked a winner that was noise. Confirm every candidate on two seeds, all six valleys, before keeping it.
- **Check the valleys one by one, not the mean.** A mean of -7 s came from one valley at -37 s and the rest at zero. The per-valley difference (the control against the candidate in each valley) is the table to read.
- **Seed matters as much as a weight.** The control setting averaged 15:22 on seed 0 and 18:37 on seed 1. Compare settings only on the same seeds.
- **Say which median.** The population milestone (from the trace, every 30 s) and each run's own time to 100 differ by about 20 s (16:55 against 16:36). Name the one used in every number.
- **Count finished buildings.** `firsts` records a building when it is in the finished list, not when it is placed. Build times are completion times; say so in any build list.
- **A build list has to name every type.** The first 100-people list counted houses as one number, so the housing steps were missing and the list seemed to stop at 77 people. Give every building its own step, and the housing steps too.
- **Save the record as the round runs.** The stock series was empty at first because the sampling tested `t % 300 === 0`, and the trace samples are not on those marks. The fix (the first sample at or after each mark) and a backfill of rounds 1 to 7 were needed. Test a recorder on one run before a round, and check that its output has data.
- **Look at the food and housing when the population grows.** The food low point (about 119 in one valley, around 10 minutes) was close, and no cheese maker is built by 100 people. So the cheese chain, the cottage and the manor are missing from the build. Check each building type's unlock rule against what the build actually makes.
- **Don't say "saved" until it is in the repo.** The build list was offered as saved before it was written. Commit, then report it.
- **Keep the search honest about the baseline.** The control (carriers 0.36, hoard 70) is the best setting on seed 0, and on seed 1 nothing beat it. Name it the baseline, not the optimum.
