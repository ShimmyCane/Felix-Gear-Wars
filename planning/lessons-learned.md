# Lessons learned

Working notes from the Felix Gear Wars build sessions. Kept in the repo so they travel with the code. (CLAUDE.md names a notes folder outside the repo, `04 AI/Felix Gear Wars/lessons.md`; that is not reachable from the repo, so this file holds the lessons.)

## What went wrong, and the fix we now use

1. **"Merged" did not mean "on main".** PRs #11 to #13 were reported as merged, but `main` did not have some of their work. Merging the branch later brought in about 57 files. *Fix:* before saying a PR landed, compare the branch with `origin/main` (`git diff --stat origin/main..HEAD`) and check the content is there.
2. **Generated text was broken, and nothing printed it back.** The character-sheet join doubled up and spaced every letter. *Fix:* after any generator runs, print a sample of its output and look at it.
3. **Layout was not checked until it was rendered.** Boxes ran off the canvas, bands covered rows, and cell text overflowed. *Fix:* every diagram and page gets a headless render before it's saved (see the `headless-page-check` skill).
4. **Names drifted after a rename.** "Book 2" still appeared in game messages after books became campaigns. *Fix:* after a rename, search for the old word (`grep -rn "Book 2" --include=*.js --include=*.html`), and fix the strings the player sees.
5. **Test fixtures were wrong, not the code.** The page-test script used `F` where the page has `globalThis.FGW`, and a test snapshot sorted before the real one. *Fix:* when a test fails, check the test first.
6. **Scratch files went in the wrong place.** A PR body was written to `/tmp` rather than the scratchpad. *Fix:* scratch goes in the scratchpad.
7. **Ambiguous nouns cost a round trip.** "Books planning folder" and "campaign 3 html file" could mean several things. The campaign question was the right thing to ask. *Fix:* when two readings lead to very different work, ask once, with the options spelled out.
8. **A file edit without a read.** Edits to `lore.html` and `game.js` needed a fresh read after other edits. *Fix:* re-read a file before editing it after any other change to it.

## What worked well

- **Generated, not typed.** The world health report, the schematic diagrams, the asset manifests and the lore data are all written by scripts from source files. Facts are not copied by hand, so they stay in step.
- **Hooks for headless tests.** `GW.test` and `window.WM` let a test drive the page without clicking through it.
- **Small, verified commits.** Each change was committed with its test result, and PRs were marked ready and merged only on the user's word.
- **Asking before guessing** on the campaign 3 page. It saved a rebuild.
- **Living world as data.** `world.json` with a health check and snapshots turns "is the world realistic" into a list of gaps and a history of changes.

## Process changes to keep

- Run `tools/check_all.sh` before every commit. It regenerates the lore data, the asset manifests and the diagrams, runs the world health check, and checks the JavaScript syntax.
- Check the branch against `main` before any "merged" statement.
- Print a sample of any generated text, and render any new picture or page.
- Re-read a file before editing it if anything else has changed it.
- Do large multi-part requests in plan mode, so the parts are agreed before the files change.

## Model fit (honest, from this session)

The session ran on Haiku 5.5. It handled mechanical and repetitive work well: generators, layouts, test scripts, file edits. The slips above were mostly careless checks, not weak reasoning, but they were the kind a more careful model or a stricter routine would catch. For lore drafting, story consistency across chapters, and design calls (the campaign 3 war model, the living-world rules), a larger model (Opus) would likely help more. For the bulk of the coding and tooling, Sonnet is a good fit at lower cost. This is an estimate, not a measured comparison.
