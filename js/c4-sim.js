// Campaign 4: the valley's rules. No DOM, so the same code runs in the page and in tools/c4_check.js.
// Numbers are in js/c4-data.js. Everything that moves is a worker with a task:
//   - a villager with a job (a tree, a rock, or a workplace) stays on it;
//   - an idle villager hauls from a building's buffer to a store, or helps build a site;
//   - the two automatic builders only build.
// Walking takes time: WORK.walk seconds per cell. Buildings are 1x1 (house, store) or 2x2 (the rest).
(function (root) {
  'use strict';
  var D = root.C4DATA || (typeof require === 'function' ? require('./c4-data.js') : null);
  var N = 9, STOCK = { x: 1, y: 1 }, RES = ['wood', 'stone', 'grain', 'flour', 'bread', 'planks'];
  var W = D.WORK;

  function zero() { var o = {}; RES.forEach(function (k) { o[k] = 0; }); return o; }
  function clone(o) { var c = {}; for (var k in o) c[k] = o[k]; return c; }
  function key(x, y) { return x + ',' + y; }
  function hashId(s) { var h = 7; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; }
  function rng(seed) { var s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
  function sizeOf(type) { return D.BUILD[type].size || 1; }
  function dist(a, b) { return Math.abs(a.x - b.x) + Math.abs(a.y - b.y); }

  function create(levelId) {
    var lv = D.levelById(levelId);
    if (!lv) throw new Error('no level ' + levelId);
    var S = {
      level: lv, t: 0, stock: zero(), made: zero(), sites: [], buildings: [], stores: [{ x: STOCK.x, y: STOCK.y, start: true }],
      trees: [], rocks: [], occ: {}, villagers: [], builders: [], eatT: 0, fedRun: 0, done: false, stars: 0, goalsDone: [],
      log: [], nextId: 1, stumps: 0, depletedRocks: 0
    };
    S.stock.wood = lv.start.wood || 0; S.stock.stone = lv.start.stone || 0;
    S.occ[key(STOCK.x, STOCK.y)] = { kind: 'stock' };
    // natural resources: placed at random (the same way each time for a level), away from the stockpile
    var cells = [];
    for (var x = 0; x < N; x++) for (var y = 0; y < N; y++) if (Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y) > 2) cells.push({ x: x, y: y });
    var r = rng(hashId(levelId)), i, j;
    for (i = cells.length - 1; i > 0; i--) { j = Math.floor(r() * (i + 1)); var tmp = cells[i]; cells[i] = cells[j]; cells[j] = tmp; }
    var c = 0;
    for (i = 0; i < lv.trees && c < cells.length; c++) {
      var p = cells[c];
      if (S.occ[key(p.x, p.y)]) continue;
      var tr = { kind: 'tree', cx: p.x, cy: p.y, phase: W.treePhases, worker: null, t: 0, stump: false };
      S.trees.push(tr); S.occ[key(p.x, p.y)] = { kind: 'tree', ref: tr }; i++;
    }
    for (i = 0; i < lv.rocks && c < cells.length; c++) {
      var q = cells[c];
      if (S.occ[key(q.x, q.y)]) continue;
      var rk = { kind: 'rock', cx: q.x, cy: q.y, phase: W.rockPhases, worker: null, t: 0 };
      S.rocks.push(rk); S.occ[key(q.x, q.y)] = { kind: 'rock', ref: rk }; i++;
    }
    S.builders.push(newWorker(0, true), newWorker(1, true));
    for (i = 0; i < (lv.villagers || 2); i++) addVillager(S, null);
    return S;
  }
  function newWorker(id, builder) { return { id: id, builder: !!builder, task: null, x: STOCK.x + 0.5, y: STOCK.y + 0.5 }; }
  function addVillager(S, home) {
    var v = { id: S.nextId++, home: home, job: null, task: null, x: STOCK.x + 0.5, y: STOCK.y + 0.5 };
    S.villagers.push(v);
    return v;
  }
  function villagerOf(S, id) { return S.villagers.filter(function (v) { return v.id === id; })[0] || null; }

  // ---- placing ----
  function freeArea(S, x0, y0, size) {
    for (var x = x0; x < x0 + size; x++) for (var y = y0; y < y0 + size; y++) {
      if (x < 0 || y < 0 || x >= N || y >= N) return 'off the grid';
      if (S.occ[key(x, y)]) return 'taken';
    }
    return null;
  }
  function canPlace(S, type, cx, cy) {
    if (S.level.allow.indexOf(type) < 0) return 'not in this level';
    return freeArea(S, cx, cy, sizeOf(type));
  }
  function place(S, type, cx, cy) {
    var why = canPlace(S, type, cx, cy);
    if (why) return why;
    var size = sizeOf(type), site = { type: type, cx: cx, cy: cy, size: size, cost: clone(D.BUILD[type].cost), got: zero(), claimed: zero() };
    S.sites.push(site);
    for (var x = cx; x < cx + size; x++) for (var y = cy; y < cy + size; y++) S.occ[key(x, y)] = { kind: 'site', ref: site };
    return 'ok';
  }
  // The top-left of a free square of this size, nearest the stockpile (for the bot and for hints).
  function nearestFree(S, type) {
    var size = sizeOf(type || 'house'), best = null, bd = 1e9;
    for (var x = 0; x < N; x++) for (var y = 0; y < N; y++) {
      if (freeArea(S, x, y, size)) continue;
      var d = Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y);
      if (d < bd) { bd = d; best = { cx: x, cy: y }; }
    }
    return best;
  }

  // ---- villagers and jobs ----
  function workable(S, kind, ref) {
    if (kind === 'tree') return ref.phase > 0 ? null : 'that tree is down';
    if (kind === 'rock') return ref.phase > 0 ? null : 'that rock is quarried out';
    if (kind === 'building') return D.BUILD[ref.type].every ? null : 'that does not need a worker';
    return 'unknown';
  }
  // Drop whatever a worker was doing: a build gives its claimed unit back to stock; a haul puts its load back in the buffer.
  function dropTask(S, w) {
    var k = w.task;
    if (!k) return;
    if (k.kind === 'build') { k.site.claimed[k.item] = Math.max(0, (k.site.claimed[k.item] || 0) - 1); S.stock[k.item]++; }
    if (k.kind === 'haul') { k.bld.buffer += k.carry; k.bld.hauling = false; }
    w.task = null;
  }
  function release(v) { if (v.job) { if (v.job.ref.worker === v.id) v.job.ref.worker = null; v.job = null; } }
  function assign(S, vid, kind, ref) {
    var v = villagerOf(S, vid);
    if (!v) return 'no such villager';
    if (!kind) { release(v); return 'ok'; }
    var why = workable(S, kind, ref);
    if (why) return why;
    if (ref.worker) return 'taken';
    release(v);
    dropTask(S, v);                                   // a job replaces hauling or building
    ref.worker = v.id; v.job = { kind: kind, ref: ref };
    return 'ok';
  }
  function villagerAt(S, vid) { return villagerOf(S, vid); }
  function unassignedCount(S) { return S.villagers.filter(function (v) { return !v.job; }).length; }
  function targetAt(S, x, y) {
    var o = S.occ[key(x, y)];
    if (!o) return null;
    if (o.kind === 'building' && D.BUILD[o.ref.type].every) return { kind: 'building', ref: o.ref };
    if (o.kind === 'tree' && o.ref.phase > 0) return { kind: 'tree', ref: o.ref };
    if (o.kind === 'rock' && o.ref.phase > 0) return { kind: 'rock', ref: o.ref };
    return null;
  }
  // Where the nearest store is to a point (the start stockpile counts as a store).
  function nearestStore(S, p) {
    var best = S.stores[0], bd = 1e9;
    S.stores.forEach(function (s) { var d = dist(p, s); if (d < bd) { bd = d; best = s; } });
    return best;
  }
  function walkTime(d) { return d * W.walk; }
  function at(o) { return { x: o.cx, y: o.cy }; }

  // ---- tasks: building, hauling ----
  function startBuildTask(S, w) {
    for (var i = 0; i < S.sites.length; i++) {
      var s = S.sites[i];
      for (var item in s.cost) {
        var need = s.cost[item] - (s.got[item] || 0) - (s.claimed[item] || 0);
        if (need > 0 && S.stock[item] > 0) {
          S.stock[item]--; s.claimed[item] = (s.claimed[item] || 0) + 1;
          var from = nearestStore(S, { x: s.cx, y: s.cy });
          var T = walkTime(dist(from, { x: s.cx, y: s.cy }));
          w.task = { kind: 'build', site: s, item: item, phase: 'out', t: 0, T: [T, W.buildTime, T], from: from };
          return true;
        }
      }
    }
    return false;
  }
  function startHaulTask(S, w) {
    for (var i = 0; i < S.buildings.length; i++) {
      var b = S.buildings[i];
      if (b.buffer > 0 && !b.hauling) {
        var st = nearestStore(S, { x: b.cx, y: b.cy }), T = walkTime(dist(st, { x: b.cx, y: b.cy }));
        b.hauling = true;
        w.task = { kind: 'haul', bld: b, phase: 'go', t: 0, T: [T, T], store: st, carry: 0 };
        return true;
      }
    }
    return false;
  }
  function stepTask(S, w, dt) {
    var k = w.task, done = false;
    k.t += dt;
    var need = k.kind === 'haul' ? k.T[k.phase === 'go' ? 0 : 1] : k.T[k.phase === 'out' ? 0 : k.phase === 'work' ? 1 : 2];
    if (k.t < need) return;
    k.t -= need;
    if (k.kind === 'build') {
      if (k.phase === 'out') k.phase = 'work';
      else if (k.phase === 'work') k.phase = 'back';
      else { deliverUnit(S, k); done = true; }
    } else {                                                  // haul
      if (k.phase === 'go') {
        var take = Math.min(2, k.bld.buffer);
        k.bld.buffer -= take; k.carry = take; k.phase = 'back';
      } else {
        S.stock[k.bld.makes] = (S.stock[k.bld.makes] || 0) + k.carry;
        k.bld.hauling = false; done = true;
      }
    }
    if (done) w.task = null;
  }
  function deliverUnit(S, k) {
    var s = k.site;
    s.got[k.item] = (s.got[k.item] || 0) + 1;
    s.claimed[k.item] = Math.max(0, (s.claimed[k.item] || 0) - 1);
    var finished = true;
    for (var item in s.cost) if ((s.got[item] || 0) < s.cost[item]) finished = false;
    if (finished) finish(S, s);
  }
  function finish(S, s) {
    S.sites.splice(S.sites.indexOf(s), 1);
    var def = D.BUILD[s.type];
    var b = { type: s.type, cx: s.cx, cy: s.cy, size: s.size, t: 0, worker: null, buffer: 0, hauling: false,
      makes: def.makes || null, isStore: !!def.store };
    S.buildings.push(b);
    for (var x = s.cx; x < s.cx + s.size; x++) for (var y = s.cy; y < s.cy + s.size; y++) S.occ[key(x, y)] = { kind: 'building', ref: b };
    if (b.isStore) S.stores.push({ x: s.cx, y: s.cy, ref: b });
    S.log.push({ t: S.t, text: 'built ' + def.name });
    var moved = def.residents || 0;
    for (var i = 0; i < moved; i++) addVillager(S, b);
  }

  // Idle villagers pick a task: haul first (the stores want stock), then help build.
  function idleWork(S, w, canHaul) {
    if (w.task) return;
    if (canHaul && startHaulTask(S, w)) return;
    startBuildTask(S, w);
  }

  // ---- production ----
  function produce(S, b, dt) {
    var def = D.BUILD[b.type];
    if (!def.every || !b.worker) return;
    b.t += dt;
    if (b.t < def.every) return;
    if (b.buffer >= W.buffer) { b.t = def.every; return; }         // full: waits for a hauler
    if (def.uses) {
      for (var item in def.uses) if (S.stock[item] < def.uses[item]) { b.t = def.every; return; }
      for (var u in def.uses) S.stock[u] -= def.uses[u];
    }
    b.t -= def.every;
    b.buffer++; S.made[def.makes]++;
  }

  // A worker who has used up a tree or rock looks for another one close by, so they keep working.
  function nextNear(S, v, kind, from) {
    var list = kind === 'tree' ? S.trees : S.rocks, best = null, bd = 5;
    list.forEach(function (r) {
      if (r.phase <= 0 || r.worker) return;
      var d = Math.max(Math.abs(r.cx - from.cx), Math.abs(r.cy - from.cy));
      if (d < bd) { bd = d; best = r; }
    });
    if (best) assign(S, v.id, kind, best);
  }

  function step(S, dt) {
    if (S.done) return;
    S.t += dt;
    // resources: a worker on a tree or rock gets a phase of wood or stone (the walk to a store is part of the time)
    S.trees.forEach(function (tr) {
      if (tr.phase <= 0 || !tr.worker) return;
      tr.t += dt;
      var cycle = W.treeEvery + 2 * walkTime(dist(at(tr), nearestStore(S, at(tr))));
      if (tr.t < cycle) return;
      tr.t = 0; tr.phase--;
      S.stock.wood += W.treeWood; S.made.wood += W.treeWood;
      if (tr.phase === 0) {
        tr.stump = true; S.stumps++;
        var v = villagerOf(S, tr.worker); tr.worker = null;
        if (v) { v.job = null; nextNear(S, v, 'tree', tr); }
      }
    });
    S.rocks.forEach(function (rk) {
      if (rk.phase <= 0 || !rk.worker) return;
      rk.t += dt;
      var cycle = W.rockEvery + 2 * walkTime(dist(at(rk), nearestStore(S, at(rk))));
      if (rk.t < cycle) return;
      rk.t = 0; rk.phase--;
      S.stock.stone += W.rockStone; S.made.stone += W.rockStone;
      if (rk.phase === 0) {
        S.depletedRocks++;
        var v2 = villagerOf(S, rk.worker); rk.worker = null;
        if (v2) { v2.job = null; nextNear(S, v2, 'rock', rk); }
      }
    });
    S.buildings.forEach(function (b) { produce(S, b, dt); });
    // builders build; idle villagers haul or build; a villager with a job works
    S.builders.forEach(function (w) { idleWork(S, w, false); if (w.task) stepTask(S, w, dt); });
    S.villagers.forEach(function (v) {
      if (v.job) { dropTask(S, v); return; }
      idleWork(S, v, true);
      if (v.task) stepTask(S, v, dt);
    });
    // residents eat bread
    S.fedRun += dt; S.eatT += dt;
    if (S.eatT >= W.eatEvery) {
      S.eatT = 0;
      var need = Math.ceil(S.villagers.length / W.eatPer);
      if (need > 0) { if (S.stock.bread >= need) S.stock.bread -= need; else S.fedRun = 0; }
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

  // Where a worker stands while on a task (for drawing): between the store and the site or building.
  function taskPosition(S, w) {
    var k = w.task;
    if (!k) return null;
    var a, b, p;
    if (k.kind === 'build') {
      a = { x: k.from.x + 0.5, y: k.from.y + 0.5 }; b = { x: k.site.cx + 0.5, y: k.site.cy + 0.5 };
      if (k.phase === 'out') p = k.t / k.T[0]; else if (k.phase === 'work') return { x: b.x, y: b.y, phase: 'work' };
      else { p = 1 - k.t / k.T[2]; }
      return { x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p, phase: k.phase, carry: true };
    }
    a = { x: k.store.x + 0.5, y: k.store.y + 0.5 }; b = { x: k.bld.cx + 0.5, y: k.bld.cy + 0.5 };
    if (k.phase === 'go') p = k.t / k.T[0]; else p = 1 - k.t / k.T[1];
    return { x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p, phase: k.phase, carry: k.phase === 'back' };
  }

  var api = { N: N, STOCK: STOCK, RES: RES, create: create, place: place, canPlace: canPlace, step: step,
    goalProgress: goalProgress, nearestFree: nearestFree, targetAt: targetAt, assign: assign, villagerAt: villagerAt,
    unassignedCount: unassignedCount, workable: workable, taskPosition: taskPosition, sizeOf: sizeOf, freeArea: freeArea };
  root.C4SIM = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
