#!/usr/bin/env node
// Campaign 4 assist diagnostic: runs the AI assist on one sub-level and prints, at the time given, where the
// level's goals stand: each goal with its chain, the stock, the buildings, the open sites, the queue, the
// strategy still to do, and the last stall notes. Use it to see why a level stalls.
// Run: node tools/c4_assist_diag.js <levelId> [seconds=the level's own limit] [--no-plan]
'use strict';
const H = require('./c4_harness.js');
const D = H.D;
const args = process.argv.slice(2);
const noPlan = args.includes('--no-plan');
const pos = args.filter(function (a) { return a.indexOf('--') !== 0; });
const id = pos[0];
if (!D.levelById(id)) { console.error('no level ' + id); process.exit(2); }
const lv = D.levelById(id);
const limit = Number(pos[1]) || H.limitFor(lv);
const run = H.runAssist(id, { noPlan: noPlan, maxT: limit });
const S = run.S, st = run.st, start = run.start;
const count = function (t) { return S.buildings.concat(S.sites).filter(function (b) { return b.type === t; }).length; };
console.log(id + ' ' + lv.title + ' at ' + Math.round(S.t - start) + 's: ' + (S.done ? 'DONE' : 'not done') + (st.bad ? ' (refused: ' + st.bad + ')' : ''));
lv.goals.forEach(function (g, i) {
  const ok = S.goalsDone[i];
  console.log('  ' + (ok ? 'ok  ' : 'NO  ') + g.text + (g.t === 'built' ? ' [have ' + count(g.b) + ']' : g.t === 'made' ? ' [made ' + (S.made[g.item] || 0) + ']' : ''));
});
const stock = Object.fromEntries(Object.entries(S.stock).filter(function (e) { return e[1] > 0; }));
console.log('  stock ' + JSON.stringify(stock));
console.log('  people ' + S.villagers.length + ', free adults ' + S.villagers.filter(function (v) { return !v.job && v.age >= D.WORK.adultAge; }).length);
const byType = {};
S.buildings.forEach(function (b) { byType[b.type] = (byType[b.type] || 0) + 1; });
console.log('  built ' + JSON.stringify(byType));
console.log('  sites ' + JSON.stringify(S.sites.map(function (x) { return [x.type, Math.round(x.labour) + '/' + x.need, x.crew, Object.keys(x.cost).filter(function (k) { return x.got[k] < x.cost[k]; })]; })));
console.log('  queue ' + JSON.stringify(st.queue) + ', urgent ' + st.urgent + ', stalled ' + !!st.stalled);
if (run.result.stalls.length) console.log('  stalls ' + run.result.stalls.map(function (x) { return x.at + 's (' + x.unmet.join('; ') + ')'; }).join(', '));
if (run.result.longestSiteWait.type) console.log('  longest wait with materials in but no crew: ' + run.result.longestSiteWait.type + ' ' + run.result.longestSiteWait.seconds + 's');
if (run.result.longestStockWait.type) console.log('  longest wait for materials: ' + run.result.longestStockWait.type + ' ' + run.result.longestStockWait.seconds + 's (' + run.result.longestStockWait.items.join(', ') + ')');
console.log('  strategy left ' + JSON.stringify(st.strategy.map(function (x) { return x.type; })));
st.log.filter(function (e) { return /stall|strategy|waits for|pause|upgrade/.test(e.text); }).slice(-8)
  .forEach(function (e) { console.log('    ' + e.t + 's ' + e.text); });
if (args.includes('--workplaces')) {
  S.buildings.filter(function (b) { return D.BUILD[b.type] && (D.BUILD[b.type].every || D.BUILD[b.type].farm); }).forEach(function (b) {
    console.log('    ' + b.type + ' at ' + b.cx + ',' + b.cy + ' worker ' + (b.worker ? 'yes' : 'NO') + (b.paused ? ' PAUSED' : '') + ' buffer ' + Math.round(b.buffer || 0) + ' inbox ' + JSON.stringify(b.inbox || {}) + ' stage ' + (b.stage || 1));
  });
}
if (args.includes('--resources')) {
  const trees = S.trees.filter(function (t) { return t.phase > 0; });
  console.log('    trees standing ' + trees.length + ' (saplings ' + trees.filter(function (t) { return t.sapling; }).length + ', with a worker ' + trees.filter(function (t) { return t.worker; }).length + '), stumps ' + S.trees.filter(function (t) { return t.phase <= 0; }).length);
  console.log('    rocks ' + S.rocks.filter(function (r) { return r.phase > 0 && !r.ore; }).length + ' stone, ' + S.rocks.filter(function (r) { return r.ore && r.phase > 0; }).length + ' ore');
  console.log('    idle adults: ' + S.villagers.filter(function (v) { return !v.job && !v.task && v.age >= D.WORK.adultAge; }).length + ', on tasks: ' + S.villagers.filter(function (v) { return v.task; }).map(function (v) { return v.task.kind; }).join(','));
  console.log('    cloth in the valley: stock ' + (S.stock.cloth || 0) + ', made ' + (S.made.cloth || 0) + '; clothing made ' + (S.made.clothing || 0));
}
