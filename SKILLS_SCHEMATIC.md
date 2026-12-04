# Skills and tools: the schematic

What has been built to make this repo: the **skills** (step-by-step methods for Claude, in `.claude/skills/`) and the **tools** they run
(in `tools/`). Arrows go from a skill to the tools it uses, and from a tool to what it makes.

```mermaid
flowchart LR
  subgraph Skills[".claude/skills"]
    W[write]
    LP[lore-chapter-pipeline]
    SD[schematic-diagrams]
    HP[headless-page-check]
  end
  subgraph Lore["Lore books: tools/"]
    L[lore.py: one command]
    LC[lore_check.py: continuity]
    PL[publish_lore.py: publish and archive]
    ML[make_lore.py: Lore page data]
    MV[make_lore_voice.py: narration per character]
    AS[audio_status.py: what to record]
    WC[write_check.py: test a book end to end]
    VO[lore_voices.json + speakers.json]
  end
  subgraph CYOA["Choose-your-own-adventure: tools/cyoa/ (portable)"]
    C[cyoa.py: build, audit, sim, road, eras, insert, cull, retarget, status, flags]
    CL[cyoa_lib.py: sheet, roads, rubric, audit, layout, road codes, editing, flags]
    CH[cyoa_html.py: the interactive map]
    LCY[lore_cyoa.py: book 4 wrapper: plan, pages, tree, edit, sync]
  end
  subgraph Diagrams["Diagrams: tools/"]
    MPS[make_planning_schematics.py]
    SL[schematic_lib.py: parchment style]
    MS[make_schematics.py: book 2 outlines]
  end
  subgraph Game["Game, balance, assets: tools/"]
    BS[balance_sim.js / balance_tune.js / bots]
    BR[balance_report.py, balance_book2/3.py]
    C4[c4_check.js, c4_harness.js + assist check, diag, replay, api check, tuner, free play race: Campaign 4]
    MA[make_assets.py, make_inspector.py, version_assets.py, workwear.py]
    WH[world_health.py]
    MVO[make_voice.py: story cards]
  end
  W --> L & WC & LCY & MPS & VO
  LP --> L & PL & ML & MV & AS
  SD --> MPS & SL
  HP --> WC
  L --> LC & PL & ML & MV & AS & WC
  LCY --> C
  C --> CL & CH
  MPS --> SL & CL
  ML --> LorePage[(lore.html)]
  CH --> Map[(planning/tree.html)]
  MPS --> SVG[(planning/schematics/*.svg)]
  MV --> Audio[(audio/lore/*.mp3)]
```

## Skills (`.claude/skills/`)
| Skill | Use it to | Runs |
|---|---|---|
| `train-ai-harness` | train and tune the Campaign 4 AI assist: baseline check, find a stall, search the weights by playing the levels, race free play to 100 people with a balance score, record the results | `c4_assist_check.py`, `c4_assist_diag.js`, `c4_tune.js`, `c4_pop_check.js`, `c4_pop_sweep.js`, `c4_pop_report.py` |
| `reimagine-asset` | redraw assets (buildings, trees, rock, animals, villagers) at 4x the resolution, review, then write back the low-res and the hi-res data | `make_c4_hires.py`, `make_building_art.py` |
| `write` | write, outline, review or extend a lore book (and book 4's choose-your-own-adventure), with its narration and tests | `lore.py`, `write_check.py`, `lore_cyoa.py`, `make_planning_schematics.py` |
| `lore-chapter-pipeline` | take a chapter from draft to published text, the Lore page and narration audio | `lore.py`, `publish_lore.py`, `make_lore.py`, `make_lore_voice.py`, `audio_status.py` |
| `schematic-diagrams` | make or refresh a diagram in the parchment style | `make_planning_schematics.py`, `schematic_lib.py` |
| `headless-page-check` | check any page in headless Chromium (errors, content, phone width, the game's test hooks) | Playwright, `GW.test`, `write_check.py --page` |

## Tools by job
| Job | Tools | Makes |
|---|---|---|
| **Lore books** (books 1 to 4) | `lore.py` (check, publish, voices, record, status, test), `lore_check.py`, `publish_lore.py`, `make_lore.py`, `write_check.py` | `lore/books/*/published/`, `js/lore_data.js`, the Lore page |
| **Narration** | `make_lore_voice.py`, `make_voice.py`, `voice_lib.py`, `audio_status.py`, `lore_voices.json`, each book's `speakers.json` | `audio/lore/`, `audio/` story cards |
| **Choose-your-own-adventure** (portable) | `tools/cyoa/`: `cyoa.py`, `cyoa_lib.py`, `cyoa_html.py`, `README.md`, `LESSONS.md` | `book.json`, `analysis.json`, `tree.html`, `report.md`, `flags.json` |
| **Book 4** | `lore_cyoa.py` (plan, pages, tree, edit, sync), `planning/tree.md`, `planning/cyoa_config.json` | book 4's pages, map, flags |
| **Diagrams** | `make_planning_schematics.py`, `schematic_lib.py`, `make_schematics.py` | `planning/schematics/*.svg` |
| **Game balance** | `balance_sim.js`, `balance_tune.js`, `bot.js`, `bot2.js`, `balance_report.py`, `balance_book2.py`, `balance_book3.py`, `balance_lib.py`, `c4_check.js`, `check_all.sh` (`--full` adds the Campaign 4 assist and replay) | `research/balance.md`, tuned numbers in `js/data.js` |
| **Campaign 4 assist harness** | `c4_harness.js` (the one level setup and run loop; `C4_TUNE`/`C4_RATIO` try other weights), `c4_assist_check.py`/`.js` (every level, side by side; `--all` for chapters 4 and 5, `--log` writes `planning/campaign4/gameplay-log.md`, `--save`/`--baseline` diff, `--markdown`, `--record` into `research/campaign4-assist-scores.json`), `c4_assist_diag.js` (why one level stalls), `c4_tune.js` (searches the assist's weights in `D.ASSIST.tune` by playing the levels; changes no file), `c4_pop_check.js` (free play: time to 100 people and five minutes of balance, with a balance score), `c4_pop_sweep.js` (variants at once, one valley or six; writes the map `planning/campaign4/pop-race.html` and `research/campaign4-pop-runs.json`), `c4_pop_report.py` (a sweep grouped by setting across valleys; every sweep's map and data kept in `planning/campaign4/pop-maps/`; `--json` also gives the build order, `firsts`), `c4_replay.py`/`.js` (saved plans replay the same), `c4_free_check.js`, `c4_api_check.js` (every `SIM.x`/`D.x` used is exported), `c4_optimize.js` | `research/campaign4-assist-brief.md`, `research/lessons_campaign4.md`, `planning/campaign4/` |
| **Assets and the world** | `make_assets.py`, `make_inspector.py`, `asset_starter.py`, `asset_scale.py`, `version_assets.py`, `workwear.py`, `world_health.py` | asset manifests, viewer and inspector pages, world health snapshots |
| **Hi-res assets** (Campaign 4, 40 voxels to the cell; the `reimagine-asset` skill) | `make_c4_hires.py` (the registry, `--lowres`, `--game`), `c4_hires_lib.py`, `c4_hires_creatures.py` (trees, rock, deer, rabbit, villagers), `c4_hires_chain.py` (barn, brewery, pig sty, tavern, pig), `c4_hires_homes.py` (hut, shack, cottage, manor), `c4_hires_huts.py` (forester, miner, mason, hunting lodge, fishery, with their staff), `c4_hires_page.py` and `.html` (the review page, drawn with the viewer's own code) | `assets/hires/*.json`, `assets/hires/PROMPTS.md`, `assets/viewer/index.html` and `assets/viewer/data/*.js`, `assets/specs/campaign4-lowres.json`, `js/c4-hires-data.js` (loaded only when High-resolution buildings is on) |

## Book 4's workflow (the newest)
```mermaid
flowchart LR
  T[planning/tree.md] -->|lore_cyoa.py edit insert / cull / retarget / status| T
  T -->|lore_cyoa.py sync| D[drafts/chapter-NN-draft-3.md]
  D -->|write the text; raise the status| D
  T -->|lore_cyoa.py tree| M[tree.html, analysis.json, report.md]
  T --> F[flags.json: what needs a writer]
  D -->|lore.py publish 4| P[Lore page, draft mode notes]
  P -->|ratings and notes| N[(fgw.notes / family database)]
  N -->|read, then edit the tree| T
```
Status ladder for every page: **blank** (other pages lead here; not written) → **sketch** (a few sentences) → **outline** (beginning,
middle, resolution and hook) → **draft** (written in full) → **polished** (every spoken line has a speaker; ready for audio).

Lessons behind all of this: `research/lessons_reimagine.md` (the 4x art, staffing and atmosphere), `research/lessons_opus.md` (stories and narration) and `tools/cyoa/LESSONS.md` (choose-your-own-adventure).

| Campaign 4 atmosphere | `js/c4-atmos.js` (drawn only, follows the game clock) | clouds with ground shadows, bird flocks, sun-following shadows in High-resolution mode, the walking market caravan (`tools/c4_hires_caravan.py`); Settings: Atmosphere |
