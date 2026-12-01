// Campaign 4: The Settled Valley. The levels, their goals and the buildings. Data only (no DOM).
// The rules that use these numbers are in js/c4-sim.js. Par is the time (seconds) for three stars.
(function (root) {
  'use strict';

  var CHAPTERS = [
    { n: 1, title: 'First Houses', blurb: 'A roof, a farm, and the wood and stone for the walls.' },
    { n: 2, title: 'Bread and Trade', blurb: 'A barn for the grain, a mill for the flour, and a bakery for the bread.' },
    { n: 3, title: 'The Valley Settled', blurb: 'Planks from the sawmill, a whole town, and everyone fed.' }
  ];

  // size: the footprint in cells (houses are 1x1; the workplaces are 2x2).
  // every: seconds per item while a worker is on it. uses: what it takes in. makes: what it puts in its buffer.
  var BUILD = {
    house:   { name: 'House',   size: 1, cost: { wood: 3, stone: 1 }, residents: 2, note: 'Two families move in.' },
    farm:    { name: 'Farm',    size: 2, cost: { wood: 3, stone: 1 }, every: 3, makes: 'grain', note: 'A farmer grows grain.' },
    store:   { name: 'Store',   size: 2, cost: { wood: 3 }, store: true, note: 'A second stockpile. Carriers bring the stock here.' },
    barn:    { name: 'Barn',    size: 2, cost: { wood: 4 }, every: 2.5, makes: 'grain', note: 'Makes grain.' },
    mill:    { name: 'Mill',    size: 2, cost: { wood: 2, stone: 3 }, every: 3, uses: { grain: 2 }, makes: 'flour', note: 'Two grain make one flour.' },
    bakery:  { name: 'Bakery',  size: 2, cost: { wood: 3, stone: 2 }, every: 3, uses: { flour: 1 }, makes: 'bread', note: 'Flour makes bread.' },
    sawmill: { name: 'Sawmill', size: 2, cost: { wood: 3, stone: 2 }, every: 4, uses: { wood: 2 }, makes: 'planks', note: 'Two logs make a plank.' }
  };

  // The valley's own work, which needs no building. A tree has phases (a trunk is cut, then the next, then it is down).
  // walk: seconds per cell for a worker. buffer: how much a workplace keeps before a hauler takes it away.
  var WORK = {
    treePhases: 3, treeWood: 4, treeEvery: 6,
    rockPhases: 2, rockStone: 3, rockEvery: 5,
    eatEvery: 15, eatPer: 3,
    walk: 0.6, buildTime: 4, buffer: 3
  };

  var LEVELS = [
    { id: '1-1', ch: 1, lv: 1, title: 'A roof', par: 120, trees: 4, rocks: 2,
      start: { wood: 10, stone: 4 }, allow: ['house', 'farm'],
      story: 'The first family asks for a roof. Place a house on a green square, and the valley will send its builders.',
      done: 'A roof over the first family.',
      goals: [{ t: 'built', b: 'house', n: 1, text: 'Build 1 house' }] },
    { id: '1-2', ch: 1, lv: 2, title: 'Two homes', par: 200, trees: 4, rocks: 2,
      start: { wood: 12, stone: 4 }, allow: ['house', 'farm'],
      story: 'A second family is on the road. Two houses, and room for four people.',
      done: 'Two homes, and four neighbours.',
      goals: [{ t: 'built', b: 'house', n: 2, text: 'Build 2 houses' }, { t: 'res', n: 4, text: '4 residents' }] },
    { id: '1-3', ch: 1, lv: 3, title: 'Wood for the walls', par: 240, trees: 5, rocks: 2,
      start: { wood: 6, stone: 2 }, allow: ['house', 'farm'],
      story: 'The trees and the quarry work all day. Keep the wood and stone coming in for the walls.',
      done: 'Plenty of wood and stone for the walls.',
      goals: [{ t: 'made', item: 'wood', n: 12, text: 'Chop 12 wood' }, { t: 'made', item: 'stone', n: 6, text: 'Quarry 6 stone' }] },

    { id: '2-1', ch: 2, lv: 1, title: 'The barn', par: 240, trees: 4, rocks: 2,
      start: { wood: 12, stone: 6 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store'],
      story: 'Grain needs a barn. Build one, and let the grain come in.',
      done: 'The barn is full of grain.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'Build a barn' }, { t: 'made', item: 'grain', n: 6, text: 'Make 6 grain' }] },
    { id: '2-2', ch: 2, lv: 2, title: 'Flour', par: 300, trees: 4, rocks: 2,
      start: { wood: 12, stone: 8 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store'],
      story: 'The mill grinds two grain into one flour. The barn needs to keep up.',
      done: 'Flour for the bakers.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'mill', n: 1, text: 'Build a mill' }, { t: 'made', item: 'flour', n: 6, text: 'Make 6 flour' }] },
    { id: '2-3', ch: 2, lv: 3, title: 'Bread for everyone', par: 320, trees: 4, rocks: 2,
      start: { wood: 14, stone: 8 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'store'],
      story: 'The bakery turns flour into bread. Six loaves for the valley.',
      done: 'Six loaves, warm from the oven.',
      goals: [{ t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'mill', n: 1, text: 'A mill' }, { t: 'built', b: 'bakery', n: 1, text: 'Build a bakery' }, { t: 'made', item: 'bread', n: 6, text: 'Bake 6 bread' }] },

    { id: '3-1', ch: 3, lv: 1, title: 'Planks', par: 300, trees: 5, rocks: 2,
      start: { wood: 14, stone: 6 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store'],
      story: 'Good planks come from the sawmill. Build one and make eight.',
      done: 'Eight planks, stacked and dry.',
      goals: [{ t: 'built', b: 'sawmill', n: 1, text: 'Build a sawmill' }, { t: 'made', item: 'planks', n: 8, text: 'Make 8 planks' }] },
    { id: '3-2', ch: 3, lv: 2, title: 'The town plan', par: 420, trees: 5, rocks: 2,
      start: { wood: 16, stone: 8 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store'],
      story: 'The valley needs a plan: houses, a barn, a mill, a bakery and a sawmill, with people to live in them.',
      done: 'A real town, with its work in place.',
      goals: [{ t: 'built', b: 'house', n: 3, text: '3 houses' }, { t: 'built', b: 'barn', n: 1, text: 'A barn' }, { t: 'built', b: 'mill', n: 1, text: 'A mill' }, { t: 'built', b: 'bakery', n: 1, text: 'A bakery' }, { t: 'built', b: 'sawmill', n: 1, text: 'A sawmill' }, { t: 'res', n: 6, text: '6 residents' }] },
    { id: '3-3', ch: 3, lv: 3, title: 'Settled', par: 480, trees: 6, rocks: 2,
      start: { wood: 18, stone: 10 }, allow: ['house', 'farm', 'barn', 'mill', 'bakery', 'sawmill', 'store'],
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

  var api = { CHAPTERS: CHAPTERS, BUILD: BUILD, WORK: WORK, LEVELS: LEVELS, levelById: levelById };
  root.C4DATA = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
