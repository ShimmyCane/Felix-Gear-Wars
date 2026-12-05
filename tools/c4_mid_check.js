#!/usr/bin/env node
// Campaign 4 free play: the assist taking over a valley mid game. A random, mostly unoptimised player builds until the valley has
// START people (30), then the assist is turned on (its brain assesses the valley and sets a strategy), and the run goes on to POP (100).
// Every other new build waits for a check-in, which this test answers yes at once (a player who approves). Measured from the moment
// the assist is turned on: seconds to POP, the level density when POP is first reached, manors, and the check-ins.
// Run: node tools/c4_mid_check.js [seeds=4] [--json]
// Env: C4_POP (100), C4_START (30), C4_MAX (seconds allowed after the assist is on, 6000), C4_TUNE and C4_RATIO as in the other tools.
'use strict';
const H = require('./c4_harness.js');
const D = H.D, SIM = H.SIM, DT = H.DT;
const POP = Number(process.env.C4_POP) || 100, START = Number(process.env.C4_START) || 30, MAX = Number(process.env.C4_MAX) || 6000;
const RANDOM_MAX = Number(process.env.C4_RANDOM_MAX) || 6000;   // game seconds the random player may take to reach START people
const OPEN_MAX = Number(process.env.C4_OPEN) || 2;   // the random player waits until fewer than this many builds are open (a player finishes one thing before the next)
// what the random player builds: a mix of everything, in no particular order; the cost must be in stock when it tries
const RANDOM_TYPES = ['house', 'house', 'farm', 'forester', 'hunting', 'mason', 'sawmill', 'store', 'barn', 'pasture', 'mill', 'bakery',
  'shack', 'fishery', 'sty', 'brewery', 'bar', 'forester', 'house', 'cheesemaker', 'sheepfold', 'weaver', 'tailor', 'school'];

// a small seeded generator for the random player (the sim has its own stream; this one only decides what the player tries)
function lcg(seed) { let s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

// one random, unoptimised build: a type the valley can afford, on a random free square near the stockpile
// place() gives a reason string when the spot or the building is refused, and nothing (or 'ok') when it is placed
// Two rules kept: the first build of a valley with no forester is a forester (or no wood ever comes in), and a valley short of stone gets a stone mason (or the valleys stall on stone).
function randomBuild(S, rnd) {
  const ok = RANDOM_TYPES.filter(function (t) { return S.allowed.indexOf(t) >= 0; });
  const hasForester = S.buildings.concat(S.sites).some(function (b) { return b.type === 'forester'; });
  const hasMason = S.buildings.concat(S.sites).some(function (b) { return b.type === 'mason'; });
  const needMason = !hasMason && (S.stock.stone || 0) < 6 && ok.indexOf('mason') >= 0;   // stone runs out before the stone runs out: quarry it first
  if (S.sites.filter(function (x) { return !x.upgrade; }).length >= OPEN_MAX) return null;
  for (let tries = 0; tries < 6; tries++) {
    const t = (!hasForester && tries === 0 && ok.indexOf('forester') >= 0) ? 'forester' : (needMason && tries <= 1) ? 'mason' : ok[Math.floor(rnd() * ok.length)];
    const cost = (D.BUILD[t] || {}).cost || {};
    const wood = (S.stock.wood || 0) + 2 * (S.stock.planks || 0);
    const paid = Object.keys(cost).every(function (k) { return k === 'wood' ? wood >= cost[k] : (S.stock[k] || 0) >= cost[k]; });
    if (!paid) continue;
    for (let k = 0; k < 40; k++) {
      const cx = Math.floor(SIM.STOCK.x + (rnd() * 2 - 1) * 14), cy = Math.floor(SIM.STOCK.y + (rnd() * 2 - 1) * 14);
      if (cx < 0 || cy < 0 || cx >= S.N || cy >= S.N) continue;
      const why = SIM.place(S, t, cx, cy);
      if (!why || why === 'ok') return t;
    }
  }
  return null;
}

function run(seed) {
  const wi = (seed - 1) % 6, realRandom = Math.random;
  Math.random = function () { return (wi + 0.5) / 6; };     // the valley: one of the six, pinned
  let S = SIM.create('free');
  Math.random = realRandom;
  const rnd = lcg(seed * 7919 + 17);
  // 1. the random player builds until the valley has START people (at most RANDOM_MAX seconds)
  let randomBuilds = 0, guard = 0;
  while (S.villagers.length < START && S.t < RANDOM_MAX && guard++ < 200000) {
    if (Math.round(S.t * 10) % 200 === 0 && randomBuild(S, rnd)) randomBuilds++;
    SIM.step(S, DT);
  }
  const startT = Math.round(S.t), startPeople = S.villagers.length, startBuildings = S.buildings.length;
  // 2. the assist is turned on: it assesses, sets its strategy, and builds; check-ins are answered yes
  const st = SIM.assistStart(S, null, { checkIn: true });
  const assessment = SIM.assessValley(S);
  const strategy = st.strategy.map(function (x) { return x.type + ' to ' + x.n; });
  const t0 = S.t;
  let checks = 0, t100 = null, dens = null, last = 0;
  while (S.t - t0 < MAX) {
    if (Math.round(S.t * 10) !== last && Math.round(S.t * 10) % 10 === 0) {
      last = Math.round(S.t * 10);
      SIM.assistAct(S, st);
      if (st.waiting) { checks++; SIM.assistApprove(st); }
    }
    if (t100 == null && S.villagers.length >= POP) { t100 = Math.round(S.t - t0); dens = SIM.levelDensity(S); break; }
    SIM.step(S, DT);
  }
  if (!dens) dens = SIM.levelDensity(S);
  const cnt = {};
  S.buildings.forEach(function (b) { cnt[b.type] = (cnt[b.type] || 0) + 1; });
  return {
    seed: seed, world: wi, startT: startT, startPeople: startPeople, startBuildings: startBuildings, randomBuilds: randomBuilds,
    assessment: SIM.summarizeAssessment(assessment), strategy: strategy,
    t100: t100, people: S.villagers.length, seconds: Math.round(S.t - t0), density: dens.density, levels: dens.levels, buildings: dens.buildings,
    manors: dens.manors, checkIns: checks, builds: st.built,
    stock: { wood: Math.round(S.stock.wood || 0), planks: Math.round(S.stock.planks || 0), stone: Math.round(S.stock.stone || 0), coins: Math.round(S.stock.coins || 0) },
    counts: cnt
  };
}

module.exports = { run: run, POP: POP, START: START };
if (require.main === module) {
  // node tools/c4_mid_check.js [seeds=4] [--only=3] [--json]: --only runs one seed (the four tests can run as four processes)
  const only = process.argv.find(function (a) { return a.indexOf('--only=') === 0; });
  const seeds = Number(process.argv.slice(2).filter(function (a) { return a[0] !== '-'; })[0]) || 4;
  const out = [];
  if (only) out.push(run(Number(only.slice(7))));
  else for (let s = 1; s <= seeds; s++) out.push(run(s));
  if (process.argv.includes('--json')) { process.stdout.write(JSON.stringify(out) + '\n'); return; }
  const m = function (s) { return s == null ? 'not reached' : Math.floor(s / 60) + ':' + ('0' + Math.round(s % 60)).slice(-2); };
  out.forEach(function (r) {
    console.log('test ' + r.seed + ' (valley ' + r.world + '): ' + r.startPeople + ' people at ' + m(r.startT) + ' with ' + r.startBuildings + ' buildings (' + r.randomBuilds + ' random placements), assist on');
    console.log('  assessed: ' + r.assessment);
    console.log('  strategy: ' + (r.strategy.join(', ') || 'nothing new'));
    console.log('  ' + POP + ' people ' + (r.t100 == null ? 'not reached in ' + m(r.seconds) + ' (' + r.people + ' people)' : 'after ' + m(r.t100) + ' of assist time') +
      '; density ' + r.density + ' (' + r.levels + ' levels in ' + r.buildings + ' buildings, ' + r.manors + ' manors); check-ins ' + r.checkIns);
  });
  const reached = out.filter(function (r) { return r.t100 != null; });
  const mean = function (a) { return a.length ? a.reduce(function (x, y) { return x + y; }, 0) / a.length : NaN; };
  console.log('summary: ' + reached.length + '/' + out.length + ' reached ' + POP + '; mean seconds ' + Math.round(mean(reached.map(function (r) { return r.t100; }))) +
    '; mean density ' + mean(out.map(function (r) { return r.density; })).toFixed(2));
}
