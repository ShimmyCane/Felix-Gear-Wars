# Campaign 4: a town to run (early plan)

Status: **very early, for discussion.** Nothing here is built or decided. Companion to `research/campaign4-games.md` (what other games do) and `research/campaign4-book.md` (the choose-your-own-adventure book for grades 5 to 8, which uses this valley as its world). Working title: *The Settled Valley* (placeholder). The game engine described here is the first half of the project; the book is the second.

**Naming.** Campaign Four is kept separate from a parallel branch that renames the first three rounds as Campaign One, Two and Three. This plan uses "Campaign Four" only and does not rename or refer to those rounds by their book numbers. Any shared naming is decided when the two branches meet.

## 1. The vision in plain words

- After the Horde is beaten, the valley is ours to run. The old Horde folk are still here, with their habits, worries and ways of doing things. The problems are still here too: food, housing, debts, sickness, rules.
- The player is the **administrator** (the Keeper, now with a desk). The job is to build a town, feed it, and make it work.
- Small conflicts can happen (a raid, a quarrel, a fire), but war is not the focus. Nobody has to win a battle to finish a level.
- It is a **job sim with a city builder's bones**. You see the farm, the market and the people's jobs. Not a spreadsheet: a picture of a farm and a market, with numbers small enough for Felix to read.
- **Watching is the fun.** Settlers-style play is loved for how the same world's pieces meet each other: carriers on a road, a baker and a miller passing a sack, a cart stopping at a tavern. Our game keeps that, and automates the heavy hauling so the player watches the valley work instead of micromanaging it. The player sets priorities; the people do the trips.
- Traditions merge and new things arrive (a printing press, a clock, a paper mill). Trade with other towns comes later.

## 2. Core loop

1. **Plots.** Each level has a map of plots (a grid, like the pegboard). Felix places buildings on them. Placement matters: a mill by the river, a bakery next to the mill, houses near the market.
2. **Goods.** Each building makes or turns goods. A farm makes grain and pigs; a mill turns grain into flour; a bakery turns flour into bread; a pig farm feeds a butcher, who feeds a sausage maker, whose sausage goes to the tavern. Goods are stored, carried and sold.
3. **People.** Each person has a job and needs (bread, ale, a bed, a doctor when ill). A worker walks from home to the job and carries goods between buildings. Idle buildings show *why* (no input, no worker, no room, no road).
4. **The market.** Goods have a price. A stall sells at the price on the day. Prices move with supply and demand, within a floor and a ceiling, and show a small trend arrow. Buy what is missing from the trader; sell the surplus.
5. **Seasons.** Spring planting, summer growing, autumn harvest, winter need. Seasons set the pace and the shortages. There is no enemy that must be beaten to end the season.
6. **Goal.** Each level ends with a goal, not a loss. Examples: 12 families housed; a tavern open for a market day; a bridge finished; a year with no hungry person. A level can be finished in a few minutes, or played through a few seasons.

## 2a. Watch the world work (design pillar)

The Settlers games are a lot of resource aggregation and micromanagement, but part of the enjoyment is watching the same world's pieces interact. We take the second and lighten the first.

- **Automatic hauling by default.** Workers and carts carry goods on their own routes. Nobody has to order each trip.
- **The player sets priorities, not trips.** For example: "bread before ale this season," "keep two sacks of flour spare," "build the next house by the well." The valley works out the rest.
- **Interactions you can see.** A miller's cart meets a baker's boy at the crossroads; a dog follows the shepherd; a family walks to the tavern on a market day. These are small, visible, and don't need reading.
- **Optional depth.** A "details" toggle shows every route, stock number and price for a player who wants to tune it. It is off by default, so a young player can watch.
- **Rules stay in `js/sim.js` and `js/data.js`.** The visible routes and small moments are drawing, and never change the rules.

## 3. Laws, customs and traditions (the "history and law" part)

Each chapter brings one rule the town must adopt, chosen by the player from two or three options. Each has a trade-off, shown in the same plain numbers:

- A **guild charter** (bakers must sell at the market day, or they can sell any day at a small cost).
- A **tithe or tax** (more coins now, fewer families want to live here).
- A **Sunday rest** (no work on the day, bread goes up, the tavern is busier).
- A **common field** (land shared by all farms, more grain, more quarrels).
- A **shared festival** (the two traditions in the town each bring a food to the feast; the feast gives a happy bonus for a season).

These are rules in `js/sim.js` and `js/data.js`, shown on cards in the story style we already use.

## 4. Culture and merging

- The eight cultures already in the game become **building styles and specialties** (the ★ idea): a Spanish mill, a Japanese tea house, an Aztec market square. A specialty building gives a bonus, as the ★ fighter does now.
- Mixed towns get both: a French bakery and a Persian tavern beside each other gives a bonus to both (an adjacency rule, the same idea as gear chains).
- The former Horde folk have their own trades (for example, their old smiths and their own bread). They are the newcomers the town learns to welcome.
- Drawing only: the three storybook looks stay as they are.

## 5. Technology

A short tech line in each chapter: water mill, paper mill and printing press, clockwork (a bell tower that sets the town's day, linked to the Great Heart), a vet's surgery. Each tech unlocks a chain, not a new fighter.

## 6. Architecture

- Houses grow in stages (a hut, a cottage, a house with a yard) when they have what they need. Stages change the drawing, not the rules alone.
- Roads: people walk the shortest road. A road from use (as in Foundation) is a later idea; for now, roads are placed.
- Walls and fire: a fire can break out in a wood-heavy street; a well and a fire house cover it. A minor, peaceful pressure.
- Each level has a **town plan** scored on simple things: houses with water, the market within reach, a park or a church for the mood. Shown as a plan card, not a hidden score.

## 7. How it fits the engine

- The game is built around a heart and gears; the town is different (agents walk and carry). Two options:
  - **A. A new mode in the same page.** Like the existing rounds do now (a mode switch and its own data). The rules go in `js/sim.js` and `js/data.js` only (the project rule), so the balance tool can see them.
  - **B. A separate page.** Cleaner for the town rules, but a second page to keep in step with the family sign-in, notes and narration.
- The pegboard can stay as the plot grid, with the gears as the first chains (a gear chain feeds a building chain). This keeps Felix's favourite part.
- Drawing: a new `Art` layer for buildings and people (no image files; drawn in code).
- Narration: story cards in three reading tiers, as before, using `tools/make_voice.py`.
- Balance: a bot that tries to finish each level, in the same style as `tools/balance_sim.js`. The goal is that a careful player can finish, and a careless one is slower, not beaten.

## 8. Milestones

| Step | What | Done when |
|---|---|---|
| M0 | This plan and the game survey | Jimmy reads it and answers the questions in section 9 |
| M1 | Paper prototype with Felix: a board of plots, five cards (farm, mill, bakery, house, tavern), two people, one market card | Felix can explain the pig → sausage → tavern chain back to us |
| M2 | One-screen slice in the game: farm → mill → bakery → tavern, three workers, prices, seasons, one goal, automatic hauling | Felix finishes a level without help, says what he liked watching, and says what he would change |
| M3 | Chapter 1 (three levels): one chain each, one law choice, the first goal cards | Bot finishes all three; Felix plays through |
| M4 | Chapters 2 to 4 (the butcher and sausage chain, the paper chain, the vet), one tech each | Balance bot run in `research/balance.md`-style report |
| M5 | Culture specialties and the merged town; the first trade (a caravan each season) | Felix plays a mixed town |
| M6 | Full campaign plan (how many chapters, the story) | Jimmy decides the length |

Keep each step small enough to test on the iPad in one sitting.

## 9. Questions for Jimmy and Felix

1. **Length.** Eight chapters of three levels (as now), or fewer and longer (a chapter is a year)?
2. **Premise.** Does this start after the Horde is beaten at the end of the first round (chapter 8, The Rust Throne), with the former Horde folk living in the valley? Or is it a different world?
3. **The player's role.** Administrator with a desk (the plan above), or still the Keeper with gears?
4. **Pace.** Seasons in real minutes (about a minute per season), or whatever the player sets with speed?
5. **Laws.** Keep the choice of law per chapter, or make laws come from the story only?
6. **Engine.** Option A (a mode in this page) or B (its own page)?
7. **Relation to `research/books-4-5.md`.** The early Book 4 idea (the Supply Roads, a travelling campaign) is separate from this plan. Leave it as it is for now, or fold it into this town plan later?
8. **Fire and sickness.** Keep them as small, gentle pressures (a well, a vet), or leave them out for the first pass?
9. **How much to manage.** Automatic hauling by default with priorities (section 2a), or should some players want to route every cart? Is the "details" toggle enough?

## 10. Risks

- **Too many numbers for a young reader.** Keep every number short, and show the chain, not a table.
- **Micromanagement creep.** The more the player must do, the less they watch. Keep hauling automatic, and test that a young player spends most of a level watching, not clicking.
- **Scope.** A town sim is large. The slice in M2 is the test before anything else is built.
- **Balance.** The economy can lock up (a bakery with no flour). The bot must catch this before Felix does.
- **Reading load.** Laws and goals need words. Keep to the three reading tiers and the pictures.
- **Desktop.** Works in a desktop browser, but the first target stays the iPad landscape layout.

## 11. What we will not do in campaign 4

- War as the main goal, or any level lost by a battle.
- Hidden timers that end a level with no warning.
- Logic gates or circuit networks.
- Names, art, levels or tunings copied from any other game.
