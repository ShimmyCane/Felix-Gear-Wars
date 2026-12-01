# Campaign 4: tax, coins and building upgrades

## Coins (built)

Coins are a resource. They come from:
- **The tax collector.** The counting house's worker walks the cottages and manors. While the counting house is staffed, every cottage and manor with people in it pays one coin a minute. (A hut or shack does not pay: they are the poorest homes.)
- **Selling goods.** The market buys bread and cheese, and the trading post sells surplus for two coins.
- **Planks.** The counting house also turns planks into coins.

Coins pay for the trading post (buying what is short, three coins a unit) and, next, for upgrades.

## Upgrades (proposed, not built)

Idea: a building has more than one stage. It starts small, then grows.

Example for a home:
1. **Stage 1, a pen on one cell.** A hut: one cell, a fence, a lean-to.
2. **Stage 2, one by two.** The same home takes the next cell.
3. **Stage 3, taller, one by two.** It grows a storey and the roof rises.

Example for a workplace: a farm starts as one plot, grows to two plots, then to a full field.

Each stage has its own cost (in coins and materials), its own output and its own art.

### What the sim needs

- A building record gets a `stage` (1, 2 or 3). The data gives each stage's size, cost, output and the drawing key.
- Upgrading keeps the worker and the home's people, unless the new size is blocked. A stage that needs a cell that is taken cannot be built.
- Output and capacity rise with the stage: a stage 2 home holds more people; a stage 2 workplace makes more per craft (the same way expertise does).

### What the art needs

- Each building needs a drawing per stage: one for stage 1 (the pen), one for stage 2 (one by two), one for stage 3 (taller). The footprint grows, so the drawing is redone at each stage, not scaled.

### Open questions

1. **Stages per building.** Three for everything, or only the homes and the farm?
2. **Costs.** Should stage 2 cost about the same as the building, and stage 3 about double?
3. **Shrinking.** If a building is sold or lost, does it drop a stage, or go back to nothing?
4. **The tax on upgrades.** Does a bigger home pay more tax (two coins a minute), or the same?
5. **Which goes first.** Homes (the hut to shack to cottage to manor path) or farms?
