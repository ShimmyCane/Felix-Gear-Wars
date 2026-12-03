#!/usr/bin/env node
// Campaign 4 assist check: runs the AI assist on each sub-level with no player, from the level's saved
// layout (or its own start when it has none). A level with no saved plan starts with an empty plan, so the
// assist has to work out the objectives itself. Prints one JSON array; tools/c4_assist_check.py makes the table.
// Run: node tools/c4_assist_check.js [levelId ...]        (default: chapters 1 to 3)
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
new Function('root', fs.readFileSync(path.join(ROOT, 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const D = require(path.join(ROOT, 'js', 'c4-data.js'));
const SIM = require(path.join(ROOT, 'js', 'c4-sim.js'));
const plans = (globalThis.C4WORLDS && globalThis.C4WORLDS.plans) || {};
const layouts = (globalThis.C4WORLDS && globalThis.C4WORLDS.layouts) || {};
const EMPTY = { order: [], gate: 2, prio: [], treesFirst: false, autoHouse: false, spare: 1 };
const NO_PLAN = process.argv.includes('--no-plan');   // ignore the saved plans: the assist works from the objectives alone
const args = process.argv.slice(2).filter(function (a) { return a !== '--no-plan'; });
const ids = args.length ? args
  : D.LEVELS.filter(function (l) { return l.ch <= 3 && !l.free; }).map(function (l) { return l.id; });

function check(id) {
  const lv = D.levelById(id);
  const d = layouts[id] ? JSON.parse(JSON.stringify(layouts[id])) : SIM.serialize(SIM.create(id));
  d.level = id; d.done = false; d.stars = 0; d.levelStart = d.t;
  d.allowed = (d.allowed || []).concat(lv.allow).filter(function (t, i, a) { return a.indexOf(t) === i; });
  const S = SIM.deserialize(d);
  const plan = (!NO_PLAN && plans[id]) || EMPTY;
  const st = SIM.assistStart(S, plan);
  const start = S.t, maxT = Math.min(2400, Math.max(900, 3 * lv.par));
  let since = 0, stallAt = null;
  while (!S.done && S.t - start < maxT && !st.bad) {
    if (since <= 0) { since = 1; SIM.assistAct(S, st); if (st.stalled && stallAt == null) stallAt = Math.round(S.t - start); }
    SIM.step(S, 0.1);
    since -= 0.1;
  }
  const unmet = lv.goals.filter(function (g, i) { return !S.goalsDone[i]; }).map(function (g) { return g.text; });
  const stuck = S.sites.filter(function (x) { return x.labour < x.need && x.crew === 0; }).map(function (x) { return x.type; });
  return {
    id: id, title: lv.title, par: lv.par, done: S.done, time: S.done ? Math.round((S.t - start) * 10) / 10 : null,
    stars: S.stars, people: S.villagers.length, bad: st.bad, stalledAt: stallAt, unmet: unmet, stuckSites: stuck,
    hasPlan: !!plans[id] && !NO_PLAN
  };
}

process.stdout.write(JSON.stringify(ids.map(check)) + '\n');
