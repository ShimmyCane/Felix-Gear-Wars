#!/usr/bin/env node
// Campaign 4 assist tuner: searches for better balancing weights (D.ASSIST.tune and the resource-hut table D.ASSIST.ratio)
// by playing the real levels. A "policy" here is a small vector of weights: thresholds, caps and how many huts each village size
// gets. The score of a policy is how long the assist takes on each level compared with its par (a level that does not finish
// counts as three pars), averaged over the levels. Search is by coordinate steps: try each weight a little up and down, keep
// what scores better, repeat. It does not change any file in the repo; it prints the best weights and saves them as JSON.
//
//   node tools/c4_tune.js [--levels 4-1,4-2] [--all] [--sweeps 1] [--only idleFrom,hutReach] [--out file.json] [--jobs 4] [--eval file.json]
//   --all     all fifteen campaign levels (default: chapters 4 and 5, plus 3-3 as a check)
//   --eval    just score the weights in a JSON file ({"tune":{...},"ratio":{...}}) and exit
// Keep the output files in the scratchpad, not the repo. One evaluation plays every level once: minutes, not seconds.
'use strict';
const cp = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const H = require('./c4_harness.js');
const CHECK = path.join(__dirname, 'c4_assist_check.js');

const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : (process.argv[i + 1] && process.argv[i + 1][0] !== '-' ? process.argv[i + 1] : true); };
const levels = arg('levels') ? String(arg('levels')).split(',') : process.argv.includes('--all') ? H.defaultIds(5) : ['3-3', '4-1', '4-2', '4-3', '5-1', '5-2', '5-3'];
const jobs = Number(arg('jobs', os.cpus().length)) || 2;
const sweeps = Number(arg('sweeps', 1));
const out = arg('out', null);

// the weights and how far each may move: [min, max, step]
const SPACE = {
  idleFrom: [4, 20, 2], idleSpare: [0, 6, 1], lowStock: [4, 30, 4], sawKeep: [0, 20, 3], labour: [0.05, 0.4, 0.05], carryShare: [0.05, 0.25, 0.05],
  ample: [6, 40, 6], lowMaterial: [5, 40, 5], planksEnough: [20, 100, 15], surplus: [30, 120, 15], surplusLow: [5, 40, 8],
  gatherMax: [1, 5, 1], gatherDone: [10, 50, 10], district: [4, 10, 1], hutReach: [6, 30, 4]
};
// the hut table moves as a whole: a multiplier on the villagers each hut serves (higher: fewer huts)
const RATIO_SCALE = { forester: [0.5, 2, 0.25], mason: [0.5, 2, 0.25] };

function scaled(base, f) { return { steps: base.steps.map(function (s) { return [Math.round(s[0] * f), s[1]]; }), stock: base.stock, comfort: base.comfort }; }
function envOf(p) {
  const ratio = {};
  Object.keys(RATIO_SCALE).forEach(function (t) { ratio[t] = scaled(H.D.ASSIST.ratio[t], p.scale[t]); });
  return { C4_TUNE: JSON.stringify(p.tune), C4_RATIO: JSON.stringify(ratio) };
}
function runLevel(id, p) {
  return new Promise(function (resolve) {
    cp.execFile('node', [CHECK, id], { env: Object.assign({}, process.env, envOf(p)), maxBuffer: 1 << 24 }, function (err, so) {
      try { resolve(JSON.parse(so)[0]); } catch (e) { resolve({ id: id, done: false, time: null, par: H.D.levelById(id).par }); }
    });
  });
}
async function evaluate(p) {
  const rows = [], queue = levels.slice();
  await Promise.all(Array.from({ length: Math.min(jobs, queue.length) }, async function () {
    while (queue.length) { const id = queue.shift(); rows.push(await runLevel(id, p)); }
  }));
  const parts = rows.map(function (r) { return r.done ? Math.min(3, r.time / r.par) : 3; });
  return { score: parts.reduce(function (a, b) { return a + b; }, 0) / parts.length, rows: rows.sort(function (a, b) { return a.id < b.id ? -1 : 1; }) };
}
const show = (e) => e.score.toFixed(3) + '  ' + e.rows.map(function (r) { return r.id + ':' + (r.done ? Math.round(r.time) : 'X'); }).join(' ');
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const round = (v, st) => Math.round(v / st * 1e6) / 1e6 * st;

(async function () {
  let best = { tune: Object.assign({}, H.D.ASSIST.tune), scale: { forester: 1, mason: 1 } };
  if (arg('eval')) {
    const j = JSON.parse(fs.readFileSync(arg('eval'), 'utf8'));
    best = { tune: Object.assign(best.tune, j.tune || {}), scale: Object.assign(best.scale, j.scale || {}) };
    console.log(show(await evaluate(best)));
    return;
  }
  let cur = await evaluate(best);
  console.log('start  ' + show(cur));
  const only = arg('only') ? String(arg('only')).split(',') : null;
  for (let sw = 0; sw < sweeps; sw++) {
    let moved = false;
    const keys = Object.keys(SPACE).concat(Object.keys(RATIO_SCALE).map(function (t) { return 'scale:' + t; })).filter(function (k) { return !only || only.indexOf(k) >= 0; });
    for (const k of keys) {
      const sc = k.indexOf('scale:') === 0, name = sc ? k.slice(6) : k, sp = sc ? RATIO_SCALE[name] : SPACE[name];
      for (const dir of [1, -1]) {
        const cand = { tune: Object.assign({}, best.tune), scale: Object.assign({}, best.scale) };
        const was = sc ? cand.scale[name] : cand.tune[name], now = clamp(round(was + dir * sp[2], sp[2]), sp[0], sp[1]);
        if (now === was) continue;
        if (sc) cand.scale[name] = now; else cand.tune[name] = now;
        const e = await evaluate(cand);
        console.log(k + ' ' + was + '→' + now + '  ' + show(e));
        if (e.score < cur.score - 0.01) { best = cand; cur = e; moved = true; console.log('  kept; best ' + cur.score.toFixed(3)); if (out) fs.writeFileSync(out, JSON.stringify({ score: cur.score, levels: levels, tune: best.tune, scale: best.scale, rows: cur.rows.map(function (r) { return [r.id, r.time]; }) }, null, 1)); break; }
      }
    }
    if (!moved) break;
  }
  console.log('best   ' + show(cur));
  console.log(JSON.stringify({ tune: best.tune, scale: best.scale }));
  if (out) fs.writeFileSync(out, JSON.stringify({ score: cur.score, levels: levels, tune: best.tune, scale: best.scale, rows: cur.rows.map(function (r) { return [r.id, r.time]; }) }, null, 1));
})();
