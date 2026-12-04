# Campaign 4 rule changes (4 Dec 2026): the spec and its status

Agreed with the owner. The free-play race now runs to 50 people with five minutes of stability for the first genealogical run; the 100 and 200 rounds from before are reference only.

| Rule | Agreed | Status |
|---|---|---|
| Starting stock (free play) | 20 wood, 20 stone, 50 food (bread) | done: `js/c4-data.js` (free-play start) |
| Hut | 2 adults + 1 child | done: `js/c4-data.js` |
| Shack | 4 adults + 2 children | done |
| Cottage | 8 adults + 4 children | done (its tiers unchanged) |
| Manor | 16 adults + 8 children | done (its tiers unchanged) |
| Children become adults | after three day cycles (`WORK.adultAge` 3) | done |
| Immigrants | a new home with no young adult to fill it waits at least two day cycles before a family from far away moves in | done: `buildings.doneAt`, `immigrate` in `js/c4-sim.js` |
| Hunting | hunters walk out, find an animal, shoot it with a bow, harvest the meat, and carry it back | done: `huntStep` in `js/c4-sim.js` (walk to the wood edge, bow shot that can miss, carry back) |
| Animals | each tree spawns one animal every two days (with variation and minus 25 percent); no more than three per 10 by 10 cells; animals flee from people and stay near trees and each other | done: spawning every two days from standing trees (factor 0.75, ±20%), cap of 3 per 10 by 10 (`woodCap`); animals stay in their wood. a shot with people within 5 cells is half as likely to hit (`fleeRange`, `fleeMiss`) |
| No trees, no game | if the local trees are all cut, hunters walk far for game; trees are then a shared resource for food and wood | done: the hunter walks to the nearest wood with game anywhere on the map, so when the local trees are cut he walks further (`huntStep`) |
| Fish | fish come from nearby lakes; a depleted lake must regrow its stock before it can be fished again; fish mongers live near the lakes | done: depletion flag and regrowth to half cap (`p.depleted`, `fishRefillsPerDay` 3); a fishery works only lakes within 12 cells (`fishReach`). The assist places fisheries by water (3 cells) |
| Tiers | a tier opens when at least one of each amenity it needs is unlocked | already the rule (`needs` on cottage and manor, `missingNeeds`); no change |
| Food chain (owner, later 4 Dec) | one wheat makes two flour; one flour makes two breads (so one wheat makes four breads) | done: `mill` uses 1 grain, multiplier 2; `bakery` multiplier 2 (fancy bread with honey unchanged, `altMultiplier` 1) |
| Corn | corn is a crop; eaten straight off the cob, or fed to the animals in the barn | unchanged (no new recipe given) |
| Forester: seedlings | a seedling goes into any free ground, but not within four cells of a building or the stockpile (the town keeps its room); a felled tree leaves no stump, the cell is free again | done: `forestTrip`, `freeCell`, `removeTree` in `js/c4-sim.js` |
| Trees mature at ten days | a tree is mature at ten days old (three growth phases of 600 seconds each); only a mature tree is felled | done: `WORK.matureDays` 10, `saplingGrow` 600; the starting trees are mature |
| Self-seeding | a mature tree drops one seedling in free ground within three cells, every ten days (each starting tree has its own random start within the first ten days) | done: `seedTrees`, `WORK.seedDays`, `WORK.seedRadius` |
| Seeding missions | a forester set to the new Seeding mission mode plants far out (the first seedling 10 to 16 cells away) and fells nothing | done: mode `sow`, `plantCells`, `WORK.missionMin`, `missionRadius`; a button in the building panel (`js/c4-game.js`) |
| Seedlings per trip | each upgrade adds one seedling a trip: one at stage 1, two at stage 2, three at stage 3 | done: `WORK.seedsPerTrip` |
| Hunting and fisheries | only to get started; bigger settlements rely on agriculture | done for free play: the assist builds at most 2 hunting lodges and 1 fishery (`D.WILD.startHunting`, `startFishing`) |
| Shack | needs milk, beer and sausages made | done: `needs: { made: ['milk', 'beer', 'sausages'] }`; the assist queues the barn, pasture, brewery, pig sty and tavern (and their inputs) when a shack is needed |
| Cottage | needs cheese and clothing made; owner to confirm the extra requirement (the message said "Also Required for cottages" with no item named) | partly done: `needs: { made: ['cheese', 'clothing'] }`. Chain: wool into cloth at the weaver (two wool make one cloth, as built), cloth into clothing at the tailor (one cloth makes one clothing). The assist queues the cheese maker, sheepfold, weaver and tailor once two shacks stand |
| Manor | needs remedy and luxury goods made, a school built, and a keep built | done: `needs: { made: ['remedy', 'soap'], built: ['school', 'keep'] }`. Luxury goods are soap (the chandlery already calls soap a luxury). The keep is tier 2 now, so the assist can build it. The assist queues the apothecary, garden hall, chandlery, butcher, school, keep (and their inputs) once two cottages stand |
| Home stages | stage 2 at 50 people, stage 3 at 100; no other unlock | done: `D.UNLOCK.homeStage2` 50, `homeStage3` 100; `upgrade()` gates homes by population in any level; the assist upgrades a home when the homes are short |
| Expertise in families (owner) | a cottage or manor child takes its expertise (time on a job and each trade) from a parent chosen at random; huts keep the quarter-of-the-best rule | done: `births` / `birthsDue` in `js/c4-sim.js` |
| Home phases and cost (owner) | early game huts and shacks; mid game cottages (from 50 people); late game manors (from 100). Huts cost 2x from 25 people; from 50 people huts and shacks cost another 2x, then the cost holds | done: `D.HOME_COST` (25 and 50, x2), `homeMult` in `costOf(type, S)`; the assist's home order follows the phase (`balanceNeeds`). Taverns for the food short are capped at two |
| Home priority (owner, later 4 Dec) | manors are more efficient for the population than the goods they cost, so a manor is preferred to a cottage, a shack or a hut once unlocked | done as written: when homes are short, the assist queues manor, then cottage, then shack, then hut (`balanceNeeds`). Measured cost: see below |

Runs: the first genealogical run is four seeds by six valleys, 0 to 50 people with five minutes of stability. Each candidate is 24 games. Three generations after that: pick the best of each to breed or vary.

Check (4 Dec, after the builds): `node tools/c4_api_check.js` passes; one valley per world at `C4_POP=50`, seed 0: worlds 0 and 3 both reach 50 people and neither is balanced within 3000 s. Hunting lodges (17 to 22) and fisheries (17 to 21) are the most built workplaces by then; see the next check.

## Phases and cost test (4 Dec, latest)

Six valleys, seed 0, to 150 people (`--max 4200`):

| Version | Reached 150 | Balanced |
|---|---|---|
| Phases and cost rise, taverns not capped | 3601 to 3793 s (5 of 6) | none |
| Phases and cost rise, taverns capped at two | 3384 to 3841 s (all 6) | 4 of 6, by 3685 to 4142 s |

Manors built: 3 in one valley (from 3681 s). Huts are still most of the homes (24 to 46 per valley). Why: a manor needs the herb garden, apothecary, butcher, chandlery, keep and school built, then remedy and soap made. Those chains were complete by about 3300 s in valley 4, after which the manor is queued; in the other valleys the population did not grow past the huts' room before 150, so no manor was needed in that window. Taverns: uncapped, five were built in one valley, which crowded out the homes.

Earlier: the expertise test, then the home priority test (below).

## Expertise test (4 Dec)

The expertise rule is in, but up to 100 people it barely changes the result: the manor-first runs have one to three manors and a cottage or two by then, so few children are born in them. Six valleys to 100 people, manor first: 100 reached at 2548 to 3961 s, 4 of 6 balanced, the same as before the rule except valley 0 (3961 s, was 4081). The owner's claim that it speeds things up in the long run needs a run to 150 or 200 people to test.

## Home priority test (4 Dec)

Six valleys, seed 0, to 100 people (`--max 4200`):

| Version | Reached 100 | Balanced |
|---|---|---|
| Huts first (shacks, no cottage or manor queued early) | 2249 to 2588 s | 6 of 6, by 2675 to 2931 s |
| Cottage chain queued after two shacks, huts still first | 2478 to 2954 s | 5 of 6 |
| Manor first (current rule, from the start) | 2548 to 4081 s | 4 of 6 (valleys 0 and 3 not balanced by 4200 s) |

Manor first: manors built in one valley only (three, from 3275 s); cottages in two. The keep, apothecary, chandlery, butcher and herb garden were built before 100 people in most valleys, which costs stock and builders the huts did not need. So in the early game the manor chain slows growth.

Open choices for the owner: (a) keep manor first from the start (as written); (b) manor first only from 100 people, when stage 3 opens and the huts run out; (c) back to huts first. The cottage's extra requirement is still to be named (the message said "Also Required for cottages" with no item).


The shack needs sausages and cheese made (milk is in the cheese). The cheese maker, tailor and apothecary had no tier, so the assist could never build them; they are now tier 2 (from 50 people), like the other trades.

Six valleys, seed 0, to 50 people, `--max 3000`: all six reach 50 and balance (2003 to 2765 s). Shacks built in valleys 2, 3 and 4 (4 to 5 each, first at 1996 to 2415 s); valleys 0, 1 and 5 never needed one (houses kept up). Every valley built one cheese maker.

Cottage and manor rules: see the table above; the cottage's extra requirement is still to be confirmed.

## Chapter check on the forester rules (4 Dec)

`node tools/c4_check.js` runs every level of chapters 1 to 5 with the bot. Both builds below have the saved-layout fix, so both finish without crashing.

| | Pre-forester (829bb09 + layout fix) | Forester rules (2e63634) |
|---|---|---|
| Not finished | 8: 2-1, 2-2, 3-3, 4-1, 4-2, 4-3, 5-1, 5-3 | 5: 2-1, 4-2, 4-3, 5-1, 5-3 |
| Adults in house broken | 5: 2-2, 2-3, 3-1, 3-2, 3-3 | 7: 2-2, 2-3, 3-1, 3-2, 3-3, 4-1, 4-2 |
| Over par (finished) | 1-2, 3-1, 5-2 | 1-2, 1-3, 2-2, 4-1, 5-2 |

The forester rules did not cause the adults-in-house breaks. Five of the seven are on the pre-forester build too, on the same levels. The forester build finishes more levels (5 unfinished, not 8). Its two extra breaks, 4-1 and 4-2, are levels where the pre-forester build never passed 8 people; the forester build grew them to 39 and 48 people, and the check fired there.

Cause of the adults-in-house breaks: not found yet. The check is in `js/c4-sim.js` (`check`, which counts adults against `homeAdults`). Not verified: children who grow up in a home already full of adults may be the route. Not changed in this commit.

The forester build's log was run after its last code edit, so no re-run is needed for this record.
