#!/usr/bin/env node
// Campaign 4 free play check: runs the AI assist on the free-play valley for a set time (no goals, so no
// finish) and prints what the valley looks like at the end: people, buildings, stock, stalls and idle time.
// Run: node tools/c4_free_check.js [seconds=1800] [valley id=free]
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
new Function('root', fs.readFileSync(path.join(ROOT, 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const D = require(path.join(ROOT, 'js', 'c4-data.js'));
const SIM = require(path.join(ROOT, 'js', 'c4-sim.js'));
const secs = Number(process.argv[2] || 1800), id = process.argv[3] || 'free';
const lv = D.levelById(id);
const S = SIM.create(id);
const st = SIM.assistStart(S, { order: [], gate: 2, prio: [], treesFirst: false, autoHouse: false, spare: 1 });
const samples = [];
let since = 0, t0 = S.t, lastSample = 0, idleSince = null, idleFor = 0, pausedNow = 0, stallEvents = 0;
while (S.t - t0 < secs && !st.bad) {
  if (since <= 0) {
    since = 1;
    const before = st.log.length;
    SIM.assistAct(S, st);
    if (st.log.slice(before).some(function (e) { return /stalled/.test(e.text); })) stallEvents++;
    const idle = S.sites.length === 0 && !st.urgent && st.queue.length === 0;
    if (idle) { if (idleSince == null) idleSince = S.t; } else if (idleSince != null) { idleFor += S.t - idleSince; idleSince = null; }
  }
  if (S.t - lastSample >= 300) {
    lastSample = S.t;
    const c = {};
    S.buildings.forEach(function (b) { c[b.type] = (c[b.type] || 0) + 1; });
    samples.push({ t: Math.round(S.t - t0), people: S.villagers.length, adults: S.villagers.filter(function (v) { return v.age >= D.WORK.adultAge; }).length,
      free: S.villagers.filter(function (v) { return !v.job && v.age >= D.WORK.adultAge; }).length,
      food: ['bread', 'meat', 'cheese', 'eggs', 'sausages', 'fancybread', 'corn'].reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0),
      wood: S.stock.wood, planks: S.stock.planks, stone: S.stock.stone, sites: S.sites.length, buildings: S.buildings.length });
  }
  SIM.step(S, 0.1);
  since -= 0.1;
}
if (idleSince != null) idleFor += S.t - idleSince;
pausedNow = S.buildings.filter(function (b) { return b.paused; }).length;
const counts = {};
S.buildings.forEach(function (b) { counts[b.type] = (counts[b.type] || 0) + 1; });
const stuck = S.sites.filter(function (x) { return x.labour < x.need && x.crew === 0; }).map(function (x) { return x.type; });
process.stdout.write(JSON.stringify({ valley: id, title: lv.title, seconds: secs, error: st.bad, people: S.villagers.length,
  buildings: counts, stock: Object.fromEntries(Object.entries(S.stock).filter(function (e) { return e[1] > 0; })),
  sites: S.sites.length, stuckSites: stuck, paused: pausedNow, stallEvents: stallEvents, idleSeconds: Math.round(idleFor), samples: samples }) + '\n');
