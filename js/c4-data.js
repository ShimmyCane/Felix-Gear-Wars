// Campaign 4: The Settled Valley. The levels, their goals and the buildings. Data only (no DOM).
// The rules that use these numbers are in js/c4-sim.js. Par is the time (seconds) for three stars.
(function (root) {
  'use strict';

  // Tax a home pays each minute while the counting house is staffed (bigger homes pay more).
  var TAX = { cottage: 1, manor: 2 };

  var CHAPTERS = [
    { n: 1, title: 'First Houses', blurb: 'A roof, a farm, and the wood and stone for the walls.' },
    { n: 2, title: 'Bread and Trade', blurb: 'A barn for the grain, a mill for the flour, and a bakery for the bread.' },
    { n: 3, title: 'The Valley Settled', blurb: 'Bigger homes, planks, meat, and the trades that need a good house.' }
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
    corn:   { name: 'Corn',   ready: true,  makes: 'corn', use: 'feed' }
  };

  var BUILD = {
    house:      { name: 'Hut',            size: 1, cost: { wood: 3, stone: 1 }, home: true, quality: 0, adults: 2, kids: 3, note: 'A small home for a couple and their children.' },
    shack:      { name: 'Shack',          size: 1, cost: { wood: 4, stone: 1 }, home: true, quality: 1, adults: 2, kids: 2, note: 'A little bigger than a hut, with a stove and a loft for the children.' },
    cottage:    { name: 'Cottage',        size: 2, cost: { wood: 8, stone: 5 }, home: true, quality: 2, needs: { made: ['cheese', 'cloth'] }, adults: 3, kids: 4, note: 'Two rooms round a yard. Tailors work here, and families are happier.' },
    manor:      { name: 'Manor',          size: 2, cost: { wood: 12, stone: 8 }, home: true, quality: 3, needs: { made: ['remedy'], built: ['school'] }, adults: 4, kids: 6, note: 'The top home: several apartments under one roof. Apothecaries live here.' },
    townhall:   { name: 'Town hall',      size: 2, cost: { wood: 6, stone: 6 }, townhall: true, note: 'The Works gathers here. The Great Heart gear turns in its face and keeps the year. Everyone is a little happier for it.' },
    farm:       { name: 'Farm',           size: 2, role: 'farmer', cost: { wood: 6, stone: 2 }, farm: true, makes: 'grain', plots: 4, note: 'Four plots of wheat. A farmer plants them, one plant for every two plots, and brings the harvest in.' },
    pasture:    { name: 'Pasture',        size: 2, role: 'cowherd', cost: { wood: 4, stone: 1 }, every: 8, uses: { feed: 1 }, makes: 'milk', note: 'Cows eat feed and give milk, one for one. A cowherd tends them.' },
    butcher:    { name: 'Butcher',        size: 2, role: 'butcher', cost: { wood: 3, stone: 1 }, every: 6, uses: { meat: 2 }, makes: 'lard', note: 'Two meat make lard. Fat for candles and soap.' },
    chandlery:  { name: 'Chandlery',       size: 2, role: 'chandler', cost: { wood: 3, stone: 2 }, every: 6, uses: { lard: 1 }, makes: 'candles', chandler: true, note: 'Lard makes candles for the homes at night, and soap (two lard) once there are candles to spare: soap is a luxury.' },
    cheesemaker: { name: 'Cheese maker', size: 2, role: 'cheesemaker', cost: { wood: 3, stone: 2 }, every: 6, uses: { milk: 2 }, makes: 'cheese', note: 'Two milk make a cheese.' },
    hunting:    { name: 'Hunting lodge', size: 2, role: 'hunter', cost: { wood: 3, stone: 1 }, every: 9, hunt: true, buffer: 8, home: true, single: true, quality: 0, adults: 2, kids: 2, note: 'A hunter brings in game from the woods. A family lives upstairs.' },
    store:      { name: 'Store',          size: 2, cost: { wood: 3 }, store: true, note: 'A second stockpile. Carriers bring the stock here.' },
    barn:       { name: 'Barn',           size: 2, role: 'farmer', cost: { wood: 4 }, every: 4, uses: { grain: 1 }, alt: { corn: 1 }, makes: 'feed', multiplier: 1.5, ownInputs: true, note: 'One grain makes one and a half feed for the animals: the barn is the efficient way to feed them.' },
    mill:       { name: 'Mill',           size: 2, role: 'miller', cost: { wood: 2, stone: 3 }, every: 3, uses: { grain: 2 }, makes: 'flour', ownInputs: true, note: 'Two grain make one flour. The miller fetches the grain.' },
    bakery:     { name: 'Bakery',         size: 2, role: 'baker', cost: { wood: 3, stone: 2 }, every: 3, uses: { flour: 1 }, makes: 'bread', alt: { flour: 1, honey: 1 }, altMakes: 'fancybread', altFirst: true, ownInputs: true, note: 'Flour makes bread. With honey as well, flour makes fancy bread, which keeps the people full for longer. The baker fetches the flour.' },
    brewery:    { name: 'Brewery',        size: 2, role: 'brewer', cost: { wood: 3, stone: 2 }, every: 5, uses: { grain: 2 }, makes: 'beer', note: 'Two grain make a jug of beer.' },
    sawmill:    { name: 'Sawmill',        size: 2, role: 'sawyer', cost: { wood: 3, stone: 2 }, every: 4, uses: { wood: 2 }, makes: 'planks', ownInputs: true, note: 'Two logs make a plank. The sawyer fetches the logs.' },
    smithy:     { name: 'Smithy',         size: 2, role: 'ironsmith', cost: { wood: 3, stone: 3 }, every: 6, uses: { iron: 1, wood: 1 }, makes: 'tools', note: 'Iron and wood make a tool. Workers need tools.' },
    fishery:    { name: 'Fishery',        size: 2, role: 'fisher', cost: { wood: 3, stone: 1 }, every: 6, fish: true, home: true, single: true, quality: 0, adults: 2, kids: 2, note: 'Fish and game for the table. A family lives in the loft.' },
    tailor:     { name: 'Tailor',         size: 2, role: 'tailor', cost: { wood: 4, stone: 2 }, every: 8, uses: { grain: 1 }, makes: 'cloth', note: 'Cloth for the valley. Two trades make a specialist.' },
    apothecary: { name: 'Apothecary',     size: 2, role: 'apothecary', cost: { wood: 4, stone: 3 }, every: 12, uses: { herbs: 1 }, makes: 'remedy', note: 'Herbs make a remedy. Two trades make a specialist.' },
    // Resources and trades: the book's specialisms (smithing, healing, banking, teaching) and the food they need.
    forester:   { name: 'Forester hut',  size: 1, role: 'forester', cost: { wood: 3, stone: 1 }, forester: true, every: 20, note: 'A forester leaves the hut to plant seedlings in the stumps, and to fell the mature trees.' },
    charcoal:   { name: 'Charcoal kiln', size: 2, role: 'charcoal burner', cost: { wood: 3, stone: 1 }, every: 12, uses: { wood: 4 }, makes: 'charcoal', note: 'Four logs slow-burned make one charcoal for the forge.' },
    mine:       { name: 'Miner hut',      size: 1, role: 'miner', cost: { wood: 3, stone: 3 }, miner: true, every: 8, makes: 'ore', note: 'A miner works the ore outcrops nearby, and goes out to prospect for new ones.' },
    mason:      { name: 'Stone mason hut', size: 1, role: 'mason', cost: { wood: 3, stone: 3 }, mason: true, every: 8, makes: 'stone', note: 'A stone mason works the stone outcrops nearby, and goes out to prospect for new ones.' },
    forge:      { name: 'Forge',          size: 2, role: 'ironsmith', cost: { wood: 2, stone: 4 }, every: 8, uses: { ore: 2, charcoal: 1 }, makes: 'iron', note: 'Two ore and a charcoal make one bar of iron.' },
    coop:       { name: 'Chicken coop',  size: 2, role: 'poultry keeper', cost: { wood: 2, stone: 1 }, every: 6, uses: { feed: 1 }, makes: 'eggs', note: 'Chickens eat feed and lay eggs. Eggs are food.' },
    sty:        { name: 'Pig sty',        size: 2, role: 'pig keeper', cost: { wood: 3, stone: 1 }, every: 12, uses: { feed: 2 }, makes: 'meat', note: 'Pigs fatten on feed: two feed make one meat. Slow, but a good store of meat.' },
    herbs:      { name: 'Garden hall',     size: 2, role: 'herbalist', cost: { wood: 2, stone: 1 }, every: 8, makes: 'herbs', note: 'Herbs for the apothecary.' },
    apiary:     { name: 'Apiary',         size: 2, role: 'beekeeper', cost: { wood: 2, stone: 1 }, every: 10, makes: 'honey', note: 'Hives of bees. Honey keeps well.' },
    bar:        { name: 'Tavern',         size: 2, cost: { wood: 4, stone: 2 }, bar: true, tavern: true, note: 'Open from the afternoon to the evening. People come for one more meal: a sausage (made from two meat) and a beer.' },
    school:     { name: 'School',         size: 2, role: 'teacher', cost: { wood: 5, stone: 4 }, school: true, note: 'Teachers train the workers. Everyone who works in a valley with a school gains expertise faster.' },
    cart:       { name: 'Cart house',    size: 2, role: 'wheelwright', cost: { wood: 4, stone: 2 }, every: 10, uses: { planks: 1, iron: 1 }, makes: 'carts', note: 'A cart carries twice what a carrier carries on one trip.' },
    market:     { name: 'Market',         size: 2, cost: { wood: 4, stone: 1 }, bank: true, note: 'The bank. Every year a caravan comes in and takes up to 100 surplus units for coins, and brings up to 100 of what is short. No worker needed. More markets, more caravans.' },
    hospital:   { name: 'Hospital',       size: 2, role: 'healer', cost: { wood: 4, stone: 4 }, every: 10, uses: { remedy: 1, oil: 1 }, makes: 'care', note: 'Remedies and oil heal the hurt and the sick. The valley is happier for it.' },
    keep:       { name: 'Keep',           size: 2, role: 'guard', cost: { wood: 4, stone: 4 }, keep: true, note: 'The town watch: guards on the wall and at the gate. The valley feels safer.' },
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
  var UPGRADE = { coins2: 10, coins3: 20, mult2: 1, mult3: 1.5, speed2: 1.5, speed3: 2, fromLevel: 4, hp: 60, storeGain: 8 };   // stage 2: 50% faster; stage 3: a second worker, 100% more (300% in all); upgrades open from the fourth level (index 3); hit points per cell

  // Game in the woods: each kind, its meat per animal, and how long a hunter takes to catch one.
  // Fish: each fish gives fishMeat, and a fishing spot (a pond) refills slowly.
  var GAME = { rabbit: { meat: 2, weight: 3 }, deer: { meat: 6, weight: 1 } };
  var WILD = { cap: 6, refill: 30, fishCap: 10, fishRefill: 20, fishMeat: 2, pondStart: 6 };

  var WORK = {
    year: 180,                     // a year is one day: 165 seconds of sun, then the night (below)
    nightLength: 15, nightSpeed: 4, // the last 15 seconds of each day: people sleep at home and the world runs four times faster
    laborShare: 0.05,              // no more than a quarter of the adults carry and build at once (the rest work their trades)
    postAfter: 120,               // a vacancy open this long goes on the job board (seconds)
    carryMult: 1,                  // labourers carry this many times the usual load (set in the Settings drawer)
    caravanUnits: 100,             // a market's caravan takes up to this many surplus units, and brings up to this many of what is short
    caravanEvery: 180,             // and it comes once a year (one 180-second day)
    childWork: 6,                  // children can work from this age, at 25% speed, growing to 100% by 12 (they go to school until then)
    childStart: 0.25, childFull: 12,
    adultAge: 16,                  // children grow up at this age and may move out
    hungry: 180,                   // seconds without a meal before a person is hungry (people eat every three minutes)
    hungryMax: 360,                // the most a person can stay full for: variety stretches it up to here
    varietyBonus: 60,              // each different kind of food eaten in the last hungryMax seconds adds this much (after the first)
    treePhases: 3, treeWood: 4, treeEvery: 6,
    rockPhases: 2, rockStone: 5, rockEvery: 5,
    train: 240, expertBonus: 0.5,  // seconds on a job to become an expert; an expert makes 150% of the output per input
    schoolBonus: 1.5,              // training speed where a school stands
    courierBonus: 1.25, masonBonus: 1.5,   // couriers walk 25% faster on carries; masons build 50% faster
    walk: 0.6, walkWoods: 2, walkTurn: 0.5,      // a step is walk seconds; a tree cell costs two steps; each turn costs half a step, so straight lines are quickest
    buffer: 8, carry: 4,                         // seconds a cell; a workplace keeps eight of its output (and eight of each input); items a carrier takes in one trip for supplies, meals and runs
    minorRadius: 6, minorKeep: 3, prospectEvery: 5, orePhases: 6,   // a minor keeps three ore outcrops within six cells; ore takes four digs
    carryOut: 2, carryIn: 4,                     // output moves carry 2 (specialists +1, experts +2, a cart doubles); input runs carry 4
    farmAct: 2, sprout: 8, grow: 16, rest: 10, plotYield: 3,   // a ripe plot is a harvest of three grain   // farm: one action (plant or harvest) and the plant's stages
    birthEvery: 60, birthChance: 0.35,           // a couple may have a child this often
    immigrantEvery: 90, immigrantChance: 0.3,    // a family from the road may move into a home with room
    // Old age: the chance a person dies in a year, at each age (log-linear between points). Nobody dies before 50.
    deathCurve: [[50, 0.002], [60, 0.01], [70, 0.05], [80, 0.15], [90, 0.35], [100, 1]],
    labourBase: 4,                               // a site needs labourBase + 2 x size x size seconds of building
    costMult: 3,                                 // scales every building cost. The game starts at 3 (the settings slider)
    // Farm harvest: how many plots a farmer brings in per season, by expertise tier.
    farmTiers: { novice: 8, specialist: 12, expert: 16 }
  };

  // Tier 2 and tier 3 buildings. Chapters 2 and 3 open them by level; a valley of enough people opens them too (UNLOCK).
  var TIER2 = ['brewery', 'smithy', 'charcoal', 'mine', 'mason', 'forge', 'sty', 'coop', 'herbs', 'apiary', 'school', 'counting', 'bar', 'butcher', 'chandlery'];
  var TIER3 = ['cart', 'market', 'hospital', 'keep', 'oilpress', 'brassworks', 'runetower', 'trading'];
  var UNLOCK = { tier2: 100, tier3: 200 };   // people in the valley: tier 2 buildings and upgrade stage 2 at 100; tier 3 buildings and stage 3 at 200
  var LEVELS = [
    { id: '1-1', ch: 1, lv: 1, title: 'A roof', par: 180, trees: 12, rocks: 4,
      start: { wood: 60, stone: 30, grain: 80, bread: 20, meat: 30 }, startBuildings: [], allow: ['house', 'forester', 'mason', 'hunting', 'shack', 'farm', 'fishery'],
      story: 'The first family asks for a roof. Place a house on a green square, and the valley will send its builders.',
      done: 'A roof over the first family.',
      goals: [{ t: 'built', b: 'house', n: 1, text: 'Build 1 house' }] },
    { id: '1-2', ch: 1, lv: 2, title: 'Two homes', par: 300, trees: 12, rocks: 4,
      start: { wood: 24, stone: 8, grain: 40, bread: 10, meat: 10 }, startBuildings: ['farm', 'hunting', 'fishery'], allow: ['house', 'shack', 'farm', 'hunting', 'fishery'],
      story: 'A second family is on the road. Two houses, and room for four people.',
      done: 'Two homes, and four neighbours.',
      goals: [{ t: 'built', b: 'house', n: 2, text: 'Build 2 houses' }, { t: 'res', n: 4, text: '4 residents' }] },
    { id: '1-3', ch: 1, lv: 3, title: 'Wood for the walls', par: 420, trees: 15, rocks: 4,
      start: { wood: 12, stone: 4, grain: 40, bread: 10, meat: 10 }, startBuildings: ['farm', 'hunting', 'fishery'], allow: ['house', 'shack', 'farm', 'hunting', 'fishery'],
      story: 'The trees and the quarry work all day. Keep the wood and stone coming in for the walls.',
      done: 'Plenty of wood and stone for the walls.',
      goals: [{ t: 'made', item: 'wood', n: 12, text: 'Chop 12 wood' }, { t: 'made', item: 'stone', n: 6, text: 'Quarry 6 stone' }] },

    { id: '2-1', ch: 2, lv: 1, title: 'The barn', par: 300, trees: 12, rocks: 4,
      start: { wood: 24, stone: 12 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store', 'fishery', 'pasture', 'cheesemaker', 'hunting'],
      story: 'Grain needs a barn. Build one, and let the grain come in.',
      done: 'The barn is full of grain.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'Build a barn' }, { t: 'made', item: 'grain', n: 6, text: 'Make 6 grain' }] },
    { id: '2-2', ch: 2, lv: 2, title: 'Flour', par: 420, trees: 12, rocks: 4,
      start: { wood: 24, stone: 16 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store', 'fishery', 'pasture', 'cheesemaker', 'hunting'],
      story: 'The mill grinds two grain into one flour. The barn needs to keep up.',
      done: 'Flour for the bakers.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'mill', n: 1, text: 'Build a mill' }, { t: 'made', item: 'flour', n: 6, text: 'Make 6 flour' }] },
    { id: '2-3', ch: 2, lv: 3, title: 'Bread for everyone', par: 600, trees: 12, rocks: 4,
      start: { wood: 28, stone: 30, grain: 40, bread: 10, meat: 10 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store', 'fishery', 'pasture', 'cheesemaker', 'hunting'],
      story: 'The bakery turns flour into bread. Six loaves for the valley.',
      done: 'Six loaves, warm from the oven.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'mill', n: 1, text: 'A mill' }, { t: 'built', b: 'bakery', n: 1, text: 'Build a bakery' }, { t: 'made', item: 'bread', n: 6, text: 'Bake 6 bread' }] },

    { id: '3-1', ch: 3, lv: 1, title: 'Planks', par: 300, trees: 15, rocks: 4,
      start: { wood: 28, stone: 12 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'shack', 'cottage', 'manor', 'tailor', 'apothecary'],
      story: 'Good planks come from the sawmill. Build one and make eight.',
      done: 'Eight planks, stacked and dry.',
      goals: [{ t: 'built', b: 'sawmill', n: 1, text: 'Build a sawmill' }, { t: 'made', item: 'planks', n: 8, text: 'Make 8 planks' }] },
    { id: '3-2', ch: 3, lv: 2, title: 'The town plan', par: 480, trees: 15, rocks: 4,
      start: { wood: 32, stone: 16 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'shack', 'cottage', 'manor', 'tailor', 'apothecary'],
      story: 'The valley needs a plan: houses, a barn, a mill, a bakery and a sawmill, with people to live in them.',
      done: 'A real town, with its work in place.',
      goals: [{ t: 'built', b: 'house', n: 3, text: '3 houses' }, { t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'mill', n: 1, text: 'A mill' }, { t: 'built', b: 'bakery', n: 1, text: 'A bakery' }, { t: 'built', b: 'sawmill', n: 1, text: 'A sawmill' }, { t: 'res', n: 6, text: '6 residents' }] },
    { id: '3-3', ch: 3, lv: 3, title: 'Settled', par: 420, trees: 18, rocks: 4,
      start: { wood: 40, stone: 20, grain: 30, bread: 6, meat: 6 }, startBuildings: ['farm', 'fishery', 'hunting'], allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store', 'fishery', 'pasture', 'cheesemaker', 'hunting', 'shack', 'cottage', 'manor', 'tailor', 'apothecary'],
      story: 'Eight people and their bread. Keep everyone fed for a full minute, and the valley is settled.',
      done: 'The valley is settled, and nobody goes hungry.',
      goals: [{ t: 'built', b: 'house', n: 4, text: '4 houses' }, { t: 'built', b: 'barn', n: 2, text: '2 barns' }, { t: 'built', b: 'mill', n: 1, text: 'A mill' }, { t: 'built', b: 'bakery', n: 1, text: 'A bakery' }, { t: 'res', n: 8, text: '8 residents' }, { t: 'fed', n: 60, text: 'Nobody hungry for 60 s' }] }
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
  var api = { VERSIONS: VERSIONS, TIER1: TIER1, TIER2: TIER2, TIER3: TIER3, UNLOCK: UNLOCK, GAME: GAME, WILD: WILD, UPGRADE: UPGRADE, TAX: TAX, CHAPTERS: CHAPTERS, BUILD: BUILD, CROPS: CROPS, WORK: WORK, LEVELS: LEVELS, levelById: levelById, TRADE_PAIRS: TRADE_PAIRS };
  root.C4DATA = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
