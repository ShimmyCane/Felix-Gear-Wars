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

**Open:** the names of the home tiers (house, cottage, courtyard, longhouse, manor) and the specialist list above. Jimmy suggested "courtyard" as a placeholder for the weaver's home.

## 7. Resources

- Grain (wheat) to start.
- **Meat** (fish, or pork, poultry, game): a second food, each with its own icon. It goes onto the stockpile and into the store as it comes in.
- Families eat from the stockpile when they are hungry and carry it home.

## 8. What is built now

- This file.
- `tests/test_campaign4_balance.py`: runs every level through the bot, checks that each level finishes and the time against par.

## 9. Still to build (not in this round)

- The farm cycle (plant, grow, harvest, rest) and its 4 x 4 drawing.
- The dispatcher queue and the dedicated hauler.
- Ages, sexes, families, children and the family limit.
- Home tiers and specialists by home size.
- Meat and the food-carrying family meal.
- Happiness.
