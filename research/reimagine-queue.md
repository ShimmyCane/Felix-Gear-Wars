# Reimagine queue: the low-res assets, in batches of five

Method (the `reimagine-asset` skill): draw a batch at 40 voxels to the cell, show it in a review page, wait for approval, then write it into the game
(`python3 tools/make_c4_hires.py <names> --lowres --game`). Production buildings (`every` in `js/c4-data.js`) have three stages; the others have one.
Done so far: townhall, store, sawmill, pasture, cheesemaker, farm, mill, bakery, barn, brewery, sty, bar (tavern), house, shack, cottage, manor, forester, mine, mason, hunting, fishery, the trees, the rock, villagers.

| Batch | Assets | Status |
|---|---|---|
| 1 | townhall, store, sawmill, pasture (+ the cow), cheesemaker | done, in the game (0.3.6) |
| 2 | tailor, apothecary, sheepfold, weaver, coop | done, in the game (0.3.7) |
| 3 | smithy, forge, charcoal, herbs, apiary | done, in the game (0.3.8) |
| 4 | butcher, chandlery, school, counting, bridge | done, in the game (0.3.9) |
| 5 | market, cart, trading, hospital, keep | done, in the game (0.3.10) |
| 6 | oilpress, brassworks, runetower, rubble, the stockpile crate | done, in the game (0.3.11) |

Animals as their own rigs (not skins): cow (batch 1), sheep (batch 2, with the sheepfold), chicken (batch 2, with the coop), then dog, boar.

## Staff and animals (the remaining art)

The workers are drawn into each redrawn building as a villager doing the job, in a `staff` animation (viewer and review only: in the game the sim's villagers walk to the building and work, so the game's `work` animation has no staff). Done in batches, same flow: draw, review, stop for approval, write.

| Batch | Buildings | State |
|---|---|---|
| A | tailor, apothecary, sheepfold, weaver, coop | drawn, in review |
| B | smithy, forge, charcoal, herbs (+ a glasshouse at stage 3), apiary (+ check the four skeps) | queued |
| C | butcher, chandlery, school, counting house, market | queued |
| D | cart house, hospital, keep, oil press, brass works | queued |
| E | rune tower, sawmill, pasture, cheese maker, barn | queued |
| F | the dog and the boar as their own rigs (the game does not draw animals yet) | queued |

New roles with their own look: butcher, chandler, shepherd, weaver, barkeep (`js/c4-art.js`).
