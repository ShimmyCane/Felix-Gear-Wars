// Felix Gear Wars: the screen for head to head (duel.html). One screen, two players who take turns at their pegboards,
// then a fight that neither can touch. The rules live in sim.js (the `duel` parts) and data.js (F.DUEL).
(function () {
  'use strict';
  var F = globalThis.FGW, Art = window.Art, Au = window.GAudio, TAU = Math.PI * 2;
  var W = 1280, H = 720, CS = 80, BOARD = { x: 24, y: 64 }, TRAY = { x: 624, y: 64, w: 632, h: 264 };
  var NAME = { ally: 'Player 1', enemy: 'Player 2' }, COL = { ally: '#2f55b5', enemy: '#a83a2c' };
  var cv = document.getElementById('cv'), ctx = cv.getContext('2d'), SC = 1, OX = 0, OY = 0, DPR = 1;
  var $ = function (id) { return document.getElementById(id); };
  var VIEW = 1600, SPEEDS = [1, 2, 4, 8], MAP = { x: 340, y: H - 30, w: 600, h: 20 };
  var scroll = 0, speed = 1, manual = 0, pan = null, coins = F.DUEL.tickCoins, sound = 0.8;
  var sim = null, paused = false, settings = false, drag = null, pick = -1, note = null, t = 0, last = 0, buttons = [], falls = {};
  var minutes = 2;
  try { minutes = Math.min(10, Math.max(1, +localStorage.getItem('fgw.duel.minutes') || 2)); } catch (e) { /* no storage */ }
  try { var v = localStorage.getItem('fgw.duel.coins'); if (v !== null) coins = Math.min(10, Math.max(0, +v || 0)); var sv = localStorage.getItem('fgw.duel.sound'); if (sv !== null) sound = +sv || 0; } catch (e) { /* no storage */ }

  function resize() {
    DPR = Math.min(2, window.devicePixelRatio || 1);
    var cw = window.innerWidth, ch = window.innerHeight;
    SC = Math.min(cw / W, ch / H); OX = (cw - W * SC) / 2; OY = (ch - H * SC) / 2;
    cv.width = Math.round(cw * DPR); cv.height = Math.round(ch * DPR); cv.style.width = cw + 'px'; cv.style.height = ch + 'px';
  }

  // ---- panels: start, settings, the winner ----------------------------------------------------
  function panel(title, text, playLabel, again) {
    $('title').textContent = title; $('text').textContent = text; $('play').textContent = playLabel; $('play').hidden = !playLabel;
    $('again').hidden = !again; $('panel').hidden = false;
  }
  $('minutes').value = minutes; $('minOut').textContent = minutes;
  $('minutes').addEventListener('input', function () {
    minutes = +this.value; $('minOut').textContent = minutes;
    try { localStorage.setItem('fgw.duel.minutes', minutes); } catch (e) { /* no storage */ }
    if (sim) sim.interval = minutes * 60;          // counts from the next fight
  });
  $('coins').value = coins; $('coinsOut').textContent = coins;
  $('coins').addEventListener('input', function () {
    coins = +this.value; $('coinsOut').textContent = coins;
    try { localStorage.setItem('fgw.duel.coins', coins); } catch (e) { /* no storage */ }
    if (sim) sim.tickCoins = coins;
  });
  $('sound').checked = sound > 0;
  $('sound').addEventListener('change', function () {
    sound = this.checked ? 0.8 : 0; Au.setVolumes(sound, 0);
    try { localStorage.setItem('fgw.duel.sound', sound); } catch (e) { /* no storage */ }
  });
  function newGame() {
    sim = new F.Sim(F.duelConfig(), { seed: Date.now() % 100000 + 1, interval: minutes * 60, tickCoins: coins });
    sim.speed = speed; scroll = 0; manual = 0; pan = null;
    paused = settings = false; drag = null; pick = -1; note = null; falls = {}; $('panel').hidden = true;
  }
  $('play').addEventListener('click', function () { Au.init(); Au.setVolumes(sound, 0); if (!ScreenTime.gate()) return; if (!sim) newGame(); else { settings = false; $('panel').hidden = true; } });
  $('again').addEventListener('click', function () { if (ScreenTime.gate()) newGame(); });
  function openSettings() { settings = true; panel('Settings', 'Coins change at once. A new fight time counts from the next fight.', 'Back', true); }

  // ---- where things are ------------------------------------------------------------------------
  function editing() { return sim.phase === 'edit' && sim.status === 'running'; }
  function field() { var y = editing() ? 340 : 56, k = W / VIEW; return { y: y, k: k, bf: { x: 0, y: 0, w: VIEW, h: (H - y) / k } }; }
  function clampScroll(x) { return Math.max(0, Math.min(sim.world - VIEW, x)); }
  function cardRect(i) { return { x: TRAY.x + 12 + i * 205, y: TRAY.y + 12, w: 197, h: 168 }; }
  function col(side, c) { return side === 'enemy' ? sim.cols - 1 - c : c; }     // player two's board is mirrored, to match where the gears drop
  function cellPos(side, c, r) { return [BOARD.x + 12 + col(side, c) * CS + CS / 2, BOARD.y + 12 + r * CS + CS / 2]; }
  function cellAt(x, y) {
    var c = Math.floor((x - BOARD.x - 12) / CS), r = Math.floor((y - BOARD.y - 12) / CS);
    return c < 0 || r < 0 || c >= sim.cols || r >= sim.rows ? null : [col(sim.me, c), r];
  }
  function smallBoard(side) {                    // the little board in that player's corner
    var k = editing() ? 0.34 : 0.44, w = (sim.cols * CS + 24) * k;
    return { x: side === 'ally' ? 8 : W - w - 8, y: field().y + 8, k: k, w: w, h: (sim.rows * CS + 24) * k };
  }
  function inside(r, x, y) { return x >= r.x && x <= r.x + r.w && y >= r.y && y <= r.y + r.h; }

  // ---- drawing ---------------------------------------------------------------------------------
  function box(x, y, w, h, fill, rad) { var c = ctx; Art.rr(c, x, y, w, h, rad || 14); c.fillStyle = fill; c.fill(); c.lineWidth = 3; c.strokeStyle = Art.ink; c.stroke(); }
  function txt(s, x, y, size, color, align, weight) { ctx.font = (weight || '800') + ' ' + size + 'px "Trebuchet MS", sans-serif'; ctx.fillStyle = color || Art.ink; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s, x, y); }
  function button(id, x, y, w, h, label, fill, off) { box(x, y, w, h, off ? '#d8ccae' : fill || Art.theme.btn); txt(label, x + w / 2, y + h / 2 + 1, 19); if (!off) buttons.push({ id: id, x: x, y: y, w: w, h: h }); }
  function gearLook(type, level) { return { type: type, level: level, charge: 0, need: F.ticksNeeded(type, level), active: false, locked: false, pulse: 0 }; }

  // the board of one player, at full size with its top-left corner at BOARD
  function drawBoard(side, live) {
    var seat = sim.seat(side), c = ctx, r, q;
    box(BOARD.x, BOARD.y, sim.cols * CS + 24, sim.rows * CS + 24, Art.theme.panel2, 18);
    for (r = 0; r < sim.rows; r++) for (q = 0; q < sim.cols; q++) {
      var p = cellPos(side, q, r);
      if (!sim.isHeart(q, r)) { c.beginPath(); c.arc(p[0], p[1], 4, 0, TAU); c.fillStyle = Art.theme.gold; c.fill(); }
    }
    var h = cellPos(side, sim.heart.c, sim.heart.r);
    Art.drawHeart(c, h[0], h[1], CS / 2, sim.heartA, 0);
    seat.gears.forEach(function (g) {
      if (live && drag && drag.gear === g && drag.moved) return;
      var at = cellPos(side, g.c, g.r), a = g.active ? sim.heartA * ((g.c + g.r) % 2 === (sim.heart.c + sim.heart.r) % 2 ? 1 : -1) : 0;
      g.need = F.ticksNeeded(g.type, g.level);
      Art.drawGear(c, g, at[0], at[1], CS / 2, a, {});
    });
  }
  function drawSmall(side) {
    var s = smallBoard(side), c = ctx;
    c.save(); c.translate(s.x, s.y); c.scale(s.k, s.k); c.translate(-BOARD.x, -BOARD.y); drawBoard(side, false); c.restore();
    box(s.x, s.y + s.h + 4, s.w, 24, COL[side], 8); txt(NAME[side], s.x + s.w / 2, s.y + s.h + 17, 15, '#fff');
  }
  function canMergeAny() { return sim.gears.some(function (a) { return sim.gears.some(function (b) { return sim.canMerge(a, b); }); }); }
  function drawTray() {
    var i;
    box(TRAY.x, TRAY.y, TRAY.w, TRAY.h, Art.theme.panel, 18);
    for (i = 0; i < 3; i++) {
      var r = cardRect(i), type = sim.tray[i]; box(r.x, r.y, r.w, r.h, pick === i ? Art.theme.gold2 : Art.theme.panel2);
      if (!type) continue;
      var p = F.trayParts(type), cost = sim.priceOf(type), can = sim.coins >= cost;
      ctx.globalAlpha = can ? 1 : 0.45;
      Art.drawGear(ctx, gearLook(p.type, p.level), r.x + r.w / 2, r.y + 64, 40, 0, {});
      txt(p.type === 'mult' ? 'Multiplier ×' + F.MULTV[p.level - 1] : Art.unitName(p.type), r.x + r.w / 2, r.y + 128, 18);
      txt(cost + ' coins', r.x + r.w / 2, r.y + 150, 17, can ? Art.ink : '#a83a2c');
      ctx.globalAlpha = 1;
    }
    var y = TRAY.y + 192;
    button('refresh', TRAY.x + 12, y, 170, 56, '↻ New gears ' + sim.refreshCost(), null, sim.coins < sim.refreshCost());
    button('merge', TRAY.x + 190, y, 130, 56, 'Merge all', null, !canMergeAny());
    button('undo', TRAY.x + 328, y, 80, 56, 'Undo', null, !sim.undo.length);
    button('done', TRAY.x + 416, y, 204, 56, sim.turns > 1 ? 'Done: next player' : 'Done: fight!', '#8fd18a');
  }
  function drawField() {
    var c = ctx, f = field(), bf = f.bf, gy = Art.groundY(bf), i;
    c.save(); c.translate(0, f.y); c.scale(f.k, f.k); c.beginPath(); c.rect(0, 0, bf.w, bf.h); c.clip();
    Art.drawBattlefield(c, bf, scroll, 'meadow', t, { hpFrac: 1, ebx: sim.world - 160, world: sim.world, towers: sim.structs.filter(function (s) { return s.tower; }) });
    c.translate(-scroll, 0);
    c.strokeStyle = 'rgba(40,25,15,0.35)'; c.lineWidth = 3; c.setLineDash([12, 12]); c.beginPath(); c.moveTo(sim.world / 2, gy - 90); c.lineTo(sim.world / 2, gy + 70); c.stroke(); c.setLineDash([]);
    var list = sim.units.slice().sort(function (a, b) { return a.y - b.y; });
    list.forEach(function (u) {
      var sx = u.x, sy = gy + 8 + u.y;
      if (u.state === 'fall') {
        var from = falls[u.id] ? [falls[u.id][0] + scroll, falls[u.id][1]] : [sx, 0], k = Math.min(1, u.t / 0.55), land = sy - 38 * u.scale * 1.3;
        Art.drawFalling(c, u, from[0] + (sx - from[0]) * k, from[1] + (land - from[1]) * k * k, u.t);
        return;
      }
      Art.drawUnit(c, u, sx, sy, t);
      if (u.state !== 'dying' && u.hp < u.max) {
        var w = 34 + u.scale * 6, by = sy - 80 * u.scale * 1.3 - 4;
        c.fillStyle = 'rgba(0,0,0,0.45)'; c.fillRect(sx - w / 2 - 1.5, by - 1.5, w + 3, 8);
        c.fillStyle = u.side === 'enemy' ? '#d9443a' : '#4caf50'; c.fillRect(sx - w / 2, by, Math.max(2, w * u.hp / u.max), 5);
      }
    });
    for (i = 0; i < sim.proj.length; i++) {
      var p = sim.proj[i], q = Math.min(1, p.t / p.dur), arc = p.kind === 'stone' ? 150 : p.kind === 'arrow' ? 50 : 8;
      Art.drawProj(c, p, p.x0 + (p.x1 - p.x0) * q, gy - 44 + p.y0 + (p.y1 - p.y0) * q - Math.sin(q * Math.PI) * arc, t);
    }
    c.restore();
  }
  // the whole field in a strip along the bottom: walls, towers, fighters, and the part now on screen. Tap or drag it to look.
  function drawMap() {
    var k = MAP.w / sim.world;
    box(MAP.x, MAP.y, MAP.w, MAP.h, Art.theme.panel, 8);
    sim.structs.forEach(function (s) { ctx.fillStyle = s.alive ? COL[s.side] : '#9a948c'; ctx.fillRect(MAP.x + s.x * k - 3, MAP.y + 3, 6, MAP.h - 6); });
    sim.units.forEach(function (u) { ctx.fillStyle = COL[u.side]; ctx.fillRect(MAP.x + u.x * k - 1.5, MAP.y + 8, 3, 3); });
    ctx.strokeStyle = Art.ink; ctx.lineWidth = 2; ctx.strokeRect(MAP.x + scroll * k, MAP.y - 2, VIEW * k, MAP.h + 4);
  }
  // the view goes to where the two armies meet, unless a player has just moved it
  function follow(dt) {
    if (manual > 0) { manual -= dt; return; }
    if (editing() || paused || settings) return;
    var a = null, b = null;
    sim.units.forEach(function (u) { if (u.dead || u.state === 'dying' || u.state === 'fall') return; if (u.side === 'ally') a = a === null ? u.x : Math.max(a, u.x); else b = b === null ? u.x : Math.min(b, u.x); });
    var mid = a === null && b === null ? sim.world / 2 : a === null ? b : b === null ? a : (a + b) / 2;
    scroll += (clampScroll(mid - VIEW / 2) - scroll) * Math.min(1, dt * 2);
  }
  function drawTop() {
    ['ally', 'enemy'].forEach(function (side) {
      var seat = sim.seat(side), x = side === 'ally' ? 12 : W - 292;
      box(x, 8, 280, 42, COL[side]); txt(NAME[side] + '   ♥ ' + seat.lives + '   ' + seat.coins + ' coins', x + 140, 30, 18, '#fff');
    });
    if (editing()) txt(NAME[sim.me] + ': build your pegboard', W / 2, 30, 26, COL[sim.me], 'center', '900');
    else if (sim.status === 'running') {
      var left = Math.max(0, Math.ceil(sim.fightT));
      txt('Round ' + (sim.round + 1) + '   ' + Math.floor(left / 60) + ':' + ('0' + left % 60).slice(-2), 540, 30, 26, Art.ink, 'center', '900');
      button('speed', 680, 8, 70, 42, '×' + speed);
      button('pause', 760, 8, 90, 42, paused ? 'Play' : 'Pause');
    }
    button('settings', 860, 8, 118, 42, '⚙ Settings');
  }
  function draw() {
    var c = ctx;
    c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#f4e7c4'; c.fillRect(0, 0, cv.width, cv.height);
    if (!sim) return;
    c.setTransform(DPR * SC, 0, 0, DPR * SC, DPR * OX, DPR * OY);
    buttons = [];
    drawField();
    if (editing()) {
      drawBoard(sim.me, true); drawTray();
      drawSmall(sim.me === 'ally' ? 'enemy' : 'ally');
      if (sim.lastHold && sim.lastHold.loser) txt(NAME[sim.lastHold.loser] + ' had the weaker army and lost ' + F.DUEL.hold + ' hearts', W / 2, H - 46, 20);
    } else { drawSmall('ally'); drawSmall('enemy'); }
    drawTop();
    drawMap();
    if (drag && drag.moved) {
      var g = drag.gear, ty = drag.card !== undefined ? F.trayParts(sim.tray[drag.card]) : null;
      Art.drawGear(c, g || gearLook(ty.type, ty.level), drag.x, drag.y - 14, CS * 0.54, 0, { glow: true });
    }
    if (note && note.until > t) { box(W / 2 - 180, 346, 360, 40, Art.theme.panel); txt(note.s, W / 2, 367, 18); }
  }

  // ---- input: only the player whose turn it is can touch anything on the board -----------------
  function say(s) { note = { s: s, until: t + 1.6 }; }
  function nope(s) { Au.play('nope'); say(s); }
  function buy(slot, cell) {
    var res = sim.buy(slot, cell[0], cell[1]);
    if (res === 'ok') { pick = -1; Au.play('place'); } else nope(res === 'poor' ? 'Not enough coins' : 'That peg is taken');
  }
  function press(id) {
    Au.play('tap');
    if (id === 'done') { pick = -1; sim.endTurn(); }
    else if (id === 'undo') sim.undoLast();
    else if (id === 'merge') { var n = sim.autoMerge(); if (n) { pick = -1; Au.play('merge'); say('Merged ' + n); } }
    else if (id === 'refresh') { if (!sim.refreshTray()) nope('Not enough coins'); }
    else if (id === 'pause') paused = !paused;
    else if (id === 'settings') openSettings();
    else if (id === 'speed') { speed = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length]; sim.speed = speed; }
  }
  function at(e) { var r = cv.getBoundingClientRect(); return [(e.clientX - r.left - OX) / SC, (e.clientY - r.top - OY) / SC]; }
  cv.addEventListener('pointerdown', function (e) {
    if (!sim || settings || drag) return; Au.init();
    var p = at(e), x = p[0], y = p[1], i;
    for (i = 0; i < buttons.length; i++) if (inside(buttons[i], x, y)) { press(buttons[i].id); return; }
    cv.setPointerCapture(e.pointerId);
    if (inside({ x: MAP.x - 10, y: MAP.y - 10, w: MAP.w + 20, h: MAP.h + 20 }, x, y)) { pan = { map: true }; lookAt(x); return; }
    if (y >= field().y) { pan = { x: x, from: scroll }; manual = 4; return; }   // drag the battlefield to look along it
    if (!editing()) return;
    for (i = 0; i < 3; i++) if (sim.tray[i] && inside(cardRect(i), x, y)) { drag = { card: i, x: x, y: y, sx: x, sy: y }; return; }
    var cell = cellAt(x, y); if (!cell) return;
    var g = sim.gearAt(cell[0], cell[1]);
    if (g) drag = { gear: g, x: x, y: y, sx: x, sy: y };
    else if (pick >= 0) buy(pick, cell);
  });
  cv.addEventListener('pointermove', function (e) {
    if (pan) { var m = at(e); if (pan.map) lookAt(m[0]); else { scroll = clampScroll(pan.from - (m[0] - pan.x) * VIEW / W); manual = 4; } return; }
    if (!drag) return; var p = at(e); drag.x = p[0]; drag.y = p[1];
    if (Math.hypot(drag.x - drag.sx, drag.y - drag.sy) > 9) drag.moved = true;
  });
  cv.addEventListener('pointerup', function (e) {
    pan = null;
    if (!drag) return; var d = drag; drag = null;
    var p = at(e), cell = cellAt(p[0], p[1]);
    if (d.card !== undefined) {
      if (!d.moved) { pick = pick === d.card ? -1 : d.card; Au.play('tap'); if (pick >= 0) say('Tap a free peg'); }
      else if (cell) buy(d.card, cell);
    } else if (d.moved) {
      if (inside(TRAY, p[0], p[1])) { if (sim.sellGear(d.gear)) { Au.play('sell'); say('Sold'); } }
      else if (cell) { var res = sim.moveGear(d.gear, cell[0], cell[1]); if (res === 'merged') Au.play('merge'); else if (res !== 'no') Au.play('place'); }
    }
  });
  cv.addEventListener('pointercancel', function () { drag = null; pan = null; });
  function lookAt(x) { scroll = clampScroll((x - MAP.x) / MAP.w * sim.world - VIEW / 2); manual = 4; }

  // ---- the loop ----------------------------------------------------------------------------------
  function events() {
    sim.events.splice(0).forEach(function (ev) {
      if (ev.k === 'pop') {                       // the fighter tumbles out of the gear on the little board
        var side = ev.c !== undefined && sim.units.filter(function (u) { return u.id === ev.unit; })[0];
        if (side) { var s = smallBoard(side.side), pos = cellPos(side.side, ev.c, ev.r), f = field(); falls[ev.unit] = [(s.x + (pos[0] - BOARD.x) * s.k) / f.k, (s.y + (pos[1] - BOARD.y) * s.k - f.y) / f.k]; }
      } else if (ev.k === 'leak') Au.play('leak');
      else if (ev.k === 'break') { Au.play('horn'); drag = null; pick = -1; }
      else if (ev.k === 'end') panel(sim.winner === 'draw' ? 'A draw!' : NAME[sim.winner] + ' wins!', 'Rounds fought: ' + (sim.round || 1), '', true);
    });
  }
  function frame(ts) {
    var dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; t += dt;
    if (sim) { if (!paused && !settings && sim.status === 'running' && !document.hidden && ScreenTime.tick(dt) === 'out') { location.href = 'index.html'; return; }
      if (!paused && !settings) sim.update(dt); events(); follow(dt); }
    draw();
    requestAnimationFrame(frame);
  }
  window.addEventListener('resize', resize);
  window.GWDuel = { sim: function () { return sim; }, scroll: function () { return scroll; }, cellPos: cellPos, cardRect: cardRect, buttons: function () { return buttons; }, view: function () { return { sc: SC, ox: OX, oy: OY }; } };   // for headless tests
  resize(); requestAnimationFrame(frame);
})();
