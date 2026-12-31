// Campaign 4: the valley's rules. No DOM, so the same code runs in the page and in the balance tools.
// Numbers are in js/c4-data.js. The rules, in short:
//   - People: each has an age and a sex. Children grow up at WORK.adultAge and may move out.
//     A couple in a home may have children. Immigrant families move into homes with room.
//   - Work: a villager on a job (a tree, a rock, or a workplace) stays on it. Everyone else is free
//     and the dispatcher gives them a task: supply a site, build it, haul a building's output to a
//     store, run input to a building, or carry food home to a family.
//   - Tasks walk: each leg takes distance x WORK.walk seconds, scaled by the person's happiness.
//   - The farm is a 4 x 4 of plots. Every other plot is planted; a plant goes plant -> sprout -> grow
//     -> ripe -> harvest -> rest, then is planted again. Its buffer holds one season (8 wheat).
(function (root) {
  'use strict';
  var D = root.C4DATA || (typeof require === 'function' ? require('./c4-data.js') : null);
  var N = 16, STOCK = { x: 1, y: 1 };
  // The map grows outward by a ring of two or three cells on each level after the first (alternating, so it is always 2 to 3).
  // It grows to the right and down, so every cell keeps its place.
  function ringWidth(j) { return j % 2 === 0 ? 2 : 3; }
  function sizeFor(idx) { var n = N; for (var j = 1; j <= idx; j++) n += 2 * ringWidth(j); return n; }   // a ring on every side
  function levelIndex(id) { for (var i = 0; i < D.LEVELS.length; i++) if (D.LEVELS[i].id === id) return i; return 0; }
  function gridN(S) { return S.N || N; }
  var RES = ['wood', 'stone', 'grain', 'flour', 'bread', 'planks', 'meat', 'fish', 'milk', 'cheese', 'beer', 'tools', 'cloth', 'remedy', 'eggs',
    'charcoal', 'ore', 'iron', 'herbs', 'honey', 'coins', 'feed', 'carts', 'care', 'oil', 'brass', 'runes', 'corn', 'sausages', 'lard', 'candles', 'soap', 'fancybread', 'wool', 'clothing'];
  var PAIRS = D.TRADE_PAIRS || {};
  var FOOD = ['bread', 'meat', 'fish', 'cheese', 'eggs', 'sausages', 'fancybread', 'corn'];   // corn is eaten straight off the cob
  var W = D.WORK, ADULT = W.adultAge;
  var TUNE = D.ASSIST.tune;   // the assist's balancing weights (data; tools/c4_tune.js searches for better ones)

  function zero() { var o = {}; RES.forEach(function (k) { o[k] = 0; }); return o; }
  function key(x, y) { return x + ',' + y; }
  function hashId(s) { var h = 7; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; }
  function rng(seed) { var s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function def(type) { return D.BUILD[type]; }
  function sizeOf(type) { return def(type).size || 1; }
  // A footprint is w cells wide and h cells deep. Most buildings are square; a few are not (the shack is one by two).
  function footOf(type) { var d = def(type); return { w: d.w || d.size || 1, h: d.h || d.size || 1 }; }
  function fw(o) { return o.w || o.size || 1; }
  function fh(o) { return o.h || o.size || 1; }
  // The advanced buildings (tiers 2 and 3) are built of planks; the beginners' wood can be planks too, two wood to a plank.
  // The extra cost of a home as the valley grows (D.HOME_COST): huts from 25 people, then huts and shacks from 50; it holds after that.
  function homeMult(S, type) {
    if (!S || (type !== 'house' && type !== 'shack')) return 1;
    var n = S.villagers.length, m = 1;
    if (type === 'house' && n >= D.HOME_COST.hutAt) m *= D.HOME_COST.mult;
    if (n >= D.HOME_COST.bothAt) m *= D.HOME_COST.mult;
    return m;
  }
  function costOf(type, S) {
    // Tier 2 and 3 buildings take planks for their wood. A building marked woodBuilt (the stone mason, a chapter-1 goal) keeps its wood.
    var c = {}, m = (W.costMult || 1) * homeMult(S, type), advanced = (D.TIER2.indexOf(type) >= 0 || D.TIER3.indexOf(type) >= 0) && !def(type).woodBuilt;
    for (var k in def(type).cost) {
      var key = advanced && k === 'wood' ? 'planks' : k;
      c[key] = (c[key] || 0) + Math.ceil(def(type).cost[k] * m);
    }
    return c;
  }
  function dist(a, b) { return Math.abs(a.x - b.x) + Math.abs(a.y - b.y); }
  function pointOf(o) { return { x: o.cx + fw(o) / 2, y: o.cy + fh(o) / 2 }; }
  function storePt(s) { return { x: s.x + 0.5, y: s.y + 0.5 }; }
  function vpos(v) { return { x: v.x, y: v.y }; }

  function create(levelId) {
    var lv = D.levelById(levelId);
    if (!lv) throw new Error('no level ' + levelId);
    // a sub-level with a saved layout (js/c4-worlds.js: the map, buildings and people it starts with) begins in it
    var saved = typeof C4WORLDS !== 'undefined' && C4WORLDS.layouts && C4WORLDS.layouts[levelId];
    if (saved) { var sd = deserialize(JSON.parse(JSON.stringify(saved))); ensureMix(sd); return sd; }
    // the stockpile and the Town hall sit in the middle of the valley; each ring grows out around it
    STOCK.x = STOCK.y = Math.floor(sizeFor(levelIndex(levelId)) / 2);
    var S = {
      level: lv, t: 0, rng: rng(hashId(levelId)), stock: zero(), reserved: zero(), made: zero(), N: sizeFor(levelIndex(levelId)), rivers: [],
      sites: [], buildings: [], stores: [{ x: STOCK.x, y: STOCK.y, start: true }], trees: [], rocks: [],
      camp: { camp: true, cx: STOCK.x, cy: STOCK.y, size: 1, meals: 0 },
      occ: {}, villagers: [], builders: [], done: false, stars: 0, goalsDone: [], fedRun: 0, log: [],
      nextId: 1, nextBirth: W.birthEvery, nextImmigrant: W.immigrantEvery, dispatchT: 0, violations: 0, lastViolation: null, jobBoard: []
    };
    for (var k in lv.start) S.stock[k] = lv.start[k];
    S.allowed = lv.allow.slice();
    S.levelStart = 0;
    S.occ[key(STOCK.x, STOCK.y)] = { kind: 'stock' };
    // the buildings the level starts with are placed first, so the trees and rocks can grow near them
    S.woods = [];
    S.ponds = [];
    ['townhall'].concat(lv.startBuildings || []).forEach(function (type) {
      var c = nearestFree(S, type, true);
      if (!c) return;
      place(S, type, c.cx, c.cy, true);
      var site = S.sites[S.sites.length - 1];
      site.got = costOf(type); site.labour = site.need;
      finish(S, site);
    });
    var world = pickWorld(levelId, S.N);
    S.decor = world ? world.decor : defaultDecor(levelId);
    if (world) applyWorld(S, world); else {
    // natural resources: shuffled with the level's own seed, away from the stockpile; the ones near the starting buildings first
    var cells = [], x, y, i, j, n, c = 0;
    var walkable = reach(S, null);                          // trees and rocks only where people can walk to them
    for (x = 0; x < S.N; x++) for (y = 0; y < S.N; y++) if (dist({ x: x, y: y }, STOCK) > 2 && walkable[key(x, y)]) cells.push({ x: x, y: y });
    for (i = cells.length - 1; i > 0; i--) { j = Math.floor(S.rng() * (i + 1)); var tmp = cells[i]; cells[i] = cells[j]; cells[j] = tmp; }
    // the nearest cells to a starting building (with a little chance) come first, so the valley starts with wood and stone close by
    var near = S.buildings.map(pointOf);
    if (near.length) {
      cells.forEach(function (c) {
        c.score = Math.min.apply(null, near.map(function (p) { return dist(c, p); })) + S.rng() * 4;
      });
      cells.sort(function (p, q) { return p.score - q.score; });
    }
    // Woods: most trees stand in groups of three to five on neighbouring cells; some stand alone.
    // Each tree is one of several designs (variants), picked at random.
    var VARIANTS = ['round', 'pine', 'birch', 'bush'];
    var treesLeft = lv.trees, guard = 0;
    var freeCells = function () { return cells.filter(function (q) { return !S.occ[key(q.x, q.y)]; }); };
    while (treesLeft > 0 && guard++ < 400) {
      var free = freeCells();
      if (!free.length) break;
      var seed = free[Math.floor(S.rng() * Math.min(free.length, 30))];
      var size = S.rng() < 0.6 ? Math.min(treesLeft, 3 + Math.floor(S.rng() * 3)) : 1;
      var grp = [];
      free.slice().sort(function (a, b) { return dist(a, seed) - dist(b, seed); }).slice(0, size).forEach(function (q) {
        var tr = { kind: 'tree', cx: q.x, cy: q.y, phase: W.treePhases, worker: null, t: 0, variant: VARIANTS[Math.floor(S.rng() * VARIANTS.length)] };
        S.trees.push(tr); S.occ[key(q.x, q.y)] = { kind: 'tree', ref: tr }; treesLeft--; grp.push(tr);
      });
      if (grp.length) S.woods.push(newWood(S, grp));
    }
    // Rocks: single rocks and small outcrops of two.
    var rocksLeft = lv.rocks; guard = 0;
    while (rocksLeft > 0 && guard++ < 400) {
      var freeR = freeCells();
      if (!freeR.length) break;
      var rs = freeR[Math.floor(S.rng() * Math.min(freeR.length, 30))];
      var rsize = S.rng() < 0.5 ? 1 : 2;
      freeR.slice().sort(function (a, b) { return dist(a, rs) - dist(b, rs); }).slice(0, Math.min(rsize, rocksLeft)).forEach(function (q) {
        var rk = { kind: 'rock', cx: q.x, cy: q.y, phase: W.rockPhases, worker: null, t: 0 };
        S.rocks.push(rk); S.occ[key(q.x, q.y)] = { kind: 'rock', ref: rk }; rocksLeft--;
      });
    }
    // ponds: a two by two pond on free ground, with fish in it
    for (n = 0; n < (lv.ponds || 1); n++) {
      var pond = null;
      for (var px = 2; px < S.N - 2 && !pond; px++) for (var py = 2; py < S.N - 2 && !pond; py++) {
        if (Math.abs(px - STOCK.x) + Math.abs(py - STOCK.y) >= 6 && freeArea(S, px, py, 2) === null) pond = { x: px, y: py };
      }
      if (!pond) break;
      for (var wx = pond.x; wx < pond.x + 2; wx++) for (var wy = pond.y; wy < pond.y + 2; wy++) S.occ[key(wx, wy)] = { kind: 'water' };
      S.ponds.push({ cx: pond.x, cy: pond.y, size: 2, fish: D.WILD.pondStart, cap: D.WILD.fishCap, worker: null });
    }
    }
    ensureMix(S);
    for (n = 0; n < (lv.villagers || 2); n++) addPerson(S, { age: 18 + Math.floor(S.rng() * 17), home: null, hungry: true });
    return S;
  }
  // The valley's mix: enough standing wood, stone rocks (not ore) and a pond with fish, whatever the level. Where
  // the generated or saved valley is short of one, the missing ones are added near the stockpile (three to ten cells).
  var MIX = { trees: 14, rocks: 6, ponds: 1 };
  // The open ground the stockpile can reach (the way people walk: water, rivers, buildings and sites block it).
  function openReach(S) {
    var blocked = { building: 1, site: 1, water: 1, river: 1 };   // as the game walks: trees and rocks are passable
    var seen = {}, q = [[STOCK.x, STOCK.y]], n = 0;
    seen[key(STOCK.x, STOCK.y)] = true;
    while (q.length) {
      var c = q.shift(); n++;
      [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (d) {
        var x = c[0] + d[0], y = c[1] + d[1], k = key(x, y);
        if (x < 0 || y < 0 || x >= S.N || y >= S.N || seen[k]) return;
        if (S.occ[k] && blocked[S.occ[k].kind]) return;
        seen[k] = true; q.push([x, y]);
      });
    }
    return n;
  }
  function ensureMix(S) {
    var VAR = ['round', 'pine', 'birch', 'bush'];
    var reach0 = openReach(S), slack = Math.max(12, Math.round(reach0 * 0.05));   // a tree or rock may not cut the valley off
    var trees = S.trees.filter(function (t) { return t.phase > 0; }).length;
    var rocks = S.rocks.filter(function (r) { return r.phase > 0 && !r.ore; }).length;
    var cells = [];
    for (var x = 0; x < S.N; x++) for (var y = 0; y < S.N; y++) {
      var d = Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y);
      if (d >= 3 && d <= 10 && !S.occ[key(x, y)]) cells.push({ x: x, y: y, score: d + S.rng() * 3 });
    }
    cells.sort(function (a, b) { return a.score - b.score; });
    cells.forEach(function (q) {
      if (S.occ[key(q.x, q.y)]) return;
      var wantTree = trees < MIX.trees && (rocks >= MIX.rocks || S.rng() < 0.7);
      if (!wantTree && rocks >= MIX.rocks) return;
      S.occ[key(q.x, q.y)] = { kind: 'tree' };                                    // try it, look, and undo if it walls the valley off
      var cut = openReach(S) < reach0 - slack;
      delete S.occ[key(q.x, q.y)];
      if (cut) return;
      if (wantTree) {
        var tr = { kind: 'tree', cx: q.x, cy: q.y, phase: W.treePhases, worker: null, t: 0, variant: VAR[Math.floor(S.rng() * VAR.length)] };
        S.trees.push(tr); S.occ[key(q.x, q.y)] = { kind: 'tree', ref: tr }; S.woods.push(newWood(S, [tr])); trees++;
      } else {
        var rk = { kind: 'rock', cx: q.x, cy: q.y, phase: W.rockPhases, worker: null, t: 0 };
        S.rocks.push(rk); S.occ[key(q.x, q.y)] = { kind: 'rock', ref: rk }; rocks++;
      }
    });
    for (var p = 0; S.ponds.length < MIX.ponds && p < cells.length; p++) {
      var c = cells[p];
      if (freeArea(S, c.x, c.y, 2, 2) !== null) continue;
      for (var wx = c.x; wx < c.x + 2; wx++) for (var wy = c.y; wy < c.y + 2; wy++) S.occ[key(wx, wy)] = { kind: 'water' };
      S.ponds.push({ cx: c.x, cy: c.y, size: 2, fish: D.WILD.pondStart, cap: D.WILD.fishCap, worker: null });
    }
  }
  // The valleys from js/c4-worlds.js: level 1-1 has its own; free play picks one at random (it must match the grid size).
  function pickWorld(levelId, n) {
    var all = typeof C4WORLDS !== 'undefined' ? C4WORLDS : null;
    if (!all) return null;
    if (levelId === '1-1' && all['1-1'] && all['1-1'].n === n) return all['1-1'];
    if (levelId === 'free' && all.free) {
      var ok = all.free.filter(function (w) { return w.n === n; });
      if (ok.length) return ok[Math.floor(Math.random() * ok.length)];
    }
    return null;
  }
  // The decoration of a valley that has no world of its own: a seed from the level's name.
  function defaultDecor(levelId) {
    return { seed: hashId(levelId), tufts: 0.14, flowers: 0.06, pebbles: 0.02, palette: ['#e8553b', '#f4d03f', '#ffffff'] };
  }
  // Puts a valley's woods, rocks and ponds on the grid. Anything already standing there is skipped.
  function applyWorld(S, w) {
    var groups = {};
    w.trees.forEach(function (t) {
      var q = { x: t[0], y: t[1] };
      if (S.occ[key(q.x, q.y)] || dist(q, STOCK) <= 2) return;
      var tr = { kind: 'tree', cx: q.x, cy: q.y, phase: W.treePhases, worker: null, t: 0, variant: t[2] };
      S.trees.push(tr); S.occ[key(q.x, q.y)] = { kind: 'tree', ref: tr };
      if (t[3] >= 0) (groups[t[3]] = groups[t[3]] || []).push(tr); else S.woods.push(newWood(S, [tr]));
    });
    Object.keys(groups).forEach(function (g) { S.woods.push(newWood(S, groups[g])); });
    w.rocks.forEach(function (r) {
      var q = { x: r[0], y: r[1] };
      if (S.occ[key(q.x, q.y)] || dist(q, STOCK) <= 2) return;
      var rk = { kind: 'rock', cx: q.x, cy: q.y, phase: W.rockPhases, worker: null, t: 0 };
      S.rocks.push(rk); S.occ[key(q.x, q.y)] = { kind: 'rock', ref: rk };
    });
    w.ponds.forEach(function (p) {
      if (freeArea(S, p[0], p[1], 2, 2) !== null) return;
      for (var wx = p[0]; wx < p[0] + 2; wx++) for (var wy = p[1]; wy < p[1] + 2; wy++) S.occ[key(wx, wy)] = { kind: 'water' };
      S.ponds.push({ cx: p[0], cy: p[1], size: 2, fish: D.WILD.pondStart, cap: D.WILD.fishCap, worker: null });
    });
  }

  // A wood (a group of trees) with the game that lives in it: rabbits, and sometimes a deer.
  function newWood(S, trees) {
    var cx = 0, cy = 0;
    trees.forEach(function (t) { cx += t.cx; cy += t.cy; });
    var w = { cx: cx / trees.length, cy: cy / trees.length, trees: trees, game: { rabbit: 0, deer: 0 }, spots: [] };
    // the game lives where the trees are: a rabbit for each tree and one more (up to six), a deer in a wood of three or more.
    // Each animal is placed on open ground near the trees (see gameSpot), so it starts on a square of its own.
    var rabbits = Math.min(6, 1 + trees.length), deer = trees.length >= 3 && S.rng() < 0.5 ? 1 : 0;
    for (var r = 0; r < rabbits; r++) addGame(S, w, 'rabbit');
    for (var d = 0; d < deer; d++) addGame(S, w, 'deer');
    return w;
  }
  function gameIn(w) { return (w.game.rabbit || 0) + (w.game.deer || 0); }
  // An animal's place: an empty square (no tree, rock, building, site or water on it) within reach of one of the wood's
  // standing trees, so the game follows the trees. Returns null when there is no such square.
  function gameSpot(S, w) {
    var R = D.WILD.animalReach, seen = {}, cands = [];
    w.trees.forEach(function (t) {
      if (!(t.phase > 0)) return;
      for (var x = t.cx - R; x <= t.cx + R; x++) for (var y = t.cy - R; y <= t.cy + R; y++) {
        var k = key(x, y);
        if (seen[k] || x < 0 || y < 0 || x >= S.N || y >= S.N || S.occ[k]) continue;
        if (x === STOCK.x && y === STOCK.y) continue;
        seen[k] = true; cands.push({ x: x, y: y });
      }
    });
    cands = cands.filter(function (c) { return !w.spots.some(function (s) { return s.cx === c.x && s.cy === c.y; }); });
    return cands.length ? cands[Math.floor(S.rng() * cands.length)] : null;
  }
  // One more animal of this kind in the wood, on its own square. False when the wood has no room near its trees.
  function addGame(S, w, kind) {
    var c = gameSpot(S, w);
    if (!c) return false;
    w.game[kind] = (w.game[kind] || 0) + 1;
    w.spots.push({ kind: kind, cx: c.x, cy: c.y });
    return true;
  }
  // An animal leaves the wood (it is shot, or it runs off onto a square that a tree or building now covers).
  function takeGame(w, kind) {
    w.game[kind] -= 1;
    for (var i = 0; i < w.spots.length; i++) if (w.spots[i].kind === kind) { w.spots.splice(i, 1); return; }
  }
  // Each tick: an animal whose square has been covered (a tree planted, a building or site put down) moves off, and is gone.
  function pruneGame(S) {
    S.woods.forEach(function (w) {
      for (var i = w.spots.length - 1; i >= 0; i--) {
        var s = w.spots[i];
        if (S.occ[key(s.cx, s.cy)]) { w.game[s.kind] -= 1; w.spots.splice(i, 1); }
      }
    });
  }
  // Genes: each trait has two alleles, one from each parent. Hair: D (dark) dominates L (fair), which dominates R (red).
  // Clothing colour: A (green) dominates B (blue), which dominates C (brown). Height: T (tall) and s (short) add up.
  var GENE_ALLELES = { hair: ['D', 'L', 'R'], cloth: ['A', 'B', 'C'], height: ['T', 's'] };
  function randomGenes(S) {
    var g = {};
    for (var t in GENE_ALLELES) g[t] = [GENE_ALLELES[t][Math.floor(S.rng() * 3) % GENE_ALLELES[t].length], GENE_ALLELES[t][Math.floor(S.rng() * GENE_ALLELES[t].length)]];
    return g;
  }
  function inheritGenes(S, p1, p2) {
    var g = {};
    for (var t in GENE_ALLELES) g[t] = [p1.genes[t][Math.floor(S.rng() * 2)], p2.genes[t][Math.floor(S.rng() * 2)]];
    return g;
  }
  // The look a genotype gives. Dominant alleles show; recessive ones show only when there are two of them.
  function hairOf(g) { return g.hair.indexOf('D') >= 0 ? 'dark' : g.hair.indexOf('L') >= 0 ? 'fair' : 'red'; }
  function clothOf(g) { return g.cloth.indexOf('A') >= 0 ? 'green' : g.cloth.indexOf('B') >= 0 ? 'blue' : 'brown'; }
  function heightOf(g) { var t = g.height.filter(function (a) { return a === 'T'; }).length; return t === 2 ? 'tall' : t === 1 ? 'average' : 'short'; }
  function addPerson(S, o) {
    var v = { id: S.nextId++, age: o.age, sex: o.sex || (S.rng() < 0.5 ? 'f' : 'm'), home: o.home || null,
      genes: o.genes || randomGenes(S),
      job: null, task: null, x: STOCK.x + 0.5, y: STOCK.y + 0.5, waiting: false, trained: 0, trades: {}, yearMark: Math.floor(o.age),
      // the people who start the level are hungry until they are fed; the ones born or moved in are fed
      lastMeal: o.hungry ? -1e9 : S.t };
    S.villagers.push(v);
    return v;
  }
  function villagerOf(S, id) { for (var i = 0; i < S.villagers.length; i++) if (S.villagers[i].id === id) return S.villagers[i]; return null; }
  function villagerAt(S, vid) { return villagerOf(S, vid); }
  function isAdult(v) { return v.age >= ADULT; }
  // The people in a home. The camp (S.camp) is where people with no home eat: the stockpile.
  function members(S, h) {
    if (h.camp) return S.villagers.filter(function (v) { return !v.home; });
    return S.villagers.filter(function (v) { return v.home === h; });
  }
  function adultsIn(S, h) { return members(S, h).filter(function (v) { return isAdult(v) && !v.waiting; }).length; }
  // A home has room for another person when its people (adults and kids together) are under its size.
  // A home's room: the base, plus what each stage adds (cottage and manor have stages; see tiers in c4-data).
  function homeAdults(h) { var d = def(h.type); return d.adults + ((h.stage || 1) - 1) * ((d.tiers && d.tiers.adults) || 0); }
  function homeKids(h) { var d = def(h.type); return d.kids + ((h.stage || 1) - 1) * ((d.tiers && d.tiers.kids) || 0); }
  function roomIn(S, h) { return def(h.type).home && members(S, h).length < homeAdults(h) + homeKids(h) && adultsIn(S, h) < homeAdults(h); }
  function kidsIn(S, h) { return members(S, h).filter(function (v) { return !isAdult(v); }).length; }
  function homeQ(v) { return v.home ? (def(v.home.type).quality || 0) : 0; }
  function happiness(S, v) {
    var h = 50 + 10 * homeQ(v);
    if (v.home && v.home.candleUntil > S.t) h += 3;                                    // a candle lit in the home
    if (S.buildings.some(function (b) { return b.type === 'townhall'; })) h += 5;   // the Town hall: everyone is a little happier
    if (S.buildings.some(function (b) { return b.type === 'keep' && !!b.worker; })) h += 3;        // the keep: the valley feels safer
    if ((S.stock.care || 0) > 0) h += 3;                                              // the hospital's care
    if (S.t - v.lastMeal > hungerOf(v)) h -= 20; else if (S.t - v.lastMeal < 20) h += 5;
    return h;
  }
  // The school's first year: when there are no children in the valley, idle adults are enrolled (they study, not work).
  // Enrolment ends after the year, or as soon as a child is in the valley.
  function schoolEnrolment(S, school, dt) {
    if (school && S.schoolSince === undefined) S.schoolSince = S.t;
    var firstYear = school && S.t - S.schoolSince < W.year;
    var children = S.villagers.some(function (v) { return !isAdult(v); });
    var on = firstYear && !children;
    S.villagers.forEach(function (v) { v.enrolled = !!(on && isAdult(v) && !v.job && !v.task); });
  }
  // An adolescent works at 25% of an adult's speed from three, growing in a straight line to 100% at nine (adulthood).
  // A pregnant mother works at half pace (the parenting penalty, until the birth).
  function workRate(v) {
    var r = 1;
    if (v.age < W.childFull) r = v.age < W.childWork ? 0 : W.childStart + (1 - W.childStart) * (v.age - W.childWork) / (W.childFull - W.childWork);
    return v.pregnant ? r * 0.5 : r;
  }
  function speedOf(S, v) {
    return clamp(1 + (happiness(S, v) - 50) / 200, 0.8, 1.2) * workRate(v);
  }
  function speedOfId(S, id) { var v = villagerOf(S, id); return v ? speedOf(S, v) : 1; }
  // The market is the bank. Each market sends a caravan once a day. The caravan takes up to caravanUnits of
  // surplus above the floor (max(25, gold): see marketFloor) for 2 coins each, and brings up to caravanUnits of what is short
  // (below the same floor) for 3 coins each. So the stock of each material rises with the gold, and the gold keeps the valley even.
  // every input any building takes in: the caravan buys whichever of them runs short
  var BUY_IN = (function () {
    var list = [];
    Object.keys(D.BUILD).forEach(function (t) {
      var d = D.BUILD[t];
      Object.keys(Object.assign({}, d.uses, d.alt)).forEach(function (i) { if (list.indexOf(i) < 0 && i !== 'coins') list.push(i); });
    });
    return list;
  })();
  var BASE_STOCK = 25, GOLD_RESERVE = 30;
  function marketFloor(S) { return Math.max(BASE_STOCK, Math.floor(S.stock.coins)); }   // the market keeps at least 25 of each material, and one of each for every coin: as gold rises, the stock rises too
  function caravan(S, b) {
    var stage = (b.upgrade && b.upgrade.stage) || b.stage || 1, units = Math.round(W.caravanUnits * W.caravanMult * (1 + 0.5 * (stage - 1))), sold = 0, bought = 0, floor = marketFloor(S);
    while (sold < units) {
      var big = null;
      RES.forEach(function (i) { if (i !== 'coins' && S.stock[i] > floor && (!big || S.stock[i] > S.stock[big])) big = i; });
      if (!big) break;
      S.stock[big] -= 1; S.stock.coins += 2; sold++;
    }
    while (bought < units && S.stock.coins >= 3 + GOLD_RESERVE) {     // the bank keeps a reserve of gold for upgrades
      var low = null;
      var want = marketFloor(S);                  // recomputed each load: buying spends gold, and the floor follows the gold
      BUY_IN.forEach(function (i) { if (S.stock[i] < want && (!low || S.stock[i] < S.stock[low])) low = i; });
      if (!low) break;
      S.stock[low] += 1; S.stock.coins -= 3; bought++;
    }
    S.caravans = S.caravans || [];
    S.caravans.push({ t: S.t, sold: sold, bought: bought, cx: b.cx, cy: b.cy, h: fh(b) });   // where it stops, for the screen
    S.log.push({ t: S.t, text: 'a caravan sold ' + sold + ' and bought ' + bought });
  }
  // Efficiency: 1 for a new hand, rising with time on a job to 1 + expertBonus for an expert.
  function effOf(S, id, type) {
    var v = villagerOf(S, id);
    if (!v) return 1;
    return (1 + W.expertBonus * Math.min(1, v.trained / W.train)) * crossBonus(v, type);
  }
  // Two trades: a worker expert in a building and in its partner (see TRADE_PAIRS) works that building 25% better.
  function crossBonus(v, type) {
    var partner = PAIRS[type];
    if (!partner || !v.trades) return 1;
    return (v.trades[type] || 0) >= W.train && (v.trades[partner] || 0) >= W.train ? 1.25 : 1;
  }
  // Output for one craft: at 150% efficiency, every other craft gives one extra item.
  function yieldOut(S, b, item, eff) {
    b.extra = (b.extra || 0) + Math.max(0, eff - 1);
    var bonus = Math.floor(b.extra);
    b.extra -= bonus;
    var n = Math.min(1 + bonus, b.cap - b.buffer);
    if (n < 1) return;
    b.buffer += n;
    S.made[item] += n;
  }

  // ---- the valley's stock, stores and placing ----
  function available(S, item) { return S.stock[item] - S.reserved[item]; }
  // The food with the most to spare, or null when there is none.
  function bestFood(S) {
    var best = null, n = 0;
    FOOD.forEach(function (f) { if (available(S, f) > n) { n = available(S, f); best = f; } });
    return best;
  }
  // A building's storage: 32 of its output and 32 of each input, plus storeGain for each stage it has grown.
  function storeOf(b) { return D.WORK.buffer + D.UPGRADE.storeGain * ((b.stage || 1) - 1); }
  function nearestStore(S, p) {
    var best = S.stores[0], bd = 1e9;
    S.stores.forEach(function (s) { var d = dist(storePt(s), p); if (d < bd) { bd = d; best = s; } });
    return best;
  }
  function freeArea(S, x0, y0, w, h) {
    h = h || w;
    for (var x = x0; x < x0 + w; x++) for (var y = y0; y < y0 + h; y++) {
      if (x < 0 || y < 0 || x >= S.N || y >= S.N) return 'off the grid';
      var o = S.occ[key(x, y)];
      if (o && !isStump(o)) return 'taken';     // a felled tree's stump is open ground
    }
    return null;
  }
  // A felled tree stays as a stump (phase 0) until a forester plants it again. Ground with a stump can be built on.
  // A rock or ore that is quarried out (or a tree felled to a stump) is open ground too.
  function isStump(o) { return (o.kind === 'tree' || o.kind === 'rock') && o.ref.phase <= 0; }
  // Takes a stump or a quarried-out rock away altogether: its cell is free again.
  function clearStump(S, o) {
    if (o.kind === 'tree') { removeTree(S, o); return; }
    var i = S.rocks.indexOf(o);
    if (i >= 0) S.rocks.splice(i, 1);
    if (S.occ[key(o.cx, o.cy)] && S.occ[key(o.cx, o.cy)].ref === o) delete S.occ[key(o.cx, o.cy)];
  }
  // The amenities a home needs before it can be built: goods made so far, and buildings standing.
  function missingNeeds(S, type) {
    var n = def(type).needs;
    if (!n) return null;
    var miss = [], nameOf = function (t) { return def(t) ? def(t).name.toLowerCase() : t; };
    // each missing thing says what is still missing in its chain: the good not yet made, and the building that makes it
    (n.made || []).forEach(function (g) { if (!S.made[g]) { var mk = makerFor(g); miss.push(g + ' made (' + (mk && def(mk) ? 'a ' + nameOf(mk) + ' makes it' : 'not yet') + ')'); } });
    (n.built || []).forEach(function (b) { if (!S.buildings.some(function (x) { return x.type === b; })) miss.push('a ' + nameOf(b) + ' built'); });
    return miss.length ? 'needs ' + miss.join(' and ') : null;
  }
  // Everything in the valley moves by w when a ring is added on the left and top, so the middle stays the middle.
  // Tasks in progress are dropped (their walks are measured from the old cells).
  function shiftWorld(S, w) {
    S.villagers.forEach(function (v) { if (v.task) cancelTask(S, v); });
    [S.buildings, S.sites, S.trees, S.rocks, S.ponds, S.woods, S.rivers, S.stores].forEach(function (list) {
      list.forEach(function (o) { if (o.cx !== undefined) { o.cx += w; o.cy += w; } if (o.x !== undefined) { o.x += w; o.y += w; } });
    });
    S.camp.cx += w; S.camp.cy += w;
    STOCK.x += w; STOCK.y += w;
    S.occ = {};
    S.occ[key(STOCK.x, STOCK.y)] = { kind: 'stock' };
    S.buildings.forEach(function (b) { for (var x = b.cx; x < b.cx + fw(b); x++) for (var y = b.cy; y < b.cy + fh(b); y++) S.occ[key(x, y)] = { kind: 'building', ref: b }; });
    S.sites.forEach(function (s) { if (s.upgrade) return; for (var x = s.cx; x < s.cx + fw(s); x++) for (var y = s.cy; y < s.cy + fh(s); y++) S.occ[key(x, y)] = { kind: 'site', ref: s }; });
    S.trees.forEach(function (t) { S.occ[key(t.cx, t.cy)] = { kind: 'tree', ref: t }; });
    S.rocks.forEach(function (r) { S.occ[key(r.cx, r.cy)] = { kind: 'rock', ref: r }; });
    S.ponds.forEach(function (p) { for (var x = p.cx; x < p.cx + 2; x++) for (var y = p.cy; y < p.cy + 2; y++) S.occ[key(x, y)] = { kind: 'water' }; });
    S.rivers.forEach(function (r) { if (!S.occ[key(r.x, r.y)]) S.occ[key(r.x, r.y)] = { kind: 'river' }; });
  }
  // The ring a level adds, on every side: trees and rocks here and there, at most one lake, and a river across one side half the time.
  function growRing(S, oldN, w) {
    var n = S.N, x, y, r, VAR = ['round', 'pine', 'birch', 'bush'];
    function inside(px, py) { return px >= w && px < w + oldN && py >= w && py < w + oldN; }
    for (x = 0; x < n; x++) for (y = 0; y < n; y++) {
      if (inside(x, y)) continue;
      if (dist({ x: x, y: y }, STOCK) <= 2 || S.occ[key(x, y)]) continue;
      r = S.rng();
      if (r < 0.14) {
        var tr = { kind: 'tree', cx: x, cy: y, phase: W.treePhases, worker: null, t: 0, variant: VAR[Math.floor(S.rng() * VAR.length)] };
        S.trees.push(tr); S.occ[key(x, y)] = { kind: 'tree', ref: tr }; S.woods.push(newWood(S, [tr]));
      } else if (r < 0.2) {
        var rk = { kind: 'rock', cx: x, cy: y, phase: W.rockPhases, worker: null, t: 0 };
        S.rocks.push(rk); S.occ[key(x, y)] = { kind: 'rock', ref: rk };
      }
    }
    if (S.rng() < 0.5) {                                   // one lake, if a free two by two fits in the ring
      for (var tries = 0; tries < 40; tries++) {
        var lx = Math.floor(S.rng() * (n - 1)), ly = Math.floor(S.rng() * (n - 1));
        var ok = lx >= 0 && ly >= 0 && lx + 1 < n && ly + 1 < n;
        for (x = lx; ok && x < lx + 2; x++) for (y = ly; ok && y < ly + 2; y++) if (S.occ[key(x, y)] || inside(x, y) || dist({ x: x, y: y }, STOCK) <= 2) ok = false;
        if (ok) {
          for (x = lx; x < lx + 2; x++) for (y = ly; y < ly + 2; y++) S.occ[key(x, y)] = { kind: 'water' };
          S.ponds.push({ cx: lx, cy: ly, size: 2, fish: D.WILD.pondStart, cap: D.WILD.fishCap, worker: null });
          break;
        }
      }
    }
    if (S.rng() < 0.5) {                                   // one river across the ring on its left or right side
      var rx = S.rng() < 0.5 ? w - 1 : w + oldN, yEnd = Math.floor(n * (0.6 + 0.4 * S.rng()));
      for (y = 0; y < yEnd && y < n; y++) {
        if (S.occ[key(rx, y)] || dist({ x: rx, y: y }, STOCK) <= 2) continue;
        S.occ[key(rx, y)] = { kind: 'river' }; S.rivers.push({ x: rx, y: y });
      }
    }
  }
  function canPlace(S, type, cx, cy, setup) {
    if (!def(type)) return 'no such building';
    if ((S.allowed || S.level.allow).indexOf(type) < 0 && !unlockedNow(S, type)) return 'not in this level yet: it opens later in the campaign, or when the people unlock it';
    var need = missingNeeds(S, type);
    if (need) return need;
    var f = footOf(type), x, y, o;
    if (def(type).bridge) {
      o = S.occ[key(cx, cy)];
      if (!o || o.kind !== 'river') return o ? 'taken' : 'a bridge goes over a river';
      return null;
    }
    for (x = cx; x < cx + f.w; x++) for (y = cy; y < cy + f.h; y++) {
      o = S.occ[key(x, y)];
      if (o && o.kind === 'river') return 'a river is in the way: build a bridge over it';
    }
    var fa = freeArea(S, cx, cy, f.w, f.h);
    if (fa) return fa;
    return !setup && wallsOff(S, type, cx, cy) ? 'that would cut part of the valley off: leave a way through' : null;
  }
  // The cells a person can walk to from the stock (through open ground, trees and bridges).
  function reach(S, closed) {
    var seen = {}, q = [STOCK.x, STOCK.y], dd = [[1, 0], [0, 1], [-1, 0], [0, -1]];
    seen[key(STOCK.x, STOCK.y)] = true;
    for (var i = 0; i < q.length; i += 2) {
      for (var j = 0; j < 4; j++) {
        var nx = q[i] + dd[j][0], ny = q[i + 1] + dd[j][1], k = key(nx, ny);
        if (!seen[k] && !(closed && closed(nx, ny)) && openCell(S, nx, ny)) { seen[k] = true; q.push(nx, ny); }
      }
    }
    return seen;
  }
  // A new building must have a walkable side to be built from, and may not shut any building, site, tree or rock off from the walkers.
  function wallsOff(S, type, cx, cy, strict) {
    var f = footOf(type), fwd = f.w, fhd = f.h;
    var inFoot = function (x, y) { return x >= cx && x < cx + fwd && y >= cy && y < cy + fhd; };
    var before = reach(S, null), after = reach(S, inFoot), side = false;
    for (var x = cx - 1; x <= cx + fwd; x++) for (var y = cy - 1; y <= cy + fhd; y++) {
      if (inFoot(x, y) || (x !== cx - 1 && x !== cx + fwd && y !== cy - 1 && y !== cy + fhd)) continue;
      if (after[key(x, y)]) side = true;
    }
    if (!side) return true;
    // strict (the level's own start): no walkable cell may be cut off from the stock at all
    if (strict) for (var k in before) { var p = k.split(','); if (!inFoot(+p[0], +p[1]) && !after[k]) return true; }
    // a building, a site, a tree or a rock that could be reached must still be reachable from one side
    var touches = function (set, o, nw, nh) {      // a cell beside the thing (not a corner: a corner is no way in)
      for (var i = 0; i < nh; i++) if (set[key(o.cx - 1, o.cy + i)] || set[key(o.cx + nw, o.cy + i)]) return true;
      for (var j = 0; j < nw; j++) if (set[key(o.cx + j, o.cy - 1)] || set[key(o.cx + j, o.cy + nh)]) return true;
      return false;
    };
    var things = S.buildings.concat(S.sites, S.trees.filter(function (t) { return t.phase > 0; }), S.rocks.filter(function (r) { return r.phase > 0; }), [{ cx: STOCK.x, cy: STOCK.y }]);
    for (var i = 0; i < things.length; i++) {
      var st = things[i], n = st.type ? footOf(st.type) : { w: 1, h: 1 };   // the stock has no type: one cell
      if (st.cx < cx + fwd && cx < st.cx + n.w && st.cy < cy + fhd && cy < st.cy + n.h) continue;   // the footprint itself
      var building = S.sites.indexOf(st) >= 0;   // a site must always be reachable from one side, to be built
      if ((building || touches(before, st, n.w, n.h)) && !touches(after, st, n.w, n.h)) return true;
    }
    return false;
  }
  function place(S, type, cx, cy, setup) {
    var why = canPlace(S, type, cx, cy, setup);
    if (why) return why;
    var f = footOf(type), w = f.w, h = f.h;
    var site = { type: type, cx: cx, cy: cy, w: w, h: h, size: Math.max(w, h), cost: costOf(type, S), got: zero(), claimed: zero(),
      labour: 0, need: W.labourBase + 2 * w * h, crew: 0 };
    for (x = cx; x < cx + w; x++) for (y = cy; y < cy + h; y++) {   // a stump under the footprint is cleared away
      var st = S.occ[key(x, y)];
      if (st && isStump(st)) clearStump(S, st.ref);
    }
    S.sites.push(site);
    for (var x = cx; x < cx + w; x++) for (var y = cy; y < cy + h; y++) S.occ[key(x, y)] = { kind: 'site', ref: site };
    // a walk still to come that goes through the new site is dropped (no one walks through a building)
    S.villagers.forEach(function (v) { if (v.task && crosses(v.task, cx, cy, w, h)) cancelTask(S, v); });
    // someone standing where the new site goes steps out to the nearest open cell beside it
    S.villagers.forEach(function (v) {
      if (v.task || Math.floor(v.x) < cx || Math.floor(v.x) >= cx + w || Math.floor(v.y) < cy || Math.floor(v.y) >= cy + h) return;
      var best = null, bd = 1e9;
      for (var x = cx - 1; x <= cx + w; x++) for (var y = cy - 1; y <= cy + h; y++) {
        if (x >= cx && x < cx + w && y >= cy && y < cy + h) continue;      // inside the site
        if (x !== cx - 1 && x !== cx + w && y !== cy - 1 && y !== cy + h) continue;   // not beside it
        if (!openCell(S, x, y)) continue;
        var d = dist({ x: x + 0.5, y: y + 0.5 }, v);
        if (d < bd) { bd = d; best = { x: x + 0.5, y: y + 0.5 }; }
      }
      if (best) { v.x = best.x; v.y = best.y; }
    });
    return 'ok';
  }
  function nearestFree(S, type, strict) {
    var f = footOf(type || 'house'), cells = [];
    for (var x = 0; x < S.N; x++) for (var y = 0; y < S.N; y++) cells.push({ cx: x, cy: y, d: Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y) });
    cells.sort(function (a, b) { return a.d - b.d; });
    for (var i = 0; i < cells.length; i++) {
      var c = cells[i];
      if (!freeArea(S, c.cx, c.cy, f.w, f.h) && !wallsOff(S, type || 'house', c.cx, c.cy, strict)) return { cx: c.cx, cy: c.cy };
    }
    return null;
  }

  // ---- jobs (the player's choice) ----
  // A building that takes a worker: one that makes something, a farm, or a post (school, keep, market, tavern) that works only while someone is on it.
  function needsWorker(d) { return !!(d.every || d.farm || d.post); }
  function staffed(S, type) { return S.buildings.some(function (b) { return b.type === type && !!b.worker; }); }
  function workable(S, kind, ref) {
    if (kind === 'tree' && ref.sapling) return 'that sapling is too young to cut';
    if (kind === 'tree') return ref.phase > 0 ? null : 'that tree is down';
    if (kind === 'rock' && ref.ore) return 'that is ore: the miner works it';
    if (kind === 'rock') return ref.phase > 0 ? null : 'that rock is quarried out';
    if (kind === 'building') { var d = def(ref.type); return needsWorker(d) ? null : 'that does not need a worker'; }
    return 'unknown';
  }
  function releaseJob(v) {
    if (v.job) {
      if (v.job.ref.worker === v.id) v.job.ref.worker = null;
      if (v.job.ref.worker2 === v.id) v.job.ref.worker2 = null;
      v.job = null;
    }
  }
  function assign(S, vid, kind, ref) {
    var v = villagerOf(S, vid);
    if (!v) return 'no such villager';
    if (!kind) { releaseJob(v); return 'ok'; }
    if (v.age < W.childWork) return 'too young to work';
    if (v.enrolled) return 'at school';
    if (!isAdult(v)) {
      // a school takes the children until they are grown; a child with no school takes only the simple jobs
      if (S.buildings.some(function (b) { return b.type === 'school'; })) return 'in school until ' + W.adultAge;
    }
    var why = workable(S, kind, ref);
    if (why) return why;
    if (kind === 'building' && (def(ref.type).quality || 0) > homeQ(v)) return 'needs a better home';
    if (ref.worker) {
      // a stage 2 building has room for a second worker
      if (kind === 'building' && (ref.stage || 1) >= 3 && !ref.worker2 && ref.worker !== v.id) {
        releaseJob(v); cancelTask(S, v);
        ref.worker2 = v.id; v.job = { kind: kind, ref: ref };
        return 'ok';
      }
      return 'taken';
    }
    releaseJob(v); cancelTask(S, v);
    ref.worker = v.id; v.job = { kind: kind, ref: ref };
    return 'ok';
  }
  // Upgrade a production building one stage. Stage 2 costs the base build plus coins and gives a second worker slot;
  // stage 3 costs 1.5 times the base build plus coins and adds an output bonus. Returns 'ok' or the reason it cannot.
  // Buildings that open with the people in the valley (see UNLOCK in the data).
  function unlockedNow(S, type) {
    var pop = S.villagers.length;
    return (D.TIER2.indexOf(type) >= 0 && pop >= D.UNLOCK.tier2) || (D.TIER3.indexOf(type) >= 0 && pop >= D.UNLOCK.tier3);
  }
  // Everything this valley can build right now: the level's own, then the ones the people have unlocked.
  function buildable(S) {
    var list = (S.allowed || S.level.allow).slice();
    [D.TIER2, D.TIER3].forEach(function (tier) { tier.forEach(function (t) { if (list.indexOf(t) < 0 && unlockedNow(S, t)) list.push(t); }); });
    return list;
  }
  function upgrade(S, b) {
    var d = def(b.type);
    if (!(d.every || d.farm || d.bar || d.tiers || d.cartHouse)) return 'that does not upgrade';
    var stage = b.stage || 1, need = stage === 1 ? D.UNLOCK.tier2 : D.UNLOCK.tier3;
    if (d.tiers) { need = stage === 1 ? D.UNLOCK.homeStage2 : D.UNLOCK.homeStage3; if (stage < 3 && S.villagers.length < need) return 'stage ' + (stage + 1) + ' of the ' + d.name.toLowerCase() + ' opens at ' + need + ' people'; }   // a home: population only, in any level
    else if (D.LEVELS.indexOf(S.level) < D.UPGRADE.fromLevel && S.villagers.length < need) return 'upgrades open later in the campaign, or with ' + need + ' people';
    if (stage >= 3) return 'already at the top stage';
    if (b.upgrading) return 'already being upgraded';
    var mult = stage === 1 ? D.UPGRADE.mult2 : D.UPGRADE.mult3;
    var cost = {};
    for (var k in d.cost) cost[k] = Math.ceil(d.cost[k] * mult);
    cost.coins = stage === 1 ? D.UPGRADE.coins2 : D.UPGRADE.coins3;
    var site = { type: b.type, cx: b.cx, cy: b.cy, w: fw(b), h: fh(b), size: b.size, cost: cost, got: zero(), claimed: zero(),
      labour: 0, need: W.labourBase + 2 * fw(b) * fh(b), crew: 0, upgrade: b };
    b.upgrading = site;
    S.sites.push(site);   // workers haul the materials to the building and build the new stage; no new cells are used
    S.log.push({ t: S.t, text: def(b.type).name + ' is being upgraded' });
    return 'ok';
  }
  // Stage speed: stage 2 is 50% faster; a second worker at stage 3 doubles it (300% faster than stage 1 with two workers).
  function stageSpeed(b) {
    var st = b.stage || 1;
    return (st >= 2 ? D.UPGRADE.speed2 : 1) * (b.worker2 && st >= 3 ? D.UPGRADE.speed3 : 1);
  }
  // Damage: a building loses hit points; at zero it falls to rubble. (Nothing calls this yet: tacos will.)
  function damage(S, b, amount) {
    b.hp = (b.hp === undefined ? D.UPGRADE.hp * fw(b) * fh(b) : b.hp) - amount;
    if (b.hp <= 0) ruin(S, b);
  }
  // A ruined building becomes rubble. Workers clear it for 25% of the build's resources, then the cells are free again.
  function ruin(S, b) {
    var d = def(b.type);
    if (b.upgrading) S.sites.splice(S.sites.indexOf(b.upgrading), 1);
    S.villagers.forEach(function (v) {
      if (v.job && v.job.ref === b) releaseJob(v);
      if (v.task && v.task.ref === b) cancelTask(S, v);
      if (v.home === b) v.home = null;
    });
    S.buildings.splice(S.buildings.indexOf(b), 1);
    S.stores = S.stores.filter(function (st) { return st.ref !== b; });
    var cost25 = {};
    for (var k in d.cost) cost25[k] = Math.ceil(d.cost[k] * 0.25);
    var rubble = { type: 'rubble', cx: b.cx, cy: b.cy, w: fw(b), h: fh(b), size: b.size, cost: cost25, got: zero(), claimed: zero(),
      labour: 0, need: W.labourBase + 2 * fw(b) * fh(b), crew: 0, rubble: true };
    for (var x = b.cx; x < b.cx + fw(b); x++) for (var y = b.cy; y < b.cy + fh(b); y++) S.occ[key(x, y)] = { kind: 'site', ref: rubble };
    S.sites.push(rubble);
    S.log.push({ t: S.t, text: d.name + ' fell to rubble' });
  }
  function unassignedCount(S) { return S.villagers.filter(function (v) { return !v.job && isAdult(v); }).length; }
  function targetAt(S, x, y) {
    var o = S.occ[key(x, y)];
    if (!o) return null;
    if (o.kind === 'building' && needsWorker(def(o.ref.type))) return { kind: 'building', ref: o.ref };
    if (o.kind === 'tree' && o.ref.phase > 0) return { kind: 'tree', ref: o.ref };
    if (o.kind === 'rock' && o.ref.phase > 0) return { kind: 'rock', ref: o.ref };
    return null;
  }
  function census(S) {
    var adults = S.villagers.filter(isAdult).length;
    return { people: S.villagers.length, adults: adults, kids: S.villagers.length - adults,
      free: unassignedCount(S), hungry: S.villagers.filter(function (v) { return S.t - v.lastMeal > hungerOf(v); }).length };
  }

  // Does a task still to walk go through this square?
  function crosses(k, cx, cy, w, h) {
    for (var i = k.i || 0; i < k.legs.length; i++) {
      var leg = k.legs[i];
      if (leg.type !== 'walk' || !leg.pts) continue;
      for (var j = 0; j < leg.pts.length; j++) {
        var x = Math.floor(leg.pts[j].x), y = Math.floor(leg.pts[j].y);
        if (x >= cx && x < cx + w && y >= cy && y < cy + h) return true;
      }
    }
    return false;
  }
  // ---- tasks: legs that walk, pick up, and drop ----
  // Walking goes round things. Water, a river and any building or site are closed (a bridge is open); trees are open but slow;
  // each turn costs a little, so a straight walk is the quickest. A closed goal (a hut, a site) is reached from a cell next to it.
  function openCell(S, x, y) {
    if (x < 0 || y < 0 || x >= S.N || y >= S.N) return false;
    var o = S.occ[key(x, y)];
    if (!o) return true;
    if (o.kind === 'water' || o.kind === 'river') return false;
    if (o.kind === 'building' || o.kind === 'site') return !!(o.ref && o.ref.type === 'bridge');
    return true;
  }
  // A* over the cells: returns the cells from the start to the goal and the cost in steps, or null when there is no way.
  function route(S, from, to) {
    var N = S.N, sx = Math.floor(from.x), sy = Math.floor(from.y), gx = Math.floor(to.x), gy = Math.floor(to.y);
    var goalOpen = openCell(S, gx, gy), DX = [1, 0, -1, 0], DY = [0, 1, 0, -1], START = 4;
    // a closed goal (a hut, a site) is reached from any open cell beside it: the goal is the whole structure
    var goalObj = goalOpen ? null : ((S.occ[key(gx, gy)] || {}).ref || null);
    // a person standing inside a building or site may walk out through that same structure
    var startObj = ((S.occ[key(sx, sy)] || {}).ref) || null;
    function h(x, y) { var d = Math.abs(x - gx) + Math.abs(y - gy); return goalOpen ? d : Math.max(0, d - 3); }
    function isGoal(x, y) {
      if (goalOpen) return x === gx && y === gy;
      if (!goalObj) return Math.abs(x - gx) + Math.abs(y - gy) === 1;
      for (var d = 0; d < 4; d++) { var o = S.occ[key(x + DX[d], y + DY[d])]; if (o && o.ref === goalObj) return true; }
      return false;
    }
    if (sx < 0 || sy < 0 || sx >= N || sy >= N) return null;
    var total = N * N * 5, g = new Array(total).fill(Infinity), prev = new Array(total).fill(-1), heap = [];
    function push(f, s) {
      heap.push([f, s]);
      for (var i = heap.length - 1; i > 0;) { var p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; var t = heap[p]; heap[p] = heap[i]; heap[i] = t; i = p; }
    }
    function pop() {
      var top = heap[0], last = heap.pop();
      if (heap.length) {
        heap[0] = last;
        for (var i = 0;;) {
          var l = 2 * i + 1, r = l + 1, m = i;
          if (l < heap.length && heap[l][0] < heap[m][0]) m = l;
          if (r < heap.length && heap[r][0] < heap[m][0]) m = r;
          if (m === i) break;
          var t = heap[m]; heap[m] = heap[i]; heap[i] = t; i = m;
        }
      }
      return top;
    }
    var start = (sy * N + sx) * 5 + START, end = -1;
    g[start] = 0; push(h(sx, sy), start);
    while (heap.length) {
      var cur = pop(), s = cur[1], dir = s % 5, cell = (s - dir) / 5, x = cell % N, y = Math.floor(cell / N);
      if (cur[0] > g[s] + h(x, y) + 1e-9) continue;               // an old entry
      if (isGoal(x, y)) { end = s; break; }
      for (var d = 0; d < 4; d++) {
        var nx = x + DX[d], ny = y + DY[d];
        var o = S.occ[key(nx, ny)];
        if (!openCell(S, nx, ny) && !(startObj && o && o.ref === startObj)) continue;
        var step = (o && o.kind === 'tree' ? W.walkWoods : 1) + (dir !== START && dir !== d ? W.walkTurn : 0);
        var ns = (ny * N + nx) * 5 + d, ng = g[s] + step;
        if (ng < g[ns]) { g[ns] = ng; prev[ns] = s; push(ng + h(nx, ny), ns); }
      }
    }
    if (end < 0) return null;
    var cells = [];
    for (var q = end; q !== -1; q = prev[q]) { var qd = q % 5, qc = (q - qd) / 5; cells.push({ x: qc % N, y: Math.floor(qc / N) }); if (q === start) break; }
    return { cells: cells.reverse(), cost: g[end] };
  }
  // A walk from one point to another, by the cells. The leg's time is its cost in steps times the walk time.
  function walkLeg(S, from, to, carry) {
    var r = route(S, from, to), pts = [from], cost = dist(from, to);
    if (r) {
      r.cells.forEach(function (c) { pts.push({ x: c.x + 0.5, y: c.y + 0.5 }); });
      var closed = !openCell(S, Math.floor(to.x), Math.floor(to.y));   // a hut or site: the walk ends at its door
      if (!closed) pts.push(to);
      cost = r.cost + dist(from, pts[1]) + (closed ? 0 : dist(pts[pts.length - 2], to));
    } else {
      pts.push(to);                                            // no way round: the straight line (the goal cannot be reached on foot)
    }
    return { type: 'walk', from: from, to: to, pts: pts, dur: W.teleport ? 0 : cost * W.walk, carry: !!carry, blocked: !r };   // teleport (a setting): walks take no time
  }
  // The point a fraction p (0 to 1) of the way along a walk's path.
  function walkAt(leg, p) {
    var pts = leg.pts, total = 0, i, seg;
    for (i = 1; i < pts.length; i++) total += dist(pts[i - 1], pts[i]);
    var want = clamp(p, 0, 1) * total, acc = 0;
    for (i = 1; i < pts.length; i++) {
      seg = dist(pts[i - 1], pts[i]);
      if (acc + seg >= want || i === pts.length - 1) {
        var f = seg ? clamp((want - acc) / seg, 0, 1) : 1;
        return { x: pts[i - 1].x + (pts[i].x - pts[i - 1].x) * f, y: pts[i - 1].y + (pts[i].y - pts[i - 1].y) * f };
      }
      acc += seg;
    }
    return { x: leg.to.x, y: leg.to.y };
  }
  // The open cell next to a pond, nearest to a point: where a fisher stands to cast.
  function pondEdge(S, pond, hp) {
    var best = null, bd = 1e9;
    for (var x = pond.cx - 1; x <= pond.cx + 2; x++) for (var y = pond.cy - 1; y <= pond.cy + 2; y++) {
      var inX = x >= pond.cx && x < pond.cx + 2, inY = y >= pond.cy && y < pond.cy + 2;
      if (inX === inY || !openCell(S, x, y)) continue;      // not a corner, not in the pond
      var q = dist({ x: x + 0.5, y: y + 0.5 }, hp);
      if (q < bd) { bd = q; best = { x: x, y: y }; }
    }
    return best;
  }
  function actLeg(at, dur, fn, carry) { return { type: 'act', at: at, dur: dur, fn: fn, carry: !!carry }; }

  // Give back what a task holds when it stops early.
  // The cart house's stage is the carrying rule for everyone: one kind of goods and the normal load with no cart house;
  // two kinds at the first stage; double the load at the second; three kinds and double the load again at the third.
  function cartBonus(S) {
    var st = 0;
    S.buildings.forEach(function (b) { if (b.type === 'cart') st = Math.max(st, b.stage || 1); });
    if (!st) return { types: 1, mult: 1 };
    return st >= 3 ? { types: 3, mult: 4 } : st === 2 ? { types: 2, mult: 2 } : { types: 2, mult: 1 };
  }
  // Gold is not carried: an upgrade's coins come out of the stock as soon as there are enough.
  function payCoins(S) {
    S.sites.forEach(function (s) {
      if (!s.cost || !s.cost.coins) return;
      var give = Math.min(s.cost.coins - s.got.coins, available(S, 'coins'));
      if (give > 0) { S.stock.coins -= give; s.got.coins += give; }
    });
  }
  function closeTask(S, v, cancelled) {
    var k = v.task;
    if (!k) return;
    if (cancelled && k.lines) {
      k.lines.forEach(function (l) {
        if (k.picked) S.stock[l.src] += l.amt;          // carried goods return to the stock
        else S.reserved[l.src] -= l.amt;                // not yet picked up: drop the reservation
        if (k.kind === 'supply' && !k.dropped) k.site.claimed[l.item] -= l.amt * l.unit;
      });
    } else if (cancelled && k.amt) {
      if (k.picked) S.stock[k.src || k.item] += k.amt;          // carried goods return to the stock
      else if (k.reserve) S.reserved[k.src || k.item] -= k.amt; // not yet picked up: drop the reservation
      if (k.kind === 'supply' && !k.dropped) k.site.claimed[k.item] -= k.amt * (k.unit || 1);
    }
    if (!cancelled && k.end) { v.x = k.end.x; v.y = k.end.y; }
    if (k.kind === 'haul') { k.ref.haulers--; k.ref.haulDoneT = S.t; }
    if (k.kind === 'run') k.ref.runners--;
    if (k.kind === 'meal') k.ref.meals--;
    if (k.kind === 'labour') k.ref.crew--;
    v.task = null;
  }
  function cancelTask(S, v) { closeTask(S, v, true); }

  // One plank stands in for one wood when the logs are gone.
  function supplySource(S, item) {
    return item === 'wood' && available(S, 'wood') <= 0 && available(S, 'planks') > 0 ? 'planks' : item;
  }
  function assignSupply(S, v, site, item) {
    var cb = cartBonus(S), lines = [], total = 0;
    var order = [item].concat(Object.keys(site.cost).filter(function (i) { return i !== item && i !== 'coins'; }));
    for (var j = 0; j < order.length && lines.length < cb.types; j++) {
      var it = order[j], need = site.cost[it] - site.got[it] - site.claimed[it];
      if (it === 'coins' || need <= 0) continue;
      // wood that runs out is replaced by planks: one plank covers two wood
      var swap = it === 'wood' && available(S, 'wood') < 1 && available(S, 'planks') >= 1;
      var src = swap ? 'planks' : supplySource(S, it), unit = swap ? 2 : 1;
      var amt = Math.min(Math.max(1, Math.round(W.carry * W.carryMult)) * cb.mult, Math.ceil(need / unit), available(S, src));
      if (amt <= 0) continue;
      S.reserved[src] += amt; site.claimed[it] += amt * unit;
      lines.push({ item: it, src: src, unit: unit, amt: amt }); total += amt;
    }
    if (!lines.length) return false;
    var sp = storePt(nearestStore(S, pointOf(site))), tp = pointOf(site);
    var k = { kind: 'supply', ref: site, site: site, item: item, lines: lines, amt: total, reserve: true, picked: false, dropped: false, i: 0, t: 0, end: tp };
    k.legs = [
      walkLeg(S, vpos(v), sp),
      actLeg(sp, 0.5, function () { k.lines.forEach(function (l) { S.stock[l.src] -= l.amt; S.reserved[l.src] -= l.amt; }); k.picked = true; return true; }),
      walkLeg(S, sp, tp, true),
      actLeg(tp, 0.5, function () { k.lines.forEach(function (l) { site.got[l.item] += l.amt * l.unit; site.claimed[l.item] -= l.amt * l.unit; }); k.dropped = true; k.amt = 0; return true; })
    ];
    v.task = k;
    return true;
  }
  // What a building makes: a farm its crop, a hunting lodge or fishery meat, anything else its product.
  function outputOf(b) { var d = def(b.type); return d.farm ? b.crop : d.hunt ? 'meat' : d.fish ? 'fish' : (d.makes || null); }   // a hunting lodge makes meat, a fishery fish (sausages are made from meat only)
  // Output moves carry 2; a specialist carrier carries 3 and an expert 4.
  function carryOf(S, v, b) {
    var tier = tierOf(effOf(S, v.id, b.type));
    var c = Math.max(1, Math.round((W.carryOut + (tier === 'expert' ? 8 : tier === 'specialist' ? 4 : 0)) * W.carryMult));
    return isAdult(v) ? c : Math.max(1, Math.round(c * workRate(v)));   // a child carries at their pace, and at least one unit
  }
  // The nearest building that takes this item in and has room for it, or null.
  function consumerFor(S, b, item) {
    var best = null, bd = 1e9, bp = pointOf(b);
    S.buildings.forEach(function (c) {
      if (c === b || !def(c.type).uses || !def(c.type).uses[item]) return;
      if ((c.inbox[item] || 0) >= storeOf(c)) return;
      var d = dist(pointOf(c), bp);
      if (d < bd) { bd = d; best = c; }
    });
    return best;
  }
  // A carrier takes a full building's output to the nearest building that uses it (if it has room), else to the nearest store.
  // A workplace: a building with a worker's trade (not a home, store or camp).
  function isWorkplace(b) { var d = def(b.type); return !!(d && (d.role || d.ownInputs)) && !d.home && !d.store; }
  function assignHaul(S, v, b) {
    if (b.buffer <= 0) return false;
    var item = outputOf(b), bp = pointOf(b);
    var c = consumerFor(S, b, item);
    var dest = c ? pointOf(c) : storePt(nearestStore(S, bp));
    var carry = carryOf(S, v, b) * cartBonus(S).mult;
    var k = { kind: 'haul', ref: b, item: item, amt: 0, reserve: false, picked: false, i: 0, t: 0, end: dest };
    k.legs = [
      walkLeg(S, vpos(v), bp),
      actLeg(bp, 0.5, function () {
        if (b.buffer < 1) return false;
        var n = Math.min(carry, b.buffer); b.buffer -= n; k.amt = n; k.picked = true; return true;
      }),
      walkLeg(S, bp, dest, true),
      actLeg(dest, 0.5, function () {
        if (c && S.buildings.indexOf(c) >= 0) {
          var give = Math.min(k.amt, Math.max(0, storeOf(c) - (c.inbox[item] || 0)));
          c.inbox[item] = (c.inbox[item] || 0) + give;
          S.stock[item] += k.amt - give;
        } else S.stock[item] += k.amt;
        k.amt = 0; return true;
      })
    ];
    v.task = k;
    return true;
  }
  function assignRun(S, v, b, item) {
    var cb = cartBonus(S), lines = [], total = 0;
    var order = [item].concat(Object.keys(def(b.type).uses || {}).filter(function (i) { return i !== item; }));
    for (var j = 0; j < order.length && lines.length < cb.types; j++) {
      var it = order[j], room = storeOf(b) - (b.inbox[it] || 0);
      var amt = Math.min(Math.max(1, Math.round(W.carryIn * W.carryMult)) * cb.mult, room, available(S, it));
      if (amt <= 0) continue;
      S.reserved[it] += amt;
      lines.push({ item: it, src: it, unit: 1, amt: amt }); total += amt;
    }
    if (!lines.length) return false;
    var bp = pointOf(b), sp = storePt(nearestStore(S, bp));
    var k = { kind: 'run', ref: b, item: item, amt: total, lines: lines, reserve: true, picked: false, i: 0, t: 0, end: bp };
    k.legs = [
      walkLeg(S, vpos(v), sp),
      actLeg(sp, 0.5, function () { k.lines.forEach(function (l) { S.stock[l.src] -= l.amt; S.reserved[l.src] -= l.amt; }); k.picked = true; return true; }),
      walkLeg(S, sp, bp, true),
      actLeg(bp, 0.5, function () { k.lines.forEach(function (l) { b.inbox[l.item] = (b.inbox[l.item] || 0) + l.amt; }); k.lines = []; k.amt = 0; return true; })
    ];
    v.task = k;
    return true;
  }
  // How long a person stays full: a food eaten adds to it for each different kind eaten in the last hungryMax seconds.
  function hungerOf(v) { return v.fullFor || W.hungry; }
  function eat(S, v, item) {
    var now = S.t;
    v.foods = (v.foods || []).filter(function (f) { return now - f.t < W.hungryMax; });
    v.foods.push({ f: item, t: now });
    var kinds = {};
    v.foods.forEach(function (f) { kinds[f.f] = true; if (f.f === 'fancybread') kinds.fancy = true; });   // fancy bread counts as two kinds
    v.fullFor = Math.min(W.hungryMax, W.hungry + W.varietyBonus * (Object.keys(kinds).length - 1));
    v.lastMeal = now;
  }
  // A hungry person with nothing else to do walks to the stockpile, takes one food, and eats it (up to three at a time).
  function assignSelfMeal(S, v) {
    var item = bestFood(S);
    if (!item || available(S, item) < 1) return false;
    if (S.villagers.filter(function (x) { return x.task && x.task.kind === 'selfmeal'; }).length >= 3) return false;
    S.reserved[item] += 1;
    var sp = storePt(nearestStore(S, vpos(v))), hp = v.home ? pointOf(v.home) : sp;
    var k = { kind: 'selfmeal', item: item, amt: 1, reserve: true, picked: false, i: 0, t: 0, end: hp };
    k.legs = [
      walkLeg(S, vpos(v), sp),
      actLeg(sp, 0.5, function () { S.stock[item] -= 1; S.reserved[item] -= 1; k.picked = true; return true; }),
      walkLeg(S, sp, hp, true),
      actLeg(hp, 1, function () { eat(S, v, item); k.picked = false; k.amt = 0; return true; })
    ];
    v.task = k;
    return true;
  }
  // Supper: as the evening starts, a household sends one free member to the stockpile for up to three times a usual
  // carry of food, then the hungry members eat at home.
  function assignSupper(S, v, h) {
    var mem = members(S, h), need = mem.filter(function (m) { return S.t - m.lastMeal > hungerOf(m); }).length;
    if (!need) return false;
    var item = bestFood(S);
    if (!item) return false;
    var amt = Math.min(Math.max(1, Math.round(3 * W.carry * W.carryMult)), need, available(S, item));
    if (amt <= 0) return false;
    S.reserved[item] += amt;
    var hp = pointOf(h), sp = storePt(nearestStore(S, hp));
    var k = { kind: 'supper', ref: h, item: item, amt: amt, reserve: true, picked: false, i: 0, t: 0, end: hp };
    k.legs = [
      walkLeg(S, vpos(v), sp),
      actLeg(sp, 0.5, function () { S.stock[item] -= k.amt; S.reserved[item] -= k.amt; k.picked = true; return true; }),
      walkLeg(S, sp, hp, true),
      actLeg(hp, 1, function () {
        var list = members(S, h).filter(function (m) { return S.t - m.lastMeal > hungerOf(m); }).sort(function (a, b) { return a.lastMeal - b.lastMeal; });
        for (var q = 0; q < k.amt && q < list.length; q++) eat(S, list[q], item);
        k.amt = 0;
        return true;
      })
    ];
    v.task = k;
    h.suppersDay = Math.floor(S.t / W.year);
    return true;
  }
  // The bar: from the afternoon to the evening, a free adult who has eaten some time ago walks to a bar and has one more meal there
  // (a unit of food and a beer, if there is one), which counts toward the variety that keeps them full.
  // The tavern: tables and seats. A table seats four; each stage adds a table (D.TAVERN).
  function barTables(b) { var T = D.TAVERN; return T.baseTables + T.tablesPerStage * ((b.stage || 1) - 1); }
  function barCapacity(b) { return barTables(b) * D.TAVERN.seatsPerTable; }
  // Who is in the room: the guests with a seat (a guest walking in does not hold one yet). The seat is the lowest number that is free.
  function barGuests(S, h) {
    return S.villagers.filter(function (x) { return x.task && x.task.kind === 'barmeal' && x.task.ref === h; });
  }
  function barSeated(S, h) { return barGuests(S, h).filter(function (x) { return x.task.seat >= 0; }); }
  function barMood(S, h) {
    var cap = barCapacity(h), n = barSeated(S, h).length;
    return n >= cap * D.TAVERN.merryAt && n > 0 ? 'merry' : n >= cap / 3 ? 'busy' : 'quiet';
  }
  // For drawing and for the panel: tables, capacity, the seated guests (seat number and who) and the mood.
  function barInfo(S, h) {
    var seated = barSeated(S, h);
    return { tables: barTables(h), capacity: barCapacity(h), seated: seated.length, walking: barGuests(S, h).length - seated.length, mood: barMood(S, h),
      guests: seated.map(function (x) { return { seat: x.task.seat, id: x.id }; }) };
  }
  function freeSeat(S, h) {
    var used = {};
    barSeated(S, h).forEach(function (x) { used[x.task.seat] = true; });
    for (var n = 0; n < barCapacity(h); n++) if (!used[n]) return n;
    return -1;
  }
  // The bar: from the afternoon to the evening, a free adult who has eaten some time ago walks to a bar, sits at a table, has one more meal
  // there (a unit of food and a beer, if there is one), which counts toward the variety that keeps them full, stays a while, and goes.
  function assignBarMeal(S, v, h) {
    // the tavern serves from its own store first (sausage, then bread); a sausage can be made from two meat in the stock
    var inStore = ['sausages', 'bread'].filter(function (f) { return (h.inbox[f] || 0) >= 1; })[0];
    var item = inStore || (available(S, 'meat') >= 2 ? 'meat' : null);
    if (!item) return false;
    var needUnits = item === 'meat' ? 2 : 1, drink = available(S, 'beer') >= 1 ? 'beer' : null;
    var hp = pointOf(h), k = { kind: 'barmeal', ref: h, item: item, amt: item === 'meat' ? needUnits : 0, reserve: item === 'meat', picked: false, i: 0, t: 0, end: hp, seat: -1 };   // only meat is held in the stock before the tavern
    if (item === 'meat') S.reserved[item] += needUnits;
    k.legs = [
      walkLeg(S, vpos(v), hp),
      // sit down: take a free seat (if the room filled up on the way, go away), eat and drink
      actLeg(hp, D.TAVERN.sitting, function () {
        var seat = freeSeat(S, h);
        if (seat < 0) { if (item === 'meat') S.reserved[item] -= needUnits; k.amt = 0; return false; }
        if (item === 'meat') { S.reserved[item] -= needUnits; if (S.stock[item] < needUnits) { k.amt = 0; return false; } S.stock[item] -= needUnits; S.made.sausages += 1; }   // two meat make a sausage
        else { if ((h.inbox[item] || 0) < 1) { k.amt = 0; return false; } h.inbox[item] -= 1; }
        eat(S, v, item === 'meat' ? 'sausages' : item);
        if (drink && S.stock.beer >= 1) { S.stock.beer -= 1; eat(S, v, 'beer'); }
        k.amt = 0; k.seat = seat; return true;
      }),
      // stay in the seat; a guest who leaves a merry room stays full a little longer
      actLeg(hp, D.TAVERN.stay, function () {
        if (barMood(S, h) === 'merry') v.fullFor = Math.min(W.hungryMax, (v.fullFor || W.hungry) + D.TAVERN.merryFull);
        k.seat = -1; return true;
      })
    ];
    v.task = k;
    return true;
  }
  function assignMeal(S, v, h) {
    var hungry = members(S, h).filter(function (m) { return S.t - m.lastMeal > hungerOf(m); });
    if (!hungry.length) return false;
    var item = bestFood(S);
    if (!item) return false;
    var amt = Math.min(Math.max(1, Math.round(W.carry * W.carryMult)) * cartBonus(S).mult, hungry.length, available(S, item));
    if (amt <= 0) return false;
    S.reserved[item] += amt;
    var hp = pointOf(h), sp = storePt(nearestStore(S, hp));
    var k = { kind: 'meal', ref: h, item: item, amt: amt, reserve: true, picked: false, i: 0, t: 0, end: hp };
    k.legs = [
      walkLeg(S, vpos(v), sp),
      actLeg(sp, 0.5, function () { S.stock[item] -= k.amt; S.reserved[item] -= k.amt; k.picked = true; return true; }),
      walkLeg(S, sp, hp, true),
      actLeg(hp, 2, function () {
        var list = members(S, h).filter(function (m) { return S.t - m.lastMeal > hungerOf(m); })
          .sort(function (a, b) { return a.lastMeal - b.lastMeal; });
        for (var q = 0; q < k.amt && q < list.length; q++) eat(S, list[q], item);
        k.amt = 0;
        return true;
      })
    ];
    v.task = k;
    return true;
  }
  function assignLabour(S, v, site) {
    if (site.crew >= W.crewMax) return false;
    site.crew++;
    var tp = pointOf(site);
    v.task = { kind: 'labour', ref: site, i: 0, t: 0, end: tp, legs: [walkLeg(S, vpos(v), tp)] };
    return true;
  }
  function complete(site) {
    for (var item in site.cost) if (site.got[item] < site.cost[item]) return false;
    return true;
  }

  function stepTask(S, v, dt) {
    var k = v.task, sp = speedOf(S, v);
    if (k.kind !== 'labour') sp *= W.courierBonus;      // a courier: carrying on foot is quicker
    if (k.kind === 'labour' && k.i >= k.legs.length) {
      k.ref.labour += dt * sp * W.masonBonus;   // a mason: building is quicker
      if (k.ref.labour >= k.ref.need) { var s = k.ref; closeTask(S, v, false); finish(S, s); }
      return;
    }
    var leg = k.legs[k.i];
    if (!leg) { closeTask(S, v, false); return; }
    k.t += dt * sp;
    if (k.t < leg.dur) return;
    k.t -= leg.dur;
    if (leg.fn && leg.fn() === false) { cancelTask(S, v); return; }
    k.i++;
    if (k.i >= k.legs.length && k.kind !== 'labour') closeTask(S, v, false);
  }
  // Where a person is while on a task (for drawing and for the next walk). Null when not on one.
  function taskPosition(S, v) {
    var k = v.task;
    if (!k) return null;
    if (k.kind === 'labour' && k.i >= k.legs.length) { var pc = pointOf(k.ref); return { x: pc.x, y: pc.y, phase: 'work', carry: false }; }
    var leg = k.legs[k.i];
    if (!leg) return null;
    if (leg.type === 'walk') {
      var p = leg.dur ? clamp(k.t / leg.dur, 0, 1) : 1, at = walkAt(leg, p);
      return { x: at.x, y: at.y, phase: 'walk', carry: leg.carry };
    }
    return { x: leg.at.x, y: leg.at.y, phase: 'act', carry: leg.carry };
  }

  // Labourers: the people carrying, building or fetching (not working a trade). No more than a quarter of the adults.
  var LABOUR = { supply: 1, labour: 1, haul: 1, run: 1, meal: 1 };
  // With the assist on, a larger share of the adults may build at once (the valley is then built faster).
  var IDLE_FROM = TUNE.idleFrom;   // small valleys need every hand to build: the cap is lifted only from this many people
  var IDLE_SPARE = TUNE.idleSpare;   // idle adults kept back before the carrier cap is lifted for a site's supplies
  function idleAdults(S) { return S.villagers.filter(function (v) { return !v.job && !v.task && !v.enrolled && isAdult(v); }).length; }
  function laborCap(S) { return Math.max(1, Math.floor((S.carryReserve ? ASSIST_LABOUR : W.laborShare) * S.villagers.filter(isAdult).length)); }
  function laborers(S) { return S.villagers.filter(function (v) { return v.task && isAdult(v) && LABOUR[v.task.kind] && v.task.kind !== 'labour' && v.task.kind !== 'meal' && !v.task.own && !v.job; }).length; }   // a worker fetching for their own building is not a carrier
  // The day: the last nightLength seconds of each year are night.
  function isNight(S) { return (S.t % W.year) >= W.year - W.nightLength; }

  // ---- the dispatcher: what needs doing, most urgent first ----
  // An item someone is waiting for that the stock cannot give: a working building short of it for its next cycle,
  // or a site still missing it. Output of this item is then carried before its building's store is full.
  var LOW_STOCK = TUNE.lowStock;   // below this, a building's output goes to the stock a load at a time, not only when its store is full
  var SAW_KEEP = TUNE.sawKeep;   // planks in stock before the sawmill stops fetching logs while a building site waits for wood
  // a building site is still missing more of this item than the stock has to give
  function siteShort(S, item) {
    var need = 0;
    S.sites.forEach(function (x) { if (x.cost[item]) need += Math.max(0, x.cost[item] - x.got[item] - x.claimed[item]); });
    return need > available(S, item);
  }
  function wanted(S, item) {
    if (!item) return false;
    var short = 0;
    S.buildings.forEach(function (c) {
      var d = def(c.type);
      if (!c.worker || c.paused || !d.uses || !d.uses[item]) return;
      short += Math.max(0, d.uses[item] - (c.inbox[item] || 0));
    });
    S.sites.forEach(function (site) {
      if (site.cost[item]) short += Math.max(0, site.cost[item] - site.got[item] - site.claimed[item]);
    });
    return short > 0 && available(S, item) < short;
  }
  function requests(S) {
    var R = [];
    S.sites.forEach(function (site) {
      var miss = [], item, need;
      for (item in site.cost) {
        need = site.cost[item] - site.got[item] - site.claimed[item];
        if (need > 0 && item !== 'coins') miss.push(item);
      }
      var sent = 0;
      miss.forEach(function (it) {
        if (sent < 2 && available(S, supplySource(S, it)) > 0) { R.push({ kind: 'supply', ref: site, item: it, prio: 0, urgency: 1, at: pointOf(site) }); sent++; }
      });
      if (!miss.length && complete(site) && site.labour < site.need && site.crew < W.crewMax)
        R.push({ kind: 'labour', ref: site, prio: 0, urgency: 1, at: pointOf(site) });
    });
    S.buildings.forEach(function (b) {
      var d = def(b.type);
      if (d.store) return;
      // hauled only when its own storage is full; a load that a building needs goes before a load for the store
      if (b.buffer >= b.cap) {
          // inputs come first: a full building's load goes ahead only once its inputs cover the next cycle
        var fed = !d.uses || Object.keys(d.uses).every(function (i) { return (b.inbox[i] || 0) >= d.uses[i]; });
        // among full buildings, the one that has waited longest for a haul goes first (so none is left out)
        R.push({ kind: 'haul', ref: b, prio: fed ? 1 : 2, urgency: Math.min(1, (S.t - (b.haulDoneT || -999)) / 180), at: pointOf(b) });
      } else if (b.buffer >= 1 && !b.haulers && wanted(S, outputOf(b))) {
        // not full, but a workplace or a site is waiting for this and the stock has none to give: carry it now
        R.push({ kind: 'haul', ref: b, prio: 1, urgency: 0.5, at: pointOf(b) });
      } else if (b.buffer >= W.carryOut && !b.haulers && outputOf(b) && (S.stock[outputOf(b)] || 0) < LOW_STOCK) {
        // a full load is ready and the stock is low on it: carry it now, so the stock shows what the valley has
        R.push({ kind: 'haul', ref: b, prio: 2, urgency: 0.3, at: pointOf(b) });
      }
      if ((d.uses || d.alt) && b.worker && !b.paused) for (var item in Object.assign({}, d.uses, d.alt)) {
        var have = b.inbox[item] || 0, cap2 = storeOf(b);
        if (b.type === 'sawmill' && item === 'wood' && (S.stock.planks || 0) >= SAW_KEEP && siteShort(S, 'wood')) continue;   // the logs go to the sites first, the planks in stock cover the wait
        // inputs first: a run for what the next cycle needs goes ahead of outputs; topping up to the store goes after them
        if (have < cap2 && available(S, item) > 0) R.push({ kind: 'run', ref: b, item: item, prio: have < (d.uses && d.uses[item] || 1) ? 1 : 2, urgency: 1 - have / cap2, at: pointOf(b) });
      }
      // the tavern keeps a store of bread and sausages for its meals, carried in like any store
      if (d.tavern && !b.paused) ['bread', 'sausages'].forEach(function (item) {
        var have = b.inbox[item] || 0, cap3 = storeOf(b);
        if (have < cap3 && available(S, item) > 0) R.push({ kind: 'run', ref: b, item: item, prio: have === 0 ? 1 : 2, urgency: 1 - have / cap3, at: pointOf(b) });
      });
    });
    S.buildings.concat([S.camp]).forEach(function (h) {
      if (!h.camp && !def(h.type).home) return;
      var hungry = members(S, h).filter(function (m) { return S.t - m.lastMeal > hungerOf(m); }).length;
      if (hungry && bestFood(S))
        R.push({ kind: 'meal', ref: h, prio: 1, urgency: Math.min(1, hungry / 2), at: pointOf(h) });
    });
    R.sort(function (a, b) { return a.prio - b.prio || b.urgency - a.urgency; });
    return R;
  }
  function nearestTo(list, p) {
    var best = null, bd = 1e9;
    list.forEach(function (v) { var d = dist(vpos(v), p); if (d < bd) { bd = d; best = v; } });
    return best;
  }
  // When a build is urgent and nobody is idle, a worker on a job is called off it.
  // Trees and rocks are called off first (no building waits for them), then workplaces.
  function pullWorker(S, p) {
    var all = S.villagers.filter(function (u) { return u.job && isAdult(u); });
    var v = nearestTo(all.filter(function (u) { return u.job.kind !== 'building'; }), p) ||
      nearestTo(all.filter(function (u) { return u.job.kind === 'building'; }), p);
    if (v) releaseJob(v);
    return v;
  }
  // Someone is always carrying something while a carry is waiting: the first carry request pulls one in.
  function carrierOnDuty(S) {
    return S.villagers.some(function (u) { return u.task && (u.task.kind === 'haul' || u.task.kind === 'run' || u.task.kind === 'meal'); });
  }
  function canPull(S, r) {
    if (r.prio === 0 && r.urgency >= 0.9) {
      var pulled = S.sites.filter(function (s) { return s.pulled; }).length;
      if (pulled === 0) return true;                         // the first build calls a worker off the job
      return !!(r.ref && r.ref.expedite) && pulled < 5;     // later builds wait, unless expedited (one at a time, up to five)
    }
    return (r.kind === 'haul' || r.kind === 'run' || r.kind === 'meal') && !carrierOnDuty(S);
  }
  // A task whose walk has no way round is not started.
  function blockedTask(k) { return !!k && k.legs.some(function (l) { return l.blocked; }); }
  function assignRequest(S, v, r) {
    var ok = assignRequestRaw(S, v, r);
    if (ok && blockedTask(v.task)) { cancelTask(S, v); return false; }
    return ok;
  }
  function assignRequestRaw(S, v, r) {
    if (r.kind === 'supply') return assignSupply(S, v, r.ref, r.item);
    if (r.kind === 'labour') return assignLabour(S, v, r.ref);
    if (r.kind === 'haul') {
      if (r.ref.haulers >= 1 + Math.floor(r.urgency * 3) || !assignHaul(S, v, r.ref)) return false;
      r.ref.haulers++; return true;
    }
    if (r.kind === 'run') {
      if (r.ref.runners >= 1 + Math.floor(r.urgency * 3) || !assignRun(S, v, r.ref, r.item)) return false;
      r.ref.runners++; return true;
    }
    if (r.kind === 'meal') {
      if ((r.ref.meals || 0) >= 1 + Math.floor(r.urgency * 2) || !assignMeal(S, v, r.ref)) return false;
      r.ref.meals = (r.ref.meals || 0) + 1; return true;
    }
    return false;
  }
  // Suitability: how much of this trade the person has, with a little chance. Children are not on the board.
  function suitability(S, v, b) {
    return (v.trades[b.type] || 0) + 0.1 * (v.trained || 0) + S.rng() * 1;
  }
  // Every vacancy is filled at once by the idle adult best suited to it, specialised or not.
  function fillBoard(S) {
    S.jobBoard = S.jobBoard.filter(function (b) { return S.buildings.indexOf(b) >= 0 && !b.worker; });
    // with the assist on, a share of the people stays free to carry: the job board does not take them
    var reserve = carryReserveOf(S);
    S.buildings.forEach(function (b) {
      if (b.worker || b.paused) return;
      if (reserve && S.villagers.filter(function (v) { return !v.job && isAdult(v); }).length <= reserve) return;
      var best = null, score = -1;
      S.villagers.forEach(function (v) {
        if (v.job || v.task || v.enrolled || (!isAdult(v) && v.age < W.childWork)) return;   // from three, adolescents take the jobs too
        if (workable(S, 'building', b)) return;
        var sc = suitability(S, v, b);
        if (sc > score) { score = sc; best = v; }
      });
      // no one idle: a carrier or builder beyond the dedicated labourers (5%) drops their load at the stock and takes the job
      if (!best && laborers(S) > laborCap(S)) {
        best = S.villagers.filter(function (v) { return isAdult(v) && !v.job && v.task && LABOUR[v.task.kind] && v.task.kind !== 'meal'; })[0] || null;
        if (best) cancelTask(S, best);
      }
      if (best && assign(S, best.id, 'building', b) === 'ok') S.log.push({ t: S.t, text: 'a worker took the job at the ' + def(b.type).name.toLowerCase() });
    });
  }
  // Auto-stock (a setting): the stockpile is the store, and goods move there and back with no carriers. Finished output goes
  // to the stockpile, every workplace's inputs are topped up from it, and sites get what they need. Builders still build.
  function autoStock(S) {
    S.buildings.forEach(function (b) {
      var d = def(b.type);
      if (d.store) return;
      var out = outputOf(b);
      if (out && b.buffer > 0) { S.stock[out] += b.buffer; b.buffer = 0; }
      if (d.uses) Object.keys(d.uses).forEach(function (item) {
        var have = b.inbox[item] || 0, add = Math.min(storeOf(b) - have, available(S, item));
        if (add > 0) { S.stock[item] -= add; b.inbox[item] = have + add; }
      });
    });
    S.sites.forEach(function (s) {
      for (var item in s.cost) {
        var need = s.cost[item] - (s.got[item] || 0) - (s.claimed[item] || 0), add = Math.min(need, available(S, item));
        if (add > 0) { S.stock[item] -= add; s.got[item] = (s.got[item] || 0) + add; }
      }
    });
  }
  function dispatch(S) {
    if (W.autoStock) autoStock(S);
    payCoins(S);
    // a candle for each home without one, as the evening starts: it burns for three or four nights
    if (evening) S.buildings.forEach(function (h) {
      if (!def(h.type).home || (h.candleUntil || 0) > S.t || S.stock.candles < 1 || h.candleDay === Math.floor(S.t / W.year)) return;
      S.stock.candles -= 1; h.candleDay = Math.floor(S.t / W.year);
      h.candleUntil = S.t + (3 + Math.floor(S.rng() * 2)) * W.year;
    });
    // as the evening starts, each household sends one free member for supper (once a day)
    var phase = S.t % W.year, evening = phase >= W.year - W.nightLength - 30 && phase < W.year - W.nightLength;
    if (evening) S.buildings.forEach(function (h) {
      if (!def(h.type).home || h.suppersDay === Math.floor(S.t / W.year)) return;
      var v = S.villagers.filter(function (x) { return !x.task && x.home === h && isAdult(x); })[0];
      if (v) assignSupper(S, v, h);
    });
    // the bars: from the afternoon to the evening, people who have eaten some time ago go for one more meal
    var barHour = phase >= 90 && phase < W.year - W.nightLength - 30;
    if (barHour) S.buildings.forEach(function (h) {
      if (!def(h.type).bar || !h.worker) return;   // the tavern serves while a barkeep is there
      S.villagers.forEach(function (v) {
        if (v.task || !isAdult(v) || S.t - v.lastMeal < hungerOf(v) / 2) return;
        if (barGuests(S, h).length >= barCapacity(h)) return;         // every seat is taken or spoken for
        assignBarMeal(S, v, h);
      });
    });
    // the hungry who are free go and get their own food
    S.villagers.forEach(function (v) { if (!v.task && S.t - v.lastMeal > hungerOf(v)) assignSelfMeal(S, v); });
    // a surge: many sites are ready and waiting for builders, so every carrier leaves its load and builds for a while
    var ready = S.sites.filter(function (s) { return !s.rubble && complete(s) && s.labour < s.need; }).length;
    if (ready >= W.surgeSites) S.surgeUntil = S.t + W.surgeHold;
    var surge = (S.surgeUntil || 0) > S.t;
    if (surge && ready > 0) S.villagers.forEach(function (v) {
      if (v.task && !v.job && isAdult(v) && LABOUR[v.task.kind] && v.task.kind !== 'labour' && v.task.kind !== 'meal') cancelTask(S, v);
    });
    // building comes first in a surge; otherwise it takes only the people left idle after the carrying, the inputs and the meals
    var reqs = requests(S);
    reqs = surge
      ? reqs.filter(function (r) { return r.kind === 'labour'; }).concat(reqs.filter(function (r) { return r.kind !== 'labour'; }))
      : reqs.filter(function (r) { return r.kind !== 'labour'; }).concat(reqs.filter(function (r) { return r.kind === 'labour'; }));
    reqs.forEach(function (r) {
      // a building that fetches its own inputs (the bakery, the sawmill): its worker goes for them first, when free, whatever the labour count
      // the owner of a workplace (its shopkeeper, baker, tailor...) fetches its own goods and takes its own output away first, when free
      // (only for what the next cycle needs: a worker away topping up stops making)
      if (r.kind === 'run' && r.prio === 1 && r.ref.worker && isWorkplace(r.ref)) {
        var mine0 = villagerOf(S, r.ref.worker);
        if (mine0 && !mine0.task && assignRequest(S, mine0, r)) return;
      }
      // a full workplace: its own worker takes the load out (to the building that uses it, else the store) and comes
      // back, rather than wait for a carrier. This trip is not counted against the carriers' cap.
      if (r.kind === 'haul' && r.ref.worker && isWorkplace(r.ref)) {
        var mine1 = villagerOf(S, r.ref.worker);
        if (mine1 && !mine1.task && assignRequest(S, mine1, r)) { mine1.task.own = true; return; }
      }
      // carrying is capped (a small share of the adults); building takes whoever is idle; families carry their own meals
      if (surge && LABOUR[r.kind] && r.kind !== 'meal' && r.kind !== 'labour') return;   // in a surge the carrying waits: the people build
      // (the cap holds while few are idle; with idle people to spare, a site short of materials gets them carried)
      if (LABOUR[r.kind] && r.kind !== 'meal' && r.kind !== 'labour' && laborers(S) >= laborCap(S) && !(S.carryReserve && r.kind === 'supply' && S.villagers.length >= IDLE_FROM && idleAdults(S) > IDLE_SPARE)) return;
      var idle = S.villagers.filter(function (v) { return !v.job && !v.task && !v.enrolled && (isAdult(v) || (LABOUR[r.kind] && v.age >= W.childWork)); });
      var v = nearestTo(idle, r.at), pulledNow = false;
      // a building that fetches its own inputs (the bakery): its worker goes, if free

      // the worker of a building fetches its own inputs or takes away its own output when nobody else does
      if (!v && r.ref && r.ref.worker && ((r.kind === 'run' && !r.ref.runners) || (r.kind === 'haul' && !r.ref.haulers))) {
        var own = villagerOf(S, r.ref.worker);
        if (own && !own.task) v = own;
      }
      if (!v && canPull(S, r)) { v = pullWorker(S, r.at); pulledNow = !!v; }
      if (pulledNow && (r.kind === 'supply' || r.kind === 'labour')) r.ref.pulled = true;   // this site has its worker, pulled once
      if (v) assignRequest(S, v, r);
    });
  }

  // ---- buildings, farms and production ----
  function UPGRADE_HP(o) { return D.UPGRADE.hp * fw(o) * fh(o); }
  function finish(S, s) {
    var at = S.sites.indexOf(s);
    if (at < 0) return;                  // already finished: never remove another site by mistake
    S.sites.splice(at, 1);
    S.villagers.forEach(function (v) { if (v.task && v.task.ref === s) cancelTask(S, v); });
    if (s.upgrade) {                     // the new stage is built
      s.upgrade.stage = (s.upgrade.stage || 1) + 1;
      s.upgrade.cap = storeOf(s.upgrade);
      s.upgrade.upgrading = null;
      S.log.push({ t: S.t, text: def(s.type).name + ' reached stage ' + s.upgrade.stage });
      return;
    }
    if (s.rubble) {                      // the rubble is cleared: the cells can be built on again
      for (var rx = s.cx; rx < s.cx + fw(s); rx++) for (var ry = s.cy; ry < s.cy + fh(s); ry++) delete S.occ[key(rx, ry)];
      S.log.push({ t: S.t, text: 'the rubble is cleared' });
      return;
    }
    var d = def(s.type);
    var b = { type: s.type, cx: s.cx, cy: s.cy, w: fw(s), h: fh(s), size: s.size, t: 0, worker: null, buffer: 0, cap: d.buffer || W.buffer, stage: 1, hp: UPGRADE_HP(s),
      inbox: {}, haulers: 0, runners: 0, meals: 0, act: 0, crop: 'grain' };
    if (d.farm) {
      b.plots = [];
      for (var i = 0; i < def(s.type).plots; i++) {
        var px = i % 2, py = Math.floor(i / 2);
        b.plots.push({ x: px, y: py, ph: 'bare', t: 0 });
      }
    }
    b.doneAt = S.t;                                        // when it was finished: a new home waits two day cycles for an immigrant
    S.buildings.push(b);
    for (var x = s.cx; x < s.cx + fw(s); x++) for (var y = s.cy; y < s.cy + fh(s); y++) S.occ[key(x, y)] = { kind: 'building', ref: b };
    if (d.store) S.stores.push({ x: s.cx, y: s.cy, ref: b });
    if (d.home) {
      addPerson(S, { age: 22 + Math.floor(S.rng() * 12), sex: 'f', home: b });
      if (!d.single) addPerson(S, { age: 22 + Math.floor(S.rng() * 12), sex: 'm', home: b });   // a lodge starts with one young worker
    }
    S.log.push({ t: S.t, text: 'built ' + d.name });
  }
  // Choose what a farm grows. Only the crops marked ready in the data can be chosen.
  function setCrop(S, b, crop) {
    if (!def(b.type).farm) return 'not a farm';
    if (!D.CROPS[crop]) return 'no such crop';
    if (!D.CROPS[crop].ready) return 'not yet';
    b.crop = crop;
    return 'ok';
  }
  // Expertise tier from efficiency: novice (one for one), specialist (from halfway), expert (150%).
  function tierOf(eff) { return eff >= 1.5 ? 'expert' : eff >= 1.25 ? 'specialist' : 'novice'; }
  // Which plots a farmer of this tier brings in. A plot the farmer skips is lost that season.
  function brings(tier, p) {
    if (tier === 'expert') return true;
    if (tier === 'specialist') return !(p.x === 1 && p.y === 1);             // 3 of 4
    return p.x === 0;                                                       // 2 of 4
  }
  function farmStep(S, b, dt, sp, eff) {
    b.plots.forEach(function (p) {
      p.t += dt;
      if (p.ph === 'sprout' && p.t >= W.sprout) { p.ph = 'grow'; p.t = 0; }
      else if (p.ph === 'grow' && p.t >= W.grow) { p.ph = 'ripe'; p.t = 0; }
      else if (p.ph === 'rest' && p.t >= W.rest) { p.ph = 'bare'; p.t = 0; }
    });
    if (!b.worker) return;
    b.act += dt * sp;
    if (b.act < W.farmAct) return;
    var ripe = null, bare = null;
    b.plots.forEach(function (p) {
      if (!ripe && p.ph === 'ripe') ripe = p;
      if (!bare && p.ph === 'bare') bare = p;
    });
    var tier = tierOf(eff);
    if (ripe && brings(tier, ripe)) {
      if (b.buffer < b.cap) { ripe.ph = 'rest'; ripe.t = 0; yieldOut(S, b, b.crop, eff * W.plotYield * (D.CROPS[b.crop].yield || 1)); b.act = 0; }
      else if (bare) { bare.ph = 'sprout'; bare.t = 0; b.act = 0; }
      else b.act = W.farmAct;
    }
    else if (ripe) { ripe.ph = 'rest'; ripe.t = 0; b.act = 0; }   // the farmer leaves this one: lost for the season
    else if (bare) { bare.ph = 'sprout'; bare.t = 0; b.act = 0; }
    else b.act = W.farmAct;                                   // nothing to do yet
  }
  // Harvest, prospect or auto. Harvest only takes what is there; prospect restocks (a forester plants, a miner or mason
  // looks for new outcrops, a hunter releases game, a fisher stocks a pond); auto prospects only when the supply nearby runs low.
  var MODES = { harvest: 1, prospect: 1, auto: 1, sow: 1 };
  function setMode(S, b, mode) {
    if (!MODES[mode] || S.buildings.indexOf(b) < 0) return 'not a mode';
    b.mode = mode;
    return 'ok';
  }
  function prospecting(b, low) {
    var m = b.mode || 'auto';
    if (m === 'prospect') return true;
    if (m === 'harvest') return false;
    return !!low;
  }
  // A hunter walks to the nearest wood with game, takes a bow shot (the animal may flee, so a shot can miss), harvests the meat and carries it back.
  function huntStep(S, b, dt, d) {
    if (!b.worker) return;
    var v = villagerOf(S, b.worker);
    if (!v) return;
    b.t += dt * speedOfId(S, b.worker) * stageSpeed(b);
    if (b.t < d.every || v.task || b.buffer >= b.cap) return;
    var hp = pointOf(b), w = null, wd = 1e9;
    S.woods.forEach(function (x) { if (gameIn(x) > 0) { var q = dist({ x: x.cx, y: x.cy }, hp); if (q < wd) { wd = q; w = x; } } });
    if (!w) return;                                         // no game in any wood: the hunter waits (the trees are the game's home)
    var edge = woodEdge(S, w);
    b.t = 0;
    var k = { kind: 'hunt', ref: b, i: 0, t: 0, end: hp, catch: 0 };
    k.legs = [
      walkLeg(S, hp, edge),
      actLeg(edge, D.WILD.shotTime, function () {
        var near = S.villagers.some(function (q) { return q.id !== b.worker && Math.hypot(q.x - w.cx, q.y - w.cy) <= D.WILD.fleeRange; });
        var hit = near ? D.WILD.bowHit * (1 - D.WILD.fleeMiss) : D.WILD.bowHit;     // animals run from people: a shot near others mostly misses
        if (gameIn(w) <= 0 || S.rng() >= hit) return true;                     // a miss: it ran off, and the hunter comes back empty
        var kind = w.game.deer > 0 && S.rng() < 0.5 ? 'deer' : (w.game.rabbit > 0 ? 'rabbit' : 'deer');
        takeGame(w, kind); k.catch = D.GAME[kind].meat; return true;
      }),
      walkLeg(S, edge, hp, true),
      actLeg(hp, 0.5, function () { b.buffer = Math.min(b.cap, b.buffer + k.catch); S.made.meat += k.catch; k.catch = 0; return true; })
    ];
    if (blockedTask(k)) return;
    v.task = k;
  }
  // The open square nearest a wood's middle, where a hunter can stand (the trees themselves block the middle).
  function woodEdge(S, w) {
    var cx = Math.round(w.cx), cy = Math.round(w.cy);
    for (var r = 0; r <= 4; r++) for (var x = cx - r; x <= cx + r; x++) for (var y = cy - r; y <= cy + r; y++) {
      if (Math.max(Math.abs(x - cx), Math.abs(y - cy)) !== r) continue;
      if (openCell(S, x, y)) return { x: x + 0.5, y: y + 0.5 };
    }
    return { x: w.cx, y: w.cy };
  }
  // The most animals a wood can hold: three in every ten by ten block of its trees.
  function woodCap(w) {
    var xs = w.trees.map(function (t) { return t.cx; }), ys = w.trees.map(function (t) { return t.cy; });
    if (!xs.length) return 0;
    var span = Math.max(Math.max.apply(null, xs) - Math.min.apply(null, xs), Math.max.apply(null, ys) - Math.min.apply(null, ys)) + 1;
    var blocks = Math.ceil(span / D.WILD.blockSize);
    return D.WILD.perBlock * blocks * blocks;
  }
  // A hunter releases a rabbit into the nearest wood with room; a fisher puts a fish into the nearest pond with room.
  // A building takes its inputs from one recipe: its usual inputs (uses), or its alternative (alt, such as corn for a barn).
  function inputSource(b, d) {
    var covered = function (rec) { return !!rec && Object.keys(rec).every(function (i) { return (b.inbox[i] || 0) >= rec[i]; }); };
    if (!d.uses && !d.alt) return 'uses';
    if (d.altFirst && covered(d.alt)) return 'alt';
    if (covered(d.uses)) return 'uses';
    if (covered(d.alt)) return 'alt';
    return null;
  }
  function produce(S, b, dt) {
    var d = def(b.type);
    if (b.paused) return;                                  // paused: makes nothing
    if (b.worker) { var pv = villagerOf(S, b.worker); if (pv && pv.task) return; }   // the output is made in the shop: on a trip, none
    if (d.forester) return;                                // a forester's trips are timed in step() (forestTrip); its clock is not run twice
    if (d.fish) return fishStep(S, b, dt, d);
    if (d.hunt) return huntStep(S, b, dt, d);
    if (d.miner || d.mason) return digStep(S, b, dt, d);
    if (d.farm) return farmStep(S, b, dt, (b.worker ? speedOfId(S, b.worker) : 1) * stageSpeed(b), b.worker ? effOf(S, b.worker, b.type) : 1);
    if (d.chandler) {
      // the chandler makes soap (two lard, a luxury) once there are candles to spare, otherwise candles (one lard)
      if (!b.worker) return;
      if (b.buffer >= b.cap) { b.t = d.every; return; }
      b.t += dt * speedOfId(S, b.worker) * stageSpeed(b);
      if (b.t < d.every) return;
      var soap = S.stock.candles >= 10 && (b.inbox.lard || 0) >= 2, need = soap ? 2 : 1;
      if ((b.inbox.lard || 0) < need) return;
      b.t = 0; b.inbox.lard -= need;
      yieldOut(S, b, soap ? 'soap' : 'candles', effOf(S, b.worker, b.type));
      return;
    }
    if (!d.every || !b.worker) return;
    var src = inputSource(b, d);
    if (!src) return;                                          // waiting for input
    if (b.buffer >= b.cap) { b.t = d.every; return; }
    b.t += dt * speedOfId(S, b.worker) * stageSpeed(b);
    if (b.t < d.every) return;
    b.t = 0;
    var used = d[src] || d.uses;
    for (var u in used) b.inbox[u] -= used[u];
    yieldOut(S, b, src === 'alt' && d.altMakes ? d.altMakes : d.makes, effOf(S, b.worker, b.type) * (src === 'alt' && d.altMakes ? (d.altMultiplier || 1) : (d.multiplier || 1)));   // a barn's multiplier: more feed from the same grain
  }

  // A fisher walks to the nearest pond with fish in it, fishes, and walks the catch back to the fishery.
  function fishStep(S, b, dt, d) {
    if (!b.worker) return;
    var v = villagerOf(S, b.worker);
    if (!v) return;
    b.t += dt * speedOfId(S, b.worker) * stageSpeed(b);
    if (b.t < d.every || v.task || b.buffer >= b.cap) return;
    var hp = pointOf(b), pond = null, pd = 1e9;
    S.ponds.forEach(function (p) { if (p.fish > 0 && !p.depleted) { var q = dist({ x: p.cx + 1, y: p.cy + 1 }, hp); if (q < pd && q <= D.WILD.fishReach) { pd = q; pond = p; } } });
    if (!pond) return;
    var edge = pondEdge(S, pond, hp);
    if (!edge) return;                                       // no open ground by this pond
    b.t = 0;
    var wp = { x: edge.x + 0.5, y: edge.y + 0.5 }, k = { kind: 'fish', ref: b, i: 0, t: 0, end: hp, catch: 0 };
    k.legs = [
      walkLeg(S, hp, wp),
      actLeg(wp, 1, function () { if (pond.fish <= 0 || pond.depleted) return false; pond.fish -= 1; if (pond.fish <= 0) pond.depleted = true; k.catch = D.WILD.fishMeat; return true; }),
      walkLeg(S, wp, hp, true),
      actLeg(hp, 0.5, function () { b.buffer = Math.min(b.cap, b.buffer + k.catch); S.made.fish += k.catch; k.catch = 0; return true; })
    ];
    if (blockedTask(k)) return;
    v.task = k;
  }
  // The outcrops within reach of a miner (ore) or a stone mason (stone) that still have something in them.
  function outcropNear(S, b, ore, reach) {
    var hp = pointOf(b), R = reach || W.minorRadius;
    return S.rocks.filter(function (r) { return !!r.ore === ore && r.phase > 0 && dist({ x: r.cx, y: r.cy }, hp) <= R; });
  }
  // The miner or the stone mason digs one unit at a time from the nearest outcrop of its kind; the output is hauled like anything else.
  // The miner or the stone mason walks out to the nearest outcrop of its kind, digs one unit, and walks it back to the hut.
  function digStep(S, b, dt, d) {
    var ore = !!d.miner;
    if (!b.worker || b.mode === 'prospect') return;   // prospecting: no digging
    b.t += dt * speedOfId(S, b.worker) * stageSpeed(b);
    if (b.t < d.every) return;
    var v = villagerOf(S, b.worker);
    if (!v || v.task) return;
    var ores = outcropNear(S, b, ore);
    if (!ores.length) ores = outcropNear(S, b, ore, 2 * W.minorRadius);   // none by the hut: the outcrops it has found further out
    if (!ores.length || b.buffer >= b.cap) { b.t = d.every; return; }
    var hp = pointOf(b), best = ores[0];
    ores.forEach(function (r) { if (dist({ x: r.cx, y: r.cy }, hp) < dist({ x: best.cx, y: best.cy }, hp)) best = r; });
    b.t = 0;
    var cp = { x: best.cx + 0.5, y: best.cy + 0.5 }, k = { kind: 'dig', ref: b, i: 0, t: 0, end: hp, dug: false };
    k.legs = [
      walkLeg(S, hp, cp),
      actLeg(cp, 1, function () { if (best.phase <= 0) return false; best.phase -= 1; k.dug = true; return true; }),
      walkLeg(S, cp, hp, true),
      actLeg(hp, 0.5, function () { if (k.dug) yieldOut(S, b, ore ? 'ore' : 'stone', effOf(S, b.worker, b.type)); return true; })
    ];
    if (blockedTask(k)) return;
    v.task = k;
  }
  // The minor walks out to a cell near the hut and finds a new outcrop there (mostly ore, sometimes stone).
  function prospect(S, v, b, wantOre) {
    var hp = pointOf(b), cell = null;
    // open ground near the hut; in a full town none is left that close, so the search looks twice as far after thirty tries
    for (var tries = 0; tries < 60 && !cell; tries++) {
      var rad = tries < 30 ? W.minorRadius : 2 * W.minorRadius;
      var x = Math.floor(hp.x + (S.rng() * 2 - 1) * rad), y = Math.floor(hp.y + (S.rng() * 2 - 1) * rad);
      if (x < 0 || y < 0 || x >= S.N || y >= S.N || S.occ[key(x, y)] || dist({ x: x, y: y }, STOCK) <= 2 || dist({ x: x, y: y }, hp) < 2 || dist({ x: x, y: y }, hp) > rad) continue;
      cell = { x: x, y: y };
    }
    if (!cell) return false;
    var ore = wantOre === undefined ? S.rng() < 0.85 : wantOre, cp = { x: cell.x + 0.5, y: cell.y + 0.5 };
    var k = { kind: 'prospect', ref: b, i: 0, t: 0, end: hp, doing: 'find' };
    k.legs = [
      walkLeg(S, hp, cp),
      actLeg(cp, 2, function () {
        var there = S.occ[key(cell.x, cell.y)];
        if (there && !isStump(there)) return true;
        if (there) clearStump(S, there.ref);                  // the old stump is gone: the square is open ground
        var rk = { kind: 'rock', cx: cell.x, cy: cell.y, phase: ore ? W.orePhases : W.rockPhases, worker: null, t: 0, ore: ore };
        S.rocks.push(rk); S.occ[key(cell.x, cell.y)] = { kind: 'rock', ref: rk };
        S.log.push({ t: S.t, text: 'a new ' + (ore ? 'ore' : 'stone') + ' outcrop was found' });
        return true;
      }),
      walkLeg(S, cp, hp, true)
    ];
    if (blockedTask(k)) return false;
    v.task = k;
    return true;
  }
  // A forester walks out from the hut: plants a seedling in a stump, or fells a mature tree (one that has grown all its phases).
  // A tree within reach of the town (the stockpile or a building): the forester clears it, so the ground can be built on.
  // Round a forester hut (within its minor radius) the town rule is relaxed: a tree may stand one open cell from a building, not four.
  // Without that a town filled with huts left its foresters no ground to plant in, and the foresters stood idle.
  var TOWN_TREE_GAP = 4, FOREST_TREE_GAP = 2;
  function inForesterZone(S, c) {
    return S.buildings.some(function (b) { return b.type === 'forester' && dist(c, pointOf(b)) <= W.minorRadius; });
  }
  function nearTown(S, c) {
    if (dist(c, STOCK) <= 4) return true;
    var gap = inForesterZone(S, c) ? FOREST_TREE_GAP : TOWN_TREE_GAP;
    return S.buildings.concat(S.sites).some(function (b) { return dist(c, pointOf(b)) <= gap; });
  }
  // Take a tree out altogether: its cell is free again, and no stump is left. It stops counting in its wood.
  function removeTree(S, tr) {
    var i = S.trees.indexOf(tr);
    if (i >= 0) S.trees.splice(i, 1);
    var o = S.occ[key(tr.cx, tr.cy)];
    if (o && o.ref === tr) delete S.occ[key(tr.cx, tr.cy)];
    tr.phase = 0; tr.worker = null;
    S.woods.forEach(function (w) { var j = w.trees.indexOf(tr); if (j >= 0) w.trees.splice(j, 1); });
  }
  // A free cell near a point, within radius (at least minDist away), and not in the town (within four cells of a building or the
  // stockpile; the hut the forester works from counts as a building, so its ring is not planted). Every free cell in the ring is
  // listed, shuffled, and the first that keeps the valley open is taken: where a forester plants a seedling, or a mature tree drops one.
  function freeCell(S, c, radius, minDist) {
    var cands = [];
    for (var x = Math.floor(c.x - radius); x <= Math.floor(c.x + radius); x++) for (var y = Math.floor(c.y - radius); y <= Math.floor(c.y + radius); y++) {
      if (x < 0 || y < 0 || x >= S.N || y >= S.N || S.occ[key(x, y)]) continue;
      var d = dist({ x: x, y: y }, c);
      if (d < minDist || d > radius) continue;
      if (nearTown(S, { x: x, y: y })) continue;
      cands.push({ cx: x, cy: y });
    }
    for (var i = cands.length - 1; i > 0; i--) { var j = Math.floor(S.rng() * (i + 1)), t = cands[i]; cands[i] = cands[j]; cands[j] = t; }
    var reach0 = openReach(S), slack = Math.max(12, Math.round(reach0 * 0.05));
    for (var m = 0; m < cands.length && m < 12; m++) {
      var q = cands[m];
      // a sapling is a tree: it may not cut the valley off (the same test as the valley mix)
      S.occ[key(q.cx, q.cy)] = { kind: 'tree' };
      var cut = openReach(S) < reach0 - slack;
      delete S.occ[key(q.cx, q.cy)];
      if (!cut) return q;
    }
    return null;
  }
  // Seedlings a forester plants on one trip: one at the first stage, and one more at each upgrade.
  function seedsOf(b) { return W.seedsPerTrip[Math.min(b.stage || 1, W.seedsPerTrip.length) - 1]; }
  // A seedling: a tree at its first growth phase, in free ground.
  function plantSapling(S, c) {
    var sap = { kind: 'tree', cx: c.cx, cy: c.cy, phase: 1, worker: null, t: 0, sapling: true, variant: ['round', 'pine', 'birch', 'bush'][Math.floor(S.rng() * 4)] };
    S.trees.push(sap); S.occ[key(c.cx, c.cy)] = { kind: 'tree', ref: sap };
    return sap;
  }
  // A mature tree (ten days old) drops a seedling in free ground near it, once every seedDays days. A tree being felled does not seed.
  function seedTrees(S, dt) {
    S.trees.forEach(function (tr) {
      if (tr.phase < W.treePhases || tr.worker) return;
      // a starting tree has its own age: its seed timer starts at a random point in the first interval
      if (tr.seedT === undefined) tr.seedT = S.rng() * W.seedDays * W.year;
      tr.seedT += dt;
      if (tr.seedT < W.seedDays * W.year) return;
      tr.seedT = 0;
      var c = freeCell(S, { x: tr.cx + 0.5, y: tr.cy + 0.5 }, W.seedRadius, 1);
      if (c) plantSapling(S, c);
    });
  }
  // The cells one planting trip plants: the first in free ground (near the hut, or far out on a seeding mission), then the rest close
  // beside it, up to the stage's count. Each is marked while the next is chosen, so no two share a cell.
  function plantCells(S, hp, b, far) {
    // near the hut first; when the ground round it is full, the forester goes on a seeding mission further out instead
    var first = far ? freeCell(S, hp, W.missionRadius, W.missionMin) : (freeCell(S, hp, W.minorRadius, 2) || freeCell(S, hp, W.missionRadius, W.missionMin));
    if (!first) return [];
    var cells = [first], n = seedsOf(b);
    S.occ[key(first.cx, first.cy)] = { kind: 'tree' };
    while (cells.length < n) {
      var nx = freeCell(S, { x: first.cx + 0.5, y: first.cy + 0.5 }, 2, 1);
      if (!nx) break;
      cells.push(nx); S.occ[key(nx.cx, nx.cy)] = { kind: 'tree' };
    }
    cells.forEach(function (c) { delete S.occ[key(c.cx, c.cy)]; });
    return cells;
  }
  // A forester walks out from the hut, on the job its mode sets. Harvest: fells mature trees. Prospect: plants seedlings in free ground
  // near the hut. Seeding mission (sow): plants far out and fells nothing. Auto: takes turns, a felling then a planting. A felled tree
  // leaves no stump; a planting trip plants as many seedlings as its stage allows. Clearing a tree near the town comes first.
  function forestTrip(S, v, b) {
    var hp = pointOf(b), mode = b.mode || 'auto', clear = null, cd = 1e9, mature = null, md = 1e9;
    S.trees.forEach(function (tr) {
      var q = dist({ x: tr.cx, y: tr.cy }, hp);
      var town = nearTown(S, { x: tr.cx, y: tr.cy });
      if (town && tr.phase > 0 && !tr.worker && q < cd) { cd = q; clear = tr; }     // clearing the town comes first
      if (tr.phase >= W.treePhases && !tr.worker && q < md) { md = q; mature = tr; }
    });
    if (mode === 'prospect' || mode === 'sow') mature = null;   // the planting modes fell nothing
    var fellNext = b.lastDoing !== 'fell', wantFell = mode === 'harvest' || (mode === 'auto' && fellNext);
    var target = null, doing = null, cells = [];
    if (clear) { target = clear; doing = 'clear'; }
    else if (wantFell && mature) { target = mature; doing = 'fell'; }
    else if (mode !== 'harvest') {
      cells = plantCells(S, hp, b, mode === 'sow');
      if (cells.length) doing = 'plant';
      else if (mature) { target = mature; doing = 'fell'; }
    }
    if (!doing) return false;
    var k = { kind: 'forest', ref: b, i: 0, t: 0, end: hp, amt: 0, item: 'wood', picked: false, doing: doing };
    b.lastDoing = doing;
    if (doing === 'plant') {
      k.legs = [];
      var at = hp;
      cells.forEach(function (c) {
        var p = { x: c.cx + 0.5, y: c.cy + 0.5 };
        k.legs.push(walkLeg(S, at, p));
        k.legs.push(actLeg(p, 1, function () {
          if (!S.occ[key(c.cx, c.cy)]) { plantSapling(S, c); S.log.push({ t: S.t, text: 'a seedling was planted' }); }
          return true;
        }));
        at = p;
      });
      k.legs.push(walkLeg(S, at, hp, true));
    } else {
      var tp = { x: target.cx + 0.5, y: target.cy + 0.5 };
      // felled wood is carried by the forester: to a sawmill with room for logs (it takes them like a store), else the nearest store
      var saw = consumerFor(S, b, 'wood');
      if (saw && dist(pointOf(saw), tp) > W.minorRadius * 2) saw = null;   // only a sawmill nearby
      var drop = saw ? pointOf(saw) : storePt(nearestStore(S, tp));
      k.legs = [
        walkLeg(S, hp, tp),
        actLeg(tp, 1, function () {
          if (S.trees.indexOf(target) < 0 || target.worker) return true;
          if (doing === 'clear' || target.phase >= W.treePhases) {
            removeTree(S, target);   // no stump: the cell is free again
            k.amt = W.treeWood; k.picked = true; S.made.wood += W.treeWood;
            if (doing === 'clear') S.log.push({ t: S.t, text: 'a tree was cleared near the town' });
          }
          return true;
        }),
        walkLeg(S, tp, drop),
        actLeg(drop, 0.5, function () {
          if (saw && S.buildings.indexOf(saw) >= 0) {
            var give = Math.min(k.amt, Math.max(0, storeOf(saw) - (saw.inbox.wood || 0)));
            saw.inbox.wood = (saw.inbox.wood || 0) + give;
            S.stock.wood += k.amt - give;
          } else S.stock.wood += k.amt;
          k.amt = 0; return true;
        }),
        walkLeg(S, drop, hp, true)
      ];
    }
    if (blockedTask(k)) return false;
    v.task = k;
    return true;
  }
  // Pull a building down. Refused for the Town hall, a building being upgraded, and a home with people in it.
  // What it held goes back to the stock; its cells are cleared; its workers are free for other work.
  function demolish(S, b) {
    if (S.buildings.indexOf(b) < 0) return 'no such building';
    var d = def(b.type);
    if (b.type === 'townhall') return 'the Town hall stays';
    if (b.upgrading) return 'it is being upgraded';
    S.villagers.forEach(function (v) { if (v.task && v.task.ref === b) cancelTask(S, v); });
    S.villagers.forEach(function (v) { if (v.home === b) v.home = null; });       // people who lived here are homeless now
    S.villagers.forEach(function (v) { if (v.job && v.job.ref === b) v.job = null; });
    var out = outputOf(b);
    if (out && b.buffer) S.stock[out] += b.buffer;
    for (var it in b.inbox) S.stock[it] += b.inbox[it];
    S.buildings.splice(S.buildings.indexOf(b), 1);
    S.stores = S.stores.filter(function (s) { return s.ref !== b; });
    for (var x = b.cx; x < b.cx + fw(b); x++) for (var y = b.cy; y < b.cy + fh(b); y++) delete S.occ[key(x, y)];
    S.log.push({ t: S.t, text: 'pulled down the ' + d.name.toLowerCase() });
    return 'ok';
  }

  // Pull down a site that is still being built: what was delivered goes back to the stock, and the builders are free.
  function pullDownSite(S, s) {
    if (S.sites.indexOf(s) < 0) return 'no such site';
    if (s.upgrade) return 'it is being upgraded';
    S.villagers.forEach(function (v) { if (v.task && v.task.ref === s) cancelTask(S, v); });
    for (var it in s.got) if (s.got[it]) S.stock[it] += s.got[it];
    for (var x = s.cx; x < s.cx + fw(s); x++) for (var y = s.cy; y < s.cy + fh(s); y++) if (S.occ[key(x, y)] && S.occ[key(x, y)].ref === s) delete S.occ[key(x, y)];
    S.sites.splice(S.sites.indexOf(s), 1);
    S.log.push({ t: S.t, text: 'pulled down a site' });
    return 'ok';
  }

  // ---- trees and rocks (a worker on a job cuts or quarries them) ----
  function nextNear(S, v, kind, from) {
    var list = kind === 'tree' ? S.trees : S.rocks, best = null, bd = 5;
    list.forEach(function (r) {
      if (r.phase <= 0 || r.worker || r.ore || r.sapling) return;
      var d = Math.max(Math.abs(r.cx - from.cx), Math.abs(r.cy - from.cy));
      if (d < bd) { bd = d; best = r; }
    });
    if (best) assign(S, v.id, kind, best);
  }
  function cycleFor(S, r, every) {
    return every + 2 * dist({ x: r.cx, y: r.cy }, storePt(nearestStore(S, { x: r.cx, y: r.cy }))) * W.walk;
  }
  // Growth: a tree below mature grows a phase every saplingGrow seconds (three phases: ten days), unless a worker is cutting it.
  function growSaplings(S, dt) {
    S.trees.forEach(function (tr) {
      if (tr.phase >= W.treePhases || tr.worker) return;
      tr.t += dt;
      if (tr.t < W.saplingGrow) return;
      tr.t = 0; tr.phase += 1;
      if (tr.phase >= W.treePhases) { tr.sapling = false; S.log.push({ t: S.t, text: 'a sapling has grown into a tree' }); }
    });
  }
  function gather(S, dt) {
    S.trees.forEach(function (tr) {
      if (tr.phase <= 0 || !tr.worker) return;
      var v = villagerOf(S, tr.worker);
      if (!v) { tr.worker = null; return; }
      tr.t += dt * speedOf(S, v);
      if (tr.t < cycleFor(S, tr, W.treeEvery)) return;
      tr.t = 0; tr.phase--;
      S.stock.wood += W.treeWood; S.made.wood += W.treeWood;
      if (tr.phase === 0) { removeTree(S, tr); releaseJob(v); nextNear(S, v, 'tree', tr); }
    });
    S.rocks.forEach(function (rk) {
      if (rk.phase <= 0 || !rk.worker) return;
      var v = villagerOf(S, rk.worker);
      if (!v) { rk.worker = null; return; }
      rk.t += dt * speedOf(S, v);
      if (rk.t < cycleFor(S, rk, W.rockEvery)) return;
      rk.t = 0; rk.phase--;
      S.stock.stone += W.rockStone; S.made.stone += W.rockStone;
      if (rk.phase === 0) { rk.worker = null; releaseJob(v); nextNear(S, v, 'rock', rk); }
    });
  }

  // ---- people: growing up, births, families moving in ----
  function moveOut(S, v) {
    var h = null, here = pointOf(v.home || { cx: 0, cy: 0, size: 1 });
    S.buildings.forEach(function (b) {
      if (!def(b.type).home || b === v.home || !roomIn(S, b)) return;
      if (!h || dist(pointOf(b), here) < dist(pointOf(h), here)) h = b;
    });
    if (h) { v.home = h; v.waiting = false; S.log.push({ t: S.t, text: 'a grown child moved into a home' }); }
    else if (!v.waiting) { v.waiting = true; S.log.push({ t: S.t, text: 'a grown child needs a house' }); }
  }
  // The chance of dying in a year at this age: log-linear between the points in W.deathCurve.
  function deathChance(age) {
    var c = W.deathCurve;
    if (age < c[0][0]) return 0;
    if (age >= c[c.length - 1][0]) return 1;
    for (var i = 0; i < c.length - 1; i++) {
      if (age >= c[i][0] && age < c[i + 1][0]) {
        var f = (age - c[i][0]) / (c[i + 1][0] - c[i][0]);
        return Math.exp(Math.log(c[i][1]) + f * (Math.log(c[i + 1][1]) - Math.log(c[i][1])));
      }
    }
    return 0;
  }
  function passAway(S, v) {
    cancelTask(S, v);
    releaseJob(v);
    S.villagers.splice(S.villagers.indexOf(v), 1);
    S.log.push({ t: S.t, text: 'an elder passed away at ' + Math.floor(v.age) });
  }
  function growPeople(S, dt) {
    S.villagers.slice().forEach(function (v) {
      var was = isAdult(v);
      v.age += dt / W.year;
      if (!was && isAdult(v) && v.home) moveOut(S, v);
      // once a year (on each birthday from 50), an old person may die
      if (Math.floor(v.age) > v.yearMark) {
        v.yearMark = Math.floor(v.age);
        if (S.rng() < deathChance(v.age)) passAway(S, v);
      }
    });
  }
  function births(S) {
    // a home with room is kept open for local adults first: its hold starts when the room appears and ends when the room is taken
    S.buildings.forEach(function (b) { if (def(b.type).home) b.roomSince = roomIn(S, b) ? (b.roomSince === undefined ? S.t : b.roomSince) : undefined; });
    S.buildings.forEach(function (h) {
      var d = def(h.type);
      if (!d.home) return;
      // a home holds its adults and kids together: grown children who wait for a house still take a place
      var ms = members(S, h), adults = ms.filter(isAdult).length, kids = ms.length - adults;
      // an adult past childbearingEnd has no more children: only the parents under it can have one
      var fertile = ms.filter(function (m) { return isAdult(m) && m.age < W.childbearingEnd; });
      // a family has a child only when everyone in it has eaten lately (a hungry family does not grow)
      var fed = ms.every(function (m) { return S.t - m.lastMeal <= hungerOf(m); });
      // a pregnancy: the mother (an adult woman) carries the child for a while, then it is born (see birthsDue)
      var expecting = ms.some(function (m) { return m.pregnant; });
      if (!expecting && fed && fertile.length >= 2 && kids < homeKids(h) && ms.length < homeAdults(h) + homeKids(h) && S.rng() < W.birthChance) {
        var parents = fertile.slice(0, 2);
        var mother = parents.filter(function (p) { return p.sex === 'f'; })[0];
        if (mother) {
          mother.pregnant = true;
          mother.dueAt = S.t + W.pregnancy * W.year;
          mother.partner = parents.filter(function (p) { return p !== mother; })[0].id;
          S.log.push({ t: S.t, text: 'a baby is on the way' });
        }
      }
    });
    S.villagers.forEach(function (v) { if (v.waiting && isAdult(v)) moveOut(S, v); });
    birthsDue(S);
  }
  // A pregnancy comes to term: the child is born at the mother's home, with the genes and expertise of both parents.
  function birthsDue(S) {
    S.villagers.slice().forEach(function (mother) {
      if (!mother.pregnant || S.t < mother.dueAt) return;
      mother.pregnant = false;
      var father = villagerOf(S, mother.partner), h = mother.home;
      if (!h || !father) return;   // the father is gone: the pregnancy ends
      var kid = addPerson(S, { age: 0, home: h, genes: inheritGenes(S, mother, father) });
      if (h.type === 'cottage' || h.type === 'manor') {
        // a cottage or manor family passes its expertise on: the child takes its expertise from a parent chosen at random (4 Dec rule),
        // for the time on a job and for each trade (a trade only one parent has is taken from that parent or not at all)
        kid.trained = S.rng() < 0.5 ? mother.trained : father.trained;
        var trades = {};
        [mother, father].forEach(function (p) { Object.keys(p.trades).forEach(function (tt) { trades[tt] = true; }); });
        Object.keys(trades).forEach(function (tt) { var p = S.rng() < 0.5 ? mother : father; kid.trades[tt] = p.trades[tt] || 0; });
      } else {
        // a natural expertise: the child starts with a quarter of the best of its parents' expertise and trades
        kid.trained = 0.25 * Math.max(mother.trained, father.trained);
        [mother, father].forEach(function (p) { for (var tt in p.trades) kid.trades[tt] = Math.max(kid.trades[tt] || 0, 0.25 * p.trades[tt]); });
      }
      S.log.push({ t: S.t, text: 'a child was born' });
    });
  }
  function immigrate(S) {
    // families come to a valley that has bread or meat to spare
    if (available(S, 'bread') + available(S, 'meat') < 4) return;
    if (S.rng() >= W.immigrantChance) return;
    var homes = S.buildings.filter(function (b) { return roomIn(S, b) && S.t - (b.doneAt || 0) >= 2 * W.year && b.roomSince !== undefined && S.t - b.roomSince >= W.homeHold * W.year; });
    if (!homes.length) return;
    var single = homes.filter(function (b) { return adultsIn(S, b) === 1; });
    var h = single.length && S.rng() < 0.7 ? single[Math.floor(S.rng() * single.length)] : homes[Math.floor(S.rng() * homes.length)];
    addPerson(S, { age: 20 + Math.floor(S.rng() * 15), home: h });
    S.log.push({ t: S.t, text: 'a family from the road moved in' });
  }

  // ---- goals and stars ----
  function countBuilt(S, type) { return S.buildings.filter(function (b) { return b.type === type; }).length; }
  function goalValue(S, g) {
    if (g.t === 'built') return countBuilt(S, g.b);
    if (g.t === 'res') return S.villagers.length;
    if (g.t === 'made') return S.made[g.item] || 0;
    if (g.t === 'stock') return S.stock[g.item] || 0;
    if (g.t === 'fed') return S.fedRun;
    return 0;
  }
  function goalProgress(S, g) { return { have: Math.min(goalValue(S, g), g.n), need: g.n }; }
  function checkGoals(S) {
    S.goalsDone = S.level.goals.map(function (g) { return goalValue(S, g) >= g.n; });
    if (S.goalsDone.every(Boolean) && !S.done && !S.level.free) {
      S.done = true;
      var took = S.t - (S.levelStart || 0);                  // par counts from when this level began
      S.stars = took <= S.level.par * 0.7 ? 3 : took <= S.level.par ? 2 : 1;
    }
  }

  // ---- saving and loading the valley. Objects that refer to each other are saved as their index in a list. ----
  // Tasks in progress are not saved: the people go back to waiting for work when a save is loaded.
  function serialize(S) {
    var bIdx = new Map(), tIdx = new Map(), rIdx = new Map(), sIdx = new Map();
    S.buildings.forEach(function (b, i) { bIdx.set(b, i); });
    S.trees.forEach(function (t, i) { tIdx.set(t, i); });
    S.rocks.forEach(function (r, i) { rIdx.set(r, i); });
    S.sites.forEach(function (s, i) { sIdx.set(s, i); });
    function refOf(o) {
      if (bIdx.has(o)) return ['b', bIdx.get(o)];
      if (tIdx.has(o)) return ['t', tIdx.get(o)];
      if (rIdx.has(o)) return ['r', rIdx.get(o)];
      return null;
    }
    return {
      v: 1, level: S.level.id, allowed: S.allowed, decor: S.decor, t: S.t, levelStart: S.levelStart, done: S.done, stars: S.stars,
      stock: S.stock, made: S.made, fedRun: S.fedRun, schoolSince: S.schoolSince, nextId: S.nextId, nextBirth: S.nextBirth, nextImmigrant: S.nextImmigrant,
      jobBoard: S.jobBoard.map(function (b) { return bIdx.get(b); }), dispatchT: S.dispatchT, regrowT: S.regrowT || 0, fishT: S.fishT || 0, tradeT: S.tradeT || 0, taxT: S.taxT || 0,
      villagers: S.villagers.map(function (v) {
        return { id: v.id, age: v.age, sex: v.sex, genes: v.genes, home: v.home ? bIdx.get(v.home) : null, waiting: !!v.waiting, trained: v.trained, pregnant: !!v.pregnant, dueAt: v.dueAt, partner: v.partner,
          trades: v.trades, lastMeal: v.lastMeal, yearMark: v.yearMark, x: v.x, y: v.y, job: v.job && refOf(v.job.ref) ? { kind: v.job.kind, ref: refOf(v.job.ref) } : null };
      }),
      buildings: S.buildings.map(function (b) {
        var o = Object.assign({}, b);
        delete o.upgrading;
        o.haulers = 0; o.runners = 0; o.meals = 0;
        return o;
      }),
      sites: S.sites.map(function (s) {
        var o = Object.assign({}, s);
        o.upgrade = s.upgrade ? bIdx.get(s.upgrade) : null;
        return o;
      }),
      trees: S.trees.map(function (t) { return Object.assign({}, t); }),
      rocks: S.rocks.map(function (r) { return Object.assign({}, r); }),
      woods: S.woods.map(function (w) { return { cx: w.cx, cy: w.cy, game: w.game, spots: w.spots.map(function (s) { return Object.assign({}, s); }), trees: w.trees.map(function (t) { return tIdx.get(t); }) }; }),
      ponds: S.ponds.map(function (p) { return Object.assign({}, p); }), N: S.N, rivers: S.rivers, stockAt: [STOCK.x, STOCK.y],
      stores: S.stores.map(function (st) { return { x: st.x, y: st.y, start: !!st.start, ref: st.ref ? bIdx.get(st.ref) : null }; })
    };
  }
  function deserialize(d) {
    var lv = D.levelById(d.level);
    if (!lv || d.v !== 1) throw new Error('not a valley save');
    if (d.stockAt) { STOCK.x = d.stockAt[0]; STOCK.y = d.stockAt[1]; }
    var decor = d.decor || defaultDecor(d.level);
    var S = {
      level: lv, t: d.t, rng: rng(hashId(d.level) + Math.floor(d.t)), stock: d.stock, reserved: zero(), made: d.made,
      sites: [], buildings: [], stores: [], trees: [], rocks: [], woods: [], ponds: [], occ: {}, villagers: [], builders: [],
      camp: { camp: true, cx: STOCK.x, cy: STOCK.y, size: 1, meals: 0 }, done: d.done, stars: d.stars, goalsDone: [],
      fedRun: d.fedRun, schoolSince: d.schoolSince, log: [], nextId: d.nextId, nextBirth: d.nextBirth, nextImmigrant: d.nextImmigrant, dispatchT: d.dispatchT,
      violations: 0, lastViolation: null, allowed: d.allowed, decor: decor, levelStart: d.levelStart, regrowT: d.regrowT, fishT: d.fishT,
      tradeT: d.tradeT, taxT: d.taxT, jobBoard: []
    };
    RES.forEach(function (k) { if (S.stock[k] === undefined) S.stock[k] = 0; if (S.made[k] === undefined) S.made[k] = 0; });
    S.trees = d.trees.map(function (t) { return Object.assign({}, t); });
    S.rocks = d.rocks.map(function (r) { return Object.assign({}, r); });
    S.buildings = d.buildings.map(function (b) { return Object.assign({}, b, { haulers: 0, runners: 0, meals: 0 }); });
    S.ponds = d.ponds.map(function (p) { return Object.assign({}, p); });
    S.N = d.N || N; S.rivers = d.rivers || [];
    // a wood keeps only the trees still standing: a layout saved before a felled tree left its wood holds an empty reference (null)
    // an old save has counts but no places: its counts wait in legacy until the map is set (below)
    S.woods = d.woods.map(function (w) {
      var old = !w.spots;
      return { cx: w.cx, cy: w.cy, game: { rabbit: old ? 0 : (w.game.rabbit || 0), deer: old ? 0 : (w.game.deer || 0) }, spots: old ? [] : w.spots.map(function (s) { return Object.assign({}, s); }),
        legacy: old ? { rabbit: w.game.rabbit || 0, deer: w.game.deer || 0 } : null, trees: w.trees.map(function (i) { return S.trees[i]; }).filter(Boolean) };
    }).filter(function (w) { return w.trees.length > 0; });
    S.stores = d.stores.map(function (st) { return { x: st.x, y: st.y, start: st.start, ref: st.ref != null ? S.buildings[st.ref] : undefined }; });
    // nobody is carrying after a load (the tasks are not saved), so whatever a site had claimed is on no one's back: claim nothing
    S.sites = d.sites.map(function (s) { return Object.assign({}, s, { claimed: zero(), upgrade: s.upgrade != null ? S.buildings[s.upgrade] : undefined }); });
    S.sites.forEach(function (s) { if (s.upgrade) s.upgrade.upgrading = s; });
    S.villagers = d.villagers.map(function (v) {
      return { id: v.id, age: v.age, sex: v.sex, genes: v.genes, home: v.home != null ? S.buildings[v.home] : null, waiting: v.waiting, trained: v.trained, pregnant: !!v.pregnant, dueAt: v.dueAt, partner: v.partner,
        trades: v.trades || {}, lastMeal: v.lastMeal, yearMark: v.yearMark, x: v.x, y: v.y, job: null, task: null };
    });
    d.villagers.forEach(function (v, i) {
      if (!v.job) return;
      var r = v.job.ref;
      var ref = r[0] === 'b' ? S.buildings[r[1]] : r[0] === 't' ? S.trees[r[1]] : S.rocks[r[1]];
      S.villagers[i].job = { kind: v.job.kind, ref: ref };
    });
    // the map: every cell that is taken, as it was
    S.rivers.forEach(function (r) { S.occ[key(r.x, r.y)] = { kind: 'river' }; });
    S.occ[key(STOCK.x, STOCK.y)] = { kind: 'stock' };
    S.buildings.forEach(function (b) { for (var x = b.cx; x < b.cx + fw(b); x++) for (var y = b.cy; y < b.cy + fh(b); y++) S.occ[key(x, y)] = { kind: 'building', ref: b }; });
    S.sites.forEach(function (s) { if (s.upgrade) return; for (var x = s.cx; x < s.cx + fw(s); x++) for (var y = s.cy; y < s.cy + fh(s); y++) S.occ[key(x, y)] = { kind: 'site', ref: s }; });
    S.trees.forEach(function (t) { S.occ[key(t.cx, t.cy)] = { kind: 'tree', ref: t }; });
    S.rocks.forEach(function (r) { S.occ[key(r.cx, r.cy)] = { kind: 'rock', ref: r }; });
    S.ponds.forEach(function (p) { for (var x = p.cx; x < p.cx + 2; x++) for (var y = p.cy; y < p.cy + 2; y++) S.occ[key(x, y)] = { kind: 'water' }; });
    // a save from before the animals had places: each animal is set down now, on open ground near its wood's trees
    S.woods.forEach(function (w) {
      if (!w.legacy) return;
      var n = w.legacy;
      w.legacy = null;
      ['rabbit', 'deer'].forEach(function (k) { for (var j = 0; j < n[k]; j++) addGame(S, w, k); });
    });
    S.builders = [];
    S.jobBoard = (d.jobBoard || []).map(function (i) { return S.buildings[i]; }).filter(Boolean);
    S.goalsDone = lv.goals.map(function (g) { return goalValue(S, g) >= g.n; });   // the goals as they stand in the save
    return S;
  }
  // The valley carries on: the next level begins in the same world (the same map, buildings, people and stock).
  // The buildings it allows are added to those already allowed; its goals and par are its own.
  function nextLevel(S, id) {
    var lv = D.levelById(id);
    if (!lv) return 'no such level';
    S.level = lv;
    var oldN = gridN(S), newN = sizeFor(levelIndex(id));
    if (newN > oldN) { var w = (newN - oldN) / 2; shiftWorld(S, w); S.N = newN; growRing(S, oldN, w); S.log.push({ t: S.t, text: 'the valley grew by a ring' }); }
    ensureMix(S);
    S.levelStart = S.t;
    S.done = false;
    S.stars = 0;
    S.goalsDone = [];
    S.allowed = (S.allowed || []).concat(lv.allow).filter(function (t, i, a) { return a.indexOf(t) === i; });
    return 'ok';
  }
  // Checks that the rules hold: no negative stock, no full buffer over its cap, no home over its cap.
  function check(S) {
    var bad = [];
    RES.forEach(function (k) {
      if (S.stock[k] < 0) bad.push('stock ' + k);
      if (S.reserved[k] < 0) bad.push('reserved ' + k);
    });
    S.buildings.forEach(function (b) {
      if (b.buffer < 0 || b.buffer > b.cap) bad.push('buffer ' + b.type);
      var d = def(b.type);
      if (d.home && adultsIn(S, b) > homeAdults(b)) bad.push('adults in ' + b.type);
      if (d.home && kidsIn(S, b) > homeKids(b)) bad.push('kids in ' + b.type);
      // a grown child with no room may stay in the parents' home (it moves out when a home opens): they are not a breach
      if (d.home && members(S, b).filter(function (v) { return !(isAdult(v) && v.waiting); }).length > homeAdults(b) + homeKids(b)) bad.push('people in ' + b.type);
    });
    if (bad.length) { S.violations += bad.length; S.lastViolation = bad[0]; }
  }

  function step(S, dt) {
    if (S.done && !S.continuing) return;      // a finished level stops, unless the player keeps building it
    var night = isNight(S);
    if (night) dt = dt * W.nightSpeed;     // night: people sleep at home and the world runs fast
    if (night) S.villagers.forEach(function (v) { v.lastMeal += dt; });   // asleep, nobody gets hungry
    S.t += dt;
    if (!night) growPeople(S, dt);
    if (!night) gather(S, dt);
    if (!night) growSaplings(S, dt);
    if (!night) seedTrees(S, dt);
    if (!night) S.buildings.forEach(function (b) {
      var bd = def(b.type);
      if (!b.worker || b.paused || !(bd.forester || bd.miner || bd.mason)) return;
      var v = villagerOf(S, b.worker);
      if (!v || v.task) return;
      if (bd.forester) {
        b.t += dt * speedOfId(S, b.worker);
        if (b.t >= bd.every && forestTrip(S, v, b)) b.t = 0;
        return;
      }
      // the miner keeps three ore outcrops (the mason three stone ones) near the hut: when there are fewer, it goes out to prospect
      var ore = !!bd.miner;
      b.prospectT = (b.prospectT || 0) + dt;
      if (b.prospectT >= W.prospectEvery && prospecting(b, outcropNear(S, b, ore).length < W.minorKeep)) { if (prospect(S, v, b, ore)) b.prospectT = 0; }
    });
    if (!night) S.buildings.forEach(function (b) { produce(S, b, dt); });
    // catches arrive at the lodge after the walk
    S.buildings.forEach(function (b) {
      if (!b.pending) return;
      b.pending = b.pending.filter(function (p) {
        if (S.t < p.at) return true;
        b.buffer = Math.min(b.cap, b.buffer + p.meat);
        S.made[b.makes || 'meat'] = (S.made[b.makes || 'meat'] || 0) + p.meat;
        return false;
      });
    });
    pruneGame(S);                                   // an animal whose square a tree or building now covers moves off
    S.regrowT = (S.regrowT || 0) + dt;
    if (S.regrowT >= W.year * D.WILD.spawnEveryDays) {
      // every standing tree spawns game (about three-quarters of one, with variation); a wood never holds more than its cap,
      // and each new animal is set down on open ground near that wood's trees
      S.regrowT = 0;
      S.woods.forEach(function (w) {
        var standing = w.trees.filter(function (t) { return t.phase > 0; }).length;
        var add = Math.round(standing * D.WILD.spawnFactor * (1 - D.WILD.spawnVariation + 2 * D.WILD.spawnVariation * S.rng()));
        var cap = woodCap(w);
        for (var i = 0; i < add && gameIn(w) < cap; i++) { if (!addGame(S, w, S.rng() < 0.6 ? 'rabbit' : 'deer')) break; }
      });
    }
    S.fishT = (S.fishT || 0) + dt;
    if (S.fishT >= W.year / D.WILD.fishRefillsPerDay) {
      S.fishT = 0;
      S.ponds.forEach(function (p) { if (p.fish < p.cap) p.fish += 1; if (p.depleted && p.fish >= Math.ceil(p.cap / 2)) p.depleted = false; });
    }
    // The tax collector: while the counting house has a worker, every cottage and manor with people in it pays once a day.
    if (S.buildings.some(function (b) { return b.type === 'counting' && b.worker; })) {
      S.taxT = (S.taxT || 0) + dt;
      if (S.taxT >= W.year) {
        S.taxT = 0;
        S.buildings.forEach(function (h) {
          var rate = D.TAX[h.type];
          if (rate && members(S, h).length > 0) S.stock.coins += rate;
        });
      }
    }
    S.buildings.forEach(function (b) {
      if (!def(b.type).bank || !b.worker) return;   // the caravan comes while a merchant keeps the market
      b.caravanT = (b.caravanT || 0) + dt * stageSpeed(b);   // an upgraded market's caravans come sooner and carry more
      if (b.caravanT >= W.year) { b.caravanT = 0; caravan(S, b); }   // a caravan a day
    });
    var school = staffed(S, 'school');       // a school teaches only while a teacher is on the job
    schoolEnrolment(S, school, dt);
    if (!night) S.villagers.forEach(function (v) {
      if (v.enrolled) { v.trained += dt * W.schoolBonus; return; }   // enrolled adults study; they do not work
      if (!v.job) return;
      v.trained += dt * (school ? W.schoolBonus : 1);   // time on a job makes an expert; a school speeds it
      var bt = v.job.kind === 'building' ? v.job.ref.type : v.job.kind;
      v.trades[bt] = (v.trades[bt] || 0) + dt * (school ? W.schoolBonus : 1);   // and trains in that trade
    });
    S.dispatchT += dt;
    S.buildings.forEach(function (b) {
      var d = def(b.type);
      if (!needsWorker(d) || b.worker) { b.vacantSince = null; return; }
      if (b.vacantSince == null) b.vacantSince = S.t;
      if (S.t - b.vacantSince >= W.postAfter && S.jobBoard.indexOf(b) < 0) S.jobBoard.push(b);
    });
    if (S.dispatchT >= 0.5 && !night) { S.dispatchT = 0; dispatch(S); fillBoard(S); }
    if (!night) S.villagers.forEach(function (v) { if (v.task) stepTask(S, v, dt); });
    pruneGame(S);                                   // a seedling planted on this step's walk takes an animal's square: that animal moves off now, not next step
    if (!night && S.t >= S.nextBirth) { S.nextBirth += W.birthEvery; births(S); }
    if (!night && S.t >= S.nextImmigrant) { S.nextImmigrant += W.immigrantEvery; immigrate(S); }
    S.fedRun += dt;
    if (S.villagers.some(function (v) { return S.t - v.lastMeal > hungerOf(v); })) S.fedRun = 0;
    check(S);
    checkGoals(S);
  }

  // ---- autoplay: the plan a player can follow, one step each game second. The balance tools and the
  // page's Watch mode both call autoplayAct, so a recorded plan replays the same way in both.
  // plan: { order: [types to place, in turn], gate: sites open at once, prio: workplace staffing order,
  //         treesFirst: people on trees before workplaces, autoHouse: add a home when workplaces wait, spare: adults kept free to carry }
  function autoplayStart(plan) { return { queue: plan.order.slice(), lastJob: {}, bad: null, log: [] }; }
  function staffPlan(S, plan) {
    var short = S.sites.some(function (site) {
      return Object.keys(site.cost).some(function (item) { return S.stock[item] < site.cost[item] - site.got[item] - site.claimed[item]; });
    });
    if (S.sites.length && !short) return;
    var free = S.villagers.filter(function (v) { return !v.job && v.age >= W.adultAge; });
    var targets = [];
    var addBuildings = function () {
      S.buildings.slice().sort(function (x, y) {
        var rx = plan.prio.indexOf(x.type) < 0 ? 99 : plan.prio.indexOf(x.type), ry = plan.prio.indexOf(y.type) < 0 ? 99 : plan.prio.indexOf(y.type);
        return rx - ry;
      }).forEach(function (b) {
        var d = def(b.type);
        if ((d.every || d.farm) && !b.worker && !b.paused) targets.push({ kind: 'building', ref: b });
      });
    };
    var addWork = function () {
      S.trees.forEach(function (t) { if (t.phase > 0 && !t.worker) targets.push({ kind: 'tree', ref: t }); });
      S.rocks.forEach(function (r) { if (r.phase > 0 && !r.worker) targets.push({ kind: 'rock', ref: r }); });
    };
    // wood or stone running low: people go to the trees and rocks first (a mason needs stone to be built)
    var low = (S.stock.wood || 0) < 3 || (S.stock.stone || 0) < 3;
    if (short || plan.treesFirst || low) { addWork(); addBuildings(); } else { addBuildings(); addWork(); }
    // the carriers the assist keeps free (with the assist on) and the plan's own spare, whichever is more
    var keep = Math.max(plan.spare || 0, carryReserveOf(S));
    free.slice(keep).forEach(function (v) {
      var t = targets.shift();
      if (t) assign(S, v.id, t.kind, t.ref);
    });
  }
  // One step of the plan. Returns nothing; st.bad is set (and the plan stops) if the game refuses a place.
  // st.choose (optional) picks the next place: { type, cx, cy }, or nothing to take the plan's own next one.
  function autoplayAct(S, plan, st) {
    if (st.bad) return;
    if (st.queue.length && S.sites.length < plan.gate + (st.stalled ? 2 : 0)) {
      var pick = st.choose ? st.choose(S, st) : null;
      if (st.choose && !pick) return;     // the assist found no square outside the ring: it waits rather than pack the stockpile
      if (!pick) {
        var c = nearestFree(S, st.queue[0]);
        if (!c) { st.bad = 'no room for ' + st.queue[0]; return; }
        pick = { type: st.queue[0], cx: c.cx, cy: c.cy };
      }
      if (st.checkIn && S.level.free && st.built % 2 === 1) {      // every other new build waits for the player (see brainStart)
        if (!st.waiting) {
          st.waiting = pick;
          st.log.push({ t: Math.round(S.t * 10) / 10, text: 'check in: may I build a ' + def(pick.type).name.toLowerCase() + ' at ' + pick.cx + ',' + pick.cy + '? ' + strategyWhy(st, pick.type) });
        }
        if (!st.approved) return;
        pick = st.waiting; st.waiting = null; st.approved = false;
      }
      var why = place(S, pick.type, pick.cx, pick.cy);
      if (why !== 'ok') {
        // a square that was free when it was asked for may not be free once approved: the assist picks again, it is not stopped
        if (st.checkIn && S.level.free) { if (st.queue.indexOf(pick.type) >= 0) st.queue.splice(st.queue.indexOf(pick.type), 1); st.log.push({ t: Math.round(S.t * 10) / 10, text: 'the square is taken now: the assist picks another place' }); return; }
        st.bad = 'refused ' + pick.type + ': ' + why; return;
      }
      st.built = (st.built || 0) + 1;
      st.queue.splice(st.queue.indexOf(pick.type), 1);
      st.log.push({ t: Math.round(S.t * 10) / 10, text: 'place ' + pick.type + ' at ' + pick.cx + ',' + pick.cy });
    }
    if (plan.autoHouse && !st.queue.length) {
      var empty = S.buildings.filter(function (b) { var x = def(b.type); return (x.every || x.farm) && !b.worker; }).length;
      var free = S.villagers.filter(function (v) { return !v.job && !v.task && v.age >= W.adultAge; }).length;
      var homing = S.sites.some(function (x) { return x.type === 'house'; });
      if (empty > free && !homing && S.buildings.some(function (b) { return b.type === 'townhall'; }) && S.stock.wood >= 10 && S.stock.stone >= 6) {
        var h = nearestFree(S, 'house');
        if (h) { place(S, 'house', h.cx, h.cy); st.log.push({ t: Math.round(S.t * 10) / 10, text: 'place house (auto) at ' + h.cx + ',' + h.cy }); }
      }
    }
    staffPlan(S, plan);
    S.villagers.forEach(function (v) {
      var key = v.job ? (v.job.kind === 'building' ? v.job.ref.type : v.job.kind) : null;
      if (key && key !== st.lastJob[v.id]) st.log.push({ t: Math.round(S.t * 10) / 10, text: 'villager ' + v.id + ' (age ' + Math.floor(v.age) + ') to ' + key });
      st.lastJob[v.id] = key;
    });
  }

  // ---- the balancer: the assist watches the valley's stock, housing and workers, and queues what fixes
  // the shortfall. It adds one building at a time, only when the stock can pay for it, so the valley grows
  // a step at a time with stock to spare. A workplace is paused (its worker is pulled off) when the
  // building work has no one free, and is started again when someone is free.
  var FOOD_KINDS = ['bread', 'meat', 'fish', 'cheese', 'eggs', 'sausages', 'fancybread', 'corn'];
  var ASSIST_LABOUR = TUNE.labour;  // the builder share with the assist on (the player's own share is WORK.laborShare)
  var CARRY_SHARE = TUNE.carryShare;     // the assist keeps this share of the people free to carry (at least one)
  var AMPLE = TUNE.ample;            // stock of an item that counts as ample: a workplace making it may be paused
  var FOOD_PER_PERSON = 1;   // the stock of food the balancer keeps, in meals per person
  function countOf(S, t) { return S.buildings.concat(S.sites).filter(function (b) { return b.type === t; }).length; }
  function homeCapacity(S) {
    return S.buildings.reduce(function (n, b) { var d = def(b.type); return n + (d.home ? (d.adults || 0) + (d.kids || 0) : 0); }, 0);
  }
  // The first thing the valley lacks, in order: the food chain, then a home, then the wood and stone to keep building.
  // Three tiers. Tier 1: the base buildings (huts, shacks, the town hall, foresters, stores) and the tier 1 list in
  // js/c4-data.js, with the farm, mill and bakery chain. Tier 2 opens at fifty people. From a hundred people the
  // balancer upgrades producers instead of building tier 3. Goal buildings are not tiered: a level needs them.
  var BASE_BUILDINGS = ['house', 'shack', 'townhall', 'forester', 'store'];
  var TIER2_AT = 50, UPGRADE_AT = TUNE.upgradeAt;   // producers are upgraded from this many people (the level density target: see TUNE)
  function tierOf(t) {
    if (BASE_BUILDINGS.indexOf(t) >= 0 || D.TIER1.indexOf(t) >= 0 || t === 'bakery') return 1;
    if (D.TIER2.indexOf(t) >= 0) return 2;
    if (D.TIER3.indexOf(t) >= 0) return 3;
    return 0;
  }
  var LOW_MATERIAL = TUNE.lowMaterial;
  var RICH_WOOD = TUNE.richWood, RICH_STONE = TUNE.richStone;
  var IDLE_CHAIN = TUNE.idleChain, IDLE_HOARD = TUNE.idleHoard;   // free play: idle hands go to a production chain, not to more raw huts, once the raw stock is hoarded
  var PARALLEL = TUNE.parallel;      // buildings the assist keeps under way at once while the stock is rich (1: one at a time)
  var HOME_SIZE = 5;                 // people a new home takes in (a house: two adults and three children)
  function carryShare(S) { return S.level && S.level.free ? TUNE.freeCarryShare : TUNE.carryShare; }   // free play keeps more hands free to carry
  function homeSlack(S) { return S.level && S.level.free ? TUNE.freeHomeSlack : TUNE.homeSlack; }
  var HOME_SLACK = TUNE.homeSlack;   // a home is queued when the people (plus this many) would not fit
  var MARKET_AT = TUNE.marketAt;     // people at which the assist builds a market (0: never)   // stone below this, with no mason, calls for the first mason
  // stock to build with freely: wood and stone well beyond what the next building costs
  function richStock(S) { return (S.stock.wood || 0) + 2 * (S.stock.planks || 0) >= RICH_WOOD && (S.stock.stone || 0) >= RICH_STONE; }
  // buildings under way at once: free play only (the levels keep one at a time: 5-3, with its rich start, got slower), and only while the stock is rich
  function parallelNow(S) { return S.level.free && richStock(S) ? PARALLEL : 1; }
  function balanceNeeds(S, st) {
    var people = S.villagers.length, food = FOOD_KINDS.reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0);
    var tierOk = function (t) {
      var tier = tierOf(t);
      return tier === 1 || (tier === 2 && people >= TIER2_AT);
    };
    var allowed = function (t) { return S.allowed.indexOf(t) >= 0 && tierOk(t); };
    // free play: hunting lodges and fisheries stop at their start counts; a home that needs goods made first waits for them
    var queuedOf = function (t) { return st.queue.filter(function (q) { return q === t; }).length; };
    var startCap = { hunting: D.WILD.startHunting, fishery: D.WILD.startFishing };
    // a mason needs an outcrop to work: no more masons than there are stone outcrops (a mason with no stone near it only stands idle)
    var stoneOutcrops = S.rocks.filter(function (k) { return !k.ore && k.phase > 0; }).length;
    var out = [], add = function (t) {
      if (!t || out.indexOf(t) >= 0) return;
      if (S.level.free && startCap[t] !== undefined && countOf(S, t) + queuedOf(t) >= startCap[t]) return;
      if (t === 'mason' && countOf(S, 'mason') + queuedOf('mason') >= Math.max(1, stoneOutcrops)) return;
      if (missingNeeds(S, t)) return;
      out.push(t);
    };
    var homesUnder = S.sites.concat(st.queue.map(function (t) { return { type: t }; })).filter(function (x) { return x.type === 'house' || x.type === 'shack'; }).length;
    var homing = homesUnder >= parallelNow(S);   // with stock to spare, several homes go up at once
    // no forester and little standing wood: the first forester comes before everything (nothing else makes wood)
    if (countOf(S, 'forester') === 0 && allowed('forester') && S.trees.filter(function (t) { return t.phase > 0; }).length < 6) add('forester');
    // resource huts keep pace with the people: a target number at each size of village (D.ASSIST.ratio), added while the stock they make is short.
    // Foresters come early, because the trees they plant take a while to grow.
    Object.keys(D.ASSIST.ratio).forEach(function (t) {
      var r = D.ASSIST.ratio[t], want = 0;
      r.steps.forEach(function (x) { if (people >= x[0]) want = x[1]; });
      var have = countOf(S, t) + st.queue.filter(function (q) { return q === t; }).length;
      if (!allowed(t) || have >= want) return;
      if (have > 0 && !S.villagers.some(function (v) { return !v.job && !v.task && isAdult(v); })) return;   // a hut with no one to work it only makes the others short-handed
      var short = r.stock ? (S.stock[r.stock] || 0) + (r.stock === 'wood' ? 2 * (S.stock.planks || 0) : 0) < r.comfort : food < r.food * FOOD_PER_PERSON * people;
      if (t === 'mason' && have === 0) short = (S.stock.stone || 0) < LOW_MATERIAL;                 // the first quarry only when stone really runs low
      if (t === 'mason' && food < FOOD_PER_PERSON * people && countOf(S, 'mason') > 0) return;   // the people eat before a second quarry
      if (t === 'mason' && !S.rocks.some(function (k) { return k.phase > 0 && !k.ore; })) return;
      if (t === 'fishery' && !S.ponds.length) return;
      if (short) add(t);
    });
    // a goal's building is needed whatever the stock: the goal cannot be met without it
    (S.level.goals || []).forEach(function (g) {
      if (g.t !== 'built' || S.allowed.indexOf(g.b) < 0) return;   // a goal's building is not tiered
      if (missingNeeds(S, g.b)) return;                             // a cottage cannot be placed before the cloth is made: its makers come first
      var have = countOf(S, g.b) + st.queue.filter(function (t) { return t === g.b; }).length;
      if (have >= g.n) return;
      // a building paid in planks needs a sawmill first: the prerequisite comes from its cost, not from the objective
      if (costOf(g.b).planks && countOf(S, 'sawmill') === 0 && allowed('sawmill')) add('sawmill');
      add(g.b);
    });
    // carriers: about a tenth of the people are free adults, to carry the stock while the rest work
    var freeAdults = S.villagers.filter(function (v) { return !v.job && isAdult(v); }).length;
    var carriers = Math.max(1, Math.ceil(carryShare(S) * people));
    // homes (free play): when the valley is short of homes, a manor is preferred, then a cottage, then a shack; a hut is the last. A manor houses
    // the most people for its goods (the owner's rule), so it goes first once its goods can be queued. Each home's makers (and their inputs)
    // are queued first; add() holds a home until its goods exist. Tier 2 homes open at 50 people (allowed).
    if (S.level.free && people + homeSlack(S) > homeCapacity(S)) {
      // the phase of the valley: shacks early, cottages mid game (from the stage 2 population), manors late (from stage 3)
      var order = people >= D.UNLOCK.homeStage3 ? ['manor', 'cottage'] : people >= D.UNLOCK.homeStage2 ? ['cottage', 'shack'] : ['shack'];   // from a hundred people: no more huts or shacks (their price has doubled twice, D.HOME_COST)
      order.forEach(function (h) {
        if (!allowed(h)) return;
        homeChain(S, h).forEach(function (t) { if (allowed(t)) add(t); });
        add(h);
      });
    }
    if ((people + homeSlack(S) > homeCapacity(S) + HOME_SIZE * homesUnder || freeAdults < carriers) && !homing) { if (people < D.UNLOCK.homeStage3 && allowed('house')) add('house'); if (people < D.UNLOCK.homeStage3 && allowed('shack')) add('shack'); }
    // food grows with the people: farms about one for every fifteen, a mill and a bakery for every two farms,
    // a hunting lodge for every twenty-five, and a fishery
    var farmsWant = Math.ceil(people / 15);
    if (food < FOOD_PER_PERSON * people || (S.level.free && food < 2 * people)) {   // free play keeps the grain chain running a little ahead
      [['farm', farmsWant], ['mill', Math.ceil(farmsWant / 2)], ['bakery', Math.ceil(farmsWant / 2)], ['hunting', Math.ceil(people / 25)], ['fishery', 1]]
        .forEach(function (c) { if (countOf(S, c[0]) < c[1] && allowed(c[0])) add(c[0]); });
      // from fifty people a tavern serves the meat as sausages (a tier 2 food)
      if (people >= TIER2_AT && food < FOOD_PER_PERSON * people && countOf(S, 'bar') < 2) { if (allowed('bar')) add('bar'); }   // two taverns at most for the food short; more would crowd out the homes
    }
    // the market is the bank: once the village is this big, a caravan each day sells the surplus and brings what is short
    if (MARKET_AT > 0 && people >= MARKET_AT && countOf(S, 'market') + st.queue.filter(function (q) { return q === 'market'; }).length === 0 && allowedNow(S, 'market')) add('market');
    // a surplus is used, not left to pile up: meat goes to the tavern, grain to the brewery (both tier 2, from fifty people)
    if ((S.stock.meat || 0) >= 200 && countOf(S, 'bar') < 2) { if (allowed('bar')) add('bar'); }
    if ((S.stock.grain || 0) >= 200 && countOf(S, 'brewery') < 1) { if (allowed('brewery')) add('brewery'); }
    if (false) {
    }
    // surplus: wood and stone in stock go into homes and useful workplaces, not left to pile up
    var surplus = S.level.free && (S.stock.wood || 0) >= 300 && (S.stock.stone || 0) >= 150;   // free play only: the goals decide the levels
    if (surplus && !homing && allowed('shack') && people < D.UNLOCK.homeStage3 && homeCapacity(S) < people + 6) add('shack');
    if (surplus) ['forester', 'mason', 'store'].forEach(function (t) { if (countOf(S, t) < 2 && allowed(t)) add(t); });
    // unemployed: adults with no workplace (beyond the carriers) get one
    if (S.level.free && freeAdults - carriers >= 3) {
      if (!IDLE_CHAIN) {
        ['forester', 'mason', 'hunting', 'fishery'].sort(function (x, y) { return countOf(S, x) - countOf(S, y); })
          .forEach(function (t) { if (allowed(t)) add(t); });
      } else {
        // a raw hut only while what it makes is short; otherwise the idle hands go to the next link of a production chain
        var hoard = { forester: (S.stock.wood || 0) + 2 * (S.stock.planks || 0) >= IDLE_HOARD, mason: (S.stock.stone || 0) >= IDLE_HOARD / 2,
          hunting: food >= people * IDLE_HOARD / 20, fishery: food >= people * IDLE_HOARD / 20 };
        // many free adults: the wood and stone workplaces are built even with a hoard, and the foresters fell mature trees (harvest mode)
        if (freeAdults - carriers >= 6) { hoard.forester = false; hoard.mason = false; S.buildings.forEach(function (b) { if (b.type === 'forester' && (b.mode || 'auto') === 'auto') setMode(S, b, 'harvest'); }); }
        ['forester', 'mason', 'hunting', 'fishery'].sort(function (x, y) { return countOf(S, x) - countOf(S, y); })
          .forEach(function (t) { if (allowed(t) && !hoard[t]) add(t); });
        var chain = ['farm', 'mill', 'bakery', 'sawmill', 'barn', 'pasture', 'cheesemaker', 'store', 'school', 'brewery', 'sheepfold', 'weaver', 'tailor', 'bar'];
        for (var ci = 0; ci < chain.length; ci++) if (allowed(chain[ci]) && countOf(S, chain[ci]) === 0 && out.indexOf(chain[ci]) < 0) { add(chain[ci]); break; }
      }
    }
    // wood comes from the foresters' trees: one forester for every ten people, more when the wood runs low
    var foresters = countOf(S, 'forester');
    if (foresters === 0 && S.stock.wood < 12 && allowed('forester')) add('forester');
    if (S.stock.wood < 12 && foresters < 3 && allowed('forester')) add('forester');   // wood is the first thing short in most valleys
    if (S.level.free && S.stock.wood < 60 && foresters < Math.ceil(people / 10) && allowed('forester')) add('forester');
    if (S.stock.stone < 6 && countOf(S, 'mason') === 0 && allowed('mason')) add('mason');
    return out;
  }
  // Suggestions for the player, one at a time and not more than every four minutes: a chain the valley could use.
  // The assist does not build these; the player can.
  function assistSuggest(S, st) {
    if (st.lastSuggest != null && S.t - st.lastSuggest < 240) return;
    var idle = S.villagers.filter(function (v) { return !v.job && isAdult(v); }).length;
    var said = null, has = function (t) { return countOf(S, t) === 0 && S.allowed.indexOf(t) >= 0; };
    if (idle >= 4 && S.allowed.indexOf('forester') >= 0 && countOf(S, 'forester') < 3) said = 'Some people have no work. A forester or a mason would give them a job.';
    else if ((S.stock.grain || 0) >= 150 && has('brewery')) said = 'Grain is piling up. A brewery would turn it into beer.';
    else if ((S.stock.meat || 0) >= 150 && has('bar')) said = 'Meat is piling up. A tavern would serve it as a sausage.';
    else if ((S.stock.stone || 0) >= 200 && has('school')) said = 'Stone is building up. A school would train the workers.';
    if (said) { st.lastSuggest = S.t; st.log.push({ t: Math.round(S.t * 10) / 10, text: 'suggest: ' + said }); }
  }
  // The makers a home needs before it can be built: the makers of its goods, and of their inputs, and any building it needs built.
  // A building already standing is taken as working, so its own inputs are not walked again.
  function makerFor(item) { return item === 'sausages' ? 'bar' : item === 'soap' ? 'chandlery' : item === 'meat' ? 'sty' : makerOf(item); }
  function homeChain(S, type) {
    var out = [], seen = {};
    var visit = function (t, depth) {
      if (!t || seen[t] || depth > 12 || countOf(S, t) > 0) return;
      seen[t] = true;
      var d = D.BUILD[t];
      if (!d) return;
      Object.keys(d.uses || {}).forEach(function (item) { visit(makerFor(item), depth + 1); });
      if (t === 'bar') visit('sty', depth + 1);                                  // the tavern's meat comes from a pig sty
      ((d.needs && d.needs.made) || []).forEach(function (item) { visit(makerFor(item), depth + 1); });
      ((d.needs && d.needs.built) || []).forEach(function (b) { visit(b, depth + 1); });
      out.push(t);
    };
    var d = D.BUILD[type];
    ((d.needs && d.needs.made) || []).forEach(function (item) { visit(makerFor(item), 1); });
    ((d.needs && d.needs.built) || []).forEach(function (b) { visit(b, 1); });
    return out;
  }
  // Free play: homes grow with the people. When the homes are short, the next stage of a cottage or manor is built (stage 2 at 50 people, stage 3 at 100).
  function upgradeHomes(S, st) {
    if (!S.level.free || S.sites.some(function (x) { return x.upgrade; })) return;
    if (S.villagers.length + homeSlack(S) <= homeCapacity(S)) return;
    if (S.stock.coins < 10) return;
    var homes = S.buildings.filter(function (b) { return def(b.type).tiers && (b.stage || 1) < 3 && !b.upgrading; });
    for (var i = 0; i < homes.length; i++) {
      if (upgrade(S, homes[i]) === 'ok') { st.log.push({ t: Math.round(S.t * 10) / 10, text: 'upgrade the ' + def(homes[i].type).name.toLowerCase() + ' to stage ' + ((homes[i].stage || 1) + 1) }); return; }
    }
  }
  // From a hundred people, the food and home buildings are upgraded (a second stage makes more, a third more still).
  function balanceUpgrades(S, st) {
    if (S.villagers.length < UPGRADE_AT || S.sites.some(function (x) { return x.upgrade; })) return;
    if (S.stock.coins < 10) return;
    var order = ['mill', 'bakery', 'farm', 'hunting', 'fishery', 'bar'];
    for (var i = 0; i < order.length; i++) {
      var b = S.buildings.filter(function (x) { return x.type === order[i] && (x.stage || 1) < 3 && !x.upgrading; })[0];
      if (b && upgrade(S, b) === 'ok') { st.log.push({ t: Math.round(S.t * 10) / 10, text: 'upgrade the ' + def(b.type).name.toLowerCase() + ': the valley is big enough to make more' }); return; }
    }
  }
  // Pause one workplace when building work waits for someone and no one is free; start paused ones again when free.
  var PLANKS_ENOUGH = TUNE.planksEnough;   // planks in stock (each worth two wood) at which the sawmill stops and leaves the logs to the sites
  function balanceWorkers(S, st) {
    // the sawmill stops while planks pile up and wood is short (the wood goes to the food and the homes), and starts again when planks run low
    // every sawmill (a second one used to keep eating the wood while the first was paused)
    S.buildings.filter(function (b) { return b.type === 'sawmill'; }).forEach(function (saw) {
      if (!saw.paused && (S.stock.planks || 0) >= PLANKS_ENOUGH && (S.stock.wood || 0) < 2 * PLANKS_ENOUGH) {
        saw.paused = true; saw.pausedByAssist = 'planks';
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'pause the sawmill: planks are plentiful and the wood is wanted' });
      } else if (saw.paused && saw.pausedByAssist === 'planks' && (S.stock.planks || 0) < PLANKS_ENOUGH / 3) {
        saw.paused = false; saw.pausedByAssist = null;
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'start the sawmill again: the planks are running low' });
      }
      // no wood at all: the sawmill gives up its logs, so a forester (nine wood) can be built
      if (!saw.paused && (S.stock.wood || 0) < 12 && countOf(S, 'forester') === 0) {
        saw.paused = true; saw.pausedByAssist = 'wood';
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'pause the sawmill: the valley needs the wood for a forester' });
      } else if (saw.paused && saw.pausedByAssist === 'wood' && ((S.stock.wood || 0) >= 30 || countOf(S, 'forester') > 0)) {
        saw.paused = false; saw.pausedByAssist = null;
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'start the sawmill again: there is wood to spare' });
      }
    });
    // standing wood is short: foresters plant fresh saplings (their default plants only stumps away from the town)
    var standing = S.trees.filter(function (t) { return t.phase > 0; }).length;
    S.buildings.filter(function (b) { return b.type === 'forester' && b.mode !== 'prospect' && b.mode !== 'harvest'; }).forEach(function (b) {
      if (standing < 6) { setMode(S, b, 'prospect'); st.log.push({ t: Math.round(S.t * 10) / 10, text: 'the forester plants new saplings: the valley is short of standing wood' }); }
    });
    gatherWhenShort(S, st);
    pauseSurplus(S, st);
    pauseHoard(S, st);
    var free = S.villagers.filter(function (v) { return !v.job && !v.task && isAdult(v); }).length;
    var waiting = S.sites.some(function (x) { return complete(x) && x.labour < x.need && x.crew < W.crewMax; });
    st.paused = st.paused || [];
    if (waiting && free === 0 && st.paused.length === 0) {
      // only a workplace whose output is ample in stock is paused: its worker is spared without the valley going short
      var cand = S.buildings.filter(function (b) {
        var d = def(b.type), out = outputOf(b);
        return (d.every || d.farm) && b.worker && !b.paused && out && ((S.stock[out] || 0) >= AMPLE || st.stalled);
      })[0];
      if (cand) {
        var v = villagerOf(S, cand.worker);
        if (v) releaseJob(v);
        cand.paused = true; cand.worker = null; st.paused.push(cand);
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'pause the ' + def(cand.type).name.toLowerCase() + ': its worker is needed for the building' });
      }
    } else if (st.paused.length && free >= 2 && !waiting) {
      var b = st.paused.shift(); b.paused = false;
      st.log.push({ t: Math.round(S.t * 10) / 10, text: 'start the ' + def(b.type).name.toLowerCase() + ' again: there are people to spare' });
    }
  }
  // A workplace whose goods pile up (SURPLUS or more) while another working building waits for one of its inputs is
  // paused, and the inputs it holds go back to the stock for the one that needs them (three mills turning grain into
  // flour, with a hundred flour in stock, left a brewery dry). It starts again once its goods run below SURPLUS_LOW.
  var SURPLUS = TUNE.surplus, SURPLUS_LOW = TUNE.surplusLow;
  // A forester or a stone mason stops while its goods are hoarded (wood, a plank counting two; stone), and starts again when the stock
  // falls. Its trees and outcrops stay where they are; the worker goes to the building work or to a chain. Free play only.
  var HOARD = { forester: [TUNE.hoardWood, TUNE.hoardWoodLow], mason: [TUNE.hoardStone, TUNE.hoardStoneLow] };
  function pauseHoard(S, st) {
    if (!S.level.free) return;
    S.buildings.forEach(function (b) {
      var h = HOARD[b.type];
      if (!h) return;
      var ample = b.type === 'forester' ? (S.stock.wood || 0) + 2 * (S.stock.planks || 0) : (S.stock.stone || 0);
      if (!b.paused && ample >= h[0]) {
        var v = b.worker && villagerOf(S, b.worker);
        if (v) releaseJob(v);
        b.paused = true; b.worker = null; b.pausedByAssist = 'hoard';
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'pause the ' + def(b.type).name.toLowerCase() + ': the ' + (b.type === 'forester' ? 'wood' : 'stone') + ' is piling up' });
      } else if (b.paused && b.pausedByAssist === 'hoard' && ample < h[1]) {
        b.paused = false; b.pausedByAssist = null;
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'start the ' + def(b.type).name.toLowerCase() + ' again: the ' + (b.type === 'forester' ? 'wood' : 'stone') + ' is running low' });
      }
    });
  }
  function pauseSurplus(S, st) {
    S.buildings.forEach(function (b) {
      var d = def(b.type), out = outputOf(b);
      if (!d.uses || !out || b.type === 'sawmill') return;           // the sawmill has its own rule (planks and wood)
      if (b.paused && b.pausedByAssist === 'surplus') {
        if ((S.stock[out] || 0) < SURPLUS_LOW) {
          b.paused = false; b.pausedByAssist = null;
          st.log.push({ t: Math.round(S.t * 10) / 10, text: 'start the ' + def(b.type).name.toLowerCase() + ' again: the ' + out + ' is running low' });
        }
        return;
      }
      if (b.paused || (S.stock[out] || 0) < SURPLUS) return;
      var input = Object.keys(d.uses).filter(function (i) { return wantedBy(S, i, b); })[0];
      if (!input) return;
      var v = b.worker && villagerOf(S, b.worker);
      if (v) releaseJob(v);
      b.paused = true; b.worker = null; b.pausedByAssist = 'surplus';
      for (var it in b.inbox) { S.stock[it] += b.inbox[it]; b.inbox[it] = 0; }
      st.log.push({ t: Math.round(S.t * 10) / 10, text: 'pause the ' + def(b.type).name.toLowerCase() + ': there is ' + out + ' to spare, and its ' + input + ' is wanted elsewhere' });
    });
  }
  // Another working building (not b) is short of this item for its next cycle.
  function wantedBy(S, item, b) {
    return S.buildings.some(function (c) {
      var d = def(c.type);
      return c !== b && c.worker && !c.paused && d.uses && d.uses[item] && (c.inbox[item] || 0) < d.uses[item] && def(c.type).makes !== def(b.type).makes;
    });
  }
  // Sites waiting for wood or stone that the stock cannot give: up to two people fell trees (or quarry rocks) until it
  // is in stock again. A free adult goes first; otherwise a workplace whose goods are plentiful is paused and its worker
  // goes (never one that makes building materials). When the stock has some to spare, they go back and it starts again.
  var GATHER_MAX = TUNE.gatherMax, GATHER_DONE = TUNE.gatherDone;
  var MATERIAL_MAKERS = ['forester', 'mason', 'sawmill', 'mine', 'charcoal'];
  function gatherWhenShort(S, st) {
    // a woodcutter or quarrier who has run out of work nearby: the workplace they came from starts again
    st.gather = (st.gather || []).filter(function (g) {
      var v = villagerOf(S, g.vid), on = !!(v && v.job && v.job.kind === g.kind);
      if (!on && g.from && S.buildings.indexOf(g.from) >= 0 && g.from.pausedByAssist === 'gather') { g.from.paused = false; g.from.pausedByAssist = null; }
      return on;
    });
    ['wood', 'stone'].forEach(function (item) {
      var kind = item === 'wood' ? 'tree' : 'rock', need = 0;
      S.sites.forEach(function (site) { if (site.cost[item]) need += Math.max(0, site.cost[item] - site.got[item] - site.claimed[item]); });
      var mine = st.gather.filter(function (g) { return g.item === item; });
      var short = need > available(S, item);
      // free play: when many adults stand idle and the stock is low, idle hands fell trees or quarry rocks even with no site waiting
      // (only when every workplace is staffed: an unstaffed workplace is a job the AI is still missing, and it comes first)
      var idleHands = !!(S.level && S.level.free) && idleAdults(S) >= TUNE.freeHarvestIdle && available(S, item) < GATHER_DONE &&
        !S.buildings.some(function (b) { var d = def(b.type); return needsWorker(d) && !b.worker && !b.paused; });
      if ((short || idleHands) && mine.length < GATHER_MAX) {
        var spots = (item === 'wood' ? S.trees : S.rocks).filter(function (r) { return r.phase > 0 && !r.worker && !r.ore; });
        if (!spots.length) return;
        var v = S.villagers.filter(function (u) { return !u.job && !u.task && isAdult(u); })[0], from = null;
        if (!v && !short) return;                       // idle hands only: a workplace is never paused for them
        if (!v) {
          from = S.buildings.filter(function (b) {
            var d = def(b.type), out = outputOf(b);
            return (d.every || d.farm) && b.worker && !b.paused && out && MATERIAL_MAKERS.indexOf(b.type) < 0 && (S.stock[out] || 0) >= AMPLE;
          }).sort(function (a, b) { return (S.stock[outputOf(b)] || 0) - (S.stock[outputOf(a)] || 0); })[0] || null;
          v = from && villagerOf(S, from.worker);
          if (!v || v.task) return;
        }
        var p = vpos(v), spot = spots.sort(function (a, b) { return dist({ x: a.cx, y: a.cy }, p) - dist({ x: b.cx, y: b.cy }, p); })[0];
        if (from) { releaseJob(v); from.paused = true; from.worker = null; from.pausedByAssist = 'gather'; }
        if (assign(S, v.id, kind, spot) === 'ok') {
          st.gather.push({ vid: v.id, from: from, item: item, kind: kind });
          st.log.push({ t: Math.round(S.t * 10) / 10, text: (from ? 'pause the ' + def(from.type).name.toLowerCase() + ': its worker ' : 'a free hand ') +
            (item === 'wood' ? 'fells trees' : 'quarries stone') + (short ? ', the building sites are waiting for ' + item : ', idle hands with ' + item + ' low') });
        } else if (from) { from.paused = false; from.pausedByAssist = null; }
      } else if (mine.length && !short && available(S, item) >= GATHER_DONE) {
        mine.forEach(function (g) {
          var v = villagerOf(S, g.vid);
          if (v && v.job && v.job.kind === kind) releaseJob(v);
          if (g.from && S.buildings.indexOf(g.from) >= 0 && g.from.pausedByAssist === 'gather') { g.from.paused = false; g.from.pausedByAssist = null; }
        });
        st.gather = st.gather.filter(function (g) { return g.item !== item; });
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'there is ' + item + ' to spare: the ' + (item === 'wood' ? 'woodcutters' : 'quarriers') + ' go back to their own work' });
      }
    });
  }
  // Queues the building that fixes the shortfall in front of the plan, one at a time, when its cost is in stock.
  function balanceQueue(S, st) {
    if (st.urgent && st.queue.indexOf(st.urgent) >= 0) return;   // the last fix is still waiting to be placed
    st.urgent = null;
    if (S.sites.length >= parallelNow(S) && !st.stalled) return;   // one building under way at a time (several when the stock is rich), unless stalled
    var pick = balanceNeeds(S, st).filter(function (t) {        // the first fix the stock can pay for
      var cost = costOf(t, S);
      // a plank pays for two wood (the sim swaps them when wood runs out)
      var wood = (S.stock.wood || 0) + 2 * (S.stock.planks || 0);
      return Object.keys(cost).every(function (k) { return k === 'wood' ? wood >= cost[k] : k === 'planks' ? (S.stock.planks || 0) >= cost[k] : (S.stock[k] || 0) >= cost[k]; });
    })[0];
    if (!pick) return;                                           // wait for the stock: no overbuilding
    st.queue.unshift(pick); st.urgent = pick; st.urgentAt = S.t;
    st.log.push({ t: Math.round(S.t * 10) / 10, text: 'queue a ' + def(pick).name.toLowerCase() + ': the valley needs it' });
  }

  // ---- objectives, dissected: each goal becomes the buildings it needs, prerequisites first. The assist keeps
  // this list as its strategy and builds from it once the economy is stable (see strategyStep).
  // The building that makes an item: the first in this preference order, else any building whose output it is.
  var MAKER_PREF = { grain: 'farm', flour: 'mill', bread: 'bakery', planks: 'sawmill', wood: 'forester', stone: 'mason', meat: 'hunting', fish: 'fishery',
    milk: 'pasture', cheese: 'cheesemaker', feed: 'barn', eggs: 'coop', honey: 'apiary', wool: 'sheepfold', cloth: 'weaver', clothing: 'tailor',
    beer: 'brewery', ore: 'mine', charcoal: 'charcoal', iron: 'forge', tools: 'smithy', remedy: 'apothecary', herbs: 'herbs', lard: 'butcher',
    candles: 'chandlery', oil: 'oilpress', brass: 'brassworks', runes: 'runetower', care: 'hospital', sausages: 'bar', fancybread: 'bakery' };
  function makerOf(item) {
    if (MAKER_PREF[item]) return MAKER_PREF[item];
    var t = Object.keys(D.BUILD).filter(function (k) { return D.BUILD[k].makes === item && k !== 'store'; })[0];
    return t || null;
  }
  function dissect(S, lv) {
    var order = [], seen = {};
    var visit = function (t, depth) {
      if (!t || seen[t] || depth > 12) return;
      seen[t] = true;
      var d = D.BUILD[t];
      if (!d) return;
      if (costOf(t).planks) visit('sawmill', depth + 1);                       // planks first
      Object.keys(d.uses || {}).forEach(function (item) { visit(makerOf(item), depth + 1); });   // inputs first
      ((d.needs && d.needs.made) || []).forEach(function (item) { visit(makerOf(item), depth + 1); });   // a cottage needs cheese and cloth made first
      ((d.needs && d.needs.built) || []).forEach(function (b) { visit(b, depth + 1); });                  // a manor needs a school built first
      if (d.farm) { /* a farm needs nothing */ }
      order.push(t);
    };
    (lv.goals || []).forEach(function (g) {
      if (g.t === 'built') { visit(g.b, 0); }
      else if (g.t === 'made' || g.t === 'stock') { visit(makerOf(g.item), 0); }
      else if (g.t === 'res') { visit('house', 0); }
    });
    // the list asks for each building once; the strategy counts how many the goals need
    var need = {};
    (lv.goals || []).forEach(function (g) { if (g.t === 'built') need[g.b] = Math.max(need[g.b] || 0, g.n); });
    return order.map(function (t) { return { type: t, n: need[t] || 1 }; });
  }
  // The economy is stable when the food covers the people, a carrier is free, and no building is waiting on materials.
  function economyStable(S) {
    var people = S.villagers.length;
    var food = FOOD_KINDS.reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0);
    var freeAdults = S.villagers.filter(function (v) { return !v.job && isAdult(v); }).length;
    var carriers = Math.max(1, Math.ceil(carryShare(S) * people));
    var waiting = S.sites.some(function (x) { return !complete(x); });
    return food >= FOOD_PER_PERSON * people && freeAdults >= carriers && !waiting && S.sites.length <= 1;
  }
  // While the valley is stalled, a site that is short of an input gets the building that makes that input
  // (planks: a sawmill; wood: a forester; stone: a mason; anything else: its maker from the objectives).
  function unblockStep(S, st) {
    if (!st.stalled || st.urgent) return;
    var sites = S.sites.filter(function (x) { return !complete(x) && !x.upgrade; });
    for (var i = 0; i < sites.length; i++) {
      var site = sites[i];
      for (var item in site.cost) {
        var missing = site.cost[item] - site.got[item] - site.claimed[item];
        if (missing <= 0) continue;
        var maker = item === 'planks' ? 'sawmill' : item === 'wood' ? 'forester' : makerOf(item);
        if (!maker || S.allowed.indexOf(maker) < 0 || countOf(S, maker) > 0) continue;   // built already: its output is on the way
        if (st.queue.indexOf(maker) >= 0) return;
        st.queue.unshift(maker); st.urgent = maker; st.urgentAt = S.t;
        st.log.push({ t: Math.round(S.t * 10) / 10, text: 'the ' + def(site.type).name.toLowerCase() + ' waits for ' + item + ': build a ' + def(maker).name.toLowerCase() + ' for it' });
        return;
      }
    }
  }
  // Once stable, the next strategy building is queued (if the goals still need it and nothing else is queued).
  function strategyStep(S, st) {
    if (!st.strategy || !st.strategy.length || st.urgent) return;
    // A valley short of food may not wait for its open sites: hungry people do not build, so the food makers go first, up to three sites.
    var FOOD_MAKERS = ['farm', 'hunting', 'fishery', 'mill', 'bakery'];
    var fed = FOOD_KINDS.reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0) >= FOOD_PER_PERSON * S.villagers.length;
    if (fed ? (S.sites.length || !economyStable(S)) : S.sites.length >= 3) return;
    var next = null;
    // the first step of the strategy that is still short and can be placed (a step that cannot be placed yet does not hold up the others)
    st.strategy.forEach(function (x) {
      if (next || (st.cool && st.cool[x.type] > S.t) || S.allowed.indexOf(x.type) < 0 || missingNeeds(S, x.type)) return;
      if (!fed && FOOD_MAKERS.indexOf(x.type) < 0) return;
      if (countOf(S, x.type) + st.queue.filter(function (t) { return t === x.type; }).length < x.n) next = x.type;
    });
    if (!next) return;
    var cost = costOf(next, S);
    var wood = (S.stock.wood || 0) + 2 * (S.stock.planks || 0);
    var pay = Object.keys(cost).every(function (k) { return k === 'wood' ? wood >= cost[k] : (S.stock[k] || 0) >= cost[k]; });
    if (!pay) return;
    st.queue.unshift(next); st.urgent = next; st.urgentAt = S.t;
    st.log.push({ t: Math.round(S.t * 10) / 10, text: 'strategy: the economy is steady, so build the ' + def(next).name.toLowerCase() + ' for the goals' });
  }

  // ---- AI assist: a helper that plays alongside the player. Before each building it looks a little
  // way ahead: it tries each kind of building the plan still asks for, on the nearest free squares,
  // plays each choice forward on a copy of the valley for a while (the rest of the plan, staffing included),
  // and takes the one that gets the most goals met soonest. The player can take over at any time.
  function cloneValley(S) { return deserialize(JSON.parse(JSON.stringify(serialize(S)))); }
  // Where the assist builds. Town buildings fill a district round its centre, a cell apart so the town has paths and
  // room; when a district has no spaced square left, the assist starts a new one further out (a store goes there
  // first). Resource huts go to the outskirts, beside their trees, rocks, ore or water, with open ground round them
  // to plant and prospect in. If nothing fits that way, the nearest free square will do (small valleys).
  var ASSIST_RING = 3;        // cells (walking) kept open round the stockpile for the assist's buildings
  var DISTRICT = TUNE.district;           // a district reaches this far (cells) from its centre
  var OUTSKIRTS = { forester: 'tree', hunting: 'tree', mason: 'rock', mine: 'ore', fishery: 'water', charcoal: 'tree' };
  var TOWN_GAP = 1;           // open cells kept between two town buildings
  var HUT_REACH = TUNE.hutReach;         // a resource hut stands at most this far (cells) beyond the town's edge
  var HUT_GAP = 2;            // and round a resource hut (it plants and prospects round it)
  function placedRects(S) {
    return S.buildings.concat(S.sites.filter(function (x) { return !x.upgrade; })).map(function (b) { return { x: b.cx, y: b.cy, w: fw(b), h: fh(b), type: b.type }; });
  }
  // the open cells between a footprint and the nearest other building (edge to edge, by rows and columns)
  function gapTo(rects, cx, cy, w, h) {
    var g = 99;
    rects.forEach(function (r) {
      var dx = Math.max(r.x - (cx + w), cx - (r.x + r.w), 0), dy = Math.max(r.y - (cy + h), cy - (r.y + r.h), 0);
      g = Math.min(g, Math.max(dx, dy));
    });
    return g;
  }
  function allowedNow(S, type) { return (S.allowed || S.level.allow).indexOf(type) >= 0 || unlockedNow(S, type); }
  function hubsOf(S, st) {
    if (!st) return [{ x: STOCK.x, y: STOCK.y }];
    // after a load the assist starts afresh: each store it built stands in a district, so the districts come back from them
    if (!st.hubs) st.hubs = [{ x: STOCK.x, y: STOCK.y }].concat(S.buildings.filter(function (b) {
      return b.type === 'store' && Math.abs(b.cx - STOCK.x) + Math.abs(b.cy - STOCK.y) > DISTRICT;
    }).map(function (b) { return { x: b.cx, y: b.cy }; }));
    return st.hubs;
  }
  // how much of a hut's resource lies within reach of a square, and how much open ground (for planting and prospecting)
  function resourceNear(S, kind, cx, cy, r) {
    var n = 0;
    if (kind === 'tree') S.trees.forEach(function (t) { if (t.phase > 0 && Math.abs(t.cx - cx) <= r && Math.abs(t.cy - cy) <= r) n++; });
    else if (kind === 'rock' || kind === 'ore') S.rocks.forEach(function (k) { if (k.phase > 0 && !!k.ore === (kind === 'ore') && Math.abs(k.cx - cx) <= r && Math.abs(k.cy - cy) <= r) n++; });
    else if (kind === 'water') S.ponds.forEach(function (p) { if (Math.abs(p.cx - cx) <= r && Math.abs(p.cy - cy) <= r) n += 4; });
    return n;
  }
  function openNear(S, cx, cy, r) {
    var n = 0;
    for (var x = cx - r; x <= cx + r; x++) for (var y = cy - r; y <= cy + r; y++) if (x >= 0 && y >= 0 && x < S.N && y < S.N && !S.occ[key(x, y)]) n++;
    return n;
  }
  // The squares to try for a building, best first (up to n of them). st (the assist's state) holds the districts.
  function freeSquares(S, type, n, st) {
    if (missingNeeds(S, type)) return [];                  // not placeable yet (the cottage waits for cloth): no square, and no new district for it
    var f = footOf(type), rects = placedRects(S), hubs = hubsOf(S, st), hut = OUTSKIRTS[type];
    var town = rects.filter(function (r) { return !OUTSKIRTS[r.type]; });
    var edge = 0;   // how far the town reaches from its nearest district centre
    var homeRects = rects.filter(function (r) { return r.type === 'house' || r.type === 'shack' || r.type === 'cottage' || r.type === 'manor'; });   // the homes already placed
    town.forEach(function (r) { hubs.forEach(function (h) { edge = Math.max(edge, Math.min(99, Math.abs(r.x - h.x) + Math.abs(r.y - h.y))); }); });
    var scored = [];
    for (var x = 0; x < S.N; x++) for (var y = 0; y < S.N; y++) {
      var d0 = Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y);
      if (d0 < ASSIST_RING) continue;
      if (freeArea(S, x, y, f.w, f.h)) continue;            // the cheap test first; the full one only for the best
      var gap = gapTo(rects, x, y, f.w, f.h), hd = 1e9;
      // the store of a new district goes in that district; everything else in the nearest one
      (type === 'store' && st && st.newHub ? [st.newHub] : hubs).forEach(function (h) { hd = Math.min(hd, Math.abs(x - h.x) + Math.abs(y - h.y)); });
      var sc;
      if (hut) {
        if (gap < HUT_GAP) continue;
        if (hd > edge + HUT_REACH) continue;                  // never so far out that nobody can carry its goods (a pond in a far corner)
        var tGap = gapTo(town, x, y, f.w, f.h);
        // beside its resource, out past the town's edge, with room round it; not so far that carrying takes all day
        sc = 3 * Math.min(resourceNear(S, hut, x + (f.w >> 1), y + (f.h >> 1), W.minorRadius), 12) + 0.5 * openNear(S, x, y, 2)
          - (tGap < 2 ? 20 : 0) - 0.6 * Math.max(0, hd - (edge + 6));
        if (hut === 'water' && resourceNear(S, 'water', x, y, 3) === 0) continue;   // a fishery stands by a pond
      } else {
        if (gap < TOWN_GAP || hd > DISTRICT) continue;
        sc = -hd;                                            // the nearest square in a district, a cell from its neighbours
      }
      // cottages and manors cluster into neighbourhoods: a square with other homes within three cells scores higher
      if (!hut && (type === 'cottage' || type === 'manor')) sc += 1.5 * Math.min(4, homeRects.filter(function (r) { return Math.abs(r.x - x) <= 3 && Math.abs(r.y - y) <= 3; }).length);
      scored.push({ cx: x, cy: y, sc: sc });
    }
    scored.sort(function (a, b) { return b.sc - a.sc; });
    var out = [];
    for (var i = 0; i < scored.length && out.length < n; i++) if (!canPlace(S, type, scored[i].cx, scored[i].cy)) out.push({ cx: scored[i].cx, cy: scored[i].cy });
    // a town building with no spaced square in any district: a new district, further out where the ground is open
    if (!out.length && !hut && st && hubs.length < 6) {
      var hub = newDistrict(S, hubs);
      if (hub) { hubs.push(hub); st.newHub = hub; st.log.push({ t: Math.round(S.t * 10) / 10, text: 'the town is full: a new district starts at ' + hub.x + ',' + hub.y }); return freeSquares(S, type, n, st); }
    }
    if (!out.length) out = nearestSquares(S, type, n);       // nothing spaced: the nearest free square, as before
    return out;
  }
  // The centre of a new district: just past the reach of the others (9 to 12 cells), where the most ground is open and walkable.
  function newDistrict(S, hubs) {
    var best = null, open = reach(S, null);
    for (var x = 2; x < S.N - 2; x++) for (var y = 2; y < S.N - 2; y++) {
      var hd = 1e9;
      hubs.forEach(function (h) { hd = Math.min(hd, Math.abs(x - h.x) + Math.abs(y - h.y)); });
      if (hd < DISTRICT + 3 || hd > 2 * DISTRICT || !open[key(x, y)]) continue;
      var sc = openNear(S, x, y, 3) - 0.3 * hd;
      if (!best || sc > best.sc) best = { x: x, y: y, sc: sc };
    }
    return best && best.sc > 20 ? { x: best.x, y: best.y } : null;
  }
  function nearestSquares(S, type, n) {
    var cells = [];
    for (var x = 0; x < S.N; x++) for (var y = 0; y < S.N; y++) cells.push({ cx: x, cy: y, d: Math.abs(x - STOCK.x) + Math.abs(y - STOCK.y) });
    cells.sort(function (a, b) { return a.d - b.d; });
    var out = [];
    for (var i = 0; i < cells.length && out.length < n; i++) {
      var c = cells[i];
      if (c.d < ASSIST_RING) continue;
      if (!canPlace(S, type, c.cx, c.cy) && !wallsOff(S, type, c.cx, c.cy, false)) out.push({ cx: c.cx, cy: c.cy });
    }
    return out;
  }
  // Plays a copy forward: the score is the goals met (0 to 1) by the end of the horizon, or, if they are all met,
  // more for the sooner they are met.
  function rollout(S0, plan, queue, horizon) {
    var S = cloneValley(S0), st = { queue: queue.slice(), lastJob: {}, bad: null, log: [] };
    var start = S.t, since = 0;
    while (!S.done && S.t - start < horizon && !st.bad) {
      if (since <= 0) { since = 1; autoplayAct(S, plan, st); }
      step(S, 0.1);
      since -= 0.1;
    }
    var frac = 0;
    S.level.goals.forEach(function (g) { var p = goalProgress(S, g); frac += p.have / p.need; });
    frac = S.level.goals.length ? frac / S.level.goals.length : 1;
    var score = S.done ? 2 + (horizon - (S.t - start)) / horizon : frac - (st.bad ? 1 : 0);
    return { score: score, seconds: Math.round((S.t - start) * 10) / 10, done: S.done };
  }
  // The assist's choice of the next place (see the note above). Returns null when there is no choice to make.
  function assistPick(S, st) {
    if (st.urgent && st.queue.indexOf(st.urgent) >= 0) {        // a fix the balancer queued: placed on the nearest square
      var u = freeSquares(S, st.urgent, 1, st)[0];
      if (u) return { type: st.urgent, cx: u.cx, cy: u.cy };
      // a fix that cannot be placed (its needs are not met, or no room) must not hold up everything else queued behind it
      st.queue.splice(st.queue.indexOf(st.urgent), 1); st.urgent = null;
      return null;
    }
    // a new district: its store comes first, so the goods made there are carried a short way
    if (st.newHub && allowedNow(S, 'store')) {
      var sq = freeSquares(S, 'store', 1, st)[0];
      st.newHub = null;
      if (sq && Object.keys(costOf('store')).every(function (k) { return available(S, k) >= costOf('store')[k]; })) {
        st.queue.unshift('store'); return { type: 'store', cx: sq.cx, cy: sq.cy };
      }
    }
    var a = st.assist, types = [];
    st.queue.forEach(function (t) { if (types.indexOf(t) < 0 && !(st.cool && st.cool[t] > S.t)) types.push(t); });   // every kind still waiting: the plan's order breaks ties (a skipped kind waits)
    var best = null;
    types.forEach(function (t) {
      freeSquares(S, t, 3, st).forEach(function (c) {
        var S2 = cloneValley(S);
        if (place(S2, t, c.cx, c.cy) !== 'ok') return;
        var q = st.queue.slice(); q.splice(q.indexOf(t), 1);
        var r = rollout(S2, a.plan, q, a.horizon);
        if (!best || r.score > best.score + 1e-9) best = { type: t, cx: c.cx, cy: c.cy, score: r.score, seconds: r.seconds, done: r.done };
      });
    });
    if (!best) return null;
    return { type: best.type, cx: best.cx, cy: best.cy, score: best.score, seconds: best.seconds, done: best.done };
  }
  // Starts the assist for a level's plan. The plan lists the places still to make from the level's start
  // (a saved layout already has its earlier buildings), so nothing is taken off the list here.
  // The carriers the assist keeps free: a tenth of the people, once the valley has twenty or more (small valleys need every hand).
  function carryReserveOf(S) {
    if (!S.carryReserve || S.villagers.length < 20) return 0;
    // a tenth of the people, and at least one carrier for every four workplaces (each full buffer needs carrying)
    var works = S.buildings.filter(function (b) { var d = def(b.type); return (d.every || d.farm) && !b.paused; }).length;
    return Math.max(1, Math.ceil(S.carryReserve * S.villagers.length), Math.ceil(works / 4));
  }
  // A level with no saved plan: the assist works out what to build from the goals alone (the page and the harness both use this).
  // ---- the assist's brain (free play). On turning it on, and every few minutes, it looks at the valley (assessValley), works out a
  // build strategy from what is there (planStrategy), and builds it in order (strategyStep). With check-ins on, every other new build
  // waits for the player: assistApprove lets it go ahead, assistSkip drops it for a while.
  var REPLAN_EVERY = 300, SKIP_FOR = 300;
  // Density of levels: each building counts its stage (1 new, 2 and 3 once upgraded); a manor is a home at stage 1 to 3 like the rest.
  function levelDensity(S) {
    var n = 0, levels = 0, manors = 0;
    S.buildings.forEach(function (b) {
      var d = def(b.type);
      if (b.type === 'manor') manors++;
      if (d.home || d.every || d.farm || d.bar) { n++; levels += b.stage || 1; }
    });
    return { density: n ? Math.round(100 * levels / n) / 100 : 0, buildings: n, levels: levels, manors: manors };
  }
  // What the valley has and lacks: people, homes and room, workplaces and sites, stock, and what is short.
  function assessValley(S) {
    var people = S.villagers.length, adults = S.villagers.filter(isAdult).length;
    var idle = S.villagers.filter(function (v) { return !v.job && !v.task && isAdult(v); }).length;
    var count = {};
    S.buildings.forEach(function (b) { count[b.type] = (count[b.type] || 0) + 1; });
    var food = FOOD_KINDS.reduce(function (n, f) { return n + (S.stock[f] || 0); }, 0);
    var wood = (S.stock.wood || 0) + 2 * (S.stock.planks || 0), room = homeCapacity(S) - people;
    var short = [];
    if (food < people) short.push('food');
    if (wood < 30) short.push('wood');
    if ((S.stock.stone || 0) < 30) short.push('stone');
    if (room < 2) short.push('homes');
    if (idle >= 3) short.push('workplaces');
    return { t: Math.round(S.t), people: people, adults: adults, kids: people - adults, idle: idle, room: room, count: count,
      sites: S.sites.map(function (x) { return x.type; }),
      stock: { wood: Math.round(S.stock.wood || 0), planks: Math.round(S.stock.planks || 0), stone: Math.round(S.stock.stone || 0), food: Math.round(food) }, short: short };
  }
  function summarizeAssessment(a) {
    return a.people + ' people (' + a.idle + ' idle), ' + a.room + ' spare places in the homes; wood ' + a.stock.wood + ', planks ' + a.stock.planks +
      ', stone ' + a.stock.stone + ', food ' + a.stock.food + (a.short.length ? '; short of ' + a.short.join(', ') : '; nothing short');
  }
  // The build strategy: the buildings still to add, in order, each with the count the valley should reach (strategyStep builds them one by one).
  // Food first (farms, mills, bakeries, hunting), then the wood and stone (the ratio table), then the homes for the people (with their makers),
  // then manors once the valley has the people for them (TUNE.manorAt; 0 never). Upgrades come from balanceUpgrades.
  function planStrategy(S, a) {
    var people = a.people, out = [], have = function (t) { return countOf(S, t); };
    var add = function (t, target, why) {
      if (!t || S.allowed.indexOf(t) < 0 || target <= have(t) || out.some(function (x) { return x.type === t; })) return;
      out.push({ type: t, n: target, why: why });
    };
    var farms = Math.ceil(people / 15);
    add('farm', farms, 'the farm grows the grain the people eat');
    add('mill', Math.ceil(farms / 2), 'a mill grinds the grain into flour');
    add('bakery', Math.ceil(farms / 2), 'a bakery makes the bread');
    add('hunting', Math.ceil(people / 25), 'a hunter brings in game for the table');
    if (S.ponds.length) add('fishery', 1, 'a fishery for the table');
    Object.keys(D.ASSIST.ratio).forEach(function (t) {
      var r = D.ASSIST.ratio[t], want = 0;
      r.steps.forEach(function (x) { if (people >= x[0]) want = x[1]; });
      if (t === 'mason' && have(t) >= Math.max(1, S.rocks.filter(function (k) { return !k.ore && k.phase > 0; }).length)) return;
      add(t, want, t === 'forester' ? 'the forester plants and fells the trees: wood for building' : t === 'mason' ? 'the stone mason quarries the stone' : 'the sawmill makes the planks');
    });
    // homes for the people now: the cheapest that can be built (a shack once its goods are made, else a hut), with the makers they need
    var need = Math.ceil(Math.max(0, people + homeSlack(S) - homeCapacity(S)) / HOME_SIZE);
    if (need > 0) {
      var order = people >= D.UNLOCK.homeStage2 ? ['cottage', 'shack', 'house'] : ['shack', 'house'];
      var h = order.filter(function (t) { return S.allowed.indexOf(t) >= 0 && !missingNeeds(S, t); })[0] || 'house';
      homeChain(S, h).forEach(function (t) { add(t, have(t) + 1, 'a ' + def(h).name.toLowerCase() + ' needs it first'); });
      add(h, have(h) + need, 'the people need homes');
    }
    // the coins for upgrades: a counting house sells the planks (the valley hoards them) for coins, from the tier 2 people
    if (people >= TIER2_AT && (S.stock.planks || 0) >= 40) add('counting', 1, 'clerks sell the planks for coins, and the coins pay for the upgrades');
    // manors: the top homes, once the valley has the people (the chain for them is built first)
    if (D.ASSIST && TUNE.manorAt > 0 && people >= TUNE.manorAt) {
      var manors = Math.floor((people - TUNE.manorAt) / 25) + 1;
      homeChain(S, 'manor').forEach(function (t) { add(t, have(t) + 1, 'a manor needs it first'); });
      add('manor', have('manor') + Math.max(0, manors - have('manor')), 'a manor houses the most people for its goods');
    }
    return out;
  }
  function strategyWhy(st, type) {
    var x = (st.strategy || []).filter(function (e) { return e.type === type && e.why; })[0];
    return x ? x.why : (D.ASSIST.why[type] || '');
  }
  function brainStart(S, st, opts) {
    var a = assessValley(S);
    st.checkIn = !!opts.checkIn; st.built = 0; st.waiting = null; st.approved = false; st.cool = {};
    st.assessment = a;
    st.strategy = planStrategy(S, a);
    st.replanAt = S.t + REPLAN_EVERY;
    st.log.push({ t: Math.round(S.t * 10) / 10, text: 'assess: ' + summarizeAssessment(a) });
    st.log.push({ t: Math.round(S.t * 10) / 10, text: 'strategy: ' + (st.strategy.length ? st.strategy.map(function (x) { return x.type + ' to ' + x.n; }).join(', ') : 'nothing new; the valley is steady') });
  }
  // The player's answer to a check-in: approve lets the waiting build go ahead; skip drops it for a few minutes.
  function assistApprove(st) { if (!st.waiting) return false; st.approved = true; return true; }
  function assistSkip(S, st) {
    if (!st.waiting) return false;
    var type = st.waiting.type;
    st.cool[type] = S.t + SKIP_FOR;
    st.queue = st.queue.filter(function (t) { return t !== type; });
    st.waiting = null; st.approved = false;
    st.log.push({ t: Math.round(S.t * 10) / 10, text: 'skipped: no ' + def(type).name.toLowerCase() + ' for five minutes' });
    return true;
  }
  var ASSIST_EMPTY_PLAN = { order: [], gate: 2, prio: [], treesFirst: false, autoHouse: false, spare: 1 };
  // opts.checkIn (free play): every other new build waits for the player's approval (assistApprove).
  function assistStart(S, plan, opts) {
    plan = plan || JSON.parse(JSON.stringify(ASSIST_EMPTY_PLAN));
    var st = autoplayStart(plan);
    S.carryReserve = carryShare(S);
    st.progressAt = null;
    st.assist = { plan: plan, horizon: D.ASSIST.horizon };
    st.strategy = dissect(S, S.level);
    st.choose = assistPick;
    if (S.level.free) brainStart(S, st, opts || {});   // the brain looks at the valley first, then builds to its strategy
    return st;
  }
  // One step of the assist: its next place (with the reason) and the staffing. Returns the new log lines,
  // each with a plain reason for a beginner.
  var STALL_SECONDS = 300;   // no goal progress this long, with a goal unmet, is a stall
  var SITE_IDLE = 600;       // free play: a site nobody has worked on this long (its people are on jobs or too hungry to build) is pulled down, its materials back in stock
  var QUEUED_WAIT = 300;     // free play: a step the assist queued and could not place this long is dropped, so it can plan again
  function goalSum(S) { var t = 0; S.level.goals.forEach(function (g) { t += Math.min(goalValue(S, g), g.n); }); return t; }
  function assistAct(S, st) {
    var n = st.log.length;
    // stall check: the balancer tries harder when the valley has stopped making progress on its goals
    var sum = goalSum(S);
    if (st.progressSum !== sum || st.progressAt == null) { st.progressSum = sum; st.progressAt = S.t; st.stalled = false; }
    else if (!S.done && S.t - st.progressAt > STALL_SECONDS && !st.stalled && S.level.goals.some(function (g, i) { return !S.goalsDone[i]; })) {
      st.stalled = true;
      st.log.push({ t: Math.round(S.t * 10) / 10, text: 'the valley has stalled: trying harder' });
    }
    // from a hundred people the valley upgrades what it has before it builds more (the 6 Dec notes)
    var upgradeFirst = S.villagers.length >= D.UNLOCK.homeStage3;
    if (upgradeFirst) balanceUpgrades(S, st);
    balanceWorkers(S, st);
    balanceQueue(S, st);
    if (!upgradeFirst) balanceUpgrades(S, st);
    upgradeHomes(S, st);
    if (S.level.free && st.replanAt != null && S.t >= st.replanAt) {       // every few minutes the valley is looked at again
      st.replanAt = S.t + REPLAN_EVERY;
      var a2 = assessValley(S);
      st.assessment = a2; st.strategy = planStrategy(S, a2);
      st.log.push({ t: Math.round(S.t * 10) / 10, text: 'assess again: ' + summarizeAssessment(a2) });
    }
    if (S.level.free) {
      // a site nobody works on (its people have jobs, or are too hungry to build) is pulled down after SITE_IDLE, and its materials go back to the stock
      S.sites.slice().forEach(function (s) {
        if (s.upgrade) return;
        if (s.labour > 0 || s.crew) { s.idleSince = null; return; }
        if (s.idleSince == null) s.idleSince = S.t;
        if (S.t - s.idleSince > SITE_IDLE && pullDownSite(S, s) === 'ok') st.log.push({ t: Math.round(S.t * 10) / 10, text: 'the ' + def(s.type).name.toLowerCase() + ' had no builders for ten minutes: pulled down' });
      });
      // a queued step that could not be placed in time is dropped, so the strategy can pick the next step
      if (st.urgent && S.t - (st.urgentAt || S.t) > QUEUED_WAIT) { st.queue = st.queue.filter(function (t) { return t !== st.urgent; }); st.urgent = null; }
    }
    strategyStep(S, st);
    unblockStep(S, st);
    assistSuggest(S, st);
    autoplayAct(S, st.assist.plan, st);
    return st.log.slice(n).map(function (e) {
      var m = /^place (\w+) at/.exec(e.text);
      var why = m && D.ASSIST.why[m[1]];
      return { t: e.t, text: why ? e.text + '. ' + why : e.text };
    });
  }

  var api = { cartBonus: cartBonus, homeAdults: homeAdults, homeKids: homeKids, ASSIST_EMPTY_PLAN: ASSIST_EMPTY_PLAN, assistStart: assistStart, assistAct: assistAct, assistPick: assistPick, assistApprove: assistApprove, assistSkip: assistSkip, assessValley: assessValley, planStrategy: planStrategy, summarizeAssessment: summarizeAssessment, levelDensity: levelDensity, cloneValley: cloneValley, autoplayStart: autoplayStart, autoplayAct: autoplayAct, barInfo: barInfo, barCapacity: barCapacity, barTables: barTables, N: N, gridN: gridN, sizeFor: sizeFor, demolish: demolish, pullDownSite: pullDownSite, outputOf: outputOf, STOCK: STOCK, RES: RES, create: create, place: place, canPlace: canPlace, step: step,
    goalProgress: goalProgress, buildable: buildable, nearestFree: nearestFree, targetAt: targetAt, assign: assign, villagerAt: villagerAt,
    unassignedCount: unassignedCount, workable: workable, taskPosition: taskPosition, sizeOf: sizeOf,
    setMode: setMode, freeArea: freeArea, occupied: function (S, x, y) { var o = S.occ[key(x, y)]; return !!o && !isStump(o); },   // a felled tree or a quarried rock is open ground
    costOf: costOf, census: census, speedOf: speedOf, happiness: happiness, requests: requests,
    hairOf: hairOf, clothOf: clothOf, heightOf: heightOf, nextLevel: nextLevel, serialize: serialize, deserialize: deserialize, workRate: workRate, upgrade: upgrade, damage: damage, ruin: ruin, effOf: effOf, crossBonus: crossBonus, deathChance: deathChance, setCrop: setCrop, yieldOut: yieldOut, tierOf: tierOf, brings: brings };
  root.C4SIM = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
