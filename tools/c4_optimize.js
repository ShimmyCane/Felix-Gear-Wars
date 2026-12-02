#!/usr/bin/env node
// Campaign 4 build optimiser for chapter 1 (sub-levels 1-1, 1-2, 1-3). It searches for the quickest way to
// meet each sub-level's goals: which building to place next, when to place it (how many sites may be open
// at once), where its villagers go (the order of workplaces, and trees or rocks first), and whether the
// valley adds homes on its own. Every run is the same simulation the page uses (js/c4-sim.js).
//
// The sub-levels run in a chain, as in the game: 1-1 starts from its own valley, and each later sub-level
// starts from the saved end of the one before (the same as a valley that carries on).
//
// Run:  node tools/c4_optimize.js                 search, print the best build for each sub-level
//       node tools/c4_optimize.js --write         also write the saved layouts into js/c4-worlds.js (layouts for 1-2 and 1-3)
//       node tools/c4_optimize.js --seed 7        a different search seed (the simulation itself is deterministic)
//       node tools/c4_optimize.js --budget 300    evaluations per restart and sub-level (default 250)
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
const argv = process.argv.slice(2);
const arg = (name, dflt) => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : dflt; };
const WRITE = argv.includes('--write');
const BUDGET = Number(arg('--budget', 250));
let seed = Number(arg('--seed', 1)) >>> 0;

// The page loads the valleys (js/c4-worlds.js) before the sim; node does the same so 1-1 is the same valley.
const worldsSrc = fs.readFileSync(path.join(ROOT, 'js', 'c4-worlds.js'), 'utf8');
new Function('root', worldsSrc)(globalThis);
const D = require(path.join(ROOT, 'js', 'c4-data.js'));
const SIM = require(path.join(ROOT, 'js', 'c4-sim.js'));

function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
function pick(a) { return a[Math.floor(rnd() * a.length)]; }
function shuffle(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

const WORKPLACES = ['farm', 'barn', 'mill', 'bakery', 'sawmill', 'pasture', 'cheesemaker', 'sty', 'fishery', 'hunting', 'mine', 'mason', 'forester', 'brewery', 'herbs', 'apiary', 'coop', 'sheepfold', 'weaver', 'tailor'];
// buildings the search may add beyond a level's goals (the ones a valley of chapter 1 can use)
const POOL = ['house', 'shack', 'farm', 'hunting', 'fishery', 'forester', 'mason', 'barn', 'mill', 'bakery', 'sawmill', 'store'];

// --- the same staffing the balance bot uses, with the workplace order as a parameter --------------
function staff(S, g) {
  const short = S.sites.some(function (site) {
    return Object.keys(site.cost).some(function (item) { return S.stock[item] < site.cost[item] - site.got[item] - site.claimed[item]; });
  });
  if (S.sites.length && !short) return;
  const free = S.villagers.filter(function (v) { return !v.job && v.age >= D.WORK.adultAge; });
  const targets = [];
  const keep = g.spare;   // this many free adults stay free to carry, whatever is waiting for a worker
  const addBuildings = function () {
    S.buildings.slice().sort(function (x, y) {
      const rx = g.prio.indexOf(x.type) < 0 ? 99 : g.prio.indexOf(x.type), ry = g.prio.indexOf(y.type) < 0 ? 99 : g.prio.indexOf(y.type);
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
  if (short || g.treesFirst) { addWork(); addBuildings(); } else { addBuildings(); addWork(); }
  free.slice(keep).forEach(function (v) {
    const t = targets.shift();
    if (t) SIM.assign(S, v.id, t.kind, t.ref);
  });
}

// --- one run: a genome played on a starting valley -----------------------------------------------
// genome: order (building types, placed in turn), gate (sites open at once), prio (workplace staffing
// order), treesFirst (people on trees before workplaces), autoHouse (add a home when workplaces wait).
function play(startDoc, levelId, g, maxT, log) {
  const lv = D.levelById(levelId);
  const d = JSON.parse(JSON.stringify(startDoc));
  d.level = levelId; d.done = false; d.stars = 0; d.levelStart = d.t;
  d.allowed = (d.allowed || []).concat(lv.allow).filter(function (t, i, a) { return a.indexOf(t) === i; });
  const S = SIM.deserialize(d);
  const start = S.t;
  const queue = g.order.slice();
  const lastJob = {};
  let since = 0, bad = false;
  const note = function (text) { if (log) log.push({ t: Math.round((S.t - start) * 10) / 10, text: text }); };
  while (!S.done && S.t - start < maxT && !bad) {
    if (since <= 0) {
      since = 1;
      if (queue.length && S.sites.length < g.gate) {
        const type = queue[0];
        const c = SIM.nearestFree(S, type);
        if (!c) { if (process.env.C4_OPT_DEBUG) console.error('no room for', type, 'at t', S.t); bad = true; break; }   // no room for a building the plan needs: the plan fails
        const why = SIM.place(S, type, c.cx, c.cy);
        if (why !== 'ok') { if (process.env.C4_OPT_DEBUG) console.error('refused', type, why, 'at t', S.t); bad = true; break; }   // the game refused the place: the plan fails
        queue.shift(); note('place ' + type + ' at ' + c.cx + ',' + c.cy);
      }
      if (g.autoHouse && !queue.length) {
        const empty = S.buildings.filter(function (b) { const x = D.BUILD[b.type]; return (x.every || x.farm) && !b.worker; }).length;
        const free = S.villagers.filter(function (v) { return !v.job && !v.task && v.age >= D.WORK.adultAge; }).length;
        const homing = S.sites.some(function (x) { return x.type === 'house'; });
        if (empty > free && !homing && S.buildings.some(function (b) { return b.type === 'townhall'; }) && S.stock.wood >= 10 && S.stock.stone >= 6) {
          const c = SIM.nearestFree(S, 'house');
          if (c) { SIM.place(S, 'house', c.cx, c.cy); note('place house (auto) at ' + c.cx + ',' + c.cy); }
        }
      }
      staff(S, g);
      if (log) S.villagers.forEach(function (v) {
        // a note only when a person takes a new kind of job (not every second for the same tree)
        const key = v.job ? (v.job.kind === 'building' ? v.job.ref.type : v.job.kind) : null;
        if (key && key !== lastJob[v.id]) note('villager ' + v.id + ' (age ' + Math.floor(v.age) + ') to ' + key);
        lastJob[v.id] = key;
      });
    }
    SIM.step(S, 0.1);
    since -= 0.1;
  }
  if (process.env.C4_OPT_DEBUG && !S.done && !bad) console.error('timeout', levelId, 'goals', JSON.stringify(S.goalsDone), 'wood', S.stock.wood, 'stone', S.stock.stone, 'grain', S.stock.grain, 'flour', S.stock.flour, 'bread', S.stock.bread, 'sites', JSON.stringify(S.sites.map(function (x) { return [x.type, x.got.wood, x.got.stone, x.labour, x.need]; })), 'buildings', JSON.stringify(S.buildings.map(function (b) { return [b.type, !!b.worker, b.buffer]; })));
  if (process.env.C4_OPT_MAP && !S.done && !bad) { for (let y = 0; y < S.N; y++) { let row = ''; for (let x = 0; x < S.N; x++) { const o = S.occ[x + ',' + y]; const st = (x === SIM.STOCK.x && y === SIM.STOCK.y); row += st ? 'S' : !o ? '.' : o.kind === 'building' ? o.ref.type[0].toUpperCase() : o.kind === 'site' ? 's' : o.kind === 'tree' ? 't' : o.kind === 'rock' ? 'r' : o.kind === 'water' ? '~' : o.kind === 'river' ? '=' : '?'; } console.error('ROW' + String(y).padStart(3) + ' ' + row); } }
  if (bad) return { ok: false, S: S, time: Infinity, score: 1e6 };
  const time = S.done ? Math.round((S.t - start) * 10) / 10 : Infinity;
  // a plan that does not finish scores by how much of its goals it met: the search can still tell better from worse
  let short = 0;
  if (!S.done) S.level.goals.forEach(function (g) { const p = SIM.goalProgress(S, g); short += (p.need - p.have) / p.need; });
  const score = S.done ? time : 2 * maxT + 100 * short;
  return { ok: S.done, S: S, time: time, score: score, stars: S.stars };
}

// --- the search -----------------------------------------------------------------------------------
function goalTypes(lv) {
  const need = [];
  lv.goals.forEach(function (g) { if (g.t === 'built') for (let i = 0; i < g.n; i++) need.push(g.b); });
  return need;
}
function startGenome(lv) {
  // the order the goals ask for, with the farm first when the chain needs grain (the balance bot's order)
  const need = goalTypes(lv);
  const order = need.slice();
  // a goal that makes grain, flour or bread needs a farm (the same rule the balance bot uses)
  const grainGoal = lv.goals.some(function (g) { return (g.t === 'made' || g.t === 'stock') && (g.item === 'grain' || g.item === 'flour' || g.item === 'bread'); });
  if (grainGoal && lv.allow.includes('farm')) order.unshift('farm');
  if (lv.goals.some(function (g) { return g.t === 'res'; }) && !order.includes('house')) order.push('house');
  return { order: order, gate: 2, prio: WORKPLACES.slice(), treesFirst: false, autoHouse: true, spare: 1 };
}
function mutate(g, lv) {
  const h = { order: g.order.slice(), gate: g.gate, prio: g.prio.slice(), treesFirst: g.treesFirst, autoHouse: g.autoHouse, spare: g.spare };
  const pool = POOL.filter(function (t) { return lv.allow.includes(t); });
  const r = rnd();
  if (r < 0.25 && h.order.length > 1) { const i = Math.floor(rnd() * h.order.length), j = Math.floor(rnd() * h.order.length); const t = h.order[i]; h.order[i] = h.order[j]; h.order[j] = t; }
  else if (r < 0.45 && pool.length) { h.order.splice(Math.floor(rnd() * (h.order.length + 1)), 0, pick(pool)); }
  else if (r < 0.55 && h.order.length > 1) { h.order.splice(Math.floor(rnd() * h.order.length), 1); }
  else if (r < 0.7) { h.gate = 1 + Math.floor(rnd() * 4); }
  else if (r < 0.85) { const i = Math.floor(rnd() * h.prio.length), j = Math.floor(rnd() * h.prio.length); const t = h.prio[i]; h.prio[i] = h.prio[j]; h.prio[j] = t; }
  else if (r < 0.93) { h.treesFirst = !h.treesFirst; }
  else if (r < 0.97) { h.autoHouse = !h.autoHouse; }
  else { h.spare = Math.floor(rnd() * 4); }
  return h;
}
function search(startDoc, lv) {
  const maxT = Math.max(600, lv.par * 2);
  let best = null, evals = 0;
  const score = function (g) { evals++; const r = play(startDoc, lv.id, g, maxT); return { g: g, time: r.score, ok: r.ok }; };
  const starts = [startGenome(lv)];
  for (let i = 0; i < 2; i++) starts.push(Object.assign({}, startGenome(lv), { prio: shuffle(WORKPLACES), treesFirst: rnd() < 0.5, gate: 1 + Math.floor(rnd() * 3), spare: Math.floor(rnd() * 4) }));
  for (const s of starts) {
    let cur = score(s);
    for (let k = 0; k < BUDGET; k++) {
      const cand = score(mutate(cur.g, lv));
      if (cand.time <= cur.time) cur = cand;                  // accept ties: it drifts along plateaus
    }
    if (!best || cur.time < best.time) best = cur;
  }
  return { best: best, evals: evals, maxT: maxT };
}

// --- chain the sub-levels -------------------------------------------------------------------------
function worldDoc(levelId) {
  const layouts = (globalThis.C4WORLDS && globalThis.C4WORLDS.layouts) || {};
  if (layouts[levelId]) return layouts[levelId];
  return SIM.serialize(SIM.create(levelId));
}
const CHAIN = ['1-1', '1-2', '1-3'];
const results = [];
let startDoc = worldDoc('1-1');
const layoutsOut = {};
for (const id of CHAIN) {
  const lv = D.levelById(id);
  const res = search(startDoc, lv);
  const log = [];
  const again = play(startDoc, id, res.best.g, res.maxT, log);   // the same plan run again: the page is deterministic
  if (!again.ok) throw new Error('no plan finishes ' + id + ': the search ended at score ' + res.best.time + '; try a bigger --budget or another --seed');
  if (again.time !== res.best.time && res.best.ok) throw new Error('non-deterministic run for ' + id + ': ' + res.best.time + ' vs ' + again.time);
  // save the state at the end of the best run: the next sub-level starts from it
  const end = SIM.serialize(again.S);
  results.push({ id: id, title: lv.title, par: lv.par, time: res.best.time, stars: again.stars, genome: res.best.g, log: log, evals: res.evals, people: again.S.villagers.length, start: Object.assign({}, startDoc.stock) });
  // the next sub-level starts from this end state, with the next level's own growth
  const next = CHAIN[CHAIN.indexOf(id) + 1];
  if (next) {
    // the saved layout keeps the map, buildings and people; the stock is the next sub-level's own start
    const S = SIM.deserialize(JSON.parse(JSON.stringify(end)));
    SIM.nextLevel(S, next);
    const nl = D.levelById(next);
    S.stock = {};
    SIM.RES.forEach(function (k) { S.stock[k] = nl.start[k] || 0; });
    startDoc = SIM.serialize(S);
    layoutsOut[next] = startDoc;
  }
}

for (const r of results) {
  console.log(r.id + ' ' + r.title + '  best ' + r.time + 's  par ' + r.par + 's  stars ' + r.stars + '  people ' + r.people + '  (' + r.evals + ' runs)');
  console.log('  starts with: ' + Object.keys(r.start).filter(function (k) { return r.start[k]; }).map(function (k) { return k + ' ' + r.start[k]; }).join(', '));
  console.log('  gate ' + r.genome.gate + ' (sites open at once), trees first ' + r.genome.treesFirst + ', auto house ' + r.genome.autoHouse + ', free adults kept to carry ' + r.genome.spare);
  r.log.forEach(function (e) { console.log('    ' + e.t + 's  ' + e.text); });
}
if (WRITE) {
  // Writes the layouts into js/c4-worlds.js as C4WORLDS.layouts (overwriting that key only).
  const file = path.join(ROOT, 'js', 'c4-worlds.js');
  const src = fs.readFileSync(file, 'utf8').replace(/  root\.C4WORLDS\.layouts = [\s\S]*?;\n/, '');
  const body = JSON.stringify(layoutsOut);
  const block = '  root.C4WORLDS.layouts = ' + body + ';\n';
  const cut = src.lastIndexOf('})(typeof globalThis');
  fs.writeFileSync(file, src.slice(0, cut) + block + src.slice(cut));
  console.log('wrote layouts for ' + Object.keys(layoutsOut).join(', ') + ' to js/c4-worlds.js');
}
