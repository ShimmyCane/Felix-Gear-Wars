// Felix and Athena's battle board, moving (battle-board.html). Every line is drawn on a canvas with a little wobble, so it
// keeps the hand-drawn feel. "Watch it draw" and "Wake it up" use the strokes of the traced drawing (the #board SVG on the
// page); "The flower strikes" acts out their rules with small actors drawn the same way; "Your turn" is a pad where a
// child's own lines move. Animations loop; they play twice, then wait for ▶.
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var cv = $('stage'), c = cv.getContext('2d'), TAU = Math.PI * 2;
  var COL = { ink: '#222', faint: '#999', blue: '#5b7fb5', red: '#d0525a', orange: '#e07b00' };
  var mode = 'story', t = 0, last = 0, playing = !window.matchMedia('(prefers-reduced-motion: reduce)').matches, loops = 0, speed = 1, auto = true;

  // ---- the wobbly pen -------------------------------------------------------------------------
  function noise(a, b) { var x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return (x - Math.floor(x)) * 2 - 1; }
  var boil = 0;                                   // changes 8 times a second, so lines shiver like a flip book
  function pen(pts, color, width, seed, upto, amp) {
    var n = upto === undefined ? pts.length : Math.max(0, Math.min(pts.length, upto));
    if (n < 2) return null;
    amp = amp === undefined ? 2 : amp;
    c.strokeStyle = color || COL.ink; c.lineWidth = width || 4; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
    var p;
    for (var i = 0; i < n; i++) {
      p = [pts[i][0] + noise(seed + i, boil) * amp, pts[i][1] + noise(seed + i + 50, boil) * amp];
      if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]);
    }
    c.stroke(); return p;
  }
  function seg(x0, y0, x1, y1) { var a = [], n = Math.max(2, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 18)); for (var i = 0; i <= n; i++) a.push([x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n]); return a; }
  function path(list) { var a = []; for (var i = 1; i < list.length; i++) a = a.concat(seg(list[i - 1][0], list[i - 1][1], list[i][0], list[i][1])); return a; }
  function ring(x, y, rx, ry) { var a = []; for (var i = 0; i <= 26; i++) a.push([x + Math.cos(i / 24 * TAU) * rx, y + Math.sin(i / 24 * TAU) * (ry || rx)]); return a; }
  function words(s, x, y, size, color, align) { c.fillStyle = color || COL.ink; c.font = '700 ' + size + 'px "Comic Sans MS","Chalkboard SE",cursive'; c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.fillText(s, x, y); }

  // ---- the strokes of the traced drawing --------------------------------------------------------
  var strokes = [], texts = [], total = 0;
  function readBoard() {
    var svg = $('board'), NS = 'http://www.w3.org/2000/svg';
    svg.querySelectorAll('path, ellipse, text').forEach(function (el) {
      var cls = el.getAttribute('class') || '', added = !!el.closest('.new');
      var color = /red/.test(cls) ? COL.red : cls === 'blue' ? COL.blue : cls === 'faint' ? COL.faint : COL.ink;
      if (el.tagName === 'text') { texts.push({ s: el.textContent, x: +el.getAttribute('x'), y: +el.getAttribute('y'), size: +el.getAttribute('font-size'), at: total }); total += 30; return; }
      var parts = [el];
      if (el.tagName === 'path') parts = el.getAttribute('d').split(/(?=M)/).map(function (d) { var p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); svg.appendChild(p); return p; });
      parts.forEach(function (g) {
        var len = g.getTotalLength(), n = Math.max(2, Math.ceil(len / 9)), pts = [];
        for (var i = 0; i <= n; i++) { var q = g.getPointAtLength(len * i / n); pts.push([q.x, q.y]); }
        var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
        strokes.push({ pts: pts, color: color, w: color === COL.faint ? 3 : 4, added: added, at: total, seed: strokes.length * 97,
          box: [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)] });
        total += pts.length + 4;
        if (g !== el) g.remove();
      });
    });
  }
  // what moves when the board wakes up: the gears turn, the flower spins, the cart rolls, the people hop
  var MOVERS = [
    { box: [500, 85, 580, 170], spin: 1 }, { box: [620, 88, 715, 190], spin: -1 }, { box: [705, 90, 800, 190], spin: 1 }, { box: [775, 70, 915, 215], spin: -0.6 },
    { box: [610, 280, 680, 355], spin: 1 }, { box: [665, 250, 755, 340], spin: -1 }, { box: [1375, 90, 1530, 245], spin: 0.5 },
    { box: [810, 858, 850, 895], spin: 4 },
    { box: [690, 1335, 830, 1460], roll: 70 },
    { box: [540, 850, 705, 1040], hop: 0 }, { box: [720, 745, 862, 975], hop: 1.6 },
    { box: [1085, 1055, 1250, 1270], hop: 0.8 }, { box: [890, 1235, 1090, 1360], hop: 2.4 },
  ];
  function moverOf(b) { for (var i = 0; i < MOVERS.length; i++) { var m = MOVERS[i].box; if (b[0] >= m[0] && b[1] >= m[1] && b[2] <= m[2] && b[3] <= m[3]) return MOVERS[i]; } return null; }

  function drawBoard(upto, alive) {
    c.setTransform(1, 0, 0, 1, -465, -20);
    var tip = null;
    strokes.forEach(function (s) {
      if (s.at > upto) return;
      var m = alive ? moverOf(s.box) : null;
      c.save();
      if (m) {
        var mx = (m.box[0] + m.box[2]) / 2, my = (m.box[1] + m.box[3]) / 2;
        if (m.spin) { c.translate(mx, my); c.rotate(t * m.spin * 0.8); c.translate(-mx, -my); }
        if (m.roll) c.translate(Math.sin(t / 8 * TAU) * m.roll, Math.abs(Math.sin(t * 9)) * -3);
        if (m.hop !== undefined) c.translate(0, -Math.abs(Math.sin(t * Math.PI + m.hop)) * 16);
      }
      var p = pen(s.pts, s.color, s.w, s.seed, upto - s.at, alive ? 2.4 : 0.8);
      if (p && upto < s.at + s.pts.length) tip = { p: p, color: s.color };
      c.restore();
    });
    texts.forEach(function (x) { if (x.at <= upto) words(x.s, x.x, x.y - x.size * 0.35, x.size, COL.ink, 'left'); });
    if (tip) marker(tip.p[0], tip.p[1], tip.color);
    c.setTransform(1, 0, 0, 1, 0, 0);
  }
  function marker(x, y, color) {
    c.save(); c.translate(x, y); c.rotate(0.6);
    c.fillStyle = color; c.beginPath(); c.moveTo(0, 0); c.lineTo(-9, -22); c.lineTo(9, -22); c.fill();
    c.fillStyle = '#e9e4da'; c.fillRect(-12, -110, 24, 88); c.fillStyle = color; c.fillRect(-12, -135, 24, 28);
    c.restore();
  }

  // ---- the story: their rules, acted out ----------------------------------------------------------
  function ease(a, b) { var k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function flower(x, y, r, spin, seed) { for (var i = 0; i < 6; i++) { var a = spin + i * TAU / 6; pen(ring(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.62), COL.red, 4, seed + i * 30, undefined, 1.4); } pen(ring(x, y, r * 0.55), COL.orange, 5, seed + 300, undefined, 1.2); }
  function cog(x, y, r, a, seed) { var p = []; for (var i = 0; i < 9; i++) [[0, 1], [0.2, 1.3], [0.55, 1.3], [0.75, 1]].forEach(function (f) { var q = a + (i + f[0]) * TAU / 9; p.push([x + Math.cos(q) * r * f[1], y + Math.sin(q) * r * f[1]]); }); p.push(p[0]); pen(path(p), COL.ink, 4, seed, undefined, 1.4); }
  function crown(x, y, w, h, seed, color) { pen(path([[x - w / 2, y], [x - w / 2, y - h], [x - w / 6, y - h * 0.35], [x, y - h * 1.15], [x + w / 6, y - h * 0.35], [x + w / 2, y - h], [x + w / 2, y], [x - w / 2, y]]), color || COL.ink, 4, seed); }
  // a person in their style: a round head, an oval body, stick arms and legs. o: s size, crown, sad, tip (fallen, 0 to 1), hand [x, y]
  function person(x, foot, o, seed) {
    var s = o.s || 1, leg = (o.leg || 70) * s;
    c.save(); c.translate(x, foot); c.rotate((o.tip || 0) * Math.PI / 2); 
    var hip = -leg, neck = hip - 56 * s, hy = neck - 24 * s;
    pen(seg(-6 * s, hip, -20 * s, 0), COL.ink, 4, seed); pen(seg(6 * s, hip, 20 * s, 0), COL.ink, 4, seed + 20);
    pen(ring(0, hip - 28 * s, 18 * s, 30 * s), COL.ink, 4, seed + 40); pen(ring(0, hy, 24 * s), COL.ink, 4, seed + 70);
    if (o.sad) { [-9, 9].forEach(function (e, i) { pen(seg((e - 5) * s, hy - 9 * s, (e + 5) * s, hy + 1 * s), COL.ink, 3, seed + 100 + i, undefined, 0.6); pen(seg((e + 5) * s, hy - 9 * s, (e - 5) * s, hy + 1 * s), COL.ink, 3, seed + 110 + i, undefined, 0.6); }); pen(path([[-8 * s, hy + 13 * s], [0, hy + 8 * s], [8 * s, hy + 13 * s]]), COL.ink, 3, seed + 120, undefined, 0.6); }
    else { c.fillStyle = COL.ink; [-8, 8].forEach(function (e) { c.beginPath(); c.arc(e * s, hy - 4 * s, 3 * s, 0, TAU); c.fill(); }); pen(path([[-10 * s, hy + 8 * s], [0, hy + 15 * s], [10 * s, hy + 8 * s]]), COL.ink, 3, seed + 130, undefined, 0.6); }
    if (o.crown) crown(0, hy - 30 * s, 56 * s, 30 * s, seed + 140, o.crown);
    var hand = o.hand || [34 * s, neck + 40 * s];
    pen(seg(-10 * s, neck + 8 * s, -34 * s, neck + 40 * s), COL.ink, 4, seed + 160); pen(seg(10 * s, neck + 8 * s, hand[0], hand[1]), COL.ink, 4, seed + 180);
    c.restore();
  }
  function cart(x, y, roll, seed) {
    pen(path([[x - 55, y - 60], [x + 45, y - 65], [x + 55, y - 20], [x - 50, y - 15], [x - 55, y - 60]]), COL.ink, 4, seed);
    [-30, 32].forEach(function (w, i) { pen(ring(x + w, y - 6, 18), COL.ink, 4, seed + 40 + i); pen(seg(x + w - Math.cos(roll) * 16, y - 6 - Math.sin(roll) * 16, x + w + Math.cos(roll) * 16, y - 6 + Math.sin(roll) * 16), COL.ink, 3, seed + 80 + i); });
    pen(path([[x + 50, y - 45], [x + 85, y - 55], [x + 72, y - 40], [x + 85, y - 55], [x + 70, y - 62]]), COL.ink, 4, seed + 100);
  }
  var LINES = [[0, '“Now your turn to buy.”'], [3.2, '“The flower need the most money.”'], [6.4, '“The flower is a powerful whip.”'], [9.4, '“This one killed the queen of death.”'], [12, '“They will all die.”'], [16, '“That guy’s dead!”'], [18.4, '“Now your turn to buy.”']];
  function story() {
    var i, line = ''; LINES.forEach(function (l) { if (t >= l[0]) line = l[1]; });
    pen(seg(20, 660, 980, 655), COL.ink, 4, 5);
    words(line, 500, 55, 40);
    var back = ease(17.5, 20);                                        // everything gets up again, so the story goes round
    // the shop: two gears, coins counting up to 238 and spent on the flower
    cog(90, 160, 40, t * 1.2, 900); cog(178, 176, 30, -t * 1.6, 950);
    var coins = Math.round(238 * ease(0.3, 2.8) * (1 - ease(3.4, 4.6)));
    pen(ring(70, 260, 22), COL.orange, 5, 990); words(String(coins), 105, 262, 44, COL.ink, 'left');
    // the champion with the flower
    var hold = ease(3.6, 5.2) * (1 - back), swing = ease(6.6, 7.6) * (1 - ease(8.6, 9.8));
    var hx = 58 - swing * 8, hy = -225 + swing * 70;
    person(250, 655, { s: 1.15, leg: 140, crown: COL.ink, hand: [hx, hy] }, 1200);
    var fx = mix(310, 250 + hx, hold), fy = mix(180, 655 + hy, hold);
    // the whip reaches from the flower to the queen
    var reach = ease(7, 8) * (1 - ease(9, 10));
    if (reach > 0) {
      var tipx = mix(fx, 670, reach), tipy = mix(fy, 480, reach), pts = [];
      for (i = 0; i <= 40; i++) { var k = i / 40; pts.push([mix(fx, tipx, k), mix(fy, tipy, k) + Math.sin(k * 9 - t * 14) * 40 * Math.sin(k * Math.PI) * (1.2 - reach * 0.8)]); }
      pen(pts, COL.red, 6, 1400);
    }
    flower(mix(fx, 670, reach), mix(fy, 480, reach), 20 + 8 * ease(3.6, 5.2), t * (2 + 6 * reach), 1500);
    // the queen of death
    var down = ease(8.3, 9.6) * (1 - back);
    person(690, 655, { s: 1.25, leg: 90, crown: COL.red, sad: down > 0.3, tip: down }, 1800);
    // the others: they fly up and spin away one by one, then drop back in
    for (i = 0; i < 4; i++) {
      var go = ease(12 + i * 0.6, 13.4 + i * 0.6) * (1 - back);
      c.save(); c.translate(395 + i * 72, 655 - go * (300 + i * 40)); c.translate(0, -60); c.rotate(go * TAU * 1.5); c.translate(0, 60); c.globalAlpha = 1 - go * 0.85;
      person(0, -Math.abs(Math.sin(t * 4 + i)) * 8 * (1 - go), { s: 0.62, leg: 60, sad: go > 0.1 }, 2100 + i * 300);
      c.restore();
      if (go > 0.35 && go < 0.98) words('✶', 395 + i * 72, 600, 40 + go * 30, COL.orange);
    }
    cart(mix(-120, 450, ease(14, 16)) - ease(17.5, 19.5) * 620, 655, t * 6 * (t > 14 && t < 16 ? 1 : 0.3), 3300);
    if (t > 15.5 && t < 18.5) for (i = 0; i < 9; i++) flower(120 + i * 95 + Math.sin(t + i) * 20, 110 + ((t - 15.5) * 130 + i * 37) % 400, 9, t * 2 + i, 3600 + i * 400);
  }

  // ---- your turn: a child's own lines, moving -----------------------------------------------------
  var mine = [], cur = null, ink = COL.ink, move = 'wiggle', group = 1;
  try { mine = JSON.parse(localStorage.getItem('fgw.board.mine') || '[]'); group = mine.reduce(function (g, s) { return Math.max(g, s.g + 1); }, 1); } catch (e) { mine = []; }
  function keep() { try { localStorage.setItem('fgw.board.mine', JSON.stringify(mine)); } catch (e) { /* storage blocked: the drawing lasts this visit */ } }
  var IDEAS = ['The queen finds a flower too. What happens?', 'Draw a gear that nobody has thought of. What comes out of it?', 'The war cart wants a new trick. Give it one.', 'Who comes to help the little ones?', 'Draw something that costs 1,000,000 coins.', 'The flower has a friend. Who is it?'], idea = 0;
  function pad() {
    var boxes = {};
    mine.forEach(function (s) { var b = boxes[s.g] || (boxes[s.g] = [1e9, 1e9, -1e9, -1e9]); s.pts.forEach(function (p) { b[0] = Math.min(b[0], p[0]); b[1] = Math.min(b[1], p[1]); b[2] = Math.max(b[2], p[0]); b[3] = Math.max(b[3], p[1]); }); });
    mine.forEach(function (s, n) {
      var b = boxes[s.g], x = (b[0] + b[2]) / 2, y = (b[1] + b[3]) / 2, done = !cur || cur.g !== s.g;
      c.save();
      if (done && s.move === 'spin') { c.translate(x, y); c.rotate(t * 1.6); c.translate(-x, -y); }
      if (done && s.move === 'jump') c.translate(0, -Math.abs(Math.sin(t * 3 + s.g)) * 70);
      if (done && s.move === 'walk') { var wide = 1000 + (b[2] - b[0]); c.translate((((b[0] + t * 90) % wide) + wide) % wide - (b[2] - b[0]) - b[0], -Math.abs(Math.sin(t * 7)) * 14); c.translate(x, b[3]); c.rotate(Math.sin(t * 7) * 0.07); c.translate(-x, -b[3]); }
      pen(s.pts, s.color, 6, n * 131, undefined, done ? 2.6 : 0);
      c.restore();
    });
    if (!mine.length) words('Draw here with your finger', 500, 375, 40, COL.faint);
  }
  function at(e) { var r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * cv.width / r.width, (e.clientY - r.top) * cv.height / r.height]; }
  cv.addEventListener('pointerdown', function (e) {
    if (mode !== 'mine') return; e.preventDefault(); try { cv.setPointerCapture(e.pointerId); } catch (x) { /* ignore */ }
    var p = at(e); cur = { pts: [p, [p[0] + 1, p[1] + 1]], color: ink, move: move, g: group }; mine.push(cur);
  });
  cv.addEventListener('pointermove', function (e) { if (!cur) return; var p = at(e), q = cur.pts[cur.pts.length - 1]; if (Math.hypot(p[0] - q[0], p[1] - q[1]) > 7) cur.pts.push(p); });
  function lift() { if (cur) { cur = null; keep(); } }
  cv.addEventListener('pointerup', lift); cv.addEventListener('pointercancel', lift);

  // ---- the loop and the buttons ------------------------------------------------------------------
  var LEN = { draw: 26, wake: 16, story: 20 }, SIZE = { draw: [1045, 1525], wake: [1045, 1525], story: [1000, 700], mine: [1000, 750] };
  function setPlaying(on) { playing = on; $('play').textContent = on ? '⏸ Pause' : '▶ Play'; }
  function setMode(m) {
    mode = m; t = 0; loops = 0; cur = null; cv.width = SIZE[m][0]; cv.height = SIZE[m][1];
    cv.style.touchAction = m === 'mine' ? 'none' : 'auto';
    document.querySelectorAll('[data-mode]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-mode') === m)); });
    $('timeRow').hidden = m === 'mine'; $('padRow').hidden = m !== 'mine';
    setPlaying(m === 'mine' || (auto && !window.matchMedia('(prefers-reduced-motion: reduce)').matches));
  }
  function frame(ts) {
    var dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts;
    if (playing) {
      t += dt * speed; boil = Math.floor(ts / 125);
      if (LEN[mode] && t >= LEN[mode]) { t = 0; if (++loops >= 2) { setPlaying(false); loops = 0; t = mode === 'draw' ? LEN.draw - 0.01 : 0; } }
    }
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv.width, cv.height);
    if (mode === 'draw') drawBoard(total * Math.min(1, t / (LEN.draw - 4)), false);
    else if (mode === 'wake') drawBoard(total, true);
    else if (mode === 'story') story();
    else pad();
    if (LEN[mode]) $('time').value = Math.round(t / LEN[mode] * 1000);
    requestAnimationFrame(frame);
  }
  document.querySelectorAll('[data-mode]').forEach(function (b) { b.addEventListener('click', function () { setMode(b.getAttribute('data-mode')); }); });
  $('play').addEventListener('click', function () { setPlaying(!playing); });
  $('restart').addEventListener('click', function () { t = 0; loops = 0; setPlaying(true); });
  $('time').addEventListener('input', function () { setPlaying(false); t = this.value / 1000 * LEN[mode] * 0.999; });
  $('speed').addEventListener('change', function () { speed = +this.value; });
  $('auto').addEventListener('change', function () { auto = this.checked; });
  function press(attr, value) { document.querySelectorAll('[' + attr + ']').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute(attr) === value)); }); }
  document.querySelectorAll('[data-ink]').forEach(function (b) { b.addEventListener('click', function () { ink = COL[b.getAttribute('data-ink')]; press('data-ink', b.getAttribute('data-ink')); }); });
  document.querySelectorAll('[data-move]').forEach(function (b) { b.addEventListener('click', function () { move = b.getAttribute('data-move'); group++; press('data-move', move); }); });
  $('friend').addEventListener('click', function () { group++; });
  $('undo').addEventListener('click', function () { mine.pop(); keep(); });
  $('clear').addEventListener('click', function () { if (mine.length && window.confirm('Rub out your whole drawing?')) { mine = []; keep(); } });
  $('another').addEventListener('click', function () { idea = (idea + 1) % IDEAS.length; $('idea').textContent = IDEAS[idea]; });
  $('idea').textContent = IDEAS[0];
  try { readBoard(); } catch (e) { $('stageNote').textContent = 'The drawing could not be read on this device: ' + e.message; }
  setMode('story'); requestAnimationFrame(frame);
})();
