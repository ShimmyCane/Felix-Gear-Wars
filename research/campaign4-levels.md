# Campaign 4: the levels and their goals

Status: playable version with villagers and gestures (30 Nov 2026). The page is `campaign4.html`, laid out like Campaign 3: a level map by chapter, a story card with the goals, the play screen, a result with stars, and the settings drawer. The rules live in `js/c4-sim.js`, the levels and buildings in `js/c4-data.js`, and the drawing in `js/c4-art.js` (copied from the town prototype, with the bakery and sawmill added). `js/c4-game.js` is the page.

## How a level works

- The valley is an 8 by 8 grid. The stockpile is at the corner (1, 1); trees and rocks are placed in a fixed order, as each level asks for them.
- Controls: one finger drags to pan; two fingers pinch to zoom and move (the mouse wheel and the + and − buttons zoom too). A tap on an empty green square builds the building chosen in the tray. Builders bring the materials from the stockpile, one unit at a time, and the building goes up one layer at a time.
- Villagers: each one does one job. Tap a villager (it is ringed in gold), then tap a tree, rock or workplace to put them to work; the places they can work are outlined in gold. Tap the villager again, or press "Put down the work", to free them. A tree or rock is worked by one villager; a workplace (barn, mill, bakery, sawmill) makes things only while it has a worker.
- Villagers come with the chapter (2 in chapter 1, 4 in chapter 2, 5 in chapter 3), and each house brings two more. A tree gives four wood in six seconds and a rock gives one stone every five seconds, while worked.
- Buildings make things from what is in the stockpile: a barn makes grain, a mill turns two grain into flour, a bakery turns flour into bread, a sawmill turns two logs (wood) into a plank.
- Villagers eat bread every fifteen seconds, one loaf for every three villagers. A short stock means someone goes hungry, which restarts the "nobody hungry" clock.
- A level is won when all its goals are met. Stars: three for finishing within 70% of the par time, two within par, one otherwise. There is no way to fail: the valley is peaceful.

## The nine levels

| Chapter | Level | Goals | Par (s) |
|---|---|---|---|
| 1 First Houses | 1-1 A roof | 1 house | 120 |
| 1 | 1-2 Two homes | 2 houses, 4 residents | 200 |
| 1 | 1-3 Wood for the walls | 12 wood and 6 stone made | 240 |
| 2 Bread and Trade | 2-1 The barn | a barn, 6 grain made | 240 |
| 2 | 2-2 Flour | a barn, a mill, 6 flour made | 300 |
| 2 | 2-3 Bread for everyone | a barn, a mill, a bakery, 6 bread made | 320 |
| 3 The Valley Settled | 3-1 Planks | a sawmill, 8 planks made | 300 |
| 3 | 3-2 The town plan | 3 houses, a barn, a mill, a bakery, a sawmill, 6 residents | 420 |
| 3 | 3-3 Settled | 4 houses, 2 barns, a mill, a bakery, 8 residents, nobody hungry for 60 s | 480 |

## How pars are set (3 Dec 2026)

A par is **twice the AI assist's best recorded time** on the level, rounded up to the next ten seconds. The times are in `research/campaign4-assist-scores.json`, and a run is added with `python3 -I tools/c4_assist_check.py --record "what changed"`. Three stars are for a finish within 70% of par, so within 1.4 times the assist's best. Two are for a finish within par. The assist plays well but not perfectly, and a person needs time to read and think, so twice its time leaves room for both.

A level the assist cannot finish yet keeps its first par (4-1, 4-2, 4-3, 5-1 and 5-3 at the time of writing). When the assist's best improves a lot, set the pars again by the same rule and say so in the commit. Never move a par only to make a level look passed.

| Level | Assist best (s) | Par (s) | Was |
|---|---|---|---|
| 1-1 A hut | 10.5 | 30 | 30 |
| 1-2 Forester, mason, hunter | 62.2 | 130 | 150 |
| 1-3 The chain to bread | 170 | 340 | 1380 |
| 2-1 Sawmill, barn and storage | 233 | 470 | 130 |
| 2-2 The chain to cheese | 508 | 1020 | 420 |
| 2-3 The chain to the tavern | 384.3 | 770 | 1740 |
| 3-1 Market and storage | 195.5 | 400 | 300 |
| 3-2 The chain to tools | 664.6 | 1330 | 800 |
| 3-3 The chain to clothing | 461.3 | 930 | 420 |
| 5-2 Remedies | 222 | 450 | 1000 |

The table of nine levels above is from the first prototype and is kept for its history; the levels now in the game are in `js/c4-data.js`.

## Balance check

`node tools/c4_check.js` runs every level with a bot that builds what the goals ask for and gives free villagers to workplaces, then trees and rocks. In the last run, every level finished, in 10 s (1-1) to 150 s (3-3), against pars of 120 s to 480 s. The same bot, run in the page (`C4GAME` hooks), finishes all nine levels with three stars. The bot builds without thinking, so a player will be slower; the pars are set to leave room for that. Pars should be checked with the author's own play.

## What is simplified (on purpose, for now)

- Hauling is abstracted: a builder's trip takes a fixed time and is drawn as a walk out and back, and a worked building takes what it needs from the stockpile rather than from carts walking to it.
- The rules and numbers are in two new files, `js/c4-sim.js` and `js/c4-data.js`. The project rule names `js/sim.js` and `js/data.js` for the gear game's rules; see the todo log for the decision still to make.
- Placeholder art: the same voxel models as the town prototype. The work-clothes placeholders are the people; the buildings are not yet the custom ones.
- No sound (Web Audio only, when it is added).
