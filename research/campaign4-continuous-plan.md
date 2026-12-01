# Campaign 4: one continuous valley, chains taught level by level (plan, revised 2 Dec)

This replaces the earlier draft. The levels are a tutorial in one world: each level teaches its chains, and the world carries on into the next.

## What is built

- **One world carries across levels.** Finishing a level and pressing **Next** continues straight into the next one, in the same world: the same map, buildings, people, stock and clock. No return to the story card.
- **Each level shows only its own goals.** Earlier goals are archived: they are not on the screen.
- **Three save slots** in the settings drawer: **Save** and **Load** for each. A save keeps the whole valley (the map, buildings, people, stock, the clock and the goals reached). Tasks in progress are not saved; people go back to waiting for work when a save is loaded.
- **Child growth:** a child starts at 25% speed at twelve and reaches full speed at eighteen. A year is three minutes.

## Levels 1 to 5: the tutorial

| Level | Chains taught | Buildings (new in this level) | Goals (for that level only) |
|---|---|---|---|
| **1** (1-1 to 1-3): the basics | Shelter and bread | hut, farm, mill, bakery, store, town hall; the hunting lodge and the fishery already stand; woods and a quarry | a hut; grain, flour and bread |
| **2**: agriculture | Pigs, corn and feed; hunting | barn (grain to feed), pig sty, corn (a second crop), the hunting lodge's game | feed; meat from the sty; corn |
| **3**: the water and the forest | Fishery, sawmill, mines, bakery | fishery (fishing spots), sawmill, mine; the bakery's second oven | fish; planks; ore |
| **4**: refining and drink | Ores into materials; tools; brewing; children | forge, charcoal kiln, smithy (tools), brewery and a bar (tavern); children are introduced here | iron; tools; beer |
| **5**: wool and cloth | Sheep, weaving, cloth; schools and tax; upgrades; experts | sheep fold (new), tailor and loom, cottage; school, counting house (tax), upgrades (stages) open; experts and teachers | cloth; a school; a tax paid |

Upgrades (stages) open from level 4 in the current code. The plan moves them to level 5, so the code will change to match once this is agreed.

## Level 6 onward: missions

From level 6 the game introduces more buildings and units, and each level is a **mission** rather than a tutorial chain. Possible missions (to choose from):
- resources: gather a stock of a material by a time;
- technology: learn a skill or build a tech building;
- happiness: keep the valley content for a number of minutes;
- supply: provide units or goods to a military need;
- war: take a battle to a neighbouring village built by another author, elsewhere on the map.

## Schools, teachers and expertise (draft)

- **Teachers** work in the school house. A teacher works **with a student at an open job** for **three minutes**, then takes a new student. The student becomes an experienced worker.
- **Expertise** develops **linearly over thirty minutes** on the job. A teacher speeds up existing and new workers while children are in the school.
- **A school teaches up to three children** at a time, and the children reach their first skill within **one minute** each.
- **Children** start work at **sixteen**, after mastering **four expertise tracks** over the years twelve to sixteen. A child who has not mastered them waits in school a little longer.
- **Advanced jobs** need advanced expertise. The matrix below is a first pass.

## Expertise matrix (first pass)

| Job (tier) | Building | Expert track | Needs |
|---|---|---|---|
| Courier (1) | carrying | Carter | a cart house |
| Farmer (1) | farm | Corn grower | corn ready |
| Pig keeper (1) | pig sty | Bacon curer | salt |
| Hunter (1) | hunting lodge | Tracker | the woods' game |
| Fisher (1) | fishery | Netter | a pond |
| Charcoal burner (1) | kiln | Fuel master | woods |
| Miner (2) | mine | Ore finder | a mine |
| Miller (2) | mill | Flour grader | flour |
| Baker (2) | bakery | Pastry baker | honey |
| Sawyer (2) | sawmill | Joiner | planks |
| Cheesemaker (2) | cheese maker | Hard-cheese maker | time to age |
| Shepherd (2) | sheep fold | Wool grader | wool |
| Mason (2) | building site | Master mason | upgrades |
| Guard (2) | keep | Captain of the watch | a keep |
| Ironsmith (3) | forge | Blacksmith | iron |
| Toolmaker (3) | smithy | Engineer | tools |
| Brewer (3) | brewery | Ale master | beer |
| Weaver (3) | tailor | Master weaver | cloth, dye |
| Healer (3) | hospital | Surgeon | remedies |
| Herbal alchemist (3) | hospital and garden hall | Alchemist | herbs and runes |
| Teacher (3) | school | Master teacher | a school |
| Clerk (3) | counting house | Auditor | ledger and trade |
| Trader (3) | market, trading post | Ambassador | speech |

A worker who is expert in two linked trades is a specialist (already built). The matrix adds expert tracks inside one trade.

## Open

1. **Level 5 upgrades:** the code opens upgrades at level 4 today. Move them to level 5 to match this plan?
2. **Corn:** is corn grown on the same farm (a choice of crop), or on a second farm?
3. **Missions:** which mission type should come first at level 6?
