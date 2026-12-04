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
const POP = 100, HOLD = 300;
// the minimums a balanced valley keeps: wood and stone to build with, planks for the next homes, and food for everyone
const MIN = {
  wood: function (S) { return 30; },
  stone: function (S) { return 30; },
  planks: function (S) { return 10; },
  food: function (S) { return S.villagers.length; }
};
function level(S, k) { return k === 'food' ? FOODS.reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0) : (S.stock[k] || 0); }

function run(maxT, opts) {
  opts = opts || {};
  const S = SIM.create('free');
  const st = SIM.assistStart(S, null);
  const t0 = S.t, trace = [];
  const broke = {};          // seconds each minimum was short, from the first time the village reached 100
  let since = 0, t100 = null, heldFrom = null, done = null, lastSample = 0;
  while (S.t - t0 < maxT && !st.bad && done == null) {
    if (since <= 0) {
      since = 1;
      SIM.assistAct(S, st);
      const people = S.villagers.length;
      if (t100 == null && people >= POP) t100 = Math.round(S.t - t0);
      if (t100 != null) {
        const short = Object.keys(MIN).filter(function (k) { return level(S, k) < MIN[k](S); });
        short.forEach(function (k) { broke[k] = (broke[k] || 0) + 1; });
        if (people < POP) short.push('people');
        if (short.length) heldFrom = null; else if (heldFrom == null) heldFrom = S.t;
        if (heldFrom != null && S.t - heldFrom >= HOLD) done = Math.round(S.t - t0);
      }
      if (opts.trace && S.t - lastSample >= 120) {
        lastSample = S.t;
        const c = {}; S.buildings.forEach(function (b) { c[b.type] = (c[b.type] || 0) + 1; });
        trace.push({ t: Math.round(S.t - t0), people: people, wood: Math.round(S.stock.wood || 0), stone: Math.round(S.stock.stone || 0), planks: Math.round(S.stock.planks || 0),
          food: Math.round(level(S, 'food')), coins: Math.round(S.stock.coins || 0), market: c.market || 0, houses: (c.house || 0) + (c.shack || 0) + (c.cottage || 0) + (c.manor || 0) });
      }
    }
    SIM.step(S, H.DT);
    since -= H.DT;
  }
  const c = {}; S.buildings.forEach(function (b) { c[b.type] = (c[b.type] || 0) + 1; });
  return { t100: t100, balancedAt: done, seconds: Math.round(S.t - t0), people: S.villagers.length, short: broke, markets: c.market || 0,
    caravans: (S.caravans || []).length, coins: Math.round(S.stock.coins || 0), buildings: c, error: st.bad || null, trace: trace };
}
module.exports = { run: run, POP: POP, HOLD: HOLD };
if (require.main === module) {
  const maxT = Number(process.argv.slice(2).filter(function (a) { return a[0] !== '-'; })[0]) || 5400;
  const r = run(maxT, { trace: process.argv.includes('--trace') });
  if (process.argv.includes('--json')) { process.stdout.write(JSON.stringify(r) + '\n'); return; }
  const m = function (s) { return s == null ? 'not reached' : Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); };
  console.log('100 people at ' + m(r.t100) + '; balanced for five minutes by ' + m(r.balancedAt) + ' (ran ' + m(r.seconds) + ', ' + r.people + ' people)');
  console.log('seconds short after 100: ' + JSON.stringify(r.short) + '; markets ' + r.markets + ', caravans ' + r.caravans + ', coins ' + r.coins);
  console.log('buildings ' + JSON.stringify(r.buildings));
  r.trace.forEach(function (x) { console.log(JSON.stringify(x)); });
}
