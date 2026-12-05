#!/usr/bin/env node
// Campaign 4 free play (chapter 7) population race: how fast the AI assist reaches 100 people, and keeps the valley balanced.
// Balanced = every minimum below holds at once, for HOLD seconds in a row, counted from when it first holds at 100 people or more.
// Prints the time to 100, the time the five minutes of balance are complete, and what broke the balance on the way.
// Run: node tools/c4_pop_check.js [maxSeconds=5400] [--json] [--trace]
// Weights from the environment as in the other tools (C4_TUNE, C4_RATIO); see tools/c4_tune.js.
'use strict';
const H = require('./c4_harness.js');
const D = H.D, SIM = H.SIM;
const FOODS = ['bread', 'meat', 'cheese', 'eggs', 'sausages', 'fancybread', 'corn', 'grain'];
const POP = Number(process.env.C4_POP) || 100, HOLD = 300;   // the population to reach: 100 for chapter 7's first race, 200 for the 100 to 200 race (C4_POP)
// the minimums a balanced valley keeps: wood and stone to build with, planks for the next homes, and food for everyone
const MIN = {
  wood: function (S) { return 30; },
  stone: function (S) { return 30; },
  planks: function (S) { return 10; },
  food: function (S) { return S.villagers.length; }
};
// Balance health, 0 to 1 for each resource: how well the stock sits between "enough" and "far too much". Below its target a resource is
// short (health = stock over target); up to SPREAD times the target is healthy (1); more than that is hoarding, which is waste
// (health falls as SPREAD times target over the stock). The score is the mean of the five, as a percentage.
const TARGET = {
  wood: function (n) { return 30 + 0.5 * n; }, stone: function (n) { return 30 + 0.3 * n; }, planks: function (n) { return 10 + 0.2 * n; },
  food: function (n) { return 1.5 * n; }, home: function (n) { return n; }
};
const SPREAD = 6;
function healthOf(v, target) {
  const r = v / Math.max(1, target);
  return r < 1 ? Math.max(0, r) : r <= SPREAD ? 1 : Math.max(0, SPREAD / r);
}
function health(S) {
  const n = S.villagers.length, h = {};
  ['wood', 'stone', 'planks', 'food'].forEach(function (k) { h[k] = healthOf(level(S, k), TARGET[k](n)); });
  // homes: room for everyone now and the next few
  const room = S.buildings.filter(function (b) { return def(b.type).home; }).reduce(function (m, b) { return m + SIM.homeAdults(b) + SIM.homeKids(b); }, 0);
  h.home = healthOf(room, n + 4);
  const vals = Object.keys(h).map(function (k) { return h[k]; });
  h.score = Math.round(100 * vals.reduce(function (a, b) { return a + b; }, 0) / vals.length);
  return h;
}
function def(t) { return D.BUILD[t]; }
function level(S, k) { return k === 'food' ? FOODS.reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0) : (S.stock[k] || 0); }

function run(maxT, opts) {
  let nb = -1; const firsts = {};
  opts = opts || {};
  // free play picks one of its valleys at random: pin it (C4_WORLD, 0 to 5) so runs can be compared, and so a run can be played again
  const wi = Number(process.env.C4_WORLD) || 0, realRandom = Math.random;
  Math.random = function () { return (wi % 6 + 0.5) / 6; };
  let S = SIM.create('free');
  Math.random = realRandom;
  // C4_SEED: start this many seconds later, which gives the run another random stream (the births, who moves in, the weather of luck)
  if (Number(process.env.C4_SEED)) { const d = SIM.serialize(S); d.t = S.t + Number(process.env.C4_SEED); S = SIM.deserialize(d); }
  const st = SIM.assistStart(S, null);
  const t0 = S.t, trace = [];
  const broke = {};          // seconds each minimum was short, from the first time the village reached 100
  let since = 0, t100 = null, heldFrom = null, done = null, lastSample = 0, dens100 = null;
  while (S.t - t0 < maxT && !st.bad && done == null) {
    if (since <= 0) {
      since = 1;
      SIM.assistAct(S, st);
      const people = S.villagers.length;
      if (S.buildings.length !== nb) { nb = S.buildings.length; const cc = {}; S.buildings.forEach(function (b) { cc[b.type] = (cc[b.type] || 0) + 1; }); Object.keys(cc).forEach(function (k) { (firsts[k] = firsts[k] || [])[cc[k] - 1] == null && (firsts[k][cc[k] - 1] = { t: Math.round(S.t - t0), people: people }); }); }
      if (t100 == null && people >= POP) { t100 = Math.round(S.t - t0); dens100 = SIM.levelDensity(S); }   // the level density when the valley first has POP people
      if (t100 != null) {
        const short = Object.keys(MIN).filter(function (k) { return level(S, k) < MIN[k](S); });
        short.forEach(function (k) { broke[k] = (broke[k] || 0) + 1; });
        if (people < POP) short.push('people');
        if (short.length) heldFrom = null; else if (heldFrom == null) heldFrom = S.t;
        if (heldFrom != null && S.t - heldFrom >= HOLD) done = Math.round(S.t - t0);
      }
      if (opts.trace && S.t - lastSample >= (opts.every || 120)) {
        lastSample = S.t;
        const c = {}; S.buildings.forEach(function (b) { c[b.type] = (c[b.type] || 0) + 1; });
        const hl = health(S);
        trace.push({ t: Math.round(S.t - t0), score: hl.score, health: { wood: hl.wood, stone: hl.stone, planks: hl.planks, food: hl.food, home: hl.home }, people: people, wood: Math.round(S.stock.wood || 0), stone: Math.round(S.stock.stone || 0), planks: Math.round(S.stock.planks || 0),
          food: Math.round(level(S, 'food')), coins: Math.round(S.stock.coins || 0), market: c.market || 0, houses: (c.house || 0) + (c.shack || 0) + (c.cottage || 0) + (c.manor || 0),
          huts: (c.forester || 0) + (c.mason || 0) + (c.hunting || 0) + (c.fishery || 0), free: S.villagers.filter(function (v) { return !v.job && v.age >= D.WORK.adultAge; }).length });
      }
    }
    SIM.step(S, H.DT);
    since -= H.DT;
  }
  const c = {}; S.buildings.forEach(function (b) { c[b.type] = (c[b.type] || 0) + 1; });
  const sc = trace.map(function (x) { return x.score; }), after = trace.filter(function (x) { return t100 != null && x.t >= t100; }).map(function (x) { return x.score; });
  const avg = function (a) { return a.length ? Math.round(a.reduce(function (x, y) { return x + y; }, 0) / a.length) : null; };
  return { world: wi % 6, avgScore: avg(sc), scoreAfter100: avg(after), t100: t100, balancedAt: done, seconds: Math.round(S.t - t0), people: S.villagers.length, short: broke, markets: c.market || 0,
    caravans: (S.caravans || []).length, coins: Math.round(S.stock.coins || 0), buildings: c, error: st.bad || null, firsts: firsts, trace: trace,
    density100: dens100 ? dens100.density : null, levels100: dens100 ? dens100.levels : null, manors100: dens100 ? dens100.manors : null, buildings100: dens100 ? dens100.buildings : null };
}
module.exports = { run: run, POP: POP, HOLD: HOLD };
if (require.main === module) {
  const maxT = Number(process.argv.slice(2).filter(function (a) { return a[0] !== '-'; })[0]) || 5400;
  const r = run(maxT, { trace: process.argv.includes('--trace'), every: Number(process.env.C4_EVERY) || 120 });
  if (process.argv.includes('--json')) { process.stdout.write(JSON.stringify(r) + '\n'); return; }
  const m = function (s) { return s == null ? 'not reached' : Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); };
  console.log('100 people at ' + m(r.t100) + '; balanced for five minutes by ' + m(r.balancedAt) + ' (ran ' + m(r.seconds) + ', ' + r.people + ' people)');
  console.log('seconds short after 100: ' + JSON.stringify(r.short) + '; markets ' + r.markets + ', caravans ' + r.caravans + ', coins ' + r.coins);
  console.log('buildings ' + JSON.stringify(r.buildings));
  r.trace.forEach(function (x) { console.log(JSON.stringify(x)); });
}
