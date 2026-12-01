#!/usr/bin/env node
// Campaign 4 balance check: runs every level with a simple bot that builds what the goals ask for,
// and reports whether each level can be finished, in how long, and against its par time.
// Uses only js/c4-data.js and js/c4-sim.js (no browser).
// Run: node tools/c4_check.js
'use strict';
const path = require('path');
const D = require(path.join(__dirname, '..', 'js', 'c4-data.js'));
const SIM = require(path.join(__dirname, '..', 'js', 'c4-sim.js'));

function planFor(level) {
  // Each 'built' goal asks for buildings; the bot places them in that order.
  const plan = [];
  level.goals.forEach(function (g) {
    if (g.t === 'built') for (let i = 0; i < g.n; i++) plan.push(g.b);
  });
  // Residents and bread need houses and a bakery, so add them when the goals need people fed.
  const wantsPeople = level.goals.some(function (g) { return g.t === 'res' || g.t === 'fed'; });
  if (wantsPeople && !plan.includes('house')) plan.push('house', 'house');
  return plan;
}

// The bot's villagers: free villagers go to a workplace that is still idle, then a tree, then a rock.
function assignAll(S) {
  const free = S.villagers.filter(function (v) { return !v.job; });
  const targets = [];
  S.buildings.forEach(function (b) { if (D.BUILD[b.type].every && !b.worker) targets.push({ kind: 'building', ref: b }); });
  S.trees.forEach(function (t) { if (t.phase > 0 && !t.worker) targets.push({ kind: 'tree', ref: t }); });
  S.rocks.forEach(function (r) { if (r.phase > 0 && !r.worker) targets.push({ kind: 'rock', ref: r }); });
  free.forEach(function (v) {
    const t = targets.shift();
    if (t) SIM.assign(S, v.id, t.kind, t.ref);
  });
}

function run(levelId) {
  const lv = D.levelById(levelId);
  const S = SIM.create(levelId);
  planFor(lv).forEach(function (type) {
    const cell = SIM.nearestFree(S, type);
    if (cell) SIM.place(S, type, cell.cx, cell.cy);
  });
  const dt = 0.1;
  let since = 0;
  while (!S.done && S.t < 1500) {
    if (since <= 0) { assignAll(S); since = 1; }
    SIM.step(S, dt);
    since -= dt;
  }
  return { id: levelId, title: lv.title, done: S.done, t: Math.round(S.t), par: lv.par, stars: S.stars,
    stock: Object.assign({}, S.stock), made: Object.assign({}, S.made), residents: S.villagers.length, buffers: S.buildings.map(function (b) { return b.type + ':' + b.buffer; }) };
}

let failures = 0;
const results = D.LEVELS.map(function (lv) { return run(lv.id); });
if (process.argv.includes('--json')) {
  console.log(JSON.stringify(results));
  process.exit(results.every(function (r) { return r.done; }) ? 0 : 1);
}
D.LEVELS.forEach(function (lv) {
  const r = run(lv.id);
  if (!r.done) failures++;
  const verdict = !r.done ? 'NOT FINISHED' : (r.t <= r.par ? 'within par' : 'over par');
  console.log(r.id.padEnd(5), r.title.padEnd(22), 'time ' + String(r.t).padStart(4) + 's  par ' + String(r.par).padStart(4) +
    's  stars ' + r.stars + '  ' + verdict);
});
console.log(failures ? failures + ' level(s) could not be finished by the bot' : 'every level can be finished by the bot');
process.exitCode = failures ? 1 : 0;
