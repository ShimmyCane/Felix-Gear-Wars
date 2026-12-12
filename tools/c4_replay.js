#!/usr/bin/env node
// Campaign 4 replay: plays each sub-level's saved plan (js/c4-worlds.js: C4WORLDS.plans) from its
// starting world (C4WORLDS.layouts for a sub-level with a saved layout; 1-1 starts from its own valley).
// It prints one JSON object per level. tools/c4_replay.py runs this and checks the runs match.
// Run: node tools/c4_replay.js [level ...]     (no level: every level with a plan)
'use strict';
const H = require('./c4_harness.js');
const ids = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(H.plans);
const MAX_T = 1500;

function replay(id) {
  const plan = H.plans[id];
  if (!H.D.levelById(id) || !plan) return { id: id, error: 'no plan' };
  const r = H.runPlan(id, plan, MAX_T), S = r.S, st = r.st, start = r.start, lv = r.lv;
  return {
    id: id, title: lv.title, par: lv.par, done: S.done, time: S.done ? Math.round((S.t - start) * 10) / 10 : null,
    stars: S.stars, people: S.villagers.length, bad: st.bad, log: st.log.map(function (e) { return [Math.round((e.t - start) * 10) / 10, e.text]; })
  };
}

process.stdout.write(JSON.stringify(ids.map(replay)) + '\n');
