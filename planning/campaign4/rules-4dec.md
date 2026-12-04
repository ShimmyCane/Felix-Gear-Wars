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
| Immigrants | a new home with no young adult to fill it waits at least two day cycles before a family from far away moves in | to do: `js/c4-sim.js` (the immigrant rule) |
| Hunting | hunters walk out, find an animal, shoot it with a bow, harvest the meat, and carry it back | to do: `js/c4-sim.js` (hunter walk, bows, carry) |
| Animals | each tree spawns one animal every two days (with variation and minus 25 percent); no more than three per 10 by 10 cells; animals flee from people and stay near trees and each other | to do: `js/c4-sim.js` and `js/c4-data.js` (spawning, the cap, fleeing) |
| No trees, no game | if the local trees are all cut, hunters walk far for game; trees are then a shared resource for food and wood | to do: follows from the animal rule |
| Fish | fish come from nearby lakes; a depleted lake must regrow its stock before it can be fished again; fish mongers live near the lakes | to do: `js/c4-sim.js` (lake stock and regrowth, the fishery's distance) |
| Tiers | a tier opens when at least one of each amenity it needs is unlocked | already the rule (`needs` on cottage and manor); check it with the new housing |
| Space | a premium: many trees, and each home uses room | to check once the forest rules are in |

Runs: the first genealogical run is four seeds by six valleys, 0 to 50 people with five minutes of stability. Each candidate is 24 games. Three generations after that: pick the best of each to breed or vary.

Check so far: `node tools/c4_api_check.js` passes; one valley (valley 0, seed 0) reaches 50 people at 16:08 with the 20/20/50 start, and is balanced later (`C4_POP=50`). Hunters still make meat from the lodge (the old rule) until the hunting rule is in.
