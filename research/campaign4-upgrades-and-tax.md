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
