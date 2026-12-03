#!/usr/bin/env node
// Campaign 4 balance check: runs every level with a simple bot that builds what the goals ask for and
// staffs the workplaces, trees and rocks. The dispatcher does the hauling, building and feeding itself.
// Reports whether each level can be finished, in how long, against its par, and whether any rule was broken.
// Uses only js/c4-data.js and js/c4-sim.js (no browser).
// Run: node tools/c4_check.js            (text table)
//      node tools/c4_check.js --json     (one JSON array, for the Python tests)
//      node tools/c4_check.js --cost-mult 5   (every building costs five times as much)
'use strict';
const path = require('path');
// the page loads the valleys and saved layouts (js/c4-worlds.js) before the sim; node does the same
new Function('root', require('fs').readFileSync(path.join(__dirname, '..', 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const D = require(path.join(__dirname, '..', 'js', 'c4-data.js'));
const SIM = require(path.join(__dirname, '..', 'js', 'c4-sim.js'));

const argv = process.argv.slice(2);
const mi = argv.indexOf('--cost-mult');
if (mi >= 0) D.WORK.costMult = Number(argv[mi + 1]) || 1;

function planFor(level) {
  // Each 'built' goal asks for buildings. Residents and food need houses, so add them when the goals need people.
  const plan = [];
  level.goals.forEach(function (g) {
    if (g.t === 'built') for (let i = 0; i < g.n; i++) plan.push(g.b);
  });
  const wantsPeople = level.goals.some(function (g) { return g.t === 'res' || g.t === 'fed'; });
  if (wantsPeople && !plan.includes('house')) plan.push('house', 'house');
  // a level that feeds everyone needs more people, so more homes (each brings its own people)
  if (level.goals.some(function (g) { return g.t === 'fed'; })) plan.push('house', 'house', 'house');
  // grain comes from a farm (barns turn grain into feed), so a level that makes grain or flour gets a farm
  const needsGrain = level.goals.some(function (g) { return (g.t === 'made' || g.t === 'stock') && (g.item === 'grain' || g.item === 'flour'); }) ||
    plan.some(function (t) { return ['barn', 'mill', 'brewery', 'sty', 'tailor'].includes(t); });
  if (needsGrain && level.allow.includes('farm')) plan.unshift('farm');
  // the advanced buildings are built of planks: a level that builds them gets a sawmill
  if (plan.some(function (t) { return D.TIER2.includes(t) || D.TIER3.includes(t); }) && level.allow.includes('sawmill')) plan.unshift('sawmill');
  // where the level allows a market, it has one: the bank buys what runs short and sells the surplus
  if (level.allow.includes('market') && level.goals.some(function (g) { return g.t === 'made'; })) plan.push('market');
  // A level that asks for everyone fed gets a fishery (meat is the second food), a second bakery and a store.
  if (level.goals.some(function (g) { return g.t === 'fed'; })) {
    if (level.allow.includes('fishery')) plan.push('fishery');
    if (level.allow.includes('bakery')) plan.push('bakery');   // a second bakery keeps the bread coming
    if (level.allow.includes('store')) plan.push('store');     // a second stockpile, near the workplaces
  }
  return plan;
}

// Staff the workplaces first, then trees, then rocks. Only adults with no job are asked.
function staffAll(S) {
  // While the sites have the stock they need, the dispatcher has the people; while they are short,
  // the bot puts people on trees and rocks so the stock comes back.
  const short = S.sites.some(function (site) {
    return Object.keys(site.cost).some(function (item) {
      return S.stock[item] < site.cost[item] - site.got[item] - site.claimed[item];
    });
  });
  if (S.sites.length && !short) return;
  const free = S.villagers.filter(function (v) { return !v.job && v.age >= D.WORK.adultAge; });
  // When a site is short of stock, the trees and rocks come first; otherwise the workplaces do.
  const targets = [];
  // Workplaces in the order the bread needs them: the farm, the mill and the bakery before the rest.
  const order = ['farm', 'bakery', 'mill', 'barn', 'brewery', 'sawmill', 'cheesemaker', 'pasture', 'sty', 'fishery', 'hunting'];
  const addBuildings = function () {
    S.buildings.slice().sort(function (x, y) {
      const rx = order.indexOf(x.type) < 0 ? 99 : order.indexOf(x.type), ry = order.indexOf(y.type) < 0 ? 99 : order.indexOf(y.type);
      return rx - ry;
    }).forEach(function (b) {
      const d = D.BUILD[b.type];
      if ((d.every || d.farm) && !b.worker) targets.push({ kind: 'building', ref: b });
    });
  };
  const addWork = function () {
    S.trees.forEach(function (t) { if (t.phase > 0 && !t.worker) targets.push({ kind: 'tree', ref: t }); });
    S.rocks.forEach(function (r) { if (r.phase > 0 && !r.worker) targets.push({ kind: 'rock', ref: r }); });
  };
  // A goal that still needs wood or stone also puts people on the trees and rocks first.
  const wantsWork = S.level.goals.some(function (g) { return g.t === 'made' && (g.item === 'wood' || g.item === 'stone') && (S.made[g.item] || 0) < g.n; });
  if (short || wantsWork) { addWork(); addBuildings(); } else { addBuildings(); addWork(); }
  // One adult stays free to carry: the dispatcher needs a carrier on duty.
  const producing = S.buildings.some(function (b) { const d = D.BUILD[b.type]; return d.every || d.farm; });
  const makers = S.buildings.filter(function (b) { const d = D.BUILD[b.type]; return d.every || d.farm; }).length;
  // With only a few hands, nobody is kept spare: the dispatcher pulls a worker onto a carry when one is waiting.
  const spare = producing && free.length >= 5 ? 1 : 0;
  free.slice(spare).forEach(function (v) {
    const t = targets.shift();
    if (t) SIM.assign(S, v.id, t.kind, t.ref);
  });
}

// Find a free square for a building, nearest the stockpile first (so the bot's layout is simple to read).
function spot(S, type) {
  // A store goes next to the mill (where the grain is carried to), other buildings nearest the stockpile.
  if (type !== 'store') return SIM.nearestFree(S, type);
  const mill = S.buildings.find(function (b) { return b.type === 'mill'; }) || S.buildings[0];
  if (!mill) return SIM.nearestFree(S, type);
  let best = null, bd = 1e9;
  for (let x = 0; x < SIM.N; x++) for (let y = 0; y < SIM.N; y++) {
    if (SIM.canPlace(S, type, x, y)) continue;                 // only a place the game would allow
    const d = Math.abs(x - mill.cx) + Math.abs(y - mill.cy);
    if (d < bd) { bd = d; best = { cx: x, cy: y }; }
  }
  return best || SIM.nearestFree(S, type);
}

// The valley carries on from the level before, as in the game: a level that follows a finished one starts in its world.
let carried = null;
function run(levelId) {
  const lv = D.levelById(levelId);
  let S;
  if (carried && carried.done && carried.level.id !== levelId) {
    const prevId = carried.level.id;
    const idx = D.LEVELS.map(function (l) { return l.id; }).indexOf(prevId);
    if (D.LEVELS[idx + 1] && D.LEVELS[idx + 1].id === levelId) { S = carried; SIM.nextLevel(S, levelId); }
  }
  if (!S) S = SIM.create(levelId);
  // place only what this valley does not have yet: the buildings the level asks for, less those already standing
  const have = {};
  S.buildings.forEach(function (b) { have[b.type] = (have[b.type] || 0) + 1; });
  const plan = planFor(lv).filter(function (type) { if (have[type]) { have[type]--; return false; } return true; });
  plan.forEach(function (type) {
    const cell = spot(S, type);
    if (cell) SIM.place(S, type, cell.cx, cell.cy);
  });
  const dt = 0.1;
  const start = S.t;                                // this level's clock (a carried valley has been running)
  let since = 0;
  while (!S.done && S.t - start < 1500) {
    if (since <= 0) {
      staffAll(S); since = 1;
      // the valley needs more people when its workplaces are empty and nobody is free: the bot builds a home for them
      const empty = S.buildings.filter(function (b) { const d = D.BUILD[b.type]; return (d.every || d.farm) && !b.worker; }).length;
      const free = S.villagers.filter(function (v) { return !v.job && !v.task && v.age >= D.WORK.adultAge; }).length;
      const homing = S.sites.some(function (x) { return x.type === 'house'; });
      if (empty > free && !homing && S.buildings.some(function (b) { return b.type === 'townhall'; })) {
        const c = SIM.nearestFree(S, 'house');
        if (c && S.stock.wood >= 10 && S.stock.stone >= 6) SIM.place(S, 'house', c.cx, c.cy);
      }
    }
    SIM.step(S, dt);
    if (process.env.C4_GOALS && S.goalsDone) { const k = S.goalsDone.join(','); if (k !== (S._gk || '')) { S._gk = k; console.error(levelId, 't', Math.round(S.t - start), 'goals', k); } }
    since -= dt;
  }
  const census = SIM.census(S);
  if (!S.done && process.env.C4_DEBUG) {
    // print why a level stalls: goals, stock, sites, buildings and people
    console.error(levelId, 'goals', JSON.stringify(S.goalsDone), 'stock', JSON.stringify(S.stock));
    console.error('  sites', JSON.stringify(S.sites.map(function (s) { return [s.type, s.got, s.claimed, s.labour, s.need, s.crew]; })));
    console.error('  buildings', JSON.stringify(S.buildings.map(function (b) { return [b.type, b.worker, b.buffer, b.haulers, b.runners]; })));
    console.error('  census', JSON.stringify(census), 'log tail', JSON.stringify(S.log.slice(-4)));
  }
  carried = S;
  return { id: levelId, title: lv.title, done: S.done, t: Math.round(S.t - start), par: lv.par, stars: S.stars,
    stock: Object.assign({}, S.stock), made: Object.assign({}, S.made), people: census.people,
    adults: census.adults, kids: census.kids, violations: S.violations, lastViolation: S.lastViolation };
}

// Levels the designers have not yet balanced: reported, but they do not fail the check (see the research notes).
const KNOWN_OPEN = [];
const results = D.LEVELS.filter(function (lv) { return !lv.free; }).map(function (lv) { return run(lv.id); });   // free play has no end
if (argv.includes('--json')) {
  console.log(JSON.stringify(results));
  process.exitCode = results.every(function (r) { return (r.done || KNOWN_OPEN.includes(r.id)) && r.violations === 0; }) ? 0 : 1;
} else {
  let failures = 0;
  results.forEach(function (r) {
    const open = KNOWN_OPEN.includes(r.id);
    if (!r.done && !open) failures++;
    const verdict = !r.done ? (open ? 'NOT FINISHED (known open)' : 'NOT FINISHED') : (r.t <= r.par ? 'within par' : 'over par');
    console.log(r.id.padEnd(5), r.title.padEnd(22), 'time ' + String(r.t).padStart(4) + 's  par ' + String(r.par).padStart(4) +
      's  stars ' + r.stars + '  people ' + r.people + '  ' + verdict + (r.violations ? '  RULES BROKEN: ' + r.lastViolation : ''));
  });
  console.log(failures ? failures + ' level(s) could not be finished by the bot' : 'every level but the known open ones can be finished by the bot');
  process.exitCode = failures ? 1 : 0;
}
