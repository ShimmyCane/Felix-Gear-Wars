// Campaign 4: the valley's rules. No DOM, so the same code runs in the page and in tools/c4_check.js.
// Numbers are in js/c4-data.js. Villagers are workers: a villager does one job (a tree, a rock, or a
// workplace building) and produces only while assigned. Hauling is abstracted: a builder's trip takes
// a fixed time, and the stockpile is the one store.
(function (root) {
  'use strict';
  var D = root.C4DATA || (typeof require === 'function' ? require('./c4-data.js') : null);
  var N = 8, STOCK = { x: 1, y: 1 }, RES = ['wood', 'stone', 'grain', 'flour', 'bread', 'planks'];

  function zero() { var o = {}; RES.forEach(function (k) { o[k] = 0; }); return o; }
  function clone(o) { var c = {}; for (var k in o) c[k] = o[k]; return c; }
  function key(cx, cy) { return cx + ',' + cy; }

  function create(levelId) {
    var lv = D.levelById(levelId);
    if (!lv) throw new Error('no level ' + levelId);
    var S = {
      level: lv, t: 0, stock: zero(), made: zero(), buildings: [], sites: [], builders: [],
      trees: [], rocks: [], villagers: [], residents: 0, eatT: 0, fedRun: 0, done: false, stars: 0, goalsDone: [],
      occupied: {}, log: [], nextId: 1
    };
    S.stock.wood = lv.start.wood || 0; S.stock.stone = lv.start.stone || 0;
    S.occupied[key(STOCK.x, STOCK.y)] = 'stock';
    D.TREES.slice(0, lv.trees).forEach(function (p) { S.trees.push({ cx: p[0], cy: p[1], left: 1, t: 0, worker: null }); S.occupied[key(p[0], p[1])] = 'tree'; });
    D.ROCKS.slice(0, lv.rocks).forEach(function (p) { S.rocks.push({ cx: p[0], cy: p[1], left: 6, t: 0, worker: null }); S.occupied[key(p[0], p[1])] = 'rock'; });
    S.builders.push(newBuilder(0), newBuilder(1));
    for (var i = 0; i < (lv.villagers || 2); i++) addVillager(S, null);
    return S;
  }
  function newBuilder(i) { return { id: i, phase: 'idle', site: null, item: null, t: 0, T: 0, x: STOCK.x + 0.5, y: STOCK.y + 0.5, from: null, to: null }; }
  function addVillager(S, home) { var v = { id: S.nextId++, home: home, job: null }; S.villagers.push(v); S.residents = S.villagers.length; return v; }

  function canPlace(S, type, cx, cy) {
    if (S.level.allow.indexOf(type) < 0) return 'not in this level';
    if (cx < 0 || cy < 0 || cx >= N || cy >= N) return 'off the grid';
    if (S.occupied[key(cx, cy)]) return 'taken';
    return null;
  }
  function place(S, type, cx, cy) {
    var why = canPlace(S, type, cx, cy);
    if (why) return why;
    S.sites.push({ type: type, cx: cx, cy: cy, cost: clone(D.BUILD[type].cost), got: zero(), claimed: zero() });
    S.occupied[key(cx, cy)] = 'site';
    return 'ok';
  }

  // ---- villagers and jobs ----
  // What a villager can work on: a tree or rock still standing, or a building that makes something.
  function workable(S, kind, ref) {
    if (kind === 'tree') return ref.left > 0 ? null : 'that tree is down';
    if (kind === 'rock') return ref.left > 0 ? null : 'that rock is quarried out';
    if (kind === 'building') return D.BUILD[ref.type].every ? null : 'that does not need a worker';
    return 'unknown';
  }
  // Give a villager a job (or none, with kind null). A job with a worker already is taken.
  function assign(S, vid, kind, ref) {
    var v = S.villagers.filter(function (x) { return x.id === vid; })[0];
    if (!v) return 'no such villager';
    if (!kind) { release(v); return 'ok'; }
    var why = workable(S, kind, ref);
    if (why) return why;
    if (ref.worker) return 'taken';
    release(v);
    ref.worker = v.id; v.job = { kind: kind, ref: ref };
    return 'ok';
  }
  function release(v) { if (v.job) { if (v.job.ref.worker === v.id) v.job.ref.worker = null; v.job = null; } }
  function villagerAt(S, vid) { return S.villagers.filter(function (x) { return x.id === vid; })[0] || null; }
  function unassignedCount(S) { return S.villagers.filter(function (v) { return !v.job; }).length; }

  // ---- builders ----
  function findJob(S) {
    for (var i = 0; i < S.sites.length; i++) {
      var s = S.sites[i];
      for (var item in s.cost) {
        var need = s.cost[item] - (s.got[item] || 0) - (s.claimed[item] || 0);
        if (need > 0 && S.stock[item] > 0) { S.stock[item]--; s.claimed[item] = (s.claimed[item] || 0) + 1; return { site: s, item: item }; }
      }
    }
    return null;
  }
  function stepBuilder(S, b, dt) {
    if (b.phase === 'idle') {
      var job = findJob(S);
      if (job) {
        b.site = job.site; b.item = job.item; b.phase = 'out'; b.t = 0;
        b.from = { x: STOCK.x + 0.5, y: STOCK.y + 0.5 }; b.to = { x: job.site.cx + 0.5, y: job.site.cy + 0.5 };
        b.T = D.WORK.carryUnit;
      }
    } else {
      b.t += dt;
      var p = Math.min(1, b.t / b.T);
      if (b.phase === 'out') {
        b.x = b.from.x + (b.to.x - b.from.x) * p; b.y = b.from.y + (b.to.y - b.from.y) * p;
        if (p >= 1) { b.phase = 'back'; b.t = 0; }
      } else if (b.phase === 'back') {
        b.x = b.to.x + (b.from.x - b.to.x) * p; b.y = b.to.y + (b.from.y - b.to.y) * p;
        if (p >= 1) { deliver(S, b); b.phase = 'idle'; b.x = STOCK.x + 0.5; b.y = STOCK.y + 0.5; }
      }
    }
  }
  function deliver(S, b) {
    var s = b.site;
    s.got[b.item] = (s.got[b.item] || 0) + 1;
    s.claimed[b.item] = Math.max(0, (s.claimed[b.item] || 0) - 1);
    var finished = true;
    for (var item in s.cost) if ((s.got[item] || 0) < s.cost[item]) finished = false;
    if (finished) finish(S, s);
    b.site = null; b.item = null;
  }
  function finish(S, s) {
    S.sites.splice(S.sites.indexOf(s), 1);
    var b = { type: s.type, cx: s.cx, cy: s.cy, t: 0, worker: null, stock: zero() };
    S.buildings.push(b);
    S.occupied[key(s.cx, s.cy)] = 'building';
    S.log.push({ t: S.t, text: 'built ' + D.BUILD[s.type].name });
    var moved = D.BUILD[s.type].residents || 0;
    for (var i = 0; i < moved; i++) addVillager(S, b);
  }

  // ---- production ----
  function produceAt(S, b, dt) {
    var def = D.BUILD[b.type];
    if (!def.every || !b.worker) return;            // no worker, no work
    b.t += dt;
    if (b.t < def.every) return;
    if (def.uses) {
      for (var item in def.uses) if (S.stock[item] < def.uses[item]) return;   // waits for its inputs
      for (var u in def.uses) S.stock[u] -= def.uses[u];
    }
    b.t -= def.every;
    S.stock[def.makes]++; S.made[def.makes]++;
  }

  function step(S, dt) {
    if (S.done) return;
    S.t += dt;
    S.builders.forEach(function (b) { stepBuilder(S, b, dt); });
    // villagers on trees and rocks
    S.trees.forEach(function (tr) {
      if (tr.left <= 0 || !tr.worker) return;
      tr.t += dt;
      if (tr.t >= D.WORK.treeEvery) { tr.t = 0; tr.left = 0; S.stock.wood += D.WORK.treeWood; S.made.wood += D.WORK.treeWood; release(villagerAt(S, tr.worker) || { job: null }); tr.worker = null; }
    });
    S.rocks.forEach(function (r) {
      if (r.left <= 0 || !r.worker) return;
      r.t += dt;
      if (r.t >= D.WORK.rockEvery) { r.t -= D.WORK.rockEvery; r.left--; S.stock.stone++; S.made.stone++; if (r.left <= 0) { release(villagerAt(S, r.worker) || { job: null }); r.worker = null; } }
    });
    S.buildings.forEach(function (b) { produceAt(S, b, dt); });
    // villagers eat bread every few seconds (one loaf for every eatPer villagers); a short stock means hunger
    S.fedRun += dt;
    S.eatT += dt;
    S.residents = S.villagers.length;
    if (S.eatT >= D.WORK.eatEvery) {
      S.eatT = 0;
      var need = Math.ceil(S.residents / D.WORK.eatPer);
      if (need > 0) {
        if (S.stock.bread >= need) S.stock.bread -= need;
        else { S.fedRun = 0; }
      }
    }
    checkGoals(S);
  }

  function countBuilt(S, type) { return S.buildings.filter(function (b) { return b.type === type; }).length; }
  function goalValue(S, g) {
    if (g.t === 'built') return countBuilt(S, g.b);
    if (g.t === 'res') return S.villagers.length;
    if (g.t === 'made') return S.made[g.item] || 0;
    if (g.t === 'stock') return S.stock[g.item] || 0;
    if (g.t === 'fed') return S.fedRun;
    return 0;
  }
  function goalMet(S, g) { return goalValue(S, g) >= g.n; }
  function goalProgress(S, g) { return { have: Math.min(goalValue(S, g), g.n), need: g.n }; }
  function checkGoals(S) {
    S.goalsDone = S.level.goals.map(function (g) { return goalMet(S, g); });
    if (S.goalsDone.every(Boolean) && !S.done) {
      S.done = true;
      S.stars = S.t <= S.level.par * 0.7 ? 3 : S.t <= S.level.par ? 2 : 1;
    }
  }

  function nearestFree(S) {
    var best = null, bd = 1e9;
    for (var x = 0; x < N; x++) for (var y = 0; y < N; y++) {
      if (S.occupied[key(x, y)]) continue;
      var d = Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y);
      if (d < bd) { bd = d; best = { cx: x, cy: y }; }
    }
    return best;
  }
  // Where a building or resource sits on the grid, for the page's taps.
  function targetAt(S, cx, cy) {
    var b = S.buildings.filter(function (x) { return x.cx === cx && x.cy === cy; })[0];
    if (b) return { kind: 'building', ref: b };
    var t = S.trees.filter(function (x) { return x.cx === cx && x.cy === cy; })[0];
    if (t) return { kind: 'tree', ref: t };
    var r = S.rocks.filter(function (x) { return x.cx === cx && x.cy === cy; })[0];
    if (r) return { kind: 'rock', ref: r };
    return null;
  }

  var api = { N: N, STOCK: STOCK, create: create, place: place, canPlace: canPlace, step: step, goalProgress: goalProgress,
    nearestFree: nearestFree, targetAt: targetAt, assign: assign, villagerAt: villagerAt, unassignedCount: unassignedCount,
    workable: workable, RES: RES };
  root.C4SIM = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
