// Campaign 4: The Settled Valley. The levels, their goals and the buildings. Data only (no DOM).
// The rules that use these numbers are in js/c4-sim.js. Par is the time (seconds) for three stars.
(function (root) {
  'use strict';

  // Tax a home pays each minute while the counting house is staffed (bigger homes pay more).
  var TAX = { cottage: 3, manor: 6 };   // coins each day (the counting house collects them once a day)

  var CHAPTERS = [
    { n: 1, title: 'First Houses', blurb: 'A roof, a farm, and the wood and stone for the walls.' },
    { n: 2, title: 'Bread and Trade', blurb: 'A barn for the grain, a mill for the flour, and a bakery for the bread.' },
    { n: 3, title: 'The Valley Settled', blurb: 'Bigger homes, planks, meat, and the trades that need a good house.' },
    { n: 4, title: 'Cottages', blurb: 'The families do well: cottages round their yards.' },
    { n: 5, title: 'Manors', blurb: 'One family rises: manors on the hill.' },
    { n: 6, title: 'Missions', blurb: 'To be built.' },
    { n: 7, title: 'Free play', blurb: 'No goals. Build what you like.' }
  ];

  // size: footprint in cells. every: seconds per item while a worker is on it.
  // uses: what the building takes in (delivered by a runner). makes: what it puts in its buffer.
  // buffer: how much it keeps for a hauler (default WORK.buffer). quality: the home quality a worker needs.
  // Homes: adults and kids are how many a home holds. quality: 0 hut, 1 cottage or longhouse, 2 courtyard, 3 manor.
  // Crops for the farm. Only wheat is open now; the others are planned (see research/campaign4-design-round3.md).
  // makes: what the crop yields. use: the drink or feed it is for (future buildings take it in).
  var CROPS = {
    grain:  { name: 'Wheat',  ready: true,  makes: 'grain', use: 'bread' },
    barley: { name: 'Barley', ready: false, makes: 'barley', use: 'beer' },
    grapes: { name: 'Grapes', ready: false, makes: 'grapes', use: 'wine' },
    corn:   { name: 'Corn',   ready: true,  makes: 'corn', use: 'food', yield: 0.5 }   // half a wheat's yield per plot; the people eat it directly
  };

  var BUILD = {
    house:      { name: 'Hut',            size: 1, cost: { wood: 3, stone: 1 }, home: true, quality: 0, adults: 2, kids: 1, note: 'A small home for a couple and their children.' },
    shack:      { name: 'Shack',          size: 2, w: 1, h: 2, cost: { wood: 4, stone: 1 }, home: true, quality: 1, needs: { made: ['milk', 'beer', 'sausages'] }, adults: 4, kids: 2, note: 'A little bigger than a hut, with a stove and a loft for the children. A shack is built once milk, beer and sausages have been made in the valley.' },
    cottage:    { name: 'Cottage',        size: 2, cost: { wood: 8, stone: 5 }, home: true, quality: 2, needs: { made: ['cheese', 'clothing'] }, adults: 8, kids: 4, tiers: { adults: 1, kids: 1 }, note: 'Two rooms round a yard. Tailors work here, and families are happier. Each stage adds a room: one more adult and one more child.' },
    manor:      { name: 'Manor',          size: 2, cost: { wood: 12, stone: 8 }, home: true, quality: 3, needs: { made: ['remedy', 'soap'], built: ['school', 'keep'] }, adults: 16, kids: 8, tiers: { adults: 2, kids: 2 }, note: 'The top home: several apartments under one roof. Apothecaries live here. Each stage adds apartments: two more adults and two more children.' },
    townhall:   { name: 'Town hall',      size: 2, cost: { wood: 6, stone: 6 }, townhall: true, note: 'The Works gathers here. The Great Heart gear turns in its face and keeps the year. Everyone is a little happier for it.' },
    farm:       { name: 'Farm',           size: 2, role: 'farmer', cost: { wood: 6, stone: 2 }, farm: true, makes: 'grain', plots: 4, note: 'Four plots of wheat. A farmer plants them, one plant for every two plots, and brings the harvest in.' },
    pasture:    { name: 'Pasture',        size: 2, role: 'cowherd', cost: { wood: 4, stone: 1 }, every: 8, uses: { feed: 1 }, makes: 'milk', note: 'Cows eat feed and give milk, one for one. A cowherd tends them.' },
    butcher:    { name: 'Butcher',        size: 2, role: 'butcher', cost: { wood: 3, stone: 1 }, every: 6, uses: { meat: 2 }, makes: 'lard', note: 'Two meat make lard. Fat for candles and soap.' },
    chandlery:  { name: 'Chandlery',       size: 2, role: 'chandler', cost: { wood: 3, stone: 2 }, every: 6, uses: { lard: 1 }, makes: 'candles', chandler: true, note: 'Lard makes candles for the homes at night, and soap (two lard) once there are candles to spare: soap is a luxury.' },
    cheesemaker: { name: 'Cheese maker', size: 2, role: 'cheesemaker', cost: { wood: 3, stone: 2 }, every: 6, uses: { milk: 2 }, makes: 'cheese', note: 'Two milk make a cheese.' },
    hunting:    { name: 'Hunting lodge', size: 2, w: 1, h: 2, role: 'hunter', cost: { wood: 3, stone: 1 }, every: 6, hunt: true, buffer: 32, home: true, single: true, quality: 0, adults: 2, kids: 2, note: 'A hunter brings in game from the woods. A family lives upstairs.' },
    store:      { name: 'Store',          size: 2, cost: { wood: 3 }, store: true, note: 'A second stockpile. Carriers bring the stock here.' },
    barn:       { name: 'Barn',           size: 2, role: 'farmer', cost: { wood: 4 }, every: 4, uses: { grain: 1 }, alt: { corn: 1 }, makes: 'feed', multiplier: 1.5, ownInputs: true, note: 'One grain makes one and a half feed for the animals: the barn is the efficient way to feed them.' },
    mill:       { name: 'Mill',           size: 2, role: 'miller', cost: { wood: 2, stone: 3 }, every: 3, uses: { grain: 1 }, multiplier: 2, makes: 'flour', ownInputs: true, note: 'One grain makes two flour. The miller fetches the grain.' },
    bakery:     { name: 'Bakery',         size: 2, role: 'baker', cost: { wood: 3, stone: 2 }, every: 3, uses: { flour: 1 }, makes: 'bread', multiplier: 2, alt: { flour: 1, honey: 1 }, altMakes: 'fancybread', altFirst: true, altMultiplier: 1, ownInputs: true, note: 'Each flour makes two breads. With honey as well, flour makes fancy bread, which keeps the people full for longer. The baker fetches the flour.' },
    brewery:    { name: 'Brewery',        size: 2, role: 'brewer', cost: { wood: 3, stone: 2 }, every: 5, uses: { grain: 2 }, makes: 'beer', note: 'Two grain make a jug of beer.' },
    sawmill:    { name: 'Sawmill',        size: 2, role: 'sawyer', cost: { wood: 3, stone: 2 }, every: 4, uses: { wood: 2 }, makes: 'planks', ownInputs: true, note: 'Two logs make a plank. The sawyer fetches the logs.' },
    smithy:     { name: 'Smithy',         size: 2, role: 'ironsmith', cost: { wood: 3, stone: 3 }, every: 6, uses: { iron: 1, wood: 1 }, makes: 'tools', note: 'Iron and wood make a tool. Workers need tools.' },
    fishery:    { name: 'Fishery',        size: 2, w: 1, h: 2, role: 'fisher', cost: { wood: 3, stone: 1 }, every: 4, fish: true, home: true, single: true, quality: 0, adults: 2, kids: 2, note: 'Fish and game for the table. A family lives in the loft.' },
    sheepfold:  { name: 'Sheepfold',       size: 2, role: 'shepherd', cost: { wood: 3, stone: 1 }, every: 8, uses: { feed: 1 }, makes: 'wool', note: 'Sheep eat feed and give wool, one for one. A shepherd tends them.' },
    weaver:     { name: 'Cotton weaver',   size: 2, role: 'weaver', cost: { wood: 3, stone: 2 }, every: 6, uses: { wool: 2 }, makes: 'cloth', note: 'Two wool make a cloth.' },
    tailor:     { name: 'Tailor',         size: 2, role: 'tailor', cost: { wood: 4, stone: 2 }, every: 8, uses: { cloth: 1 }, makes: 'clothing', note: 'Cloth becomes clothing. Two trades make a specialist.' },
    apothecary: { name: 'Apothecary',     size: 2, role: 'apothecary', cost: { wood: 4, stone: 3 }, every: 12, uses: { herbs: 1 }, makes: 'remedy', note: 'Herbs make a remedy. Two trades make a specialist.' },
    // Resources and trades: the book's specialisms (smithing, healing, banking, teaching) and the food they need.
    forester:   { name: 'Forester hut',  size: 2, w: 1, h: 2, role: 'forester', cost: { wood: 3, stone: 1 }, forester: true, every: 20, note: 'A forester leaves the hut to plant seedlings in free ground, and to fell the mature trees (no stump is left). Each upgrade plants another seedling a trip. A seeding mission goes far out.' },
    charcoal:   { name: 'Charcoal kiln', size: 2, role: 'charcoal burner', cost: { wood: 3, stone: 1 }, every: 12, uses: { wood: 4 }, makes: 'charcoal', note: 'Four logs slow-burned make one charcoal for the forge.' },
    mine:       { name: 'Miner hut',      size: 2, w: 1, h: 2, role: 'miner', cost: { wood: 3, stone: 3 }, miner: true, every: 8, makes: 'ore', note: 'A miner works the ore outcrops nearby, and goes out to prospect for new ones.' },
    mason:      { name: 'Stone mason hut', size: 2, w: 1, h: 2, role: 'mason', cost: { wood: 3 }, mason: true, woodBuilt: true, every: 8, makes: 'stone', note: 'A stone mason works the stone outcrops nearby, and goes out to prospect for new ones.' },
    forge:      { name: 'Forge',          size: 2, role: 'ironsmith', cost: { wood: 2, stone: 4 }, every: 8, uses: { ore: 2, charcoal: 1 }, makes: 'iron', note: 'Two ore and a charcoal make one bar of iron.' },
    coop:       { name: 'Chicken coop',  size: 2, role: 'poultry keeper', cost: { wood: 2, stone: 1 }, every: 6, uses: { feed: 1 }, makes: 'eggs', note: 'Chickens eat feed and lay eggs. Eggs are food.' },
    sty:        { name: 'Pig sty',        size: 2, role: 'pig keeper', cost: { wood: 3, stone: 1 }, every: 12, uses: { feed: 2 }, makes: 'meat', note: 'Pigs fatten on feed: two feed make one meat. Slow, but a good store of meat.' },
    herbs:      { name: 'Garden hall',     size: 2, role: 'herbalist', cost: { wood: 2, stone: 1 }, every: 8, makes: 'herbs', note: 'Herbs for the apothecary.' },
    apiary:     { name: 'Apiary',         size: 2, role: 'beekeeper', cost: { wood: 2, stone: 1 }, every: 10, makes: 'honey', note: 'Hives of bees. Honey keeps well.' },
    bar:        { name: 'Tavern',         size: 2, cost: { wood: 4, stone: 2 }, bar: true, tavern: true, post: true, role: 'barkeep', serves: { meat: 2, beer: 1 }, note: 'Open from the afternoon to the evening. People come for one more meal: a sausage (made from two meat) and a beer. They sit at the tables, four to a table; each stage adds a table, so the room holds more. A full room is merry.' },
    school:     { name: 'School',         size: 2, role: 'teacher', cost: { wood: 5, stone: 4 }, school: true, post: true, note: 'Teachers train the workers. Everyone who works in a valley with a school gains expertise faster.' },
    cart:       { name: 'Cart house',    size: 2, cost: { wood: 4, stone: 2 }, cartHouse: true, note: 'Everyone carries more. The first stage lets a trip carry two kinds of goods; the second doubles the load; the third carries three kinds and doubles the load again.' },
    market:     { name: 'Market',         size: 2, cost: { wood: 4, stone: 1 }, bank: true, post: true, role: 'trader', note: 'The bank. Every year a caravan comes in and takes up to 100 surplus units for coins, and brings up to 100 of what is short. A merchant keeps the books. More markets, more caravans.' },
    hospital:   { name: 'Hospital',       size: 2, role: 'healer', cost: { wood: 4, stone: 4 }, every: 10, uses: { remedy: 1, oil: 1 }, makes: 'care', note: 'Remedies and oil heal the hurt and the sick. The valley is happier for it.' },
    keep:       { name: 'Keep',           size: 2, role: 'guard', cost: { wood: 4, stone: 4 }, keep: true, post: true, note: 'The town watch: guards on the wall and at the gate. The valley feels safer.' },
    oilpress:   { name: 'Oil press',      size: 2, role: 'pressman', cost: { wood: 2, stone: 1 }, every: 8, uses: { honey: 2 }, makes: 'oil', note: 'Two honey press one oil, for lamps and the hospital.' },
    brassworks: { name: 'Brass works',    size: 2, role: 'brassmaker', cost: { wood: 3, stone: 3 }, every: 10, uses: { ore: 1, iron: 1 }, makes: 'brass', note: 'Ore and iron make brass: fittings, gears and the big homes.' },
    runetower:  { name: 'Rune tower',     size: 2, role: 'rune scholar', cost: { wood: 4, stone: 4 }, every: 12, makes: 'runes', note: 'Rune stones are read and cut here. Runes keep the far ring.' },
    trading:    { name: 'Trading post',   size: 2, role: 'trader', cost: { wood: 3, stone: 2 }, note: 'Old trading post: no longer trades. Use the market.' },
    bridge:     { name: 'Bridge', size: 1, cost: { wood: 2, stone: 2 }, bridge: true, note: 'A bridge carries the valley across a river, so the far bank can be built on.' },
    counting:   { name: 'Counting house', size: 2, role: 'clerk', cost: { wood: 4, stone: 4 }, every: 8, uses: { planks: 1 }, makes: 'coins', note: 'Clerks keep the books. Planks sold make coins.' },
  };

  // The valley's own work, which needs no building. Walking takes time (walk seconds a cell).
  // Upgrades: a production building has three stages. Stage 2 (a second worker) costs the base build and
  // coins; stage 3 (an output bonus) costs 1.5 times the base build.
  // The tavern: guests sit at tables (four seats a table) and stay a while. Each stage adds a table. A room this full is merry, and the guests
  // who finish in a merry room stay full a little longer. Anonymous guests: they are the villagers who come in for a meal.
  var TAVERN = { baseTables: 2, tablesPerStage: 1, seatsPerTable: 4, stay: 16, sitting: 0.6, merryAt: 0.7, merryFull: 30 };
  // Huts and shacks get dearer as the valley grows (4 Dec rule): a hut costs twice once there are 25 people, and at 50 people huts and shacks
  // each cost another twice; the cost then holds. Early on the valley builds huts and shacks, mid game cottages, late game manors.
  var HOME_COST = { hutAt: 25, bothAt: 50, mult: 2 };
  var UPGRADE = { coins2: 10, coins3: 20, mult2: 1, mult3: 1.5, speed2: 1.5, speed3: 2, fromLevel: 9, hp: 60, storeGain: 32 };   // stage 2: 50% faster; stage 3: a second worker, 100% more (300% in all); upgrades open from the fourth level (index 3); hit points per cell

  // Game in the woods: each kind, its meat per animal, and how long a hunter takes to catch one.
  // Fish: each fish gives fishMeat, and a fishing spot (a pond) refills slowly.
  var GAME = { rabbit: { meat: 2, weight: 3 }, deer: { meat: 6, weight: 1 } };
  // Game lives in the woods (4 Dec rules): each standing tree spawns about three-quarters of an animal every two days, with variation;
  // a 10 by 10 block of a wood holds at most three. A hunter walks out, shoots with a bow (the animal may flee), and carries the meat back.
  // Fish come from lakes: a lake fished down to nothing is depleted until it refills to half its cap; it refills slowly.
  var WILD = { cap: 6, fishCap: 10, fishRefillsPerDay: 3, fishMeat: 2, pondStart: 6,
    spawnEveryDays: 2, spawnFactor: 0.75, spawnVariation: 0.2, blockSize: 10, perBlock: 3,
    animalReach: 3,                   // an animal lives on open ground within three cells of a standing tree of its wood (never on a tree's square)
    bowHit: 0.6, shotTime: 1.5,
    startHunting: 2, startFishing: 1,   // free play: the assist's hunting lodges and fisheries only start the food; farms carry it after that
    fleeRange: 5, fleeMiss: 0.5,      // people within 5 cells of a wood make its animals run: a shot is then half as likely to hit
    fishReach: 12 };                  // a fishery works only lakes within 12 cells of it (its fish monger lives by the lake)

  var WORK = {
    year: 180,                     // a year is one day: 165 seconds of sun, then the night (below)
    nightLength: 15, nightSpeed: 4, // the last 15 seconds of each day: people sleep at home and the world runs four times faster
    laborShare: 0.05,              // no more than a quarter of the adults carry and build at once (the rest work their trades)
    postAfter: 120,               // a vacancy open this long goes on the job board (seconds)
    carryMult: 1,                  // labourers carry this many times the usual load (set in the Settings drawer)
    caravanUnits: 100,             // a market's caravan takes up to this many surplus units, and brings up to this many of what is short
    caravanMult: 1,                // the Settings slider: how many more units each caravan carries
    childWork: 3,                  // a child (under three) does not work; from three an adolescent works at 25% speed (carrying, supplies)
    childStart: 0.25, childFull: 9, // ...growing in a straight line to 100% by nine, which is when they are an adult
    adultAge: 9,                   // adults from this age (nine day cycles, a day cycle is a year): children from three work at a part pace and count as children in a home (in school if there is one); at nine they are adults and may move out
    childbearingEnd: 40,           // an adult this old or older has no more children (only the parents under it can have a child)
    homeHold: 1,                   // a home with room is kept open this many years (one day cycle each) for local adults first, before a family from the road may take it
    pregnancy: 1,                  // a pregnancy lasts this many days (one day cycle is a year): the mother works at half pace until the birth
    hungry: 180,                   // seconds without a meal before a person is hungry (people eat every three minutes)
    hungryMax: 360,                // the most a person can stay full for: variety stretches it up to here
    varietyBonus: 60,              // each different kind of food eaten in the last hungryMax seconds adds this much (after the first)
    treePhases: 3, treeWood: 4, treeEvery: 6,
    matureDays: 10,                // a tree is mature at ten days old: three growth phases, then it can be felled, and a mature tree seeds
    saplingGrow: 600,              // seconds for each growth phase (three phases make ten days: a day is one year, 180 seconds)
    seedDays: 10, seedRadius: 3,   // a mature tree drops a seedling in free ground within three cells, once every ten days
    missionMin: 10, missionRadius: 16,   // a seeding mission plants between these distances from its forester hut (cells, first seedling)
    seedsPerTrip: [1, 2, 3],       // seedlings a forester plants on one trip, by its stage: one, then two, then three (each upgrade adds one)
    rockPhases: 2, rockStone: 5, rockEvery: 5,
    train: 240, expertBonus: 0.5,  // seconds on a job to become an expert; an expert makes 150% of the output per input
    schoolBonus: 1.5,              // training speed where a school stands
    courierBonus: 1.25, masonBonus: 1.5,   // couriers walk 25% faster on carries; masons build 50% faster
    walk: 0.6, walkWoods: 2, walkTurn: 0.5,      // a step is walk seconds; a tree cell costs two steps; each turn costs half a step, so straight lines are quickest
    buffer: 32, carry: 16,                       // seconds a cell; a workplace keeps 32 of its output (and 32 of each input); items a carrier takes in one trip for supplies, meals and runs
    minorRadius: 6, minorKeep: 3, prospectEvery: 5, orePhases: 6,   // a minor keeps three ore outcrops within six cells; ore takes four digs
    carryOut: 8, carryIn: 16,                    // output moves carry 8 (specialists +4, experts +8, a cart doubles); input runs carry 16
    farmAct: 2, sprout: 8, grow: 16, rest: 10, plotYield: 3,   // a ripe plot is a harvest of three grain   // farm: one action (plant or harvest) and the plant's stages
    birthEvery: 60, birthChance: 0.35,           // a couple may have a child this often
    immigrantEvery: 90, immigrantChance: 0.3,    // a family from the road may move into a home with room
    // Old age: the chance a person dies in a year, at each age (log-linear between points). Nobody dies before 50.
    deathCurve: [[50, 0.002], [60, 0.01], [70, 0.05], [80, 0.15], [90, 0.35], [100, 1]],
    surgeSites: 3,                               // this many ready sites (materials in, waiting for builders) call every carrier to build
    surgeHold: 120,                              // seconds the carriers stay on building once called
    crewMax: 4,                                  // idle villagers build a site together, up to this many at once
    labourBase: 4,                               // a site needs labourBase + 2 x size x size seconds of building
    costMult: 3,                                 // scales every building cost. The game starts at 3 (the settings slider)
    // Farm harvest: how many plots a farmer brings in per season, by expertise tier.
    farmTiers: { novice: 8, specialist: 12, expert: 16 }
  };

  // Tier 2 and tier 3 buildings. Chapters 2 and 3 open them by level; a valley of enough people opens them too (UNLOCK).
  var TIER2 = ['brewery', 'smithy', 'charcoal', 'mine', 'mason', 'forge', 'sty', 'coop', 'herbs', 'apiary', 'school', 'counting', 'bar', 'butcher', 'chandlery', 'sheepfold', 'weaver', 'cheesemaker', 'tailor', 'apothecary', 'keep', 'cottage', 'manor'];   // cheese, clothes and remedies open with the other trades from fifty people
  var TIER3 = ['market', 'hospital', 'oilpress', 'brassworks', 'runetower', 'trading'];
  var UNLOCK = { tier2: 100, tier3: 200, homeStage2: 50, homeStage3: 100 };   // people in the valley: tier 2 buildings and upgrade stage 2 at 100; tier 3 buildings and stage 3 at 200; a cottage or manor goes to stage 2 at 50 people and stage 3 at 100 (population only)
  // Pars: twice the AI assist's best recorded time, rounded up to ten seconds (research/campaign4-assist-scores.json);
  // a level the assist cannot finish yet keeps its first par. The rule: research/campaign4-levels.md.
  var LEVELS = [
    { id: '1-1', ch: 1, lv: 1, title: 'A hut', par: 30, trees: 12, rocks: 4,
      start: { wood: 60, stone: 30, grain: 80, bread: 20, meat: 30 }, startBuildings: [], allow: ['house', 'farm', 'hunting', 'fishery'],
      story: 'The first family asks for a roof. Place a hut on a green square, and the valley will send its builders.',
      done: 'A hut over the first family.',
      goals: [{ t: 'built', b: 'house', n: 1, text: 'Build a hut' }] },
    { id: '1-2', ch: 1, lv: 2, title: 'Forester, mason, hunter', par: 130, trees: 12, rocks: 4,
      start: { wood: 40, stone: 30, grain: 40, bread: 10, meat: 10 }, startBuildings: ['farm', 'hunting', 'fishery'], allow: ['house', 'shack', 'farm', 'hunting', 'fishery', 'forester', 'mason'],
      story: 'The forester plants and fells the trees, the mason quarries the stone, and a second hunter brings in the game.',
      done: 'Wood, stone and game, all in hand.',
      goals: [{ t: 'built', b: 'house', n: 2, text: 'Build 2 houses' }, { t: 'res', n: 4, text: '4 residents' }, { t: 'built', b: 'forester', n: 1, text: 'A forester' }, { t: 'built', b: 'mason', n: 1, text: 'A stone mason' }, { t: 'built', b: 'hunting', n: 2, text: 'A second hunting lodge' }] },
    { id: '1-3', ch: 1, lv: 3, title: 'The chain to bread', par: 340, trees: 15, rocks: 4,
      start: { wood: 30, stone: 12, grain: 40, bread: 10, meat: 10 }, startBuildings: ['farm'], allow: ['house', 'shack', 'farm', 'barn', 'mill', 'bakery', 'hunting', 'fishery', 'forester', 'mason'],
      story: 'Grain becomes flour at the mill, and flour becomes bread at the bakery. Build the chain, and bake.',
      done: 'The chain from field to loaf is working.',
      goals: [{ t: 'built', b: 'farm', n: 1, text: 'Build a farm for the grain' }, { t: 'built', b: 'house', n: 1, text: 'Build a house' }, { t: 'built', b: 'mill', n: 1, text: 'Build a mill' }, { t: 'built', b: 'bakery', n: 1, text: 'Build a bakery' }, { t: 'made', item: 'bread', n: 6, text: 'Bake 6 bread' }] },

    { id: '2-1', ch: 2, lv: 1, title: 'Sawmill, barn and storage', par: 470, trees: 12, rocks: 4,
      start: { wood: 24, stone: 12 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store', 'cart', 'sawmill', 'fishery', 'pasture', 'cheesemaker', 'hunting'],
      story: 'Planks from the sawmill, feed from the barn, and a store where the carriers can bring things in.',
      done: 'A sawmill, a barn and a store.',
      unlock: { people: 6, built: { mill: 1, bakery: 1 } },
      goals: [{ t: 'built', b: 'sawmill', n: 1, text: 'Build a sawmill' }, { t: 'built', b: 'barn', n: 1, text: 'Build a barn' }, { t: 'built', b: 'store', n: 1, text: 'Build a store' }, { t: 'built', b: 'shack', n: 2, text: 'Build 2 shacks for the families' }] },
    { id: '2-2', ch: 2, lv: 2, title: 'The chain to cheese', par: 1020, trees: 12, rocks: 4,
      start: { wood: 24, stone: 16, grain: 30 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store', 'cart', 'sawmill', 'fishery', 'pasture', 'cheesemaker', 'hunting'],
      story: 'Cows eat feed from the barn and give milk. The cheese maker turns two milk into a cheese.',
      done: 'Cheese on the shelf.',
      goals: [{ t: 'built', b: 'farm', n: 1, text: 'Build a farm for the grain' }, { t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'pasture', n: 1, text: 'Build a pasture' }, { t: 'built', b: 'cheesemaker', n: 1, text: 'Build a cheese maker' }, { t: 'made', item: 'cheese', n: 4, text: 'Make 4 cheese' }] },
    { id: '2-3', ch: 2, lv: 3, title: 'The chain to the tavern', par: 770, trees: 12, rocks: 4,
      start: { wood: 28, stone: 30, grain: 40, bread: 10, meat: 10 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store', 'cart', 'sawmill', 'fishery', 'pasture', 'cheesemaker', 'hunting'],
      story: 'The brewery makes beer from grain, and the pig sty makes meat. The tavern serves both, with a sausage.',
      done: 'The tavern is open, with beer and sausages.',
      goals: [{ t: 'built', b: 'brewery', n: 1, text: 'Build a brewery' }, { t: 'built', b: 'sty', n: 1, text: 'Build a pig sty' }, { t: 'built', b: 'bar', n: 1, text: 'Build a tavern' }, { t: 'made', item: 'beer', n: 4, text: 'Brew 4 beer' }] },

    { id: '3-1', ch: 3, lv: 1, title: 'Market and storage', par: 400, trees: 15, rocks: 4,
      start: { wood: 28, stone: 12 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'shack', 'cottage', 'manor', 'tailor', 'apothecary', 'market'],
      story: 'A market is the bank: a caravan comes each year to buy the surplus and bring what is short. Build a market and a store.',
      done: 'The bank is open.',
      unlock: { people: 8, built: { barn: 1, cheesemaker: 1 }, made: { cheese: 4 } },
      goals: [{ t: 'built', b: 'market', n: 1, text: 'Build a market' }, { t: 'built', b: 'store', n: 1, text: 'Build a store' }] },
    { id: '3-2', ch: 3, lv: 2, title: 'The chain to tools', par: 1330, trees: 15, rocks: 4,
      start: { wood: 40, stone: 30, grain: 30 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'shack', 'cottage', 'manor', 'tailor', 'apothecary', 'market'],
      story: 'Ore from the mine, and charcoal from the kiln, make iron at the forge. The smithy makes tools from iron.',
      done: 'Tools from the smithy.',
      goals: [{ t: 'built', b: 'mine', n: 1, text: 'Build a mine' }, { t: 'built', b: 'charcoal', n: 1, text: 'Build a charcoal kiln' }, { t: 'built', b: 'forge', n: 1, text: 'Build a forge' }, { t: 'built', b: 'smithy', n: 1, text: 'Build a smithy' }, { t: 'made', item: 'tools', n: 4, text: 'Make 4 tools' }] },
    { id: '3-3', ch: 3, lv: 3, title: 'The chain to clothing', par: 930, trees: 18, rocks: 4,
      start: { wood: 40, stone: 20, grain: 60 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'shack', 'cottage', 'manor', 'tailor', 'apothecary', 'market'],
      story: 'Grain goes to the tailor, who weaves cloth.',
      done: 'Cloth on the bolt.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'A barn for the sheep feed' }, { t: 'built', b: 'sheepfold', n: 1, text: 'Build a sheepfold' }, { t: 'built', b: 'weaver', n: 1, text: 'Build a cotton weaver' }, { t: 'built', b: 'tailor', n: 1, text: 'Build a tailor' }, { t: 'made', item: 'cloth', n: 6, text: 'Weave 6 cloth' }, { t: 'made', item: 'clothing', n: 4, text: 'Make 4 clothing' }] },

    { id: '4-1', ch: 4, lv: 1, title: 'A cottage', par: 420, trees: 15, rocks: 4,
      start: { wood: 60, stone: 40, grain: 60, bread: 20, meat: 20, milk: 10 }, startBuildings: ['farm', 'barn'], allow: ['house', 'shack', 'cottage', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'tailor', 'market'],
      story: 'The families are doing well. Build a cottage: two rooms round a yard.',
      done: 'A cottage in the valley.',
      unlock: { people: 10, made: { cheese: 4, cloth: 6 } },
      goals: [{ t: 'built', b: 'pasture', n: 1, text: 'A pasture for milk' }, { t: 'built', b: 'cheesemaker', n: 1, text: 'A cheese maker' }, { t: 'built', b: 'sheepfold', n: 1, text: 'A sheepfold for wool' }, { t: 'built', b: 'weaver', n: 1, text: 'A cotton weaver for cloth' }, { t: 'made', item: 'cheese', n: 2, text: 'Make 2 cheese' }, { t: 'made', item: 'cloth', n: 2, text: 'Weave 2 cloth' }, { t: 'built', b: 'cottage', n: 1, text: 'Build a cottage' }] },
    { id: '4-2', ch: 4, lv: 2, title: 'Three cottages', par: 480, trees: 15, rocks: 4,
      start: { wood: 80, stone: 60, grain: 60, bread: 20, meat: 20, milk: 10 }, startBuildings: ['farm', 'barn'], allow: ['house', 'shack', 'cottage', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'tailor', 'market'],
      story: 'More families want cottages. Three of them.',
      done: 'Three cottages, round their yards.',
      goals: [{ t: 'built', b: 'pasture', n: 1, text: 'A pasture' }, { t: 'built', b: 'cheesemaker', n: 1, text: 'A cheese maker' }, { t: 'built', b: 'sheepfold', n: 1, text: 'A sheepfold' }, { t: 'built', b: 'weaver', n: 1, text: 'A cotton weaver' }, { t: 'made', item: 'cheese', n: 2, text: 'Make 2 cheese' }, { t: 'made', item: 'cloth', n: 2, text: 'Weave 2 cloth' }, { t: 'built', b: 'cottage', n: 3, text: 'Build 3 cottages' }] },
    { id: '4-3', ch: 4, lv: 3, title: 'Five cottages', par: 540, trees: 15, rocks: 4,
      start: { wood: 100, stone: 80, grain: 80, bread: 20, meat: 20, milk: 10 }, startBuildings: ['farm', 'barn'], allow: ['house', 'shack', 'cottage', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'tailor', 'market'],
      story: 'The valley is becoming a town of cottages. Five of them.',
      done: 'Five cottages, and a town to match.',
      goals: [{ t: 'built', b: 'pasture', n: 1, text: 'A pasture' }, { t: 'built', b: 'cheesemaker', n: 1, text: 'A cheese maker' }, { t: 'built', b: 'sheepfold', n: 1, text: 'A sheepfold' }, { t: 'built', b: 'weaver', n: 1, text: 'A cotton weaver' }, { t: 'made', item: 'cheese', n: 2, text: 'Make 2 cheese' }, { t: 'made', item: 'cloth', n: 2, text: 'Weave 2 cloth' }, { t: 'built', b: 'cottage', n: 5, text: 'Build 5 cottages' }] },

    { id: '5-1', ch: 5, lv: 1, title: 'The school', par: 900, trees: 15, rocks: 4,
      start: { wood: 120, stone: 90, grain: 80, bread: 20, meat: 20, milk: 20, cloth: 10, cheese: 10, herbs: 10 }, startBuildings: ['farm', 'barn'], allow: ['house', 'shack', 'cottage', 'manor', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'tailor', 'market', 'school', 'apothecary', 'herbs'],
      story: 'One family has grown rich. Build a manor: the top home, with several apartments under one roof.',
      done: 'A manor on the hill.',
      unlock: { people: 12, built: { cottage: 3 } },
      goals: [{ t: 'built', b: 'school', n: 1, text: 'Build a school' }, { t: 'built', b: 'cottage', n: 2, text: 'Build 2 cottages' }] },
    { id: '5-2', ch: 5, lv: 2, title: 'Remedies', par: 450, trees: 15, rocks: 4,
      start: { wood: 160, stone: 120, grain: 80, bread: 20, meat: 20, milk: 20, cloth: 10, cheese: 10, herbs: 20 }, startBuildings: ['farm', 'barn'], allow: ['house', 'shack', 'cottage', 'manor', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'tailor', 'market', 'school', 'apothecary', 'herbs'],
      story: 'Two manors, and the families to fill them.',
      done: 'Two manors, and their households.',
      unlock: { built: { school: 1 } },
      goals: [{ t: 'built', b: 'apothecary', n: 1, text: 'Build an apothecary' }, { t: 'built', b: 'herbs', n: 1, text: 'Build a herb garden' }, { t: 'made', item: 'remedy', n: 4, text: 'Make 4 remedies' }] },
    { id: '5-3', ch: 5, lv: 3, title: 'Manors', par: 1100, trees: 15, rocks: 4,
      start: { wood: 200, stone: 160, grain: 100, bread: 20, meat: 20, milk: 20, cloth: 10, cheese: 10, herbs: 30 }, startBuildings: ['farm', 'barn'], allow: ['house', 'shack', 'cottage', 'manor', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'cart', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'tailor', 'market', 'school', 'apothecary', 'herbs'],
      story: 'Three manors on the hill, looking down on the valley.',
      done: 'Three manors above the valley.',
      unlock: { built: { apothecary: 1 }, made: { remedy: 4 } },
      goals: [{ t: 'built', b: 'manor', n: 2, text: 'Build 2 manors' }, { t: 'res', n: 12, text: '12 residents' }] },

    { id: 'free', ch: 7, lv: 1, title: 'Free play', par: 0, trees: 18, rocks: 6, free: true, unlock: { built: { manor: 1 } },
      start: { wood: 20, stone: 20, bread: 50 }, allow: Object.keys(BUILD),   // 4 Dec rules: 20 wood, 20 stone, 50 food (bread)
      story: 'No goals and no end. Build what you like, and see how the valley grows.',
      done: 'The valley is yours.',
      goals: [] }
  ];

  // More hands come with each chapter: 2 villagers at the start of chapter 1, 4 in chapter 2, 5 in chapter 3.
  LEVELS.forEach(function (l) { if (!l.villagers) l.villagers = l.ch === 1 ? 2 : l.ch === 2 ? 4 : 5; });

  function levelById(id) {
    for (var i = 0; i < LEVELS.length; i++) if (LEVELS[i].id === id) return LEVELS[i];
    return null;
  }

  // Up to the fifth level only huts and shacks. Cottages and manors open after their amenities (see BUILD.needs).
  LEVELS.forEach(function (l, i) {
    if (l.allow.indexOf('forester') < 0) l.allow.push('forester');
    if (i < 5) { if (l.allow.indexOf('shack') < 0) l.allow.push('shack'); return; }
    ['cottage', 'manor'].forEach(function (t) { if (l.allow.indexOf(t) < 0) l.allow.push(t); });
  });
  // The Town hall is part of every world (the sim places it at the start). Later trades open from chapter 2.
  LEVELS.forEach(function (l) {
    if (l.allow.indexOf('townhall') < 0) l.allow.push('townhall');
    if (l.ch >= 2) TIER2.forEach(function (t) { if (l.allow.indexOf(t) < 0) l.allow.push(t); });
    if (l.ch >= 3) TIER3.forEach(function (t) { if (l.allow.indexOf(t) < 0) l.allow.push(t); });
  });

  // Every level after the first has a bridge in its list (the rings add rivers to cross).
  LEVELS.forEach(function (l, i) { if (i >= 1 && l.allow.indexOf('bridge') < 0) l.allow.push('bridge'); });

  // Trades that pair up. A worker who is expert in both trades of a pair is a specialist in that building (+25%).
  var TRADE_PAIRS = { counting: 'market', market: 'counting', farm: 'smithy', smithy: 'farm', hospital: 'runetower', runetower: 'hospital' };

  // Tier 1: the simple jobs a child can do (no skill, no home needed).
  var TIER1 = ['farm', 'barn', 'mill', 'pasture', 'fishery', 'hunting', 'sawmill', 'herbs', 'apiary', 'charcoal', 'mine', 'mason', 'coop', 'sty'];

  // The version log, newest first. Shown in the Settings drawer of Campaign 4.
  var VERSIONS = [
    { v: '0.3.16', when: '2026-12-06', notes: [
      'Fish is food of its own: a fishery makes fish, and sausages are made from meat only; the stock lists fish apart from meat and eggs',
      'The market keeps at least 25 of each material, and one of each for every coin: as gold rises, the stock rises with it',
      'From a hundred people the valley upgrades its buildings before it builds more, and it builds no more huts or shacks; cottages and manors cluster into neighbourhoods',
      'With many free adults, the valley builds foresters and masons even when the stock is high, and the foresters fell the mature trees',
      'A wood has a rabbit for each of its trees (up to six), and a deer in a wood of three or more',
      'A building that cannot be placed says what is still missing: the good not yet made and the building that makes it, or the building not yet built'
    ] },
    { v: '0.3.15', when: '2026-12-03', notes: [
      'Hunting lodges and fisheries make 50 percent more meat: a hunter takes game every six seconds (was nine), a fisher lands a fish every four (was six)',
      'The AI assist builds huts and homes for the people, tiers its buildings, upgrades producers from a hundred people, and suggests the other chains instead of building them',
      'Every valley has a mix of wood, stone and water; a felled tree or a quarried rock leaves open ground; resource huts prospect and harvest in auto mode'
    ] },
    { v: '0.3.14', when: '2026-12-02', notes: [
      'Every redrawn building has its worker drawn into the hi-res picture for review (the game keeps drawing its villagers at work)',
      'The butcher, chandler, shepherd, weaver and barkeep get their own clothes; the garden hall has a glasshouse at its third stage; the dog and the boar are drawn as their own animals'
    ] },
    { v: '0.3.13', when: '2026-12-02', notes: [
      'Every building now has a worker: the school needs a teacher (training bonus and enrolment), the keep a guard (the safer valley), the market a merchant (the caravan), and the tavern a barkeep (evening meals)',
      'Each takes one adult off other work, like any workplace; a vacancy goes on the job board and is outlined in gold when you pick a villager'
    ] },
    { v: '0.3.12', when: '2026-12-02', notes: [
      'Atmosphere: clouds drift over the valley with shadows on the ground, and flocks of birds cross it (Settings: Atmosphere)',
      'With High-resolution buildings on, buildings, trees, rocks and people cast shadows away from the sun: long in the morning and evening, short at noon',
      'The market caravan is now a unit that walks in on the road: a covered wagon, an ox, a driver and a merchant, who stop in front of the market to trade'
    ] },
    { v: '0.3.11', when: '2026-12-02', notes: [
      'The oil press, brass works and rune tower are redrawn at four times the detail, with three stages each; rubble and the stockpile crate too',
      'Turning press arms and dripping oil, a glowing furnace and turning gear, runes that pulse on the tower, dust over the rubble'
    ] },
    { v: '0.3.10', when: '2026-12-02', notes: [
      'The market, cart house, trading post, hospital and keep are redrawn at four times the detail (the cart house and hospital have three stages)',
      'A swinging scale and bunting at the market, a turning wheel at the cart house, a watchman on the keep wall'
    ] },
    { v: '0.3.9', when: '2026-12-02', notes: [
      'The butcher, chandlery, school, counting house and bridge are redrawn at four times the detail (the butcher, chandlery and counting house have three stages)',
      'A swinging gold bell on the school, candle flames, a turning ledger page, and ripples under the bridge'
    ] },
    { v: '0.3.8', when: '2026-12-02', notes: [
      'The smithy, forge, charcoal kiln, garden hall and apiary are redrawn at four times the detail, with three stages each',
      'Glowing hearths and furnaces, a hammer and sparks, a smoking kiln mound, swaying herbs and circling bees'
    ] },
    { v: '0.3.7', when: '2026-12-02', notes: [
      'The tailor, apothecary, sheepfold, cotton weaver and chicken coop are redrawn at four times the detail, with three stages each',
      'Sheep and hens have their own drawings: sheep graze, hens peck and eggs appear in the basket'
    ] },
    { v: '0.3.6', when: '2026-12-02', notes: [
      'The town hall, store, sawmill, pasture and cheese maker are redrawn at four times the detail (the sawmill, pasture and cheese maker have three stages)',
      'The Great Heart gear turns on the town hall; the sawmill has a water wheel; the pasture has cows'
    ] },
    { v: '0.3.5', when: '2026-12-02', notes: [
      'The barn, the brewery and the pig sty are redrawn at four times the detail, with three stages each (doors and hay, kettles and a rolling barrel, pigs rooting)',
      'Zoomed right in with High-resolution buildings on, they show their work animation while a worker is on the job'
    ] },
    { v: '0.3.4', when: '2026-12-02', notes: [
      'The homes and the resource huts are redrawn at four times the detail: hut, shack, cottage, manor, forester, miner, stone mason, hunting lodge and fishery',
      'The five resource huts are one cell by two at every stage (the yard grows, not the hut) and can be upgraded',
      'Cottages and manors have three stages: each adds room (a cottage one more adult and one more child, a manor two of each) and an Upgrade button',
      'Villagers wear a hat for their trade, women wear a dress, and a mother to be has a small bump; animation follows the game clock at a calmer pace'
    ] },
    { v: '0.3.3', when: '2026-12-02', notes: [
      'The tavern has tables: four seats to a table, two tables to start and one more at each stage, so it holds 8, then 12, then 16 guests',
      'Guests walk in, take a seat, eat and drink, stay a while and go; a room that is 70% full is merry and those who leave it stay full longer',
      'Production buildings and the tavern have an Upgrade button in their panel (stages 1 to 3)',
      'Zoomed right in with High-resolution buildings on, the tavern shows its guests at the tables'
    ] },
    { v: '0.3.2', when: '2026-12-02', notes: [
      'The farm, mill and bakery, the trees, rocks and villagers are redrawn at four times the detail, with animations; the low-resolution versions are made from them',
      'Villagers, trees and rocks are half the size they were, so the valley is less crowded',
      'Settings: High-resolution buildings (off by default) shows them in fine detail when you zoom right in, and lets you zoom in further'
    ] },
    { v: '0.3.1', when: '2026-12-02', notes: [
      'A workplace with nothing to work from asks for its input first (the sawmill gets its wood sooner)',
      'The building panel shows how many of that kind are in use, out of how many there are, and what is stored on site'
    ] },
    { v: '0.3.0', when: '2026-12-01', notes: [
      'Look is the default tool: panning never places a building; tap a building to see inside it',
      'Building panel: empty or occupied, inputs, what it makes, and how many of each building the valley has',
      'Icons for buildings, resources and people; speeds 1×, 2×, 3×, 4× and 8× as buttons',
      'Zoom out without a limit; far out, houses are hatched blocks and people are dots',
      'Restore the last completed level from the Saves panel',
      'The market is a bank: a caravan a year takes surplus for gold and brings what is short; upgrades make caravans bigger and sooner',
      'Miners and stone masons walk out to dig; full buildings have their load hauled first',
      'Children work from six, at full output from twelve',
      'Walking goes round water, rivers and buildings; trees slow people; turns cost a little',
      'Level 1-1 starts empty, with more stock to build with'
    ] }
  ];
  // AI assist: how far ahead it looks (seconds), and the reason it gives a beginner for each building it places.
  var ASSIST = {
    horizon: 480,
    // The assist's balancing weights. tools/c4_tune.js plays the levels with other values and keeps the ones that finish fastest.
    tune: {
      idleFrom: 7,        // people at which idle adults carry a site's supplies past the carrier cap...
      idleSpare: 3,       // ...while more than this many are idle
      lowStock: 12,       // an item below this: a workplace's output goes to the stock a load at a time
      sawKeep: 6,         // planks in stock before the sawmill stops fetching logs while a site waits for wood
      labour: 0.2,       // the carrier share of the adults with the assist on
      carryShare: 0.15,    // the share of the people kept free to carry
      ample: 12,          // an item at this stock counts as ample: its maker may be paused
      lowMaterial: 15,    // stone below this, with no mason, calls for the first mason
      planksEnough: 60,   // planks (worth two wood each) at which the sawmill stops
      surplus: 60,        // an output piled up to this, while another building needs its input, pauses its maker...
      surplusLow: 20,     // ...until the stock falls to this
      gatherMax: 2,       // people sent to fell or quarry while sites are short
      gatherDone: 20,     // stock at which they go back to their own work
      district: 6,        // cells a district reaches from its centre
      homeSlack: 1,       // a home is queued when the people plus this many would not fit in the homes
      freeCarryShare: 0.3, // free play only: the share of the people kept free to carry
      freeHomeSlack: 2,   // free play only: homes are queued this far ahead
      freeHarvestIdle: 8, // free play only: this many idle adults send one to fell or quarry while wood or stone is below gatherDone (4 kept too many on trees; 8 was the best of 4, 8 and off on two seeds)
      idleChain: 1,       // free play: 1 sends idle adults to the next production chain once raw stock is hoarded (0: more raw huts, the old rule)
      idleHoard: 100,     // wood (a plank counts two) at which a forester is no longer wanted for idle hands; stone at half; food at this over twenty per person
      parallel: 3,        // free play: buildings kept under way at once while the stock is rich (1: one at a time)
      richWood: 120,      // wood (a plank counts two) and stone at which the stock counts as rich...
      richStone: 60,
      marketAt: 0,        // people at which the assist builds a market (0: never)
      hutReach: 14,       // cells a resource hut stands beyond the town's edge, at most
      hoardWood: 300,     // free play: a forester stops while wood (a plank counts two) is at this, and starts again below hoardWoodLow
      hoardWoodLow: 120,
      hoardStone: 200,    // free play: a stone mason stops while stone is at this, and starts again below hoardStoneLow
      hoardStoneLow: 60,
      upgradeAt: 50,      // free play: producers are upgraded from this many people (a stage each, see balanceUpgrades); 100 gave density 1.00 at 100 people
      manorAt: 100       // free play: manors are built from this many people (0: never); a manor needs its chain first
    },
    // How many resource huts the assist keeps at each size of village: [people from, huts]. A hut is added while the village has
    // fewer than its step and the stock it makes is short: wood and stone below 'comfort' (a plank counts two wood),
    // food below 'food' times what the people eat. Foresters come early: the trees they plant take a while to grow.
    ratio: {
      forester: { steps: [[0, 1], [8, 2], [16, 3], [26, 4], [40, 5], [60, 6], [90, 8]], stock: 'wood', comfort: 60 },
      mason:    { steps: [[0, 1], [30, 2], [60, 3], [100, 4]], stock: 'stone', comfort: 20 },
      // planks run short once the tier 2 buildings (keep, school, apothecary, chandlery) take them for their wood: a second sawmill at 30 people
      sawmill:  { steps: [[0, 1], [30, 2], [60, 3]], stock: 'planks', comfort: 10 }
    },
    why: {
      house: 'People need a home. A hut holds two grown-ups and three children.',
      shack: 'A shack holds two grown-ups and two children, and the people need somewhere to sleep.',
      farm: 'The farm grows the grain. Grain is the start of the bread.',
      mill: 'The mill grinds one grain into two flour.',
      bakery: 'The bakery makes bread from flour: the food for the people.',
      forester: 'The forester plants the trees and fells the mature ones: wood for building. It takes a while to get going, so it comes early and one for every few people.',
      mason: 'The stone mason digs the stone for the walls.',
      hunting: 'A hunter brings game from the woods: meat for the table.',
      fishery: 'Fish from the pond: more food.',
      barn: 'The barn turns grain into feed for the animals.',
      pasture: 'Cows eat the feed and give milk.',
      cheesemaker: 'Two milk make a cheese.',
      sawmill: 'The sawmill turns two logs into a plank, for the bigger buildings.',
      store: 'A second stockpile, so the carriers do not walk so far.'
    }
  };
  var api = { ASSIST: ASSIST, HOME_COST: HOME_COST, TAVERN: TAVERN, VERSIONS: VERSIONS, TIER1: TIER1, TIER2: TIER2, TIER3: TIER3, UNLOCK: UNLOCK, GAME: GAME, WILD: WILD, UPGRADE: UPGRADE, TAX: TAX, CHAPTERS: CHAPTERS, BUILD: BUILD, CROPS: CROPS, WORK: WORK, LEVELS: LEVELS, levelById: levelById, TRADE_PAIRS: TRADE_PAIRS };
  root.C4DATA = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
