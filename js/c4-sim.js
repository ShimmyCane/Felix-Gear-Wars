// Campaign 4: the valley's rules. No DOM, so the same code runs in the page and in tools/c4_check.js.
// Numbers are in js/c4-data.js. Hauling is abstracted: a builder's trip takes a fixed time, and
// production runs from the stock (the valley's workers are not drawn one by one here).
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
      trees: [], rocks: [], residents: 0, eatT: 0, fedRun: 0, chopT: 0, done: false, stars: 0, goalsDone: [],
      occupied: {}, log: []
    };
    S.stock.wood = lv.start.wood || 0; S.stock.stone = lv.start.stone || 0;
    S.occupied[key(STOCK.x, STOCK.y)] = 'stock';
    D.TREES.slice(0, lv.trees).forEach(function (p) { S.trees.push({ cx: p[0], cy: p[1], left: 1 }); S.occupied[key(p[0], p[1])] = 'tree'; });
    D.ROCKS.slice(0, lv.rocks).forEach(function (p) { S.rocks.push({ cx: p[0], cy: p[1], left: 6, t: 0 }); S.occupied[key(p[0], p[1])] = 'rock'; });
    S.builders.push(newBuilder(0), newBuilder(1));
    return S;
  }
  function newBuilder(i) { return { id: i, phase: 'idle', site: null, item: null, t: 0, T: 0, x: STOCK.x + 0.5, y: STOCK.y + 0.5, from: null, to: null }; }

  function canPlace(S, type, cx, cy) {
    if (S.level.allow.indexOf(type) < 0) return 'not in this level';
    if (cx < 0 || cy < 0 || cx >= N || cy >= N) return 'off the grid';
    if (S.occupied[key(cx, cy)]) return 'taken';
    return null;
  }
  function place(S, type, cx, cy) {
    var why = canPlace(S, type, cx, cy);
    if (why) return why;
    var site = { type: type, cx: cx, cy: cy, cost: clone(D.BUILD[type].cost), got: zero(), claimed: zero() };
    S.sites.push(site);
    S.occupied[key(cx, cy)] = 'site';
    return 'ok';
  }

  // A builder takes the next unit a site still needs, if the stock has one.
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
    S.buildings.push({ type: s.type, cx: s.cx, cy: s.cy, t: 0, stock: zero() });
    S.occupied[key(s.cx, s.cy)] = 'building';
    S.log.push({ t: S.t, text: 'built ' + D.BUILD[s.type].name });
    if (D.BUILD[s.type].residents) S.residents += D.BUILD[s.type].residents;
  }

  function produce(S, b, dt) {
    var def = D.BUILD[b.type];
    if (!def.every) return;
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
    // the valley's own work: a lumberjack on the trees, one quarry on each rock
    var tree = null;
    for (var i = 0; i < S.trees.length; i++) if (S.trees[i].left > 0) { tree = S.trees[i]; break; }
    if (tree) {
      S.chopT += dt;
      if (S.chopT >= D.WORK.treeEvery) { S.chopT = 0; tree.left = 0; S.stock.wood += D.WORK.treeWood; S.made.wood += D.WORK.treeWood; }
    }
    S.rocks.forEach(function (r) {
      if (r.left <= 0) return;
      r.t += dt;
      if (r.t >= D.WORK.rockEvery) { r.t -= D.WORK.rockEvery; r.left--; S.stock.stone++; S.made.stone++; }
    });
    S.buildings.forEach(function (b) { produce(S, b, dt); });
    // residents eat bread every few seconds; a short stock means someone goes hungry
    S.fedRun += dt;
    S.eatT += dt;
    if (S.eatT >= D.WORK.eatEvery) {
      S.eatT = 0;
      var need = Math.ceil(S.residents / 2);
      if (need > 0) {
        if (S.stock.bread >= need) S.stock.bread -= need;
        else { S.fedRun = 0; }
      }
    }
    checkGoals(S);
  }

  function goalMet(S, g) {
    if (g.t === 'built') { return S.buildings.filter(function (b) { return b.type === g.b; }).length >= g.n; }
    if (g.t === 'res') return S.residents >= g.n;
    if (g.t === 'made') return (S.made[g.item] || 0) >= g.n;
    if (g.t === 'stock') return (S.stock[g.item] || 0) >= g.n;
    if (g.t === 'fed') return S.fedRun >= g.n;
    return false;
  }
  function goalProgress(S, g) {
    var have = 0;
    if (g.t === 'built') have = S.buildings.filter(function (b) { return b.type === g.b; }).length;
    else if (g.t === 'res') have = S.residents;
    else if (g.t === 'made') have = S.made[g.item] || 0;
    else if (g.t === 'stock') have = S.stock[g.item] || 0;
    else if (g.t === 'fed') have = S.fedRun;
    return { have: Math.min(have, g.n), need: g.n };
  }
  function checkGoals(S) {
    S.goalsDone = S.level.goals.map(function (g) { return goalMet(S, g); });
    if (S.goalsDone.every(Boolean) && !S.done) {
      S.done = true;
      S.stars = S.t <= S.level.par * 0.7 ? 3 : S.t <= S.level.par ? 2 : 1;
    }
  }

  // Test and tooling: run a level with a list of building types, placed on the nearest free cells.
  function nearestFree(S) {
    var best = null, bd = 1e9;
    for (var x = 0; x < N; x++) for (var y = 0; y < N; y++) {
      if (S.occupied[key(x, y)]) continue;
      var d = Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y);
      if (d < bd) { bd = d; best = { cx: x, cy: y }; }
    }
    return best;
  }

  var api = { N: N, STOCK: STOCK, create: create, place: place, canPlace: canPlace, step: step, goalProgress: goalProgress,
    nearestFree: nearestFree, RES: RES };
  root.C4SIM = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
