#!/usr/bin/env node
// Campaign 4 free play population race, several variants at once. Each variant is a small tweak of the assist's weights
// (D.ASSIST.tune, and a scale on the forester and mason tables); each plays the free-play valley in its own process, sampled every
// 30 seconds with a balance score (see tools/c4_pop_check.js). The results are saved as a map: one self-contained page with
// a 3D graph of time, resource and balance health, a heat grid, and the balance score and population of every variant over time.
//
//   node tools/c4_pop_sweep.js [--out planning/campaign4/pop-race.html] [--max 4200] [--jobs 4] [--variants file.json]
//   --variants  a JSON list [{ "name": "...", "tune": {...}, "scale": {"forester": 2} }]; the default list is below
// The map is one HTML file: open it in a browser (no server, no libraries).
'use strict';
const cp = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const H = require('./c4_harness.js');
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const OUT = path.resolve(arg('out', path.join(__dirname, '..', 'planning', 'campaign4', 'pop-race.html')));
const MAXT = Number(arg('max', 4200)), JOBS = Number(arg('jobs', os.cpus().length)) || 2;
const TAG = arg('tag', '');
const POP = Number(arg('pop', 100)) || 100;   // the population the race is run to (C4_POP in the check)
const VARIANTS = arg('variants') ? JSON.parse(fs.readFileSync(arg('variants'), 'utf8')) : [
  { name: 'baseline' },
  { name: 'two at once', tune: { parallel: 2 } },
  { name: 'three at once', tune: { parallel: 3 } },
  { name: 'four at once', tune: { parallel: 4 } },
  { name: 'three at once + slack 4', tune: { parallel: 3, homeSlack: 4 } },
  { name: 'three at once + slack 8', tune: { parallel: 3, homeSlack: 8 } },
  { name: 'three at once + market 100', tune: { parallel: 3, marketAt: 100 } },
  { name: 'four at once + slack 4 + market 100', tune: { parallel: 4, homeSlack: 4, marketAt: 100 } }
];
function envOf(v) {
  const ratio = {};
  Object.keys(v.scale || {}).forEach(function (t) {
    const b = H.D.ASSIST.ratio[t];
    ratio[t] = { steps: b.steps.map(function (s) { return [Math.round(s[0] * v.scale[t]), s[1]]; }), stock: b.stock, comfort: b.comfort };
  });
  return Object.assign({}, process.env, { C4_TUNE: JSON.stringify(v.tune || {}), C4_RATIO: JSON.stringify(ratio), C4_EVERY: '30', C4_SEED: String(v.seed || 0), C4_WORLD: String(v.world || 0), C4_POP: String(POP) });
}
function play(v) {
  return new Promise(function (resolve) {
    cp.execFile('node', [path.join(__dirname, 'c4_pop_check.js'), String(MAXT), '--json', '--trace'], { env: envOf(v), maxBuffer: 1 << 28 }, function (err, so) {
      let r = null; try { r = JSON.parse(so); } catch (e) { r = { error: String(err || 'no output'), trace: [] }; }
      resolve(Object.assign({ name: v.name, tune: v.tune || {}, scale: v.scale || {} }, r));
    });
  });
}
(async function () {
  const queue = VARIANTS.slice(), results = [];
  await Promise.all(Array.from({ length: Math.min(JOBS, queue.length) }, async function () {
    while (queue.length) { const v = queue.shift(); const r = await play(v); results.push(r); console.log(r.name + ': ' + POP + ' at ' + r.t100 + ', balanced by ' + r.balancedAt + ', mean score ' + r.avgScore + ' (' + r.people + ' people, ' + r.markets + ' markets)'); }
  }));
  results.sort(function (a, b) { return VARIANTS.findIndex(function (v) { return v.name === a.name; }) - VARIANTS.findIndex(function (v) { return v.name === b.name; }); });
  // the build order of a run: when each building first appears (firsts, from c4_pop_check --json) and the first time each population
  // milestone is reached in the trace (milestones: 25 to 400 people, every 25 from 25 to 200, then every 50)
  const milestones = function (tr) { const o = {}; [25, 50, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400].forEach(function (m) { const h = (tr || []).find(function (p) { return p.people >= m; }); o[m] = h ? h.t : null; }); return o; };
  const slim = results.map(function (r) { return { name: r.name, tune: r.tune, scale: r.scale, t100: r.t100, balancedAt: r.balancedAt, avgScore: r.avgScore, scoreAfter100: r.scoreAfter100,
    people: r.people, markets: r.markets, caravans: r.caravans, coins: r.coins, error: r.error, trace: r.trace, firsts: r.firsts || {}, milestones: milestones(r.trace),
    density100: r.density100, levels100: r.levels100, manors100: r.manors100, buildings100: r.buildings100 }; });
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  const made = new Date().toISOString().slice(0, 10);
  fs.writeFileSync(OUT.replace(/\.html$/, '.json'), JSON.stringify({ made: made, maxSeconds: MAXT, pop: POP, variants: slim }));
  fs.writeFileSync(OUT, require('./c4_pop_map.js')(slim, MAXT, made, POP));   // the page shows this JSON too (its training data panel)
  // the compact history of every sweep (no traces): research/campaign4-pop-runs.json
  if (TAG) {
    const hist = path.join(__dirname, '..', 'research', 'campaign4-pop-runs.json');
    const all = fs.existsSync(hist) ? JSON.parse(fs.readFileSync(hist, 'utf8')) : { about: 'Free play (chapter 7) population race: the assist with variants of its weights. t100 and balancedAt are game seconds (null: not reached). Made by tools/c4_pop_sweep.js --tag.', sweeps: [] };
    all.sweeps = all.sweeps.filter(function (x) { return x.tag !== TAG; });
    // Each row says what it changed from the file's defaults (changed), its valley and seed, and its note (from the variant, or --note for the sweep).
    // control is the first variant of the sweep: the row's t100 and score are compared with it in the same valley (vsControl).
    const meta = function (name) { return VARIANTS.find(function (v) { return v.name === name; }) || {}; };
    const defaults = H.D.ASSIST.tune;
    // buildOrder: each building in the order it first appears, with the game second and the people then
    const buildOrderOf = function (firsts) { return Object.keys(firsts || {}).map(function (b) { const e = (firsts[b] || []).find(function (x) { return x; }); return e ? { building: b, t: e.t, people: e.people, count: firsts[b].filter(function (x) { return x; }).length } : null; }).filter(Boolean).sort(function (a, b) { return a.t - b.t; }); };
    // series: the stock and the people every 5 minutes of game time (wood, stone, planks, food, people, balance score)
    // the first trace sample at or after each 5-minute mark (the trace samples every 30 s, starting at about 30 s, so not exactly on the mark)
    const seriesOf = function (tr) { const out = []; const last = (tr || []).length ? tr[tr.length - 1].t : 0; for (let m = 300; m <= last; m += 300) { const p = tr.find(function (x) { return x.t >= m; }); if (p) out.push({ t: p.t, people: p.people, wood: p.wood, stone: p.stone, planks: p.planks, food: p.food, score: p.score }); } return out; };
    const setting = function (name) { return String(name).split(' | ')[0]; };
    const controlSetting = slim[0] ? setting(slim[0].name) : '';
    // the control's game in the same valley AND on the same seed (a sweep over several seeds compares like with like)
  const sameValley = function (r) { return slim.find(function (x) { return setting(x.name) === controlSetting && (meta(x.name).world || 0) === (meta(r.name).world || 0) && (meta(x.name).seed || 0) === (meta(r.name).seed || 0); }) || {}; };
    all.sweeps.push({ tag: TAG, date: new Date().toISOString().slice(0, 10), maxSeconds: MAXT, note: arg('note', ''), control: controlSetting, rows: slim.map(function (r) {
      const m = meta(r.name), changed = {};
      Object.keys(r.tune || {}).forEach(function (k) { if (r.tune[k] !== defaults[k]) changed[k] = r.tune[k]; });
      const c = sameValley(r);
      return { name: r.name, note: m.note || '', changed: changed, scale: r.scale, seed: m.seed || 0, world: m.world || 0, t100: r.t100, balancedAt: r.balancedAt, avgScore: r.avgScore, scoreAfter100: r.scoreAfter100, people: r.people, markets: r.markets, coins: r.coins,
        milestones: r.milestones, buildOrder: buildOrderOf(r.firsts), series: seriesOf(r.trace),
        vsControl: { t100: r.t100 == null || c.t100 == null ? null : r.t100 - c.t100, score: r.avgScore == null || c.avgScore == null ? null : r.avgScore - c.avgScore } }; }) });
    fs.writeFileSync(hist, JSON.stringify(all, null, 1) + '\n');
  }
  console.log('map written to ' + path.relative(process.cwd(), OUT));
})();
