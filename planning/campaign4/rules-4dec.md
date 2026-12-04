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
| Space | a premium: many trees, and each home uses room | not built: needs a definition from the owner (placement already keeps homes off trees and rock) |

Runs: the first genealogical run is four seeds by six valleys, 0 to 50 people with five minutes of stability. Each candidate is 24 games. Three generations after that: pick the best of each to breed or vary.

Check (4 Dec, after the builds): `node tools/c4_api_check.js` passes; one valley per world at `C4_POP=50`, seed 0: worlds 0 and 3 both reach 50 people and neither is balanced within 3000 s. Hunting lodges (17 to 22) and fisheries (17 to 21) are the most built workplaces by then; see the next check.

## Test after the build (4 Dec)

World 0, seed 0, to 50 people at 3000 s: 177 people, not balanced, 22 hunting lodges and 21 fisheries built. World 3: 140 people, not balanced, 17 and 17. The genealogical run has not been done yet.
