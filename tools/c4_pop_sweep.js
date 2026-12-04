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
const VARIANTS = arg('variants') ? JSON.parse(fs.readFileSync(arg('variants'), 'utf8')) : [
  { name: 'baseline' },
  { name: 'homes ahead (slack 4)', tune: { homeSlack: 4 } },
  { name: 'homes ahead (slack 8)', tune: { homeSlack: 8 } },
  { name: 'market at 40', tune: { marketAt: 40 } },
  { name: 'slack 4 + market 40', tune: { homeSlack: 4, marketAt: 40 } },
  { name: 'fewer huts (x2)', scale: { forester: 2, mason: 2 } },
  { name: 'slack 4 + fewer huts', tune: { homeSlack: 4 }, scale: { forester: 2, mason: 2 } },
  { name: 'slack 4 + market + fewer huts', tune: { homeSlack: 4, marketAt: 40 }, scale: { forester: 2, mason: 2 } }
];
function envOf(v) {
  const ratio = {};
  Object.keys(v.scale || {}).forEach(function (t) {
    const b = H.D.ASSIST.ratio[t];
    ratio[t] = { steps: b.steps.map(function (s) { return [Math.round(s[0] * v.scale[t]), s[1]]; }), stock: b.stock, comfort: b.comfort };
  });
  return Object.assign({}, process.env, { C4_TUNE: JSON.stringify(v.tune || {}), C4_RATIO: JSON.stringify(ratio), C4_EVERY: '30' });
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
    while (queue.length) { const v = queue.shift(); const r = await play(v); results.push(r); console.log(r.name + ': 100 at ' + r.t100 + ', balanced by ' + r.balancedAt + ', mean score ' + r.avgScore + ' (' + r.people + ' people, ' + r.markets + ' markets)'); }
  }));
  results.sort(function (a, b) { return VARIANTS.findIndex(function (v) { return v.name === a.name; }) - VARIANTS.findIndex(function (v) { return v.name === b.name; }); });
  const slim = results.map(function (r) { return { name: r.name, tune: r.tune, scale: r.scale, t100: r.t100, balancedAt: r.balancedAt, avgScore: r.avgScore, scoreAfter100: r.scoreAfter100,
    people: r.people, markets: r.markets, caravans: r.caravans, coins: r.coins, error: r.error, trace: r.trace }; });
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT.replace(/\.html$/, '.json'), JSON.stringify({ made: new Date().toISOString().slice(0, 10), maxSeconds: MAXT, variants: slim }));
  fs.writeFileSync(OUT, require('./c4_pop_map.js')(slim, MAXT));
  console.log('map written to ' + path.relative(process.cwd(), OUT));
})();
