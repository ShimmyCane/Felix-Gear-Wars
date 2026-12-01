# Ideas from campaigns 1 to 3, for the valley (units, buildings, roles)

Campaigns 1 to 3 are the gear game. Their units, champions and buildings are in `js/data.js` (campaign 2: the Gear Works, `F.B2_BUILDINGS`; campaign 3: the Lanes, `F.B3_BUILDINGS`) and the notes in `schematic.md`, `research/champions.md` and `research/characters.md`. This note lists what is worth carrying into Campaign 4, as a building, a worker role, or a resource. Nothing here is built yet. Each idea says what it would take in and give out, so it can go into `js/c4-data.js` once you pick it.

## What exists in the gear game

- **Units, campaign 1:** spearman, archer, fighter, assassin, knight, tank, mage, catapult, monk, shield caster.
- **Units, campaign 2:** crossbowman, apprentice, battlemage, rider, healer (and the book 1 units).
- **Units, campaign 3:** builder, flanker, freezer, summoner.
- **Champions (boss gear):** dragon, king, Felix the cart, griffin, golem, unicorn.
- **Buildings, campaign 2:** farm, sawmill, mine, market, barracks, archery workshop, wizards tower, stables, church, queen's hall (trains the elite twice as fast).
- **Buildings, campaign 3:** foundry, ice house, shrine.
- **Resources, campaign 2:** food, wood, runes (from the mine), gold (from the market).

## Buildings

| Idea | From | In the valley | Takes in | Gives out |
|---|---|---|---|---|
| Market | campaign 2 market | Sells surplus for coins, at a price that moves with stock | planks, cheese, meat | coins (and buys stock when short) |
| Ice house | campaign 3 ice house (freezer) | Keeps meat and fish from spoiling, so the stock lasts | meat | stored meat (no loss) |
| Queen's hall | campaign 2 queen's hall | The guildhall: workers who train here gain expertise twice as fast | coins | nothing (a multiplier, like the school) |
| Stables | campaign 2 stables (knight, rider) | Pack horses: a carrier leaves with a bigger load | grain (feed) | a horse, which doubles one carrier's load |
| Archery workshop | campaign 2 archery | Makes bows and fletching for the hunting lodge | planks, iron | bows |
| Foundry | campaign 3 foundry (builder, flanker) | Makes tools for roads and building sites | iron, charcoal | tools (faster building) |
| Shrine | campaign 3 shrine (summoner) | A place of rest after a death; people in the valley are happier near it | candles (honey) | happiness |
| Church | campaign 2 church (monk, healer) | Heals the sick and the hurt; a healer works from the apothecary | herbs | healing (fewer lost days, later) |
| Wizards tower | campaign 2 wizards tower | The school of the clock: keeps the Great Heart and the year, and reads the rune stones | runes, coins | the year (a calendar for the town) |
| Barracks | campaign 2 barracks | The watch: guards on the walls and at the gate | bread, tools | guards (safety, later) |
| Road | campaign 3 lanes | Roads between buildings: walking on a road is faster | stone | a faster walk on the road |
| Cart house | campaign 4 champion (Felix the cart) | Carts carry twice what a carrier can | planks, iron | carts (a bigger carry for each trip) |

## Workers and roles

| Idea | From | In the valley | Notes |
|---|---|---|---|
| Courier | campaign 3 flanker (fast) | A carrier who moves faster than the others | the flanker's speed; a role for hauling, not a building |
| Mason | campaign 3 builder | Builds faster on a site; tends a road | the builder's job, not a fighter |
| Mediator | campaign 3 monk | Settles disputes between families; lifts their happiness | the monk's turn; a manor role |
| Guard | campaign 1 fighter | Stands at the gate; keeps the town safe when raids come | barracks |
| Scout | campaign 1 assassin | Watches the roads and gives warning of raiders | spying is in the book's list of specialisms |
| Mayor | campaign 2 king | Rallies the valley: happiness near the Town hall | the king's rally, applied to people |
| Herbalist (healer) | campaign 2 healer | Works the herb garden and the church | already a role |
| Wizard | campaign 1 mage | Works the wizards tower; teaches expertise | school-level specialism |
| Cowherd (horseman) | campaign 1 knight | Herds the pasture with a horse | with stables |

## Resources

| Resource | From | In the valley | Used by |
|---|---|---|---|
| Runes | campaign 2 mine | Rune stones from the mine, for the wizards tower and the clock | the wizards tower, the Town hall's calendar |
| Gold | campaign 2 market | Coins from the market and the counting house | the queen's hall, the market |
| Candles | campaign 3 shrine | Wax from the apiary | the shrine |

## Suggestions for the next step

1. **Pick the three that help the goals most.** The ice house helps the "nobody hungry" goal directly. The stables and the cart house help carrying, which is the bottleneck in 3-3. The market helps the coin economy.
2. **Pick one unit idea and one building.** The courier (a faster carrier) and the wizards tower (the calendar) fit the book's Town hall.
3. **Test each one with the balance bot** before it goes into a level.

## Open

- Whether the Town hall's calendar ("the year") should be a building of its own or part of the Town hall (see `research/campaign4-design-round3.md`, the gear and the year).
- Whether champions and monsters are in the valley at all, or only the people's trades.
