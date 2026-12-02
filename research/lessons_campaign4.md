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

## Next time

1. Fast-forward `main` before each branch, and keep PRs small.
2. Add the touch-input and save-round-trip tests to the headless checks.
3. Run the balance bot before and after each rule change, and record the table in the PR.
4. Before judging a branch, compare its added lines with `main` and test the comparison on a known line first.
5. Make rotation and other view changes with one transform and a probe at a fixed point.
6. Keep this file current: add a line when a lesson repeats.
