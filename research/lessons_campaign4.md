# Campaign 4 (The Settled Valley): lessons learned

Written after the build-out of the valley: the town rules, the walking model, the dispatcher, the bar and panel, saves, the balance bot, and the population rules. Each lesson says what happened and what to do next time.

## Git and branches

- **Fetch before you branch.** A local `main` that was not fast-forwarded after squash merges sent work onto an old base. Run `git fetch` and fast-forward `main` before every new branch.
- **Squash merges leave old branches behind.** A branch that was squash-merged is not an ancestor of `main`, so the next push looks like a rewrite. Restart from `main` under a new name rather than force-pushing, and say so in the PR.
- **Stacking several unmerged branches is costly.** Six small branches all touched `js/c4-sim.js`. Merging them at the end meant hand-resolving conflicts in the export list, the save functions and the data constants. Merge small PRs as you go.
- **Keep commits to one idea.** The footprint, storage and population changes each touched the same data constants. Separate commits made the conflicts easy to read.

## Testing

- **Test gestures with real touch input.** A synthetic `pointerdown` on the canvas passed, but a real second finger on the tray or a panel did nothing, because the handlers only listened on the canvas. Use the DevTools touch protocol for twist and pinch tests.
- **Test save and load as a round trip.** A finished save loaded with every goal shown as not done, and the valley froze with no result screen. Anything a save derives (goal ticks, completion, schedules) must be recomputed on load.
- **Add a test hook for anything a tap cannot reach.** A worker stands on every workplace, so the building panel could not be opened by tapping. `C4GAME.selectBuilding` made the buttons testable.
- **Keep browser runs short.** Advancing the sim 40,000 times blocked the shell for minutes. Use `advance(2)` in loops of a few thousand, or background the long ones.
- **Check the balance bot against a baseline.** Small rule changes moved many levels between finished and not finished, and the bot is noisy. Run it on the unchanged code with `git stash` first, then change one rule at a time.
- **Respect a request to pause testing.** When the owner paused larger testing, smoke checks in the browser were enough, and the bot was left alone until asked.

## Rules and data

- **Rules belong in `js/c4-sim.js` and `js/c4-data.js`.** The decoration and the random valleys are data or drawing only, which keeps the rules readable and the balance tool honest.
- **"Blocked" needs one definition.** Trees, rocks and ore had different meanings for "in the way", and a felled tree or a quarried rock kept its cell blocked. Define an open cell once (`isStump`) and use it in placement, walls, walking and demolition.
- **Changing a helper's signature needs every caller.** `freeArea` gained a height argument, and a caller that passed only a width silently checked nothing. When a signature grows, search every call site and give the new argument a default.
- **Grep every use before you change a shape.** Moving from square to rectangular footprints touched about forty places (sizes, occupancy loops, walls, sprites, drawing). Replace them all in one pass and check with a search for leftover `size` uses.
- **Turn art with the map.** Building sprites stayed fixed while the valley turned, so the first rotated footprint looked wrong. Sprites use the same quarter turn as the map and take width and height.
- **Keep an old default when a field is added.** Saves from before a change must still load. Give new fields a fallback (for example, a footprint falls back to its square size).

## Design

- **Ask the question with the options.** "Prospect" meant three different things, and a multiple-choice question settled it in one reply. Ask early when a word can mean more than one mechanic.
- **Say which reading you took.** "Load capacity" and "specialist" were interpreted as carry values and the expert bonuses. Stating that let the owner correct it before merging.
- **Name the trade-off in the PR.** The owner-fetch rule was tested in three forms. Only the narrow one kept the bot's results close to the baseline, and the PR says which one shipped.

## Process

- **Split chained shell commands.** A chain that ended in a push was blocked by the permission check and left a half-done state. Run the commit, the push and the PR as separate steps.
- **Confirm the state after a refusal.** After a blocked push, check whether the commit landed and where HEAD is before doing anything else.
- **Write scratch tests outside the repo.** The test scripts stayed in the scratchpad, so the repo only holds the game, the data and the tools.

## Next time

1. Fast-forward `main` before each branch, and keep PRs small.
2. Add the touch-input and save-round-trip tests to the headless checks.
3. Run the balance bot before and after each rule change, and record the table in the PR.
4. Keep this file current: add a line when a lesson repeats.
