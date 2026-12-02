#!/usr/bin/env node
// Campaign 4 replay: plays each sub-level's saved plan (js/c4-worlds.js: C4WORLDS.plans) from its
// starting world (C4WORLDS.layouts for a sub-level with a saved layout; 1-1 starts from its own valley).
// It prints one JSON object per level. tools/c4_replay.py runs this and checks the runs match.
// Run: node tools/c4_replay.js [level ...]     (no level: every level with a plan)
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
new Function('root', fs.readFileSync(path.join(ROOT, 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const D = require(path.join(ROOT, 'js', 'c4-data.js'));
const SIM = require(path.join(ROOT, 'js', 'c4-sim.js'));

const plans = (globalThis.C4WORLDS && globalThis.C4WORLDS.plans) || {};
const layouts = (globalThis.C4WORLDS && globalThis.C4WORLDS.layouts) || {};
const ids = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(plans);
const MAX_T = 1500;

function startOf(id) {
  if (layouts[id]) return JSON.parse(JSON.stringify(layouts[id]));
  return SIM.serialize(SIM.create(id));
}

function replay(id) {
  const lv = D.levelById(id);
  const plan = plans[id];
  if (!lv || !plan) return { id: id, error: 'no plan' };
  const d = startOf(id);
  d.level = id; d.done = false; d.stars = 0; d.levelStart = d.t;
  d.allowed = (d.allowed || []).concat(lv.allow).filter(function (t, i, a) { return a.indexOf(t) === i; });
  const S = SIM.deserialize(d);
  const start = S.t;
  const st = SIM.autoplayStart(plan);
  let since = 0;
  while (!S.done && S.t - start < MAX_T && !st.bad) {
    if (since <= 0) { since = 1; SIM.autoplayAct(S, plan, st); }
    SIM.step(S, 0.1);
    since -= 0.1;
  }
  return {
    id: id, title: lv.title, par: lv.par, done: S.done, time: S.done ? Math.round((S.t - start) * 10) / 10 : null,
    stars: S.stars, people: S.villagers.length, bad: st.bad, log: st.log.map(function (e) { return [Math.round((e.t - start) * 10) / 10, e.text]; })
  };
}

process.stdout.write(JSON.stringify(ids.map(replay)) + '\n');
