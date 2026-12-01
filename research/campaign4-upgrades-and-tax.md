# Campaign 4: tax, coins and building upgrades

Decisions from the 2 Dec round, and what is built.

## Coins

Coins come from the tax collector (the counting house's worker), from selling bread and cheese at the market, from the trading post's sales, and from planks at the counting house. They pay for the trading post's purchases and for upgrades.

## Tax (built)

While the counting house is staffed, each home with people in it pays each minute:
- a **cottage** pays 1 coin,
- a **manor** pays 2 coins (bigger homes pay more).

Huts and shacks pay nothing.

## Family homes at work (built)

The **hunting lodge** and the **fishery** each house one family: two adults and two children, living above the work. They keep their worker and their output.

## Upgrades (built for production buildings)

Every production building has three stages. Homes do not have stages.

| Stage | What it adds | Cost |
|---|---|---|
| 1 | The base building | the base build |
| 2 | A second worker slot; the two workers work 60% faster together | the base build, times 1, plus 10 coins |
| 3 | An output bonus of 25% | 1.5 times the base build, plus 20 coins |

The upgrade is instant in the simulation (`upgrade` in `js/c4-sim.js`), so the resources come out of the stock at once. Real upgrades should be hauled to the site like a new build; that is the next step.

## Rubble (decided, not built)

If a building is lost, it becomes **rubble**. Workers clear the rubble for **25% of the original build's resources**, then the cell can be built on again. Nothing can destroy a building yet: rubble needs a raid or another source of damage to be used.

## Build order (decided, not built)

The order the valley's first builds should follow: huts first, then farms, then more huts, then more farms, and so on. The bot does not follow this order yet; it builds what the goals ask for.

## Open

- Whether the upgrade should be a site that is hauled and built, rather than instant.
- The bot does not upgrade yet. A later round can teach it when to.

## Round 2 decisions (built)

- **Stages:** stage 2 is 50% faster. Stage 3 adds a second worker slot, and two workers together double the speed again: 300% faster than stage 1 with two workers. The stage-3 output bonus is dropped.
- **Upgrades are construction sites.** Workers haul the materials and the coins to the building, then build the new stage. The building keeps working while it is upgraded. Upgrades open from the fourth level (2-1), read from "level four or five".
- **Hit points:** every building has hit points (60 per cell). `damage(S, building, amount)` takes them off, and a building at zero **falls to rubble** (`ruin`). Nothing calls `damage` yet; tacos will.
- **Rubble:** workers clear it for 25% of the building's original cost, then the cells can be built on again.
- **Lodges:** the hunting lodge and the fishery start with one young worker. A partner arrives later, through immigration (a family from the road more often joins a home with one adult). Children follow in the background. Ages are never shown.
