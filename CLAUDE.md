# Felix Gear Wars — Claude Code pointer

Purpose: a gear-powered lane defense game for Felix. A turning heart gear drives the gears he places on a pegboard; each gear makes a fighter, and the fighters drop to the battlefield and fight waves of the Rust Horde before they reach the wall. Campaign: 8 chapters × 3 levels (a new fighter each chapter, a boss on level 3), a free-for-all level, a crown boss gear that makes a random champion, a fun curve that sizes the waves, gear prices that creep up, castles and towers that shoot, shorter maps early, eight cultures (French, Spanish, Aztec, Indian, Japanese, Chinese, Persian, Egyptian) each with a ★ specialty fighter (+25%), their own fighter names, headgear and blades, three storybook looks, narrated story cards.

Track: A. Family play

- Design: `schematic.md` · Story plan: `research/story.md` · Art research: `research/art_styles.md` · Balance: `research/balance.md`
- Q&A history: `convo/` (never compact; start a new version instead)
- AI notes: `04 AI/Felix Gear Wars/brief.md` and `lessons.md` · in this repo: `research/lessons_opus.md` (stories and narration) and `research/lessons_reimagine.md` (the 4x art, staffing, atmosphere)
- Shared conventions: root `CLAUDE.md` (public repo, privacy)
- Skills and tools built for this repo, and what each makes: `SKILLS_SCHEMATIC.md`
- Tickets for this repo: `/review-tickets`

How to run: open `index.html` (no server or build; works from `file://`).
Code map: `js/data.js` (units, counters, chapters, stories, level builder) · `js/sim.js` (all rules, no DOM; the screen reads `sim.units/gears/proj` and drains `sim.events`) · `js/art.js` (drawing, eight styles through `Art.C()`, campaign 2's copper colours in `CAMP2`, cultures: `Art.unitName`, `cultHead`, `blade`) · `js/champ_art.js` (the champions' jointed rigs: `st.a` attack, `st.sp` special; `champions.html` shows them) · `js/champ_moves.js` (the 54 champion moves' drawing, `moves.html` shows them; their odds and effects are `F.MOVES` in `data.js`, listed in rank order) · `js/audio.js` (synth sound, music, `say()` for narration) · `js/audio_manifest.js` (made by `tools/make_voice.py`) · `js/game.js` (layout, input, camera, HUD, map, story, results, ⚙️; `GW.test` has hooks for headless tests) · `js/notes.js`, `js/family.js`, `js/tracker.js` (the play tracker, per person on this device; `tracker.html` shows it). Head to head (test): `duel.html` + `js/duel.js`, rules in `sim.js` (`duel`) and `F.DUEL` in `data.js`.
Narration: `python3 -I tools/make_voice.py --model <dir>` re-records changed story texts (setup in the tool's header; the model stays outside the repo). Writing lore (words, narration, tests, epilogues): the `write` skill (`.claude/skills/write/SKILL.md`). Lore chapters: one command, `python3 -I tools/lore.py check | publish N "note" | voices N | record N --model <dir> | status | test N --page` (diagram: `planning/schematics/lore-workflow.svg`). Underneath: `python3 -I tools/make_lore_voice.py --model <dir> --book N` (a voice per character from `tools/lore_voices.json`, speaker fixes in `lore/books/<book>/speakers.json`, check with `--plan --guesses`), then `python3 tools/make_lore.py`.
Check: `node tools/balance_sim.js all 10` (balance, no browser). Book 4 is a choose-your-own-adventure (one file per page; plan in its outline D `pages` block): `python3 -I tools/lore_cyoa.py pages` walks every reader through it; the full framework is `lore/books/book-4-the-newcomer/planning/tree.md`, checked and mapped by `python3 -I tools/lore_cyoa.py tree` (portable tools in `tools/cyoa/`, see its README and LESSONS). Lore: `python3 -I tools/lore_check.py` (continuity: pronouns, retired names, unpublished drafts, stale speaker fixes) and `python3 -I tools/audio_status.py` (which narration needs recording again). Headless Chromium for the page: drive it with `GW.test` (`showStory`, `startLevel`, `sim()`, `cards()`, `cellXY()`, `view()`). Keep test scripts out of the repo.

Project rules:
- Every merge to `main` bumps the version: `F.version` in `js/data.js`, the `?v=` strings in `index.html`, `campaign3.html` and `campaign4.html`, and a new section at the top of `CHANGELOG.md`. Devices load the new code only when the version changes.
- Public repo. First names only; no photos, school or location details.
- Original game: our own names, characters and art, drawn in code. Mechanics like other gear games are fine; copying their names, art or levels is not.
- Sound effects and music are Web Audio synthesis only. The one exception: story narration clips in `audio/` (Jimmy asked for them on 2026-11-16), made by `tools/make_voice.py`. No image files.
- Art inspiration from historical artists and traditions only, never a living artist's style.
- Supabase: Family project, table `fgw_notes`, publishable key only. SQL in `supabase/` (run `test_001_`, then `001_`, then `verify_001_`); nothing is applied until Jimmy asks.
- Rules go in `js/sim.js` and `js/data.js` only (so the balance tool sees them). Drawing never changes the rules.
