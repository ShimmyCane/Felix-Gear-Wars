// Felix Gear Wars: the Campaign 2 and 3 test harness. It does NOT play for a person. It plays the levels with a few fixed
// policies (so a result can be repeated), records WHY a level was won or lost, and tries "what if" settings without touching
// the rules files. Run: node tools/b23_harness.js <command> [options]
//
//   economy  [--book 2|3]                       the money side on paper: income, upgrade price, payback, units per minute
//   diagnose --level 2.3 [--book 2|3] [--policy balanced] [--seed 100] [--variant file.json:name]
//                                                one level, traced every 15 s, with every wave
//   sweep    --variants file.json --tag name [--book 2|3|23] [--policies balanced,eco,army] [--seeds 3] [--mode medium]
//            [--levels all|2.3,5.1] [--jobs 4] [--note "..."] [--out dir]
//                                                every variant over the levels; writes <tag>.json and <tag>.html
//
// A variant is { "name": "...", "tune": {F.TUNE keys}, "res": {"rate": 1.2, "farm": 1.5, "b3": 1.6, "growth": 1.4, "costGrowth": 1.25},
//   "train": {"time": 0.8, "cost": 1.0, "units": {"spearman": {"time": 0.7}}}, "press": 1.0, "trickleSec": 8, "queue": 6,
//   "enemyLevelMax": 3, "rally": {"min": 3, "x": 500, "near": 160}, "whatIf": {"unitCap": 6, "starEvery": 2, "speedPerLevel": 0.25} }.
// Everything except `whatIf` is a number the rules already read. `whatIf` are rules the game does not have yet: the harness
// patches them in memory, so an idea can be measured before it goes into js/sim.js (and then it must move there).
'use strict';
var path = require('path'), fs = require('fs'), cp = require('child_process'), ROOT = path.join(__dirname, '..');
require(path.join(ROOT, 'js/data.js')); require(path.join(ROOT, 'js/sim.js'));
var F = globalThis.FGW, P = F.Sim.prototype;

// ---- options --------------------------------------------------------------------------------------------
function args(argv) {
  var o = { _: [] };
  for (var i = 0; i < argv.length; i++) {
    if (argv[i].slice(0, 2) === '--') { var k = argv[i].slice(2), v = argv[i + 1]; if (v === undefined || v.slice(0, 2) === '--') o[k] = true; else { o[k] = v; i++; } }
    else o._.push(argv[i]);
  }
  return o;
}

// ---- variants: set numbers in memory, restore afterwards -------------------------------------------------
var saved = null;
function snapshot() {
  saved = { TUNE: Object.assign({}, F.TUNE), TRAIN: JSON.parse(JSON.stringify(F.TRAIN_BOOK)), rates: {}, b3: F.B3_RES_RATE, g: F.RES_GROWTH, cg: F.RES_COST_GROWTH,
    tr: F.TRICKLE_SEC, q: F.B2_QUEUE, rally: Object.assign({}, F.RALLY), el: F.enemyLevel, m2: Object.assign({}, F.B2_MODE_PRESS), m3: Object.assign({}, F.B3_MODE_PRESS),
    b2Tick: P.b2Tick, b2Train: P.b2Train, b2Upgrade: P.b2Upgrade };
  Object.keys(F.B2_BUILDINGS).forEach(function (k) { saved.rates[k] = F.B2_BUILDINGS[k].rate; });
}
function restore() {
  if (!saved) return;
  Object.keys(saved.TUNE).forEach(function (k) { F.TUNE[k] = saved.TUNE[k]; });
  F.TRAIN_BOOK = JSON.parse(JSON.stringify(saved.TRAIN));
  Object.keys(saved.rates).forEach(function (k) { F.B2_BUILDINGS[k].rate = saved.rates[k]; });
  F.B3_RES_RATE = saved.b3; F.RES_GROWTH = saved.g; F.RES_COST_GROWTH = saved.cg; F.TRICKLE_SEC = saved.tr; F.B2_QUEUE = saved.q; Object.assign(F.RALLY, saved.rally); F.enemyLevel = saved.el;
  Object.assign(F.B2_MODE_PRESS, saved.m2); Object.assign(F.B3_MODE_PRESS, saved.m3);
  P.b2Tick = saved.b2Tick; P.b2Train = saved.b2Train; P.b2Upgrade = saved.b2Upgrade;
}
var WHATIF = {};                                     // the active whatIf, read by the patched methods
function applyVariant(v) {
  snapshot(); v = v || {}; WHATIF = v.whatIf || {};
  if (v.tune) Object.keys(v.tune).forEach(function (k) { F.TUNE[k] = v.tune[k]; });
  var r = v.res || {};
  Object.keys(F.B2_BUILDINGS).forEach(function (k) { var B = F.B2_BUILDINGS[k]; if (B.kind === 'res') B.rate = saved.rates[k] * (r.rate || 1) * (r[k] || 1); });
  if (r.b3) F.B3_RES_RATE = r.b3; if (r.growth) F.RES_GROWTH = r.growth; if (r.costGrowth) F.RES_COST_GROWTH = r.costGrowth;
  var t = v.train;
  if (t) Object.keys(F.TRAIN_BOOK).forEach(function (b) {
    Object.keys(F.TRAIN_BOOK[b]).forEach(function (u) {
      var row = F.TRAIN_BOOK[b][u], per = (t.units && t.units[u]) || {}, cm = (t.cost || 1) * (per.cost || 1), tm = (t.time || 1) * (per.time || 1);
      row[0] = Math.round(row[0] * cm); row[1] = Math.round(row[1] * cm); row[2] = Math.round(row[2] * cm); row[3] = Math.round(row[3] * cm); row[4] = row[4] * tm;
    });
  });
  if (v.press) { Object.keys(F.B2_MODE_PRESS).forEach(function (m) { F.B2_MODE_PRESS[m] *= v.press; }); Object.keys(F.B3_MODE_PRESS).forEach(function (m) { F.B3_MODE_PRESS[m] *= v.press; }); }
  if (v.trickleSec) F.TRICKLE_SEC = v.trickleSec;
  if (v.queue) F.B2_QUEUE = v.queue;
  if (v.rally) Object.assign(F.RALLY, v.rally);
  if (v.enemyLevelMax) { var cap = v.enemyLevelMax, orig = saved.el; F.enemyLevel = function (c, idx) { return Math.min(cap, orig(c, idx)); }; }
  patchWhatIf();
}
// what-if rules (not in the game yet). They wrap the sim methods, so the real rules files stay as they are.
function patchWhatIf() {
  var w = WHATIF, o = { b2Tick: saved.b2Tick, b2Train: saved.b2Train, b2Upgrade: saved.b2Upgrade };
  if (w.starEvery) {          // a unit leaves its building with 1 + floor((level - 1) / starEvery) stars, up to 6
    P.b2Tick = function (dt) {
      var n = this.units.length; o.b2Tick.call(this, dt);
      for (var i = n; i < this.units.length; i++) {
        var u = this.units[i]; if (u.side !== 'ally' || u.bid === undefined) continue;
        var b = this.buildings.filter(function (x) { return x.id === u.bid; })[0]; if (!b) continue;
        var lv = Math.min(F.MAXLEVEL, 1 + Math.floor((b.level - 1) / w.starEvery)); if (lv <= 1) continue;
        var t = this.makeUnit('ally', u.type, lv, u.x, false); this.units.pop();
        ['hp', 'max', 'atk', 'def', 'range', 'big', 'scale', 'level', 'special'].forEach(function (k) { u[k] = t[k]; });
      }
    };
  }
  if (w.speedPerLevel !== undefined) {   // seconds to train: base / (1 + speedPerLevel * (level - 1)) (the game uses 0.25)
    P.b2Train = function (bid, unit) {
      var r = o.b2Train.call(this, bid, unit); if (r !== 'ok') return r;
      var b = this.buildings.filter(function (x) { return x.id === bid; })[0], q = b.queue[b.queue.length - 1];
      var secs = F.b2UnitTime(unit, this.book) / (1 + w.speedPerLevel * (b.level - 1)) / (F.B2_BUILDINGS[b.type].speed || 1);
      q.left = q.total = secs; return r;
    };
  }
  if (w.unitCap) {                       // unit buildings upgrade up to this level in the chapters (the game stops at 3)
    P.b2Upgrade = function (bid) {
      var b = this.buildings.filter(function (x) { return x.id === bid; })[0]; if (!b) return 'none';
      var res = F.B2_BUILDINGS[b.type].kind === 'res';
      if (!res && !this.cfg.free && b.level >= w.unitCap) return 'none';
      var cost = upgradeCost(this, b); if (this.coins < cost.gold || this.res.wood < cost.wood) return 'poor';
      this.coins -= cost.gold; this.res.wood -= cost.wood; this.spent += cost.gold; b.level++; return 'ok';
    };
  }
}
// the price of the next upgrade of a building: what the rules charge (and what the what-if cap charges past level 3)
function upgradeCost(sim, b) {
  var res = F.B2_BUILDINGS[b.type].kind === 'res';
  return res || b.level >= 3 ? F.resUpgradeCost(b.level, sim.cfg.free) : { gold: 60 * b.level, wood: 20 * b.level };
}
function unitBuildingCap(sim) { return WHATIF.unitCap || 3; }

// ---- policies: fixed ways of playing, so a number can be repeated and compared -------------------------------
// balanced = the bot of tools/bot2.js. eco = leans on the resource buildings. army = never upgrades a resource building.
// smith = upgrades unit buildings before resource buildings (needed to test stars from building level). rush = trains at once, never upgrades anything. A harness result is "what a simple, steady player gets", not what a player can do.
var ORDER = ['market', 'farm', 'barracks', 'sawmill', 'mine', 'archery', 'wizards', 'stables', 'church'], EXTRA3 = ['icehouse', 'foundry', 'shrine'];
var POLICIES = {
  balanced: { upRes: true, upUnit: true, reserve: 40, queue: 2, resFirst: true },
  eco:      { upRes: true, upUnit: false, reserve: 0, queue: 2, resFirst: true },
  army:     { upRes: false, upUnit: true, reserve: 40, queue: 4, resFirst: false },
  smith:    { upRes: true, upUnit: true, reserve: 0, queue: 2, resFirst: false },   // unit buildings first: the only policy that reaches high unit-building levels
  clicker:  { upRes: true, upUnit: true, reserve: 0, queue: 2, resFirst: false, random: true },   // a child who clicks: trains what he can, upgrades a random building now and then, no plan
  rush:     { upRes: false, upUnit: false, reserve: 0, queue: 6, resFirst: false },
};
function act(sim, rnd, pol) {
  var p = sim.plotX.length, free = -1, i, k;
  for (i = 0; i < p; i++) if (!sim.plotUse[i]) { free = i; break; }
  if (free >= 0 && sim.book !== 3) {
    var have = sim.buildings.map(function (b) { return b.type; }), order = ORDER;
    var kinds = order.filter(function (t) { return F.B2_BUILDINGS[t] && F.B2_BUILDINGS[t].unlock <= sim.cfg.ch; });
    var all = kinds.every(function (t) { return have.indexOf(t) >= 0; });
    for (k = 0; k < order.length; k++) {
      var want = order[k], B = F.B2_BUILDINGS[want], n = have.filter(function (x) { return x === want; }).length;
      if (!B || B.unlock > sim.cfg.ch) continue;
      if (n >= 1 && !(all && n < 2)) continue;
      var slot = sim.tray.indexOf(want);
      if (slot < 0) { if (sim.coins >= 10 && rnd() < 0.3) sim.refreshTray(); continue; }
      if (sim.coins >= B.cost && sim.res.wood >= B.wood && sim.res.runes >= B.runes) { sim.b2Place(slot, free); break; }
      break;
    }
  }
  sim.buildings.forEach(function (b) {          // train: the newest unit whose four costs are in stock
    var B = F.B2_BUILDINGS[b.type]; if (B.kind !== 'unit') return;
    var un = F.unlockedFor(sim.cfg), opts = B.units.filter(function (u) { return un.indexOf(u) >= 0; }).reverse();
    for (var j = 0; j < opts.length; j++) { if (b.queue.length >= pol.queue) break; if (!sim.trainShort(opts[j])) sim.b2Train(b.id, opts[j]); }
  });
  var cap = unitBuildingCap(sim);
  var up = sim.buildings.filter(function (b) {
    var res = F.B2_BUILDINGS[b.type].kind === 'res';
    return res ? pol.upRes : (pol.upUnit && (sim.cfg.free || b.level < cap));
  });
  up.sort(function (x, y) { var rx = F.B2_BUILDINGS[x.type].kind === 'res' ? 0 : 1, ry = F.B2_BUILDINGS[y.type].kind === 'res' ? 0 : 1; return (pol.resFirst ? rx - ry : 0) || x.level - y.level; });
  if (pol.random) { if (rnd() < 0.15 && up.length) { var rb = up[Math.floor(rnd() * up.length)], rc = upgradeCost(sim, rb); if (sim.coins >= rc.gold && sim.res.wood >= rc.wood) sim.b2Upgrade(rb.id); } return; }
  for (i = 0; i < up.length; i++) {
    var c = upgradeCost(sim, up[i]);
    if (sim.coins >= c.gold + pol.reserve && sim.res.wood >= c.wood + (pol.reserve ? 10 : 0)) { sim.b2Upgrade(up[i].id); break; }
  }
}

// ---- one run, with the data a balance needs --------------------------------------------------------------
function allyPower(sim) {
  var t = 0; sim.units.forEach(function (u) { if (u.side === 'ally' && !u.dead && u.state !== 'dying' && !u.hero) t += F.unitPower(u.type) * F.SM[u.level - 1] * Math.max(0.2, u.hp / u.max); });
  return t;
}
function enemyPower(sim) {
  var t = 0; sim.units.forEach(function (u) { if (u.side === 'enemy' && !u.dead && u.state !== 'dying') t += F.unitPower(u.type) * F.SM[u.level - 1] * Math.max(0.2, u.hp / u.max) * (u.boss ? 9 : 1); });
  return t;
}
function run(cfg, seed, polName, opt) {
  opt = opt || {}; var pol = POLICIES[polName], sim = new F.Sim(cfg, { noEvents: true, seed: seed }), rnd = F.rng(seed * 31 + 7);
  var m = { n: 0, army: 0, armyPeak: 0, idle: 0, short: { food: 0, wood: 0, gold: 0, runes: 0, ready: 0, full: 0 }, trained: 0, enemyLv: {}, ratioSum: 0, ratioN: 0 };
  var waves = [], trace = [], lastWave = -1, leaksAt = 0, mk = sim.makeUnit;
  sim.makeUnit = function (side) { if (side === 'ally') m.trained++; return mk.apply(this, arguments); };
  sim.start();
  var steps = 30 * 900;
  for (var s = 0; s < steps && sim.status === 'running'; s++) {
    if (s % 30 === 0) act(sim, rnd, pol);
    sim.step(1 / 30);
    if (sim.waveIdx !== lastWave && sim.lastWaveInfo) {                  // a wave has just launched
      if (waves.length) waves[waves.length - 1].leaks = sim.leaks - leaksAt;
      leaksAt = sim.leaks; lastWave = sim.waveIdx; var w = sim.lastWaveInfo, lv = w.spawn.length ? w.spawn[0].level : 1;
      var ap = allyPower(sim); waves.push({ n: sim.waveIdx + 1, t: Math.round(sim.t), size: w.size, wavePower: Math.round(w.power), lvl: lv, boss: w.spawn.some(function (q) { return q.boss; }), allyPower: Math.round(ap), allies: sim.alliesAlive(), leaks: 0 });
      m.enemyLv[lv] = (m.enemyLv[lv] || 0) + 1; if (w.power > 0) { m.ratioSum += ap / w.power; m.ratioN++; }
    }
    if (s % 30 === 0) {                                                   // once a second: the stock and the queues
      var a = sim.alliesAlive(); m.army += a; m.armyPeak = Math.max(m.armyPeak, a); m.n++;
      var units = 0, idle = 0;
      sim.buildings.forEach(function (b) {
        if (b.kind !== 'unit') return; units++;
        if (b.queue.length) { if (b.queue[0].left <= 0) m.short.full++; return; }
        idle++; var B = F.B2_BUILDINGS[b.type], un = F.unlockedFor(sim.cfg), cheapest = null;
        B.units.filter(function (u) { return un.indexOf(u) >= 0; }).forEach(function (u) { var sh = sim.trainShort(u); if (cheapest === null || !sh) cheapest = sh; });
        m.short[cheapest || 'ready']++;
      });
      m.idle += units ? idle / units : 0;
      if (s % (30 * 15) === 0 && opt.trace) {
        var resL = 0, resN = 0, unitL = 0, unitN = 0;
        sim.buildings.forEach(function (b) { if (b.kind === 'res') { resL += b.level; resN++; } else { unitL += b.level; unitN++; } });
        trace.push({ t: Math.round(sim.t), army: a, allyPower: Math.round(allyPower(sim)), foes: sim.enemiesAlive(), foePower: Math.round(enemyPower(sim)), coins: Math.round(sim.coins), food: Math.round(sim.res.food), wood: Math.round(sim.res.wood),
          runes: Math.round(sim.res.runes), resLv: resN ? +(resL / resN).toFixed(2) : 0, unitLv: unitN ? +(unitL / unitN).toFixed(2) : 0, lives: sim.lives });
      }
    }
  }
  if (waves.length) waves[waves.length - 1].leaks = sim.leaks - leaksAt;
  var n = Math.max(1, m.n), lvTotal = 0, lvN = 0; sim.buildings.forEach(function (b) { lvTotal += b.level; lvN++; });
  var res = { status: sim.status, leaks: sim.leaks, lives: cfg.lives, secs: Math.round(sim.t), stars: sim.stars(), army: +(m.army / n).toFixed(1), armyPeak: m.armyPeak, trained: m.trained,
    idle: +(m.idle / n).toFixed(3), short: m.short, enemyLv: m.enemyLv, powerRatio: m.ratioN ? +(m.ratioSum / m.ratioN).toFixed(2) : 0, waves: waves.length, buildings: sim.buildings.length,
    avgBuildingLevel: lvN ? +(lvTotal / lvN).toFixed(2) : 0, coins: Math.round(sim.coins) };
  if (opt.trace) { res.trace = trace; res.waveLog = waves; }
  return res;
}
function makeCfg(book, ch, lv, mode) { return book === 3 ? F.b3Config(ch, lv, { mode: mode }) : F.b2Config(ch, lv, { mode: mode }); }
function levelList(book, spec) {
  var out = [], chapters = book === 3 ? F.B3_CHAPTERS.length : F.B2_CHAPTERS.length, per = book === 3 ? F.B3_LV : F.B2_LV;
  if (spec && spec !== 'all') spec.split(',').forEach(function (s) { var a = s.split('.'); if (+a[0] <= chapters) out.push({ ch: +a[0], lv: +a[1] }); });
  else for (var c = 1; c <= chapters; c++) for (var l = 1; l <= per; l++) out.push({ ch: c, lv: l });
  return out;
}

// ---- sweep: variants x books x levels x policies x seeds, spread over worker processes -------------------------
function runJob(job) {                       // one variant, one book: returns a row per level and policy
  applyVariant(job.variant); var rows = [];
  levelList(job.book, job.levels).forEach(function (L) {
    job.policies.forEach(function (pn) {
      var acc = { win: 0, leaks: 0, secs: 0, stars: 0, army: 0, armyPeak: 0, trained: 0, idle: 0, powerRatio: 0, buildings: 0, avgBuildingLevel: 0 }, short = { food: 0, wood: 0, gold: 0, runes: 0, ready: 0, full: 0 }, lvs = {}, lives = 0, sample = null;
      for (var k = 0; k < job.seeds; k++) {
        var r = run(makeCfg(job.book, L.ch, L.lv, job.mode), 100 + k, pn, { trace: k === 0 && job.trace }); lives = r.lives;
        if (r.status === 'won') acc.win++; ['leaks', 'secs', 'stars', 'army', 'trained', 'idle', 'powerRatio', 'buildings', 'avgBuildingLevel'].forEach(function (f) { acc[f] += r[f]; }); acc.armyPeak = Math.max(acc.armyPeak, r.armyPeak);
        Object.keys(short).forEach(function (x) { short[x] += r.short[x]; }); Object.keys(r.enemyLv).forEach(function (x) { lvs[x] = (lvs[x] || 0) + r.enemyLv[x]; });
        if (k === 0 && job.trace) sample = { trace: r.trace, waveLog: r.waveLog };
      }
      var n = job.seeds, row = { book: job.book, ch: L.ch, lv: L.lv, boss: L.lv === 5, policy: pn, win: +(acc.win / n).toFixed(2), leaks: +(acc.leaks / n).toFixed(1), lives: lives, secs: Math.round(acc.secs / n), stars: +(acc.stars / n).toFixed(2),
        army: +(acc.army / n).toFixed(1), armyPeak: acc.armyPeak, trained: Math.round(acc.trained / n), idle: +(acc.idle / n).toFixed(3), powerRatio: +(acc.powerRatio / n).toFixed(2), buildings: +(acc.buildings / n).toFixed(1), avgBuildingLevel: +(acc.avgBuildingLevel / n).toFixed(2), short: short, enemyLv: lvs };
      if (sample) row.sample = sample; rows.push(row);
    });
  });
  restore(); return rows;
}
function summarise(rows) {
  var by = {}; rows.forEach(function (r) { var k = r.book + '/' + r.policy; (by[k] = by[k] || []).push(r); });
  var out = {}; Object.keys(by).forEach(function (k) {
    var a = by[k], n = a.length, avg = function (f) { return +(a.reduce(function (t, r) { return t + f(r); }, 0) / n).toFixed(3); };
    out[k] = { levels: n, win: avg(function (r) { return r.win; }), leakShare: avg(function (r) { return r.leaks / r.lives; }), stars: avg(function (r) { return r.stars; }),
      boss: +(a.filter(function (r) { return r.boss; }).reduce(function (t, r) { return t + r.win; }, 0) / Math.max(1, a.filter(function (r) { return r.boss; }).length)).toFixed(3), idle: avg(function (r) { return r.idle; }), powerRatio: avg(function (r) { return r.powerRatio; }), secs: avg(function (r) { return r.secs; }) };
  });
  return out;
}
function sweep(o) {
  var vfile = o.variants, variants = vfile ? JSON.parse(fs.readFileSync(vfile, 'utf8')) : [{ name: 'current rules' }];
  var books = o.book === '2' ? [2] : o.book === '3' ? [3] : [2, 3], policies = (o.policies || 'balanced,eco,army').split(','), seeds = +(o.seeds || 3), mode = o.mode || 'medium';
  var jobs = []; variants.forEach(function (v) { books.forEach(function (b) { jobs.push({ variant: v, book: b, levels: o.levels || 'all', policies: policies, seeds: seeds, mode: mode, trace: !!o.trace }); }); });
  var tag = o.tag || 'sweep', out = o.out || path.join(ROOT, 'planning/campaign23/maps'), nJobs = +(o.jobs || 4), results = new Array(jobs.length), next = 0, running = 0, t0 = Date.now();
  function launch() {
    while (running < nJobs && next < jobs.length) {
      (function (i) {
        running++; var c = cp.spawn(process.execPath, [__filename, 'worker'], { stdio: ['pipe', 'pipe', 'inherit'] }), buf = '';
        c.stdout.on('data', function (d) { buf += d; }); c.stdin.end(JSON.stringify(jobs[i]));
        c.on('close', function () { results[i] = JSON.parse(buf); running--; process.stderr.write('done ' + (i + 1) + '/' + jobs.length + '\n'); if (next >= jobs.length && !running) finish(); else launch(); });
      })(next++);
    }
  }
  function finish() {
    var data = { tag: tag, note: o.note || '', made: new Date().toISOString().slice(0, 10), mode: mode, seeds: seeds, policies: policies, seconds: Math.round((Date.now() - t0) / 1000), variants: [] };
    variants.forEach(function (v, vi) {
      var rows = []; jobs.forEach(function (j, ji) { if (j.variant === v) rows = rows.concat(results[ji]); });
      data.variants.push({ name: v.name, settings: v, summary: summarise(rows), rows: rows });
    });
    fs.mkdirSync(out, { recursive: true });
    fs.writeFileSync(path.join(out, tag + '.json'), JSON.stringify(data));
    fs.writeFileSync(path.join(out, tag + '.html'), require('./b23_page.js')(data));
    fs.writeFileSync(path.join(out, tag + '.variants.json'), JSON.stringify(variants, null, 1));
    console.log('wrote ' + path.join(out, tag + '.html'));
    data.variants.forEach(function (v) { console.log(v.name); Object.keys(v.summary).forEach(function (k) { var s = v.summary[k]; console.log('  ' + k.padEnd(14) + 'win ' + String(Math.round(s.win * 100)).padStart(3) + '%  boss ' + String(Math.round(s.boss * 100)).padStart(3) + '%  leaks ' + String(Math.round(s.leakShare * 100)).padStart(3) + '% of lives  stars ' + s.stars.toFixed(2) + '  idle ' + Math.round(s.idle * 100) + '%  power ratio ' + s.powerRatio); }); });
  }
  launch();
}

// ---- diagnose: one level, traced -----------------------------------------------------------------------------
function diagnose(o) {
  var book = +(o.book || 2), L = (o.level || '2.3').split('.'), pn = o.policy || 'balanced', seed = +(o.seed || 100), v = { name: 'current rules' };
  if (o.variant) { var a = o.variant.split(':'), list = JSON.parse(fs.readFileSync(a[0], 'utf8')); v = list.filter(function (x) { return !a[1] || x.name === a[1]; })[0]; }
  applyVariant(v); var cfg = makeCfg(book, +L[0], +L[1], o.mode || 'medium'), r = run(cfg, seed, pn, { trace: true }); restore();
  console.log('book ' + book + ' level ' + o.level + ' (' + cfg.title + '), policy ' + pn + ', seed ' + seed + ': ' + r.status + ', leaks ' + r.leaks + '/' + r.lives + ', ' + r.secs + ' s, stars ' + r.stars);
  console.log('trained ' + r.trained + ', army avg ' + r.army + ' peak ' + r.armyPeak + ', idle buildings ' + Math.round(r.idle * 100) + '%, power ratio (you / wave) ' + r.powerRatio + ', enemy levels by wave ' + JSON.stringify(r.enemyLv));
  console.log('idle building causes (seconds): ' + JSON.stringify(r.short));
  console.log('\nwave  t(s) size  lvl  wavePower  yourPower  allies  leaks');
  r.waveLog.forEach(function (w) { console.log(String(w.n).padStart(4) + String(w.t).padStart(6) + String(w.size).padStart(5) + String(w.lvl).padStart(5) + String(w.wavePower).padStart(11) + String(w.allyPower).padStart(11) + String(w.allies).padStart(8) + String(w.leaks).padStart(7) + (w.boss ? '  boss' : '')); });
  console.log('\n  t   army  yourPower foes foePower coins food wood runes resLv unitLv lives');
  r.trace.forEach(function (x) { console.log([x.t, x.army, x.allyPower, x.foes, x.foePower, x.coins, x.food, x.wood, x.runes, x.resLv, x.unitLv, x.lives].map(function (z) { return String(z).padStart(5); }).join(' ')); });
}

// ---- economy: the money side on paper ------------------------------------------------------------------------
function economy(o) {
  var book = +(o.book || 2), mult = book === 3 ? F.B3_RES_RATE : 1, ch = +(o.ch || 8), units = F.unlockedFor({ book: book, ch: ch });
  console.log('Book ' + book + ', chapter ' + ch + '. Resource buildings: output per second at each level, the next upgrade price, and the seconds it takes to pay back.');
  console.log('building   rate  L1/s  L2/s  L3/s  L5/s  L8/s | upgrade L1  L3  L5  L8 (gold+wood) | payback L1->2 s');
  Object.keys(F.B2_BUILDINGS).forEach(function (k) {
    var B = F.B2_BUILDINGS[k]; if (B.kind !== 'res') return;
    var at = function (l) { return (B.rate * F.resGrowth(l) * mult).toFixed(2); }, uc = function (l) { var c = F.resUpgradeCost(l); return c.gold + '+' + c.wood; };
    var gain = B.rate * mult * (F.resGrowth(2) - 1), c1 = F.resUpgradeCost(1), cost = c1.gold + c1.wood;
    console.log(k.padEnd(10) + String(B.rate).padStart(5) + [1, 2, 3, 5, 8].map(function (l) { return at(l).padStart(6); }).join('') + ' |' + [1, 3, 5, 8].map(function (l) { return uc(l).padStart(10); }).join('') + ' | ' + (cost / gain).toFixed(0) + ' (' + B.makes + ')');
  });
  console.log('\nGold trickle: 1 coin per ' + F.TRICKLE_SEC + ' s = ' + (60 / F.TRICKLE_SEC).toFixed(1) + '/min with no market.');
  console.log('\nUnit training in book ' + book + ' (unlocked by chapter ' + ch + '). One unit building at level 1, level 3 and level 6, nonstop:');
  console.log('unit        food wood gold runes  secs | per min L1 L3 L6 | spend per min at L3: food wood gold runes | farms of L1 it eats');
  var farm = F.B2_BUILDINGS.farm.rate * mult;
  units.forEach(function (u) {
    var c = F.trainCost(u, book), t = F.b2UnitTime(u, book); if (!c) return;
    var pm = function (l) { return 60 / (t / (1 + 0.25 * (l - 1))); }, p3 = pm(3);
    console.log(u.padEnd(11) + [c.food, c.wood, c.gold, c.runes].map(function (x) { return String(x).padStart(4); }).join(' ') + String(t).padStart(6) + ' | ' + [1, 3, 6].map(function (l) { return pm(l).toFixed(1).padStart(8); }).join('') + ' |' + [c.food, c.wood, c.gold, c.runes].map(function (x) { return (x * p3).toFixed(0).padStart(6); }).join('') + ' | ' + (c.food * p3 / 60 / farm).toFixed(1));
  });
  console.log('\nEnemy side: stat multiplier per star level F.SM = ' + JSON.stringify(F.SM) + '. Enemy wave level by fun-curve share c (idx 12+): c<=0.6 -> ' + F.enemyLevel(0.5, 12) + ', c>0.6 -> ' + F.enemyLevel(0.7, 12) + ', c>0.92 -> ' + F.enemyLevel(0.95, 12) + ' (idx<12: ' + F.enemyLevel(0.95, 5) + ').');
  console.log('Ally side: a unit leaves a building at star level 1 (sim.js b2Tick). Building level only changes training time (x' + 0.25 + ' per level). Unit building level cap in chapters: 3.');
}

var o = args(process.argv.slice(2)), cmd = o._[0];
if (cmd === 'worker') { var inp = ''; process.stdin.on('data', function (d) { inp += d; }); process.stdin.on('end', function () { process.stdout.write(JSON.stringify(runJob(JSON.parse(inp)))); }); }
else if (cmd === 'sweep') sweep(o);
else if (cmd === 'diagnose') diagnose(o);
else if (cmd === 'economy') economy(o);
else console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(0, 19).join('\n'));
module.exports = { run: run, applyVariant: applyVariant, restore: restore, POLICIES: POLICIES };
