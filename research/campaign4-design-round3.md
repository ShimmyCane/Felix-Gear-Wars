# Campaign 4: design round 3 (1 Dec 2026)

Notes from Jimmy's third round of feedback, with the decisions taken for now. Anything marked **open** needs his call. Rules go in `js/c4-data.js` and `js/c4-sim.js`; this file is the reasoning.

## 1. House and farm are separate buildings

- **House** grows the population: workers and specialists.
- **Farm** grows things for the town. Pastoral for now: wheat.
- Level 1 starts with both, as before. Nothing to change there.

## 2. Farm

- **Size 4 x 4.** It breathes like the other buildings, and the farmer is visible on it.
- **Crop grid:** the farm is a one-cell grid of plots. Every two plots hold one wheat plant (so 8 wheat plants on a 4 x 4 at once, if the grid is 4 x 4 of plots and half are planted). Decision: a 4 x 4 farm has 16 plots, 8 planted.
- **Cycle, not one-in-one-out:** each plant goes through **plant → grow → harvest → rest (recede)**, then the cycle starts again. The rest phase is the lag before the next planting.
- **Phases shown:** bare soil, sprout, growing, ripe (golden), stubble. Each phase has its own drawing; the farm changes colour across the season.
- **Output:** a harvest of ripe wheat goes into the farm's buffer.
- **Storage:** the farm holds one season's growth, or **eight wheat**, in its buffer before a hauler must take it away. Decision: buffer size on farms = 8.
- **Pig sty (later):** the same idea with a fattening phase, and eats wheat. Not built now; the rules should allow it.
- **Input-to-output rule:** most buildings are one unit in, one unit out, with a fixed time. Farm and sty are cycle buildings with a lag.

## 3. Villagers and work

- A villager with no building and no build task **wanders**: walks around, takes a task as they see fit.
- **Queue:** when a building's output is full (its buffer is at capacity), it joins a queue for haulers. Other queues: a site waiting for materials (a build request), and a building short of input.
- **Dispatcher:** each tick the valley decides:
  - a build request goes to the **top of the queue**: it waits for workers in the middle of a job to finish, then one worker is sent to bring materials;
  - a **dedicated hauler** is always kept on duty; more haulers are added when outputs back up, and let go when the queues are empty;
  - a building short of input gets a runner, sized by how urgent the shortage is (empty = urgent, half-full = not);
  - the rest keep their own specialist work when assigned.
- **Rule: always at least one hauler and one builder working** while any site or output is waiting.

## 4. Balance and tests

- A Python test file runs every level through the balance bot (`tests/test_campaign4_balance.py`).
- Costs: the goal is roughly 5–10 times the current costs, so the early game lasts longer. **Open:** Jimmy's note says "five to ten" more resources; the test does not yet fix a multiplier, it just checks that every level still finishes.

## 5. Population, families and homes

- **Each villager has an age and a sex.** They can have children, the children grow up and need their own resources.
- **Families, not a boom:** a house starts as a couple (a mom and a dad) and grows through births. Immigrants come rarely. Children grow up, and the house's administrator (the valley) says when a grown child should move into their own house.
- **A house holds a varied number of people:** a couple, plus children, up to a small family limit. Decision: at most **2 adults and 3 children** per 1 x 1 house. The house tells the valley when it is full.
- **Eating:** everyone eats now and then, and carries food home to their house to eat with their family (a small celebration, a happy beat).

## 6. Bigger homes (naming for the tiers)

Working names, for Jimmy to pick:

| Tier | Size | Adults | Notes |
|------|------|--------|-------|
| Hut (house) | 1 x 1 | 2 | the start |
| Cottage | 2 x 2 | 2 + children | the first upgrade; more people |
| Longhouse or multi-generation home | 2 x 2 | up to 4 adults | grandparents allowed |
| Courtyard house | 3 x 3 | several apartments | a compound: several families around a yard |
| Manor | 4 x 4 | several apartments | the top home |

- Bigger homes make **higher-quality villagers**: a specialist who lives in a cottage is happier than one in a hut; in a manor, happier still.
- **Happiness** is a small score per villager. It raises their work speed (a small amount) and gives a little more incentive to stay on a task.
- **Specialists by home size:**
  - a **baker or farmer** lives in a cottage or better;
  - a **weaver or tailor** works from a courtyard house;
  - an **apothecary, a merchant, a teacher and a priest** need a manor. This adds variety to services.

**Decided (round 5):** the home tiers are hut (1 x 1), shack (2 x 2), cottage (3 x 3) and manor (4 x 4). Tailors work from a cottage.

## 7. Resources

- Grain (wheat) to start.
- **Meat** (fish, or pork, poultry, game): a second food, each with its own icon. It goes onto the stockpile and into the store as it comes in.
- Families eat from the stockpile when they are hungry and carry it home.

## 8. What is built now

- This file.
- `tests/test_campaign4_balance.py`: runs every level through the bot, checks that each level finishes and the time against par.

## 9. Built in this round, and what is still open

Built (`js/c4-sim.js`, `js/c4-data.js`, `js/c4-art.js`, `js/c4-game.js`):

- **Farm, 4 x 4:** sixteen plots, every other plot planted (eight plants). Plant, sprout (8 s), grow (16 s), ripe, harvest, rest (10 s), bare, planted again. One farmer action (plant or harvest) takes 2 s. The buffer holds eight wheat. Plots are coloured by stage on the ground.
- **Dispatcher:** requests in priority order: a site's supply trips and its labour (priority 0), meals and carries when urgent (1), output and input runs (2). Idle adults take requests nearest first. A worker on a job is called off only for an urgent build, or when no one is carrying and a carry waits (trees and rocks first). Carriers per building rise with urgency.
- **Tasks walk:** every leg costs distance x 0.6 s, scaled by happiness (0.8 to 1.2). A carrier takes four items a trip.
- **Families:** each person has an age and a sex. A couple may have a child (every 60 s, 35%), only when everyone in the home has eaten lately. Children grow up at 16 (10 s a year) and move into a home with room, or wait for one. A home holds its adults and kids together: hut 2 + 3, cottage 2 + 4, longhouse 4 + 4, courtyard 6 + 8, manor 8 + 10. Immigrant families come to a home with room, when there is bread or meat to spare.
- **Food:** bread and meat (fishery). A person who has not eaten for 90 s is hungry. Carriers bring food from the store to the home. People with no home eat at the stockpile. The people who start a level are hungry until they are fed.
- **Specialists:** a tailor needs a courtyard house (quality 2), an apothecary a manor (quality 3). Other workplaces need no particular home.
- **Invariants:** the sim checks every step that stock and reservations are not negative, buffers stay within their caps, and no home is over its people cap. The balance tool reports any broken rule.

Balance results (normal costs, `node tools/c4_check.js`): every level finishes within par, except 3-3.

- **3-3 is open.** The valley starts with five people and four full huts, so it begins at 25 people. Keeping all of them fed for a full minute needs more food than this economy makes, and the carrying chain is the limit. Options for you to choose: fewer starting people, slower immigration, a third bakery, or a longer goal.
- **Costs at five times** (your "five to ten" note): 1-1 and 1-2 finish but over par, and 2-3, 3-2 and 3-3 do not finish with this bot. Ten times is harder still. The tests check the rules at five times; they do not require those levels to finish.

Still open:

- Crops: barley (beer), grapes (wine), corn (feed). Only wheat is open; the others are in the data, marked not ready.
- Cheese into the meals is in; other dairy products are not.
- Interior animations: planned in `assets/specs/campaign4-scenes.json`; not drawn yet.
- The names of the home tiers (hut, cottage, longhouse, courtyard, manor).
- Larger buildings draw with their one-cell models (placeholder art).
- Happiness is only a speed and a home bonus so far; the cloth and remedy outputs are stored but do nothing yet.

Python tests: `python3 -m unittest tests/test_campaign4_balance.py` (11 tests; the 3-3 test is an expected failure until the gap closes).

## 10. Round 4 (2 Dec 2026)

Built:

- **Trees and regrowth removed from this round.** Trees are cut in three phases and then gone. A forester who replants is future work.
- **Crops:** `CROPS` in the data. Wheat is ready; barley (beer), grapes (wine) and corn (feed) are planned. `setCrop` refuses crops that are not ready.
- **Dairy:** a pasture (3 x 3, a cowherd) makes milk; a dairy (2 x 2) makes cheese from two milk. Cheese is a food for the meals.
- **Expertise:** each person's time on a job counts toward training (`WORK.train`, 240 s). A novice makes one for one. An expert makes 150% of the output per input: every other craft gives one extra item, so 10 crafts give 15. Expertise stops there. Training in school is future work.
- **Assigned workers take care of their own needs:** when a building has no carrier on duty, its worker fetches its inputs or takes away its output, and goes back to the job after.
- **Old age:** nobody dies before 50. The yearly chance rises with age: 0.2% at 50, 1% at 60, 5% at 70, 15% at 80, 35% at 90, certain by 100 (`WORK.deathCurve`, log-linear between the points).
- **Art, footprint:** a building of size N x N is drawn at ten voxels per cell, so a 2 x 2 building has a 20 x 20 base. The bigger models are scaled copies of the one-cell models for now. The art brief is in `research/campaign4-art-brief.md`.
- **Interior animations:** planned per building in `assets/specs/campaign4-scenes.json` (interior props, worker tasks, loops). Not drawn yet.

Still open:

- Real art for the large buildings (detail at each footprint, not scaled copies).
- Drawing the interior animations and the worker's expertise mark.
- Other crops and their buildings (beer, wine, feed), and other dairy products.
- The forester (replanting trees) — future work.
- Level 3-3 is still the known balance gap.

## 11. Round 5 (2 Dec 2026, art and difficulty)

Decisions and what was built:

- **Home tiers:** hut 1 x 1 (2 adults, 3 kids), shack 2 x 2 (2 adults, 2 kids), cottage 3 x 3 (4 adults, 6 kids; tailors work here), manor 4 x 4 (8 adults, 10 kids; apothecaries work here). Longhouse and courtyard are dropped.
- **Farm yield:** every plot is planted. A novice farmer brings in 8 of the 16 plots a season, a specialist 12, an expert 16. A plot the farmer leaves is lost for that season.
- **Cheese maker:** the dairy is now the cheese maker (2 x 2, two milk make a cheese). A hunting lodge (2 x 2) brings in meat.
- **Starting world:** every level starts with twice its old stockpile. Level 3-3 also starts with a farm, a fishery and a hunting lodge already built, and a bigger stockpile (wood 40, stone 20, grain 30, bread 6, meat 6).
- **Difficulty slider:** the settings drawer has a slider for building costs, 1x to 10x, starting at 3x. It is saved in the browser and takes effect at the next level.
- **Game year:** 30 seconds (a child takes eight minutes to grow up). At 10 seconds, the starting villagers reached old age before a level could end.
- **Rock stone:** 5 per phase (was 3), so the stone economy holds at 3x.
- **Specialists:** a worker in a home-quality job, or an expert, wears a small gold star above the head (one voxel).
- **Wardrobes:** each role has its own clothes and tool: builder (hi-vis, hard hat, hammer), farmer (smock, straw hat, hoe), baker (white coat and cap, peel), miller, woodcutter (axe), quarrier (pick), sawyer (saw), fisher (rod), hunter (bow), cowherd (stick), cheese maker (pail), carrier (sack), tailor (shears), apothecary (bottle).
- **Interior drawing (first step):** workers show their working pose, animated, and the bakery's oven glows while it is staffed. The showcase page draws a bakery and a farm interior, both looping.
- **Art scale:** a 2 x 2 building has a 20 x 20 voxel base, and so on. The bigger models are still scaled copies of the one-cell models.

Balance at the new 3x default (`node tools/c4_check.js`):

- Every level finishes except 3-3. 3-2 finishes within par with two stars.
- 3-3 now stalls on the "nobody hungry for a minute" goal, not on food. Stock is plentiful, but meals to the homes queue behind the other carrying and people get hungry now and then.

Still open:

- Interior animations for the other buildings.
- Authored art for the large buildings (detail at each footprint).
- Meals for 3-3, which need quicker delivery to the homes.
- Happiness effects beyond speed and the home bonus.
- The forester (replanting trees), and schooling for expertise.
