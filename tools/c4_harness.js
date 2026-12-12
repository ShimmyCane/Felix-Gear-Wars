// Campaign 4 harness: the one place the Node tools load the rules and set a sub-level up the way the page does.
// Used by c4_assist_check.js, c4_assist_diag.js, c4_replay.js and c4_free_check.js, so they cannot drift apart
// (each used to have its own copy of the level setup).
//
//   const H = require('./c4_harness.js');
//   const run = H.runAssist('2-2', { noPlan: false, trace: 60 });   // run.S, run.st, run.result
//
// Rules stay in js/c4-sim.js and js/c4-data.js; this file only starts levels, steps them and reports.
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');

// the page loads the valleys and saved layouts (js/c4-worlds.js) before the sim; Node does the same
new Function('root', fs.readFileSync(path.join(ROOT, 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const D = require(path.join(ROOT, 'js', 'c4-data.js'));
// C4_TUNE (JSON) replaces some of the assist's balancing weights (D.ASSIST.tune) and C4_RATIO the resource-hut table (D.ASSIST.ratio),
// before the rules load: this is how tools/c4_tune.js tries other values. Not set: the data file's own values.
if (process.env.C4_TUNE) Object.assign(D.ASSIST.tune, JSON.parse(process.env.C4_TUNE));
if (process.env.C4_RATIO) Object.assign(D.ASSIST.ratio, JSON.parse(process.env.C4_RATIO));
const SIM = require(path.join(ROOT, 'js', 'c4-sim.js'));
const W = globalThis.C4WORLDS || {};
const plans = W.plans || {};
const layouts = W.layouts || {};

const EMPTY_PLAN = SIM.ASSIST_EMPTY_PLAN;   // the same empty plan the page's assist uses
const DT = 0.1;          // the sim step, as on the page
const ACT_EVERY = 1;     // the assist and the autoplay decide once a game second

function level(id) {
  const lv = D.levelById(id);
  if (!lv) throw new Error('no level ' + id + ' (levels look like 2-2)');
  return lv;
}

// The time a run may take before it counts as not finished: three times par, between 15 and 40 minutes.
function limitFor(lv) { return Math.min(2400, Math.max(900, 3 * lv.par)); }

// The starting valley of a sub-level: its saved layout (the end of the optimiser's run of the level before),
// or its own fresh start. The level's buildings are added to what the valley already allowed.
function startState(id) {
  const lv = level(id);
  const d = layouts[id] ? JSON.parse(JSON.stringify(layouts[id])) : SIM.serialize(SIM.create(id));
  d.level = id; d.done = false; d.stars = 0; d.levelStart = d.t;
  d.allowed = (d.allowed || []).concat(lv.allow).filter(function (t, i, a) { return a.indexOf(t) === i; });
  return SIM.deserialize(d);
}

function unmetGoals(S) { return S.level.goals.filter(function (g, i) { return !S.goalsDone[i]; }).map(function (g) { return g.text; }); }
function stuckSites(S) { return S.sites.filter(function (x) { return x.labour < x.need && x.crew === 0; }).map(function (x) { return x.type; }); }
// Watches the sites, two ways: how long each one has had all its materials but no crew (the "sites waiting for
// labour" stall in the assist brief), and how long each one has waited for its materials. They are different
// problems: the first is people, the second is stock or carrying.
function ready(s) { return Object.keys(s.cost).every(function (k) { return (s.got[k] || 0) >= s.cost[k]; }); }
function siteWatch() {
  const crewSince = new Map(), stockSince = new Map();
  let crew = { type: null, seconds: 0 }, stock = { type: null, seconds: 0, items: [] };
  const track = function (map, s, on, t) { if (!on) { map.delete(s); return 0; } if (!map.has(s)) map.set(s, t); return t - map.get(s); };
  return {
    tick: function (S) {
      const live = new Set(S.sites);
      [crewSince, stockSince].forEach(function (m) { m.forEach(function (_, s) { if (!live.has(s)) m.delete(s); }); });
      S.sites.forEach(function (s) {
        const r = ready(s);
        const wc = track(crewSince, s, r && s.labour < s.need && s.crew === 0, S.t);
        if (wc > crew.seconds) crew = { type: s.type, seconds: Math.round(wc) };
        const ws = track(stockSince, s, !r, S.t);
        if (ws > stock.seconds) stock = { type: s.type, seconds: Math.round(ws), items: Object.keys(s.cost).filter(function (k) { return (s.got[k] || 0) < s.cost[k]; }) };
      });
    },
    crew: function () { return crew; },
    stock: function () { return stock; }
  };
}

// Runs the AI assist on one sub-level with no player.
// opts: noPlan (ignore the saved plan), maxT (seconds), trace (seconds between samples, 0 for none),
//       until(S, st) (stop early when it returns true)
function runAssist(id, opts) {
  opts = opts || {};
  const lv = level(id);
  const t0 = Date.now();
  const S = startState(id);
  const hasPlan = !!plans[id] && !opts.noPlan;
  const st = SIM.assistStart(S, hasPlan ? plans[id] : null);   // null: the sim's empty plan, a fresh copy
  const start = S.t, maxT = opts.maxT || limitFor(lv);
  const stalls = [], trace = [], sites = siteWatch();
  let since = 0, wasStalled = false, nextSample = 0;
  while (!S.done && S.t - start < maxT && !st.bad) {
    if (since <= 0) {
      since = ACT_EVERY;
      SIM.assistAct(S, st);
      sites.tick(S);
      if (st.stalled && !wasStalled) stalls.push({ at: Math.round(S.t - start), unmet: unmetGoals(S) });
      wasStalled = !!st.stalled;
      if (opts.trace && S.t - start >= nextSample) { nextSample += opts.trace; trace.push(sample(S, start)); }
      if (opts.until && opts.until(S, st)) break;
    }
    SIM.step(S, DT);
    since -= DT;
  }
  const result = {
    id: id, title: lv.title, par: lv.par, done: S.done, time: S.done ? Math.round((S.t - start) * 10) / 10 : null,
    stars: S.stars, people: S.villagers.length, bad: st.bad || null, hasPlan: hasPlan,
    stalledAt: stalls.length ? stalls[0].at : null, stalls: stalls, unmet: unmetGoals(S), stuckSites: stuckSites(S),
    longestSiteWait: sites.crew(), longestStockWait: sites.stock(), violations: S.violations || 0, ms: Date.now() - t0
  };
  if (opts.trace) result.trace = trace;
  return { S: S, st: st, start: start, result: result };
}

// Plays a saved plan (the optimiser's genome) with the plain autoplay, as tools/c4_replay.js checks.
function runPlan(id, plan, maxT) {
  const lv = level(id);
  const S = startState(id);
  const start = S.t;
  const st = SIM.autoplayStart(plan);
  let since = 0;
  while (!S.done && S.t - start < (maxT || 1500) && !st.bad) {
    if (since <= 0) { since = ACT_EVERY; SIM.autoplayAct(S, plan, st); }
    SIM.step(S, DT);
    since -= DT;
  }
  return { S: S, st: st, start: start, lv: lv };
}

// One line of the trace: goals, people, the main stock and the open sites.
function sample(S, start) {
  const pick = ['wood', 'planks', 'stone', 'grain', 'flour', 'bread', 'meat', 'milk', 'cheese', 'ore', 'charcoal', 'tools', 'cloth', 'clothing'];
  const stock = {};
  pick.forEach(function (k) { if (S.stock[k]) stock[k] = Math.round(S.stock[k]); });
  return { t: Math.round(S.t - start), goals: S.level.goals.map(function (g, i) { return S.goalsDone[i] ? 1 : 0; }).join(''),
    people: S.villagers.length, free: S.villagers.filter(function (v) { return !v.job && v.age >= D.WORK.adultAge; }).length,
    stock: stock, sites: S.sites.map(function (x) { return x.type + (x.crew ? '' : '!'); }) };
}

// The ids of the campaign levels a check covers by default: chapters 1 to 3, no free play.
function defaultIds(maxCh) {
  return D.LEVELS.filter(function (l) { return l.ch <= (maxCh || 3) && !l.free; }).map(function (l) { return l.id; });
}

module.exports = { ROOT: ROOT, D: D, SIM: SIM, plans: plans, layouts: layouts, EMPTY_PLAN: EMPTY_PLAN, DT: DT,
  level: level, limitFor: limitFor, startState: startState, runAssist: runAssist, runPlan: runPlan,
  unmetGoals: unmetGoals, stuckSites: stuckSites, defaultIds: defaultIds, sample: sample };
