# Campaign 4: lessons learned

Working notes from the Campaign 4 sessions (research, the town prototype, the asset tools, the inspector and viewer). Kept in the repo, like `planning/lessons-learned.md`, so they travel with the code. Each lesson says what went wrong or what worked, and the rule we use now.

## What went wrong, and the fix we now use

1. **"Merged" was ambiguous.** A PR that GitHub still shows as open was described as merged. *Fix:* before saying a PR landed, check GitHub (`gh api repos/…/pulls/N`) and `git log origin/main`. Say which one you checked.
2. **A rule was broken without anyone noticing.** The gallery pictures are image files, and the project forbids them. Generating them was easy; checking the rules against the output was not done. *Fix:* before adding a generated output, check it against the rules in CLAUDE.md.
3. **Earlier decisions were left in the text.** The asset schematic still describes the old four-facing cross-fade and the 200-voxel size after both were replaced. *Fix:* when a behaviour changes, search the docs for the old description (`grep -rn "cross-fade\|200" research assets`) and update every hit in the same commit.
4. **Two files were edited by a script and then by hand.** A Python edit and a template edit both changed `make_inspector.py` in the same stretch, and an edit was refused because a file had changed on disk. *Fix:* re-read a file before editing it after any tool has written to it.
5. **A file write was refused after the file was edited elsewhere.** The generator was rewritten in full by mistake; the template it needed was missing until it was added. *Fix:* keep the page template in its own file from the start, so the generator only fills it in.
6. **Test scripts had their own bugs.** A test called a page hook in the wrong context, and a spin test showed zero because 120 frames was exactly one full turn. *Fix:* when a test shows an odd result, first check what the test asks for, then the code.
7. **A performance claim was made from one measurement.** A 200-voxel mill was first timed at 84 ms a frame, then re-timed after a change. The first figure was from a test that baked a new angle every frame. *Fix:* time the stress case and the normal case, and say which one a number is.
8. **Generated files went out of date after a change.** Pages and indexes had to be regenerated after each template change, and one regeneration was missed before a test. *Fix:* every change to a generator is followed by a regeneration and a test in the same step.

## What worked well

- **Generated, not typed.** The worlds, the asset index, the levels, the work-clothes catalogue and the schematic tables all come from one source (`make_inspector.py`, `workwear.py`). Adding an asset adds its worlds, its index entry and its level without editing a page.
- **One template for several pages.** The inspector, the viewer and the Campaign 4 page share one engine. A fix in the template reached every page at the next build.
- **Versioned asset files.** Each asset carries its version and history in its own JSON file, so a change to a body shape is recorded in that file, and a change with no content change keeps its version.
- **Headless tests after each change.** Every change ran the same regression: all worlds with captions, all assets through their animations, the woodyard chain, and no page errors. It caught a missing function and a missing arrow file before they were committed.
- **Asking before guessing** on the scope of the book (ages, scope, the Settlers reference). The answers changed the design more than a first draft would have.
- **Lazy loading by file.** Each asset is its own script file, so a deep link loads only what it needs.

## Process changes to keep

- Run `tools/check_all.sh` before every commit (it regenerates the lore data, the asset manifests and the diagrams, runs the world health check, and checks the JavaScript syntax).
- Run the `headless-page-check` skill after any change to a page.
- Check the branch against `main` before saying a PR is merged.
- Search the docs for an old behaviour after any change to it.
- Keep open questions and inconsistencies in `research/campaign4-todo.md`, not in chat.

## Model fit (honest, from these sessions)

These sessions ran on Haiku 5.5. The work was mostly generators, page code, tests and long research notes. It did well on repetitive and mechanical work, and on the test loops that caught real bugs. The slips were mostly careless checks: a stale description left in a doc, a file edited after another tool had written it, and a test that asserted the wrong thing. Those are checkable steps, so they are now in the process list above.

## Lessons from the valley rounds (1 to 2 Dec 2026)

Written after the valley plays in headless tests and the bot's runs. Each lesson says what happened and what to do next time.

1. **Staffing decides more than buildings do.** A workplace with no worker makes nothing, and a level can stall on a single missing worker (2-3 had four people for four workplaces). Check who is on which job before changing any number. The bot's staffing order (farm, bakery, mill, then the rest) and its one-spare-carrier rule are now part of the test.
2. **Run the bot after every rule change.** A change that looks local can move a level from finished to stuck: the new hunting lodge and the new pond both moved 2-3, and a different random draw moved it again. Keep a margin on the levels nearest the edge.
3. **Random placement is shared.** Every new random draw (woods, ponds, the first villagers) shifts the rest of the map. Expect small shifts in the bot's times after any such change, and check the levels that were close.
4. **The economy check catches "making from nothing".** The rule that no recipe creates items unless it has a multiplier found the barn's grain problem in one run. Keep the table generated from the data, so it can't drift.
5. **Goals can be impossible without a rule being wrong.** Level 3-3 was stuck on "nobody hungry for a minute", not on food: meals reached the homes too slowly, and the valley had run out of wood. Work out which resource or path is actually short before changing the goal or the economy.
6. **A test that expects a fixed number breaks when the rules change.** Several tests (starting people, sizes, par) needed updating when the rules moved. Tests for rules should check the rule (for example, that a cottage needs cheese and cloth), not a number that might change.
7. **Commit what the tools write.** The building data is written by a generator and was left out of two commits. Check `git status` before committing, and include `assets/` when the generator runs.
8. **A file the page reads must be a file it can read without a server.** The building art is data in a script (`js/c4-building-art.js`), not JSON fetched at run time, so it works from a local file.
9. **Ask before building a whole system.** Several rounds were built from a short note (tax, upgrades, families). The notes that worked best listed the decisions and the open questions, and the user answered them before the code was written.
10. **Keep the plan in the repo and the plan's status up to date.** The chain plan was revised three times in one day. Each revision names what is built and what is still a draft, so nobody reads a plan as built.
11. **Save the whole state as plain data, and link the objects back up on load.** The valley saves by index (a worker's job points to a building by its place in the list). Tasks in progress are not saved, and people go back to waiting for work on load.
12. **Test the page after each change.** A headless run caught a function used before it was defined, a button that stayed disabled, and a farm tap that placed a building over a farm. Run `headless-page-check` after each page change, not only at the end.
