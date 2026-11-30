// Campaign 4 page: the level map, the story card, the play screen, the result, and the settings drawer.
// Rules are in js/c4-sim.js, the levels in js/c4-data.js, drawing in js/c4-art.js.
(function () {
  'use strict';
  var D = window.C4DATA, SIM = window.C4SIM, ART = window.C4ART;
  var KEY = 'fgw.c4';
  var P = { stars: {} };
  try { var raw = JSON.parse(localStorage.getItem(KEY) || '{}'); P.stars = raw.stars || {}; } catch (e) { /* storage blocked */ }
  function saveP() { try { localStorage.setItem(KEY, JSON.stringify({ stars: P.stars })); } catch (e) { /* ignore */ } }
  function $(id) { return document.getElementById(id); }
  function previewOn() { try { return !!(+JSON.parse(localStorage.getItem('fgw.settings') || '{}').preview); } catch (e) { return false; } }
  // Campaign 4 opens after campaign 3's last level (the same test the home page uses).
  function campaign3Done() { try { var pr = JSON.parse(localStorage.getItem('fgw.progress') || '{}'); return !!(pr.stars && pr.stars['b3c10l5'] > 0); } catch (e) { return false; } }
  function campaignOpen() { return previewOn() || campaign3Done(); }
  // Inside a campaign a level opens when the one before it has a star.
  function levelOpen(i) { if (!campaignOpen()) return false; if (i === 0) return true; return (P.stars[D.LEVELS[i - 1].id] || 0) > 0; }
  function starsText(n) { return (n >= 1 ? '★' : '☆') + (n >= 2 ? '★' : '☆') + (n >= 3 ? '★' : '☆'); }

  // ---- screens ----
  function show(name) {
    ['screenMap', 'screenStory', 'screenPlay', 'screenResult'].forEach(function (id) { $(id).hidden = id !== name; });
    document.body.setAttribute('data-screen', name);
  }

  // ---- map ----
  function buildMap() {
    var grid = $('mapGrid'); grid.innerHTML = '';
    var open = campaignOpen();
    $('mapLock').hidden = open;
    D.CHAPTERS.forEach(function (ch) {
      var head = document.createElement('div'); head.className = 'c4Chapter';
      head.innerHTML = '<h2>Chapter ' + ch.n + ': ' + ch.title + '</h2><p>' + ch.blurb + '</p>';
      grid.appendChild(head);
      var row = document.createElement('div'); row.className = 'c4Row';
      D.LEVELS.forEach(function (lv, i) {
        if (lv.ch !== ch.n) return;
        var ok = levelOpen(i), st = P.stars[lv.id] || 0;
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'lvBtn'; b.disabled = !ok;
        b.innerHTML = '<span class="lvNum">' + lv.ch + '-' + lv.lv + '</span><span class="lvName">' + lv.title + '</span>' +
          '<span class="lvStars">' + (ok ? starsText(st) : '🔒') + '</span>';
        b.addEventListener('click', function () { openStory(lv.id); });
        row.appendChild(b);
      });
      grid.appendChild(row);
    });
    show('screenMap');
  }

  // ---- story card ----
  var current = null;
  function openStory(id) {
    current = D.levelById(id);
    var ch = D.CHAPTERS[current.ch - 1];
    $('storyTitle').textContent = current.ch + '-' + current.lv + ' · ' + current.title;
    $('storySub').textContent = 'Chapter ' + current.ch + ': ' + ch.title + '  ·  par ' + current.par + ' s for three stars';
    $('storyText').textContent = current.story;
    $('storyGoals').innerHTML = '';
    current.goals.forEach(function (g) { var li = document.createElement('li'); li.textContent = g.text; $('storyGoals').appendChild(li); });
    $('storyAllowed').textContent = 'You can build: ' + current.allow.map(function (t) { return D.BUILD[t].name; }).join(', ') + '.';
    show('screenStory');
  }

  // ---- play ----
  var S = null, paused = false, speed = 1, last = 0, endT = 0, raf = 0, selType = null, msgT = 0;
  var cv = $('cv'), ctx = cv.getContext('2d'), DPR = 1, Z = 1, TX = 0, TY = 0;

  function layout() {
    var w = window.innerWidth, h = window.innerHeight;
    DPR = window.devicePixelRatio || 1;
    cv.width = Math.round(w * DPR); cv.height = Math.round(h * DPR);
    cv.style.width = w + 'px'; cv.style.height = h + 'px';
    var N = ART.N, gridW = N * ART.TW, gridH = N * ART.TH + 90;
    var top = 150, bottom = h - 130, availH = Math.max(160, bottom - top);
    Z = Math.min((w * 0.94) / gridW, (availH * 0.92) / gridH);
    TX = w / 2; TY = top + availH / 2 + 30 * Z;
  }
  function startLevel(id) {
    current = D.levelById(id);
    S = SIM.create(id);
    selType = current.allow[0];
    paused = false; speed = 1; endT = 0;
    $('playTitle').textContent = current.ch + '-' + current.lv + ' · ' + current.title;
    buildTray();
    layout();
    show('screenPlay');
    say('Tap a green square to build ' + D.BUILD[selType].name.toLowerCase() + '.');
    updateHud();
    cancelAnimationFrame(raf);
    last = performance.now();
    raf = requestAnimationFrame(frame);
  }
  function buildTray() {
    var tray = $('tray'); tray.innerHTML = '';
    current.allow.forEach(function (t) {
      var def = D.BUILD[t], b = document.createElement('button');
      b.type = 'button'; b.className = 'trayBtn'; b.setAttribute('aria-pressed', t === selType ? 'true' : 'false');
      var cost = Object.keys(def.cost).map(function (k) { return def.cost[k] + ' ' + k; }).join(', ');
      b.innerHTML = '<strong>' + def.name + '</strong><small>' + cost + '</small>';
      b.addEventListener('click', function () {
        selType = t;
        Array.prototype.forEach.call(tray.children, function (c) { c.setAttribute('aria-pressed', c === b ? 'true' : 'false'); });
        say('Tap a green square to build the ' + def.name.toLowerCase() + '. ' + def.note);
      });
      tray.appendChild(b);
    });
  }
  function say(text) { $('playMsg').textContent = text; msgT = 3; }

  function tapCell(px, py) {
    var ux = (px - TX) / Z, uy = (py - TY) / Z;
    var a = ux / (ART.TW / 2), b = uy / (ART.TH / 2);
    var cx = Math.floor((a + b) / 2), cy = Math.floor((b - a) / 2);
    return { cx: cx, cy: cy };
  }
  cv.addEventListener('pointerdown', function (e) {
    if (!S || S.done) return;
    var r = cv.getBoundingClientRect(), c = tapCell(e.clientX - r.left, e.clientY - r.top);
    var res = SIM.place(S, selType, c.cx, c.cy);
    if (res === 'ok') { say(D.BUILD[selType].name + ' started. The builders will bring the materials.'); }
    else if (res === 'taken') say('That square is taken.');
    else if (res === 'off the grid') say('Build on the green squares.');
    else say('That cannot be built in this level.');
    updateHud();
  });

  function frame(now) {
    var dt = Math.min(0.1, Math.max(0.001, (now - last) / 1000)); last = now;
    if (S && !paused && !S.done) {
      var acc = dt * speed;                       // game seconds this frame, in steps of 0.05
      while (acc > 0 && !S.done) { SIM.step(S, Math.min(0.05, acc)); acc -= 0.05; }
      if (S.done && !endT) { endT = now; onDone(); }
    }
    if (S) draw();
    if (msgT > 0) { msgT -= dt; if (msgT <= 0) $('playMsg').textContent = ''; }
    if (S && !S.done) { updateHud(); }
    raf = requestAnimationFrame(frame);
  }

  // ---- drawing ----
  function drawAnch(c, sx, sy, scale) {
    ctx.save();
    if (scale && scale !== 1) { ctx.translate(sx, sy); ctx.scale(1, scale); ctx.translate(-sx, -sy); }
    ctx.drawImage(c, sx - ART.CANVAS_AX, sy - ART.CANVAS_AY, ART.CANVAS_W, ART.CANVAS_H);
    ctx.restore();
  }
  function toScreen(cx, cy) { return ART.iso(cx, cy); }
  function draw() {
    var N = ART.N, t = S.t;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = getComputedStyle(document.body).backgroundColor || '#f4ead6';
    ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.setTransform(DPR * Z, 0, 0, DPR * Z, DPR * TX, DPR * TY);
    // ground: the valley's grid, with the stockpile on dirt
    for (var j = 0; j < SIM.N; j++) for (var i = 0; i < SIM.N; i++) {
      var pts = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(function (p) { return toScreen(p[0], p[1]); });
      ctx.beginPath(); pts.forEach(function (p, n) { if (n) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
      var base = (i <= 2 && j <= 2) ? 0xd7b98a : (((i + j) & 1) ? 0xa8d683 : 0x9ccb76);
      ctx.fillStyle = ART.shade(base, 1); ctx.fill();
      ctx.strokeStyle = ART.shade(base, 0.97); ctx.lineWidth = 0.6; ctx.stroke();
    }
    var items = [];
    function depth(cx, cy) { return cx + cy; }
    S.trees.forEach(function (tr) { if (tr.left > 0) items.push({ d: depth(tr.cx, tr.cy), draw: function () { var p = toScreen(tr.cx + 0.5, tr.cy + 0.5); drawAnch(ART.sprite('tree0', 0, ART.model('tree0').top), p[0], p[1]); } }); });
    S.rocks.forEach(function (r) { if (r.left > 0) items.push({ d: depth(r.cx, r.cy), draw: function () { var p = toScreen(r.cx + 0.5, r.cy + 0.5); drawAnch(ART.sprite('rock', 0, ART.model('rock').top), p[0], p[1]); } }); });
    items.push({ d: depth(SIM.STOCK.x, SIM.STOCK.y), draw: function () { var p = toScreen(SIM.STOCK.x + 0.5, SIM.STOCK.y + 0.5); drawAnch(ART.sprite('crate', 0, ART.model('crate').top), p[0], p[1]); } });
    S.buildings.forEach(function (b) {
      items.push({ d: depth(b.cx, b.cy), draw: function () {
        var p = toScreen(b.cx + 0.5, b.cy + 0.5), key = b.type;
        var breathe = 1 + 0.012 * Math.sin(t * 2.1 + b.cx * 3 + b.cy);
        drawAnch(ART.sprite(key, 0, ART.model(key).top), p[0], p[1], breathe);
      } });
    });
    S.sites.forEach(function (s) {
      items.push({ d: depth(s.cx, s.cy), draw: function () {
        var p = toScreen(s.cx + 0.5, s.cy + 0.5), got = 0, total = 0;
        for (var k in s.cost) { total += s.cost[k]; got += s.got[k] || 0; }
        var frac = total ? got / total : 0;
        if (frac <= 0) { drawPlot(s.cx, s.cy); return; }
        var key = s.type, top = ART.model(key).top;
        drawAnch(ART.sprite(key, 0, Math.max(1, Math.ceil(frac * top))), p[0], p[1]);
      } });
    });
    S.builders.forEach(function (b) {
      items.push({ d: depth(b.x, b.y), draw: function () {
        var p = toScreen(b.x, b.y), key;
        if (b.phase === 'out' || b.phase === 'back') {
          var moving = true, carry = b.item ? 1 : 0, step = Math.floor(t * 5) % 2;
          key = 'person-' + step + '-' + carry + '-none-0';
          if (b.phase === 'back' && b.t < 0.4) key = 'person-s-0-hammer-' + (Math.floor(t * 4) % 2);
        } else key = 'person-s-0-none-0';
        drawAnch(ART.sprite(key, 0, ART.model(key).top), p[0], p[1]);
      } });
    });
    items.sort(function (a, b) { return a.d - b.d; });
    items.forEach(function (it) { it.draw(); });
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }
  function drawPlot(cx, cy) {
    var pts = [[cx, cy], [cx + 1, cy], [cx + 1, cy + 1], [cx, cy + 1]].map(function (p) { return toScreen(p[0], p[1]); });
    ctx.beginPath(); pts.forEach(function (p, n) { if (n) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
    ctx.fillStyle = 'rgba(255,240,200,0.55)'; ctx.fill();
    ctx.setLineDash([3, 3]); ctx.strokeStyle = '#8a6a3a'; ctx.lineWidth = 1.2; ctx.stroke(); ctx.setLineDash([]);
  }

  // ---- goals and status ----
  function updateHud() {
    if (!S) return;
    var list = $('goalsList'); list.innerHTML = '';
    current.goals.forEach(function (g, i) {
      var pr = SIM.goalProgress(S, g), li = document.createElement('li');
      li.textContent = (S.goalsDone[i] ? '✔ ' : '○ ') + g.text + ' (' + pr.have + '/' + pr.need + ')';
      if (S.goalsDone[i]) li.className = 'done';
      list.appendChild(li);
    });
    var stock = SIM.RES.filter(function (k) { return S.stock[k]; }).map(function (k) { return k + ' ' + S.stock[k]; }).join(' · ');
    $('stockText').textContent = stock || 'Nothing in the stockpile';
    $('timeText').textContent = Math.floor(S.t / 60) + ':' + String(Math.floor(S.t % 60)).padStart(2, '0') + ' · par ' + current.par + ' s';
    $('pauseBtn').textContent = paused ? 'Play' : 'Pause';
  }
  function onDone() {
    var id = current.id, prev = P.stars[id] || 0;
    if (S.stars > prev) P.stars[id] = S.stars;
    saveP();
    setTimeout(function () { showResult(); }, 900);
  }
  function showResult() {
    $('resTitle').textContent = 'Level ' + current.ch + '-' + current.lv + ' complete';
    $('resStars').textContent = starsText(S.stars);
    $('resText').textContent = current.done + ' ' + (S.stars === 3 ? 'Well done, under par.' : S.stars === 2 ? 'Done in good time.' : 'Done. Try for a faster valley next time.');
    var nextIdx = D.LEVELS.indexOf(current) + 1;
    $('resNext').hidden = nextIdx >= D.LEVELS.length;
    show('screenResult');
  }

  // ---- settings and wiring ----
  function wire() {
    $('storyPlay').addEventListener('click', function () { startLevel(current.id); });
    $('storyBack').addEventListener('click', buildMap);
    $('pauseBtn').addEventListener('click', function () { paused = !paused; updateHud(); });
    $('speedBtn').addEventListener('click', function () { speed = speed === 1 ? 2 : 1; $('speedBtn').textContent = speed + '×'; });
    $('quitBtn').addEventListener('click', function () { cancelAnimationFrame(raf); S = null; buildMap(); });
    $('resRetry').addEventListener('click', function () { startLevel(current.id); });
    $('resMap').addEventListener('click', buildMap);
    $('resNext').addEventListener('click', function () { var i = D.LEVELS.indexOf(current) + 1; if (i < D.LEVELS.length) openStory(D.LEVELS[i].id); });
    $('gear').addEventListener('click', function () { $('drawer').hidden = !$('drawer').hidden; });
    $('closeDrawer').addEventListener('click', function () { $('drawer').hidden = true; });
    $('btnMap').addEventListener('click', function () { $('drawer').hidden = true; buildMap(); });
    $('btnReset').addEventListener('click', function () {
      if (!confirm('Reset the stars for Campaign 4? Other campaigns are not changed.')) return;
      P.stars = {}; saveP(); buildMap();
    });
    window.addEventListener('resize', function () { if (S) layout(); });
  }

  wire();
  buildMap();
  window.addEventListener('resize', layout);
  // Hooks for tests.
  window.C4GAME = { buildMap: buildMap, openStory: openStory, startLevel: startLevel, state: function () { return S; },
    stars: P.stars, place: function (type, cx, cy) { selType = type; return SIM.place(S, type, cx, cy); },
    advance: function (sec) { for (var i = 0; i < Math.round(sec / 0.05); i++) SIM.step(S, 0.05); if (S && S.done && !endT) { endT = 1; onDone(); } updateHud(); draw(); } };
})();
