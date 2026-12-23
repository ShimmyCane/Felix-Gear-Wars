// Felix Gear Wars: the champion moves, three of tier A and three of tier B each. Drawing only: the game's rules for them
// (how long, when they land, what they do) are F.MOVES in data.js. moves.html shows them all; the game plays them with play().
//
// A move: { name, dur (seconds), a|sp (play the rig's own attack or special), keys (or a pose timeline of its own),
//   st(s) extra rig settings, body(s) {x, y, rot, sx, sy} to fling the whole champion about, hide(s),
//   under(c, s, E) and over(c, s, E) effects in scene units, hit (when the enemies are struck) and react (what happens) }.
// s runs 0..1 through the move. Scene units: the champion's feet are at 0,0; E.X[i] is where enemy i stands.
(function () {
  'use strict';
  var Art = globalThis.Art, F = globalThis.FGW, H = Art.champ, TAU = Math.PI * 2;
  var win = H.win, bump = H.bump, rnd = H.rnd, clamp = H.clamp, ease = H.EASE, glow = H.glow, sparkle = H.sparkle;
  function lerp(a, b, t) { return a + (b - a) * t; }
  function ink(c, w) { c.strokeStyle = Art.ink; c.lineWidth = w || 2; c.lineJoin = 'round'; c.lineCap = 'round'; }
  function dot(c, x, y, r, col, al) { if (r <= 0) return; c.globalAlpha = al === undefined ? 1 : clamp(al); c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.globalAlpha = 1; }
  function disc(c, x, y, r, col) { if (r <= 0) return; ink(c); c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = col; c.fill(); c.stroke(); }
  function path(c, pts, col, w) { c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); if (w) { c.strokeStyle = col; c.lineWidth = w; c.stroke(); } else { c.closePath(); ink(c); c.fillStyle = col; c.fill(); c.stroke(); } }
  function fly(a, b, k, up) { return { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k) - Math.sin(k * Math.PI) * up }; }

  // ---- big effects ---------------------------------------------------------------------------
  var FIRE = ['#fff7c2', '#ffc43a', '#f4641c', '#7a4a42'], SPORE = ['#f6e0ff', '#d18cff', '#9a4fd6', '#6a3a8a'], SOUL = ['#eafff0', '#8dffb0', '#2fc46a', '#1d5c3c'],
    GOLD = ['#fffbe0', '#ffe27a', '#f0a92e', '#9a6a1e'], SLIME = ['#e6ffd8', '#9ae88a', '#46a852', '#27603a'], SMOKE = ['#fff', '#d9d2c4', '#a89c8a', '#6e655a'];
  function boom(c, x, y, k, R, pal) {                      // a flash, a ball of puffs, a ring and flung chips
    if (k <= 0 || k >= 1) return;
    var o = ease.out(k), i;
    glow(c, x, y, R * 1.5, '255,240,190', 0.8 * (1 - k));
    for (i = 0; i < 14; i++) { var an = i * TAU / 14 + rnd(i), d = R * o * (0.35 + rnd(i + 3) * 0.6); dot(c, x + Math.cos(an) * d, y + Math.sin(an) * d * 0.8 - 10 * k, R * (0.42 - 0.3 * k) * (0.6 + rnd(i + 7)), pal[i % 3 === 0 ? 1 : k > 0.55 ? 3 : 2], 1 - k * k); }
    dot(c, x, y, R * 0.6 * (1 - k), pal[0], 1 - k);
    H.ringOut(c, x, y + R * 0.3, k, R * 1.8, '255,255,255', R * 0.16);
    for (i = 0; i < 12; i++) { var a2 = -Math.PI * rnd(i + 11), v = R * (1 + rnd(i + 15)); dot(c, x + Math.cos(a2) * v * o, y + Math.sin(a2) * v * o + R * 1.4 * k * k, R * 0.09, pal[2], 1 - k); }
  }
  function rays(c, x, y, k, n, len, col, w) { if (k <= 0 || k >= 1) return; c.globalAlpha = 1 - k; c.strokeStyle = col; c.lineWidth = w || 4; for (var i = 0; i < n; i++) { var an = i * TAU / n + 0.3; c.beginPath(); c.moveTo(x + Math.cos(an) * len * k, y + Math.sin(an) * len * k); c.lineTo(x + Math.cos(an) * len * (k + 0.45), y + Math.sin(an) * len * (k + 0.45)); c.stroke(); } c.globalAlpha = 1; }
  function crescent(c, x, y, r, a0, a1, th, col, al) {     // a great curved slash
    if (al <= 0) return; c.globalAlpha = clamp(al); c.fillStyle = col; c.beginPath(); c.arc(x, y, r, a0, a1); c.arc(x - Math.cos((a0 + a1) / 2) * th, y - Math.sin((a0 + a1) / 2) * th, r, a1, a0, true); c.closePath(); c.fill(); c.globalAlpha = 1;
  }
  function bolt(c, x1, y1, x2, y2, seed, al, col) {
    if (al <= 0) return; var pts = [[x1, y1]], i; for (i = 1; i < 7; i++) pts.push([lerp(x1, x2, i / 7) + (rnd(seed + i) - 0.5) * 26, lerp(y1, y2, i / 7) + (rnd(seed + i + 9) - 0.5) * 26]); pts.push([x2, y2]);
    c.globalAlpha = al * 0.45; path(c, pts, col || '#ffe76a', 12); c.globalAlpha = al; path(c, pts, '#ffffff', 3.4); c.globalAlpha = 1;
  }
  function spike(c, x, h, w, col) { if (h <= 1) return; path(c, [[x - w, 3], [x - w * 0.35, -h * 0.7], [x, -h], [x + w * 0.45, -h * 0.55], [x + w, 3]], col); }
  function cracks(c, x0, x1, al, col) { if (al <= 0) return; c.globalAlpha = al; for (var j = 0; j < 3; j++) { var pts = [[x0, 2]]; for (var i = 1; i <= 8; i++) pts.push([lerp(x0, x1, i / 8), 3 + (i % 2 ? -5 : 4) + j * 3 - 3]); path(c, pts, j === 1 ? col : Art.ink, j === 1 ? 3 : 2); } c.globalAlpha = 1; }
  function soldier(c, x, y, s, rot, col) {                 // a small figure carried, swallowed or raised
    c.save(); c.translate(x, y); c.rotate(rot || 0); c.scale(s, s); ink(c);
    path(c, [[-7, -20], [7, -20], [9, -4], [-9, -4]], col || '#b3402f'); disc(c, 0, -27, 7, '#e8b98d'); path(c, [[-7, -30], [0, -40], [7, -30]], '#a8a4a0');
    path(c, [[-4, -4], [-7, 8]], Art.ink, 5); path(c, [[4, -4], [8, 7]], Art.ink, 5); c.restore();
  }
  function ghost(c, x, y, s, al, t, dir) {
    if (al <= 0 || s <= 0) return; c.save(); c.translate(x, y); c.scale((dir || 1) * s, s); glow(c, 0, 0, 30, '110,255,150', al * 0.7); c.globalAlpha = al * 0.85; c.fillStyle = '#dfffe6'; c.strokeStyle = '#2fc46a'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(-12, 4); c.quadraticCurveTo(-14, -18, 2, -18); c.quadraticCurveTo(16, -16, 14, 2);
    c.quadraticCurveTo(2, 4, -4 + Math.sin(t * 9) * 3, 10); c.quadraticCurveTo(-14, 16, -30 + Math.sin(t * 8 + x) * 5, 12); c.quadraticCurveTo(-16, 8, -12, 4); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#123a1c'; c.beginPath(); c.ellipse(1, -7, 2.6, 4, 0, 0, TAU); c.ellipse(9, -7, 2.4, 3.6, 0, 0, TAU); c.ellipse(6, 1, 3, 2.4, 0, 0, TAU); c.fill();
    c.strokeStyle = '#dfffe6'; c.lineWidth = 4; c.beginPath(); c.moveTo(8, -1); c.quadraticCurveTo(20, -4, 26, 2 + Math.sin(t * 11) * 3); c.stroke(); c.restore(); c.globalAlpha = 1;
  }
  function flame(c, x, y, h, t, seed) { for (var i = 0; i < 3; i++) { var k = [1, 0.68, 0.38][i], w = h * 0.34 * k, sway = Math.sin(t * 14 + seed + i) * h * 0.12; c.fillStyle = ['#f4641c', '#ffc43a', '#fff7c2'][i]; c.beginPath(); c.moveTo(x - w, y); c.quadraticCurveTo(x - w * 1.3, y - h * k * 0.6, x + sway, y - h * k); c.quadraticCurveTo(x + w * 1.3, y - h * k * 0.55, x + w, y); c.closePath(); c.fill(); } }
  function bigShroom(c, x, y, s, rot) { if (s > 0) H.shroom(c, function (col) { return Art.C(col); }, x, y, s, rot); }
  function spray(c, s, E, t0, from, n, arc, sizes, pal, boomR) {   // a whole handful thrown: n mushrooms fan out and burst
    for (var i = 0; i < n; i++) {
      var start = t0 + rnd(i) * 0.07, end = start + 0.24 + rnd(i + 4) * 0.08, to = { x: E.X[0] - 34 + rnd(i + 2) * (E.X[2] - E.X[0] + 76), y: -6 - rnd(i + 6) * 34 };
      var k = win(s, start, end); if (k > 0 && k < 1) { var p = fly(from, to, k, arc * (0.5 + rnd(i + 8))); bigShroom(c, p.x, p.y, sizes * (0.7 + rnd(i + 1) * 0.7), k * 11 + i); }
      boom(c, to.x, to.y, win(s, end, end + 0.28), boomR * (0.7 + rnd(i + 5) * 0.6), pal);
    }
  }

  // ---- the moves -------------------------------------------------------------------------------
  function K(type, list) { var base = H.rest[type]; return [[0, base]].concat(list, [[1, {}, 'io']]); }
  var MOVES = {};

  MOVES.queen = {
    A: [
      { name: 'Huge handful', dur: 1.7, a: true, hit: 0.56, react: 'knock',
        over: function (c, s, E) { if (s > 0.2 && s < 0.56) for (var i = 0; i < 7; i++) bigShroom(c, lerp(-40, -54, bump(s, 0.2, 0.56)) + rnd(i) * 40, -128 - rnd(i + 3) * 40, 1.6, i);
          spray(c, s, E, 0.54, { x: 48, y: -126 }, 20, 100, 1.9, SPORE, 36); boom(c, E.X[1], -30, win(s, 0.82, 1), 78, SPORE); } },
      { name: 'Boulder mushroom', dur: 2.0, a: true, hit: 0.58, react: 'knock',
        over: function (c, s, E) { var from = { x: 40, y: -130 }, grow = win(s, 0.12, 0.5); if (s > 0.12 && s < 0.56) bigShroom(c, -34, -150 - 20 * grow, 1 + 3.4 * grow, Math.sin(s * 40) * 0.1);
          var hops = [[0.56, 0.68, from, { x: E.X[0], y: -20 }, 80], [0.68, 0.78, { x: E.X[0], y: -20 }, { x: E.X[1] + 30, y: -20 }, 62], [0.78, 0.88, { x: E.X[1] + 30, y: -20 }, { x: E.X[2] + 40, y: -20 }, 46]];
          hops.forEach(function (h) { var k = win(s, h[0], h[1]); if (k > 0 && k < 1) { var p = fly(h[2], h[3], k, h[4]); bigShroom(c, p.x, p.y, 4.4, k * 7); } boom(c, h[3].x, -18, win(s, h[1], h[1] + 0.2), 54, SPORE); }); } },
      { name: 'Sprouting wave', dur: 1.8, keys: K('queen', [[0.3, { hx: -6, hy: -28, lean: -0.2, wx: -30, wy: -44, ham: 2.6, two: 1 }, 'out'], [0.45, { wx: -34, wy: -52, ham: 2.9, two: 1 }], [0.56, { hx: 12, hy: -30, lean: 0.35, wx: 34, wy: -34, ham: 0.25, two: 1, fx: 24 }, 'in'], [0.75, { hx: 12, lean: 0.2, wx: 26, wy: -76, ham: -1.1, two: 1, fx: 24 }, 'out']]), hit: 0.66, react: 'launch',
        over: function (c, s, E) { crescent(c, 20, -48, 84, -0.6, 1.5, 34, '#ffd0c8', bump(s, 0.5, 0.72));
          for (var i = 0; i < 9; i++) { var x = 66 + i * ((E.X[2] + 30 - 66) / 8), at = 0.56 + i * 0.028, g = ease.back(win(s, at, at + 0.14)), off = 1 - win(s, 0.9, 1); bigShroom(c, x, -18 * g - (i % 2) * 6, (1.4 + i * 0.28) * g * off, Math.sin(i) * 0.25); boom(c, x, -4, win(s, at, at + 0.2), 22, SPORE); } } }
    ],
    B: [
      { name: 'Titan hammer', dur: 2.4, hit: 0.5, react: 'launch', st: function (s) { return s < 0.5 ? { smash: s / 0.5 } : { sp: win(s, 0.62, 1) }; },
        keys: null, hs: function (s) { return 1 + 1.8 * win(s, 0.08, 0.3) - 1.8 * win(s, 0.85, 1); },
        over: function (c, s, E) { boom(c, 150, -26, win(s, 0.5, 0.82), 110, SPORE); H.ringOut(c, 130, 0, win(s, 0.5, 0.95), 280, '190,110,255', 22); H.ringOut(c, 130, 0, win(s, 0.56, 1), 330, '255,255,255', 12);
          cracks(c, 80, 320, bump(s, 0.5, 1), '#c77bff'); spray(c, s, E, 0.5, { x: 140, y: -30 }, 14, 130, 1.2, SPORE, 24); } },
      { name: 'Hammer whirlwind', dur: 2.4, keys: K('queen', [[0.16, { wx: 30, wy: -56, ham: 0, two: 1, lean: 0.1, hy: -30 }, 'out'], [0.82, { wx: 30, wy: -56, ham: 0, two: 1, lean: 0.1, hy: -30 }], [0.92, { lean: -0.1 }]]), hit: 0.4, react: 'fly',
        body: function (s) { var k = win(s, 0.16, 0.82); return { x: ease.io(k) * 90 * (1 - win(s, 0.84, 1)), y: -bump(s, 0.16, 0.82) * 14, sx: k > 0 && k < 1 ? Math.cos(k * TAU * 4) || 0.05 : 1 }; },
        over: function (c, s) { var k = win(s, 0.16, 0.82); if (k <= 0 || k >= 1) return; var x = ease.io(k) * 90; for (var i = 0; i < 6; i++) { c.globalAlpha = 0.75 - i * 0.1; c.strokeStyle = i % 2 ? '#d18cff' : '#ffb0a0'; c.lineWidth = 9 - i; c.beginPath(); c.ellipse(x, -24 - i * 24, 70 + i * 13, 15 + i * 2, 0, (s * 60 + i * 2) % TAU, (s * 60 + i * 2) % TAU + 4.2); c.stroke(); } c.globalAlpha = 1;
          for (var j = 0; j < 14; j++) { var a = s * 22 + j * 2.1, r = 60 + rnd(j) * 70; bigShroom(c, x + Math.cos(a) * r, -30 - rnd(j + 2) * 110 + Math.sin(a) * 18, 0.8, a); } H.dust(c, x, (s * 5) % 1, 90); } },
      { name: 'Mushroom forest', dur: 2.6, a: false, hit: 0.46, react: 'launch', st: function (s) { return s < 0.4 ? { smash: s / 0.4 } : { sp: win(s, 0.6, 1) }; },
        over: function (c, s, E) { cracks(c, 60, E.X[2] + 50, bump(s, 0.4, 0.95), '#c77bff');
          [[E.X[0] - 20, 0.44, 4.6], [E.X[1], 0.5, 6.4], [E.X[2] + 24, 0.56, 5.2], [E.X[0] - 76, 0.42, 3], [E.X[2] + 74, 0.62, 3.6]].forEach(function (m, i) { var g = ease.back(win(s, m[1], m[1] + 0.16)) * (1 - win(s, 0.9, 1)); if (g <= 0) return; path(c, [[m[0] - 3 * m[2], 2], [m[0] - 2 * m[2], -14 * m[2] * g], [m[0] + 2 * m[2], -14 * m[2] * g], [m[0] + 3 * m[2], 2]], '#f1e6cc'); bigShroom(c, m[0], -14 * m[2] * g - 4, m[2] * g, Math.sin(s * 14 + i) * 0.07); boom(c, m[0], -8, win(s, m[1], m[1] + 0.24), 44, SPORE); });
          for (var i = 0; i < 40; i++) { var k = (s * 1.6 + rnd(i)) % 1; if (s > 0.56) dot(c, 40 + rnd(i + 1) * (E.X[2] + 60), -190 + k * 180, 2 + rnd(i + 2) * 3, SPORE[1 + i % 2], 1 - k); } } }
    ]
  };

  function breathStream(c, s, from, to, width, t0, t1, n) {
    var on = win(s, t0, t0 + 0.14), off = 1 - win(s, t1, t1 + 0.12); if (on <= 0 || off <= 0) return;
    for (var i = 0; i < n; i++) { var k = (rnd(i) + s * 3.2) % 1; if (k > on) continue; var p = { x: lerp(from.x, to.x, k), y: lerp(from.y, to.y, k) };
      dot(c, p.x + (rnd(i + 9) - 0.5) * width * k * 0.6, p.y + (rnd(i + 3) - 0.5) * width * k + Math.sin(s * 40 + i) * 4, 4 + width * 0.34 * k, FIRE[k < 0.2 ? 0 : k < 0.5 ? 1 : k < 0.82 ? 2 : 3], off * (1 - k * k * 0.7)); }
  }
  var HOVER = { nx: 58, ny: -62, cx: 26, cy: -62, tilt: 0.18, jaw: 0.95 };
  MOVES.dragon = {
    A: [
      { name: 'Inferno breath', dur: 1.9, a: true, hit: 0.64, react: 'burn',
        over: function (c, s, E) { var m = { x: 112, y: -148 }; glow(c, m.x + 40, m.y + 30, 90, '255,150,40', bump(s, 0.55, 0.95)); breathStream(c, s, m, { x: E.X[2] + 90, y: -16 }, 120, 0.55, 0.86, 150);
          for (var i = 0; i < 11; i++) { var x = E.X[0] - 60 + i * 22, g = win(s, 0.64 + i * 0.012, 0.74 + i * 0.012) * (1 - win(s, 0.9, 1)); if (g > 0) flame(c, x, 2, (34 + rnd(i) * 40) * g, s * 3, i); } } },
      { name: 'Meteor spit', dur: 2.0, keys: K('dragon', [[0.18, { nx: 10, ny: -92, tilt: -0.5, jaw: 0.3 }, 'out'], [0.26, HOVER, 'in'], [0.36, { nx: 16, ny: -90, tilt: -0.4, jaw: 0.3 }, 'out'], [0.44, HOVER, 'in'], [0.54, { nx: 8, ny: -96, tilt: -0.6, jaw: 0.5, rot: -0.2 }, 'out'], [0.66, { nx: 62, ny: -58, cx: 24, tilt: 0.25, jaw: 1.2, rot: 0.14 }, 'in'], [0.82, HOVER]]), hit: 0.82, react: 'launch',
        over: function (c, s, E) { [[0.26, E.X[0] - 20, 14], [0.44, E.X[2], 14], [0.66, E.X[1], 34]].forEach(function (f, i) { var k = win(s, f[0], f[0] + 0.14), from = { x: 120, y: -150 }, to = { x: f[1], y: -18 };
            if (k > 0 && k < 1) { var p = fly(from, to, k, 20); for (var j = 6; j >= 0; j--) { var q = fly(from, to, Math.max(0, k - j * 0.045), 20); dot(c, q.x, q.y, f[2] * (1 - j * 0.11), FIRE[j < 2 ? 1 : j < 5 ? 2 : 3], 1 - j * 0.11); } dot(c, p.x, p.y, f[2] * 0.55, FIRE[0]); }
            boom(c, to.x, to.y, win(s, f[0] + 0.14, f[0] + 0.4), f[2] * (i === 2 ? 3.2 : 3), FIRE); }); } },
      { name: 'Hurricane wings', dur: 2.0, keys: K('dragon', [[0.3, { nx: 14, ny: -96, tilt: -0.4, jaw: 0.6, body: -10, rot: -0.3 }, 'out'], [0.55, { nx: 46, ny: -66, tilt: 0.2, jaw: 0.9, body: 6, rot: 0.2 }, 'in'], [0.8, { nx: 40, ny: -72, jaw: 0.5, rot: 0.08 }]]), hit: 0.6, react: 'fly',
        over: function (c, s, E) { for (var i = 0; i < 5; i++) { var k = win(s, 0.42 + i * 0.06, 0.78 + i * 0.06); if (k > 0 && k < 1) crescent(c, 40 + k * (E.X[2] + 40), -74 + i * 6, 50 + i * 9 + k * 46, -1.2, 1.2, 20, '#ffffff', (1 - k) * 0.95); }
          var tw = bump(s, 0.58, 1); if (tw > 0) for (var j = 0; j < 9; j++) { c.globalAlpha = tw * 0.8; c.strokeStyle = j % 2 ? '#e8f4ff' : '#a9c4dd'; c.lineWidth = 6; c.beginPath(); var w = 14 + j * 9; c.ellipse(E.X[1] + Math.sin(s * 20 + j) * 8, -4 - j * 22, w, 9 + j, 0, (s * 40 + j) % TAU, (s * 40 + j) % TAU + 4.6); c.stroke(); c.globalAlpha = 1; } } }
    ],
    B: [
      { name: 'Giant chomp', dur: 2.2, sp: true, hit: 0.45, react: 'eat', st: function (s) { return { hs: 1 + 1.5 * bump(s, 0.08, 0.86) }; },
        body: function (s) { return { x: 70 * bump(s, 0.2, 0.75), y: -6 * bump(s, 0.2, 0.75) }; },
        over: function (c, s, E) { boom(c, E.X[0], -34, win(s, 0.43, 0.68), 66, SMOKE); rays(c, E.X[0], -34, win(s, 0.43, 0.66), 14, 90, '#fff', 6);
          breathStream(c, s, { x: 96, y: -176 }, { x: 190, y: -240 }, 70, 0.76, 0.86, 50); } },
      { name: 'Firestorm strafe', dur: 2.6, keys: K('dragon', [[0.14, { rot: -0.25, nx: 20, ny: -92, jaw: 0.4 }, 'out'], [0.24, HOVER, 'in'], [0.76, HOVER], [0.88, { rot: -0.1 }]]), hit: 0.5, react: 'burn',
        body: function (s) { return { x: -70 * bump(s, 0, 0.24) + 250 * ease.io(win(s, 0.24, 0.76)) * (1 - ease.io(win(s, 0.8, 1))), y: -110 * ease.io(win(s, 0.02, 0.24)) * (1 - ease.io(win(s, 0.8, 1))) }; },
        over: function (c, s, E) { var k = ease.io(win(s, 0.24, 0.76)), x = 250 * k; if (s > 0.24 && s < 0.76) breathStream(c, s, { x: x + 112, y: -256 }, { x: x + 140, y: -12 }, 90, 0.22, 0.74, 90);
          for (var i = 0; i < 16; i++) { var fx = 110 + i * 19, g = win(x + 130, fx, fx + 30) * (1 - win(s, 0.86, 1)); if (s > 0.24 && g > 0) { flame(c, fx, 2, (40 + rnd(i) * 66) * g, s * 3, i); } } boom(c, E.X[1], -20, win(s, 0.55, 0.85), 80, FIRE); } },
      { name: 'Meteor tail slam', dur: 2.4, keys: K('dragon', [[0.3, { rot: -0.5, nx: 20, ny: -100, jaw: 0.8 }, 'out'], [0.54, { rot: 0.3, nx: 60, ny: -40, jaw: 1 }, 'in'], [0.72, { rot: 0.1 }, 'out']]), hit: 0.54, react: 'launch',
        body: function (s) { var up = ease.out(win(s, 0.05, 0.34)) * (1 - ease.in(win(s, 0.4, 0.54))); return { x: 110 * ease.io(win(s, 0.2, 0.54)) * (1 - ease.io(win(s, 0.74, 1))), y: -150 * up + 34 * bump(s, 0.5, 0.74), rot: s > 0.34 && s < 0.54 ? win(s, 0.34, 0.54) * TAU : 0 }; },
        over: function (c, s) { crescent(c, 120, -70, 110, -1.9, 1.6, 40, '#ff9a3a', bump(s, 0.4, 0.66)); boom(c, 180, -14, win(s, 0.54, 0.86), 100, FIRE); H.ringOut(c, 160, 0, win(s, 0.54, 1), 270, '255,160,60', 20); cracks(c, 90, 340, bump(s, 0.54, 1), '#ff8a2a');
          for (var i = 0; i < 10; i++) { var k = win(s, 0.55, 0.95); if (k > 0 && k < 1) { var a = -Math.PI * (0.1 + 0.8 * rnd(i)); var x = 180 + Math.cos(a) * 160 * k, y = -10 + Math.sin(a) * 180 * k + 190 * k * k; flame(c, x, y, 26 * (1 - k), s * 4, i); } } } }
    ]
  };

  MOVES.king = {
    A: [
      { name: 'Earth-splitter', dur: 1.7, a: true, hit: 0.62, react: 'launch',
        over: function (c, s) { crescent(c, 24, -80, 130, -1.8, 1.0, 54, '#ffe27a', bump(s, 0.5, 0.82)); crescent(c, 24, -80, 112, -1.6, 0.9, 24, '#ffffff', bump(s, 0.52, 0.78)); boom(c, 130, -14, win(s, 0.62, 0.9), 62, GOLD); cracks(c, 80, 290, bump(s, 0.62, 1), '#ffd24a'); for (var i = 0; i < 7; i++) spike(c, 120 + i * 28, 58 * bump(s, 0.64 + i * 0.025, 0.86 + i * 0.02), 12, '#c9a36a'); } },
      { name: 'Triple whirl', dur: 1.9, keys: K('king', [[0.14, { wx: -10, wy: -74, sw: -2.8, two: 1, lean: -0.2 }, 'out'], [0.26, { wx: 30, wy: -36, sw: 0.7, two: 1, lean: 0.3, hx: 8, fx: 20 }, 'in'], [0.4, { wx: -12, wy: -40, sw: 2.7, two: 1, lean: -0.1 }, 'out'], [0.52, { wx: 32, wy: -66, sw: -0.5, two: 1, lean: 0.3, hx: 12, fx: 24 }, 'in'], [0.66, { wx: -6, wy: -90, sw: -2.3, two: 1, lean: -0.3, hy: -40 }, 'out'], [0.78, { wx: 32, wy: -30, sw: 0.9, two: 1, lean: 0.5, hx: 14, fx: 28, hy: -26 }, 'in'], [0.9, { wx: 30, wy: -30, sw: 0.9, two: 1, lean: 0.4, fx: 28 }]]), hit: 0.78, react: 'knock',
        body: function (s) { return { x: 34 * win(s, 0.2, 0.78) * (1 - win(s, 0.9, 1)), y: -26 * bump(s, 0.55, 0.78) }; },
        over: function (c, s) { crescent(c, 40, -68, 104, -1.9, 1.0, 40, '#ffffff', bump(s, 0.18, 0.36)); crescent(c, 70, -72, 110, -1.2, 2.2, 38, '#9fd8ff', bump(s, 0.43, 0.62)); crescent(c, 80, -70, 140, -2.0, 1.1, 62, '#ffe27a', bump(s, 0.7, 0.96)); boom(c, 160, -22, win(s, 0.77, 1), 70, GOLD); rays(c, 150, -50, win(s, 0.76, 0.96), 12, 100, '#fff2b0', 6); } },
      { name: 'Sunblade wave', dur: 1.8, keys: K('king', [[0.3, { wx: -14, wy: -70, sw: -2.7, two: 1, lean: -0.3, hx: -8 }, 'out'], [0.46, { wx: -16, wy: -72, sw: -2.9, two: 1, lean: -0.34, hx: -9, fx: 16, fy: -12 }], [0.56, { wx: 34, wy: -48, sw: 0.15, two: 1, lean: 0.4, hx: 12, fx: 26 }, 'in'], [0.82, { wx: 34, wy: -46, sw: 0.3, two: 1, lean: 0.36, fx: 26 }]]), hit: 0.72, react: 'fly',
        over: function (c, s, E) { glow(c, -30, -130, 46, '255,230,120', bump(s, 0.2, 0.55)); var k = win(s, 0.54, 0.96); if (k > 0 && k < 1) { var x = 60 + k * (E.X[2] + 80); for (var i = 4; i >= 0; i--) crescent(c, x - i * 22, -70, 66 + 30 * k - i * 5, -1.35, 1.35, 30 - i * 4, i ? '#ffc43a' : '#fffbe0', (1 - i * 0.18) * (1 - k * k * 0.6)); for (var j = 0; j < 10; j++) sparkle(c, x - rnd(j) * 90, -70 + (rnd(j + 3) - 0.5) * 120, 7, '#ffe27a', 1 - k); } boom(c, E.X[1], -44, win(s, 0.72, 0.96), 60, GOLD); } }
    ],
    B: [
      { name: 'Crown of light', dur: 2.6, sp: true, hit: 0.45, react: 'fly',
        under: function (c, s) { var g = bump(s, 0.3, 1); if (g > 0) { c.globalAlpha = 0.5 * g; c.fillStyle = '#fff2b0'; c.fillRect(-52, -400, 104, 400); c.fillRect(-28, -400, 56, 400); c.globalAlpha = 1; } },
        over: function (c, s) { [0.4, 0.52, 0.64].forEach(function (t0, i) { H.ringOut(c, 0, -2, win(s, t0, t0 + 0.34), 330, i % 2 ? '255,255,255' : '255,204,60', 18); }); rays(c, 0, -90, win(s, 0.4, 0.85), 20, 230, '#ffe27a', 7); for (var i = 0; i < 34; i++) { var k = (s * 2 + rnd(i)) % 1; if (s > 0.35) sparkle(c, -180 + rnd(i + 3) * 380, -k * 190, 7, i % 3 ? '#ffe27a' : '#fff', bump(s, 0.35, 1) * (1 - k)); } } },
      { name: 'Sword of kings', dur: 2.6, keys: K('king', [[0.18, { wx: 8, wy: -92, sw: -1.55, two: 1, lean: -0.15, fx: 13, bx: -13 }, 'back'], [0.52, { wx: 4, wy: -92, sw: -1.75, two: 1, lean: -0.3, hy: -40 }], [0.62, { wx: 32, wy: -36, sw: 0.5, two: 1, lean: 0.5, hx: 10, hy: -27, fx: 25 }, 'in'], [0.84, { wx: 32, wy: -34, sw: 0.55, two: 1, lean: 0.48, fx: 25 }]]), hit: 0.62, react: 'launch',
        over: function (c, s) { var g = ease.back(win(s, 0.2, 0.44)) * (1 - win(s, 0.82, 0.96)); if (g > 0) { var ang = s < 0.52 ? -1.55 : lerp(-1.75, 0.02, ease.in(win(s, 0.52, 0.62))), px = lerp(6, 40, win(s, 0.52, 0.62)), py = lerp(-190, -90, win(s, 0.52, 0.62)), L = 300 * g, ux = Math.cos(ang), uy = Math.sin(ang), nx = -uy, ny = ux;
              c.globalAlpha = 0.45; path(c, [[px, py], [px + ux * L, py + uy * L]], '#ffe27a', 64 * g); c.globalAlpha = 0.92; path(c, [[px + nx * 20, py + ny * 20], [px + ux * L * 0.86 + nx * 17, py + uy * L * 0.86 + ny * 17], [px + ux * L, py + uy * L], [px + ux * L * 0.86 - nx * 17, py + uy * L * 0.86 - ny * 17], [px - nx * 20, py - ny * 20]], '#fff6c0'); c.globalAlpha = 1; path(c, [[px, py], [px + ux * L * 0.9, py + uy * L * 0.9]], '#ffffff', 5); }
          boom(c, 260, -34, win(s, 0.62, 0.92), 120, GOLD); H.ringOut(c, 220, 0, win(s, 0.62, 1), 230, '255,220,90', 18); cracks(c, 80, 360, bump(s, 0.62, 1), '#ffd24a'); } },
      { name: 'Ghost knights', dur: 2.8, keys: K('king', [[0.16, { wx: 8, wy: -92, sw: -1.55, two: 0, lx: -16, ly: -74, lean: -0.18 }, 'back'], [0.34, { wx: 8, wy: -92, sw: -1.55, lx: -18, ly: -70, lean: -0.15 }], [0.44, { wx: 34, wy: -60, sw: -0.1, two: 1, lean: 0.3, hx: 8, fx: 22 }, 'in'], [0.86, { wx: 34, wy: -58, sw: -0.05, two: 1, lean: 0.26, fx: 22 }]]), hit: 0.64, react: 'knock',
        over: function (c, s, E) { for (var i = 0; i < 5; i++) { var k = win(s, 0.36 + i * 0.05, 0.88 + i * 0.03); if (k <= 0 || k >= 1) continue; var x = -90 + k * (E.X[2] + 200), y = -Math.abs(Math.sin(k * 26 + i)) * 16 - (i % 2) * 18, al = Math.min(1, k * 5, (1 - k) * 4);
              glow(c, x, y - 40, 54, '255,220,90', 0.7 * al); c.globalAlpha = 0.85 * al; soldier(c, x, y - 10, 2.0, 0.2, '#f0b93a'); path(c, [[x + 6, y - 48], [x + 76, y - 56]], '#fff6c0', 6); path(c, [[x + 76, y - 64], [x + 96, y - 57], [x + 76, y - 50]], '#fffbe0'); c.globalAlpha = 1; H.dust(c, x - 20, (k * 6) % 1, 34); }
          boom(c, E.X[1], -34, win(s, 0.66, 0.92), 74, GOLD); } }
    ]
  };

  MOVES.cart = {
    A: [
      { name: 'Battering ram', dur: 1.6, a: true, hit: 0.63, react: 'launch', body: function (s) { return { x: -30 * bump(s, 0, 0.55) + 70 * bump(s, 0.5, 0.98), y: -26 * bump(s, 0.6, 0.86) }; },
        over: function (c, s) { boom(c, 200, -50, win(s, 0.62, 0.92), 74, GOLD); rays(c, 196, -54, win(s, 0.61, 0.85), 16, 110, '#fff', 7); H.debris(c, 190, -30, win(s, 0.63, 1), 24, 110, '#9a6a38', 8); } },
      { name: 'Broadside cannon', dur: 2.0, keys: K('cart', [[0.2, { squash: 0.2, brow: 1 }, 'out'], [0.3, { x: -20, rot: -0.2, squash: -0.14, brow: 1 }, 'in'], [0.44, { squash: 0.16, brow: 1 }], [0.54, { x: -20, rot: -0.2, squash: -0.14, brow: 1 }, 'in'], [0.68, { squash: 0.16, brow: 1 }], [0.78, { x: -34, lift: 8, rot: -0.34, squash: -0.2, brow: 1 }, 'in']]), hit: 0.82, react: 'fly',
        over: function (c, s, E) { c.save(); ink(c); path(c, [[24, -128], [72, -140], [78, -112], [30, -104]], '#4a4f5c'); disc(c, 75, -126, 14, '#2e323c'); c.restore();
          [[0.26, E.X[0], 13], [0.5, E.X[1], 13], [0.74, E.X[2], 24]].forEach(function (b) { var k = win(s, b[0], b[0] + 0.14), from = { x: 82, y: -126 }, to = { x: b[1], y: -16 }; boom(c, 92, -128, win(s, b[0], b[0] + 0.16), b[2] * 2.2, SMOKE); if (k > 0 && k < 1) { var p = fly(from, to, k, 46); disc(c, p.x, p.y, b[2], '#2e323c'); dot(c, p.x - 4, p.y - 5, b[2] * 0.3, '#9aa2b4'); flame(c, p.x - b[2], p.y + 6, b[2] * 1.6, s * 5, 1); } boom(c, to.x, to.y, win(s, b[0] + 0.14, b[0] + 0.38), b[2] * 3.6, FIRE); }); } },
      { name: 'Buzz-saw wheels', dur: 2.0, keys: K('cart', [[0.2, { x: -24, squash: 0.18, brow: 1 }, 'out'], [0.66, { x: 66, rot: 0.06, brow: 1, lance: 14 }, 'in'], [0.8, { x: 60, brow: 1 }]]), hit: 0.6, react: 'fly',
        over: function (c, s) { var x = s < 0.2 ? -24 * win(s, 0, 0.2) : s < 0.66 ? lerp(-24, 66, ease.in(win(s, 0.2, 0.66))) : lerp(66, 0, win(s, 0.8, 1)), on = bump(s, 0.08, 0.9); if (on <= 0) return;
          [-30, 32].forEach(function (wx) { var cx = x * 1.75 + wx * 1.7, cy = -32; var pts = []; for (var i = 0; i < 28; i++) { var a = i * TAU / 28 + s * 40, r = (i % 2 ? 30 : 52) * (0.4 + on * 0.6); pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } c.globalAlpha = 0.9; path(c, pts, '#cdd4e2'); c.globalAlpha = 1; disc(c, cx, cy, 10, '#6f7686'); });
          for (var j = 0; j < 30; j++) { var k = (s * 7 + rnd(j)) % 1; dot(c, x * 1.75 - 30 - k * 130 * rnd(j + 2), -4 - Math.sin(k * Math.PI) * 60 * rnd(j + 4), 4 * (1 - k), j % 2 ? '#ffc43a' : '#fff7c2', on); } } }
    ],
    B: [
      { name: 'Blazing charge', dur: 2.6, sp: true, hit: 0.56, react: 'launch', body: function (s) { return { x: 110 * win(s, 0.36, 0.62) * (1 - ease.io(win(s, 0.78, 1))) }; },
        under: function (c, s) { var k = win(s, 0.36, 0.64); for (var i = 0; i < 14; i++) { var x = -50 + i * 22, g = win(k * 300, i * 22, i * 22 + 30) * (1 - win(s, 0.7, 0.96)); if (s > 0.36 && g > 0) flame(c, x, 3, (30 + rnd(i) * 44) * g, s * 4, i); } },
        over: function (c, s) { boom(c, 300, -54, win(s, 0.55, 0.86), 118, FIRE); H.ringOut(c, 250, 0, win(s, 0.56, 1), 210, '255,180,70', 18); H.debris(c, 280, -30, win(s, 0.56, 1), 30, 150, '#9a6a38', 9); } },
      { name: 'Monster cart', dur: 2.8, keys: K('cart', [[0.2, { squash: 0.3, brow: 1 }, 'out'], [0.34, { squash: -0.2, brow: 1 }, 'back'], [0.46, { lift: 16, rot: -0.3, brow: 1 }, 'out'], [0.58, { x: 16, rot: 0.12, squash: 0.24, brow: 1 }, 'in'], [0.7, { x: 22, lift: 10, rot: -0.2, brow: 1 }, 'out'], [0.8, { x: 30, rot: 0.1, squash: 0.2, brow: 1 }, 'in']]), hit: 0.58, react: 'flat',
        body: function (s) { var g = 1 + 1.0 * ease.back(win(s, 0.18, 0.4)) * (1 - ease.io(win(s, 0.86, 1))); return { sx: g, sy: g }; },
        over: function (c, s) { [0.58, 0.8].forEach(function (t0) { boom(c, 190, -8, win(s, t0, t0 + 0.2), 66, SMOKE); H.ringOut(c, 130, 0, win(s, t0, t0 + 0.2), 260, '255,255,255', 16); cracks(c, 40, 330, bump(s, t0, t0 + 0.2), '#c9a36a'); }); rays(c, 0, -90, win(s, 0.28, 0.5), 16, 170, '#ffe27a', 7); } },
      { name: 'Firework finale', dur: 2.8, keys: K('cart', [[0.16, { squash: 0.24, brow: 1 }, 'out'], [0.24, { squash: -0.16, lift: 10, brow: 1 }, 'in'], [0.34, { squash: 0.16, brow: 1 }], [0.42, { squash: -0.16, lift: 10, brow: 1 }, 'in'], [0.52, { squash: 0.16, brow: 1 }], [0.6, { squash: -0.16, lift: 10, brow: 1 }, 'in'], [0.74, { brow: 1 }]]), hit: 0.56, react: 'fly',
        over: function (c, s, E) { var cols = [FIRE, SPORE, SOUL, GOLD, ['#e8f6ff', '#7fd0ff', '#2a7fd6', '#1c4a80'], FIRE, GOLD]; for (var i = 0; i < 7; i++) { var t0 = 0.2 + i * 0.075, k = win(s, t0, t0 + 0.2), from = { x: -14, y: -130 }, to = { x: E.X[0] - 50 + rnd(i) * (E.X[2] - E.X[0] + 110), y: -40 - rnd(i + 3) * 120 };
              if (k > 0 && k < 1) { var p = fly(from, to, k, 150); for (var j = 0; j < 7; j++) { var q = fly(from, to, Math.max(0, k - j * 0.03), 150); dot(c, q.x, q.y, 7 - j, cols[i][1], 1 - j * 0.14); } disc(c, p.x, p.y, 7, cols[i][2]); }
              boom(c, to.x, to.y, win(s, t0 + 0.2, t0 + 0.42), 58, cols[i]); rays(c, to.x, to.y, win(s, t0 + 0.2, t0 + 0.42), 14, 80, cols[i][1], 4); } } }
    ]
  };

  var GFLY = { bx: -4, by: -62, rot: -0.3, f1x: 20, f1y: -44, f2x: 8, f2y: -40, hx: 26, hy: -98 };
  MOVES.griffin = {
    A: [
      { name: 'Savage rake', dur: 1.6, a: true, hit: 0.64, react: 'launch', body: function (s) { return { x: 40 * bump(s, 0.46, 0.94), y: -14 * bump(s, 0.1, 0.55) }; },
        over: function (c, s) { for (var i = -1; i <= 1; i++) { var k = win(s, 0.56, 0.86); if (k > 0 && k < 1) crescent(c, 100 + k * 40, -66 + i * 34, 82, -1.25, 1.25, 22, i ? '#ffffff' : '#ffe27a', 1 - k); } boom(c, 180, -44, win(s, 0.63, 0.9), 58, SMOKE); } },
      { name: 'Feather daggers', dur: 1.8, keys: K('griffin', [[0.3, { bx: -16, by: -66, rot: -0.55, hx: 6, hy: -110, open: 0.7 }, 'out'], [0.56, { bx: 10, by: -50, rot: 0.2, hx: 48, hy: -76, open: 0.5 }, 'in'], [0.8, GFLY]]), hit: 0.72, react: 'knock',
        over: function (c, s, E) { for (var i = 0; i < 22; i++) { var t0 = 0.46 + rnd(i) * 0.18, k = win(s, t0, t0 + 0.18); var from = { x: 20 + rnd(i + 1) * 30, y: -90 - rnd(i + 2) * 80 }, to = { x: E.X[0] - 30 + rnd(i + 3) * (E.X[2] - E.X[0] + 60), y: -4 - rnd(i + 4) * 34 }, an = Math.atan2(to.y - from.y, to.x - from.x);
              if (k > 0) { var p = fly(from, to, Math.min(1, k), 0); c.save(); c.translate(p.x, p.y); c.rotate(an); if (k >= 1) c.globalAlpha = 1 - win(s, 0.9, 1); else path(c, [[-60, 0], [-20, 0]], 'rgba(255,255,255,0.7)', 3); ink(c, 1.6); path(c, [[-24, 0], [-10, -6], [8, 0], [-10, 6]], i % 3 ? '#e9e4d6' : '#c9a24a'); c.restore(); c.globalAlpha = 1; }
              if (k >= 1) boom(c, to.x, to.y, win(s, t0 + 0.18, t0 + 0.32), 18, SMOKE); } } },
      { name: 'Eagle scream', dur: 1.8, keys: K('griffin', [[0.3, { bx: -10, by: -58, rot: -0.4, hx: 6, hy: -112, tilt: -0.6, open: 0.1 }, 'out'], [0.46, { bx: 8, by: -52, rot: 0.1, hx: 56, hy: -86, tilt: 0.15, open: 1.3 }, 'in'], [0.82, { bx: 8, by: -52, rot: 0.08, hx: 55, hy: -86, tilt: 0.15, open: 1.3 }]]), hit: 0.56, react: 'fly',
        over: function (c, s, E) { for (var i = 0; i < 7; i++) { var k = win(s, 0.44 + i * 0.055, 0.7 + i * 0.055); if (k > 0 && k < 1) { c.globalAlpha = 1 - k; c.strokeStyle = i % 2 ? '#ffe27a' : '#ffffff'; c.lineWidth = 9 * (1 - k) + 2; c.beginPath(); c.arc(116 + k * 60, -124 + k * 60, 16 + k * (E.X[2] - 60), -0.5, 1.15); c.stroke(); c.globalAlpha = 1; } } rays(c, 132, -130, win(s, 0.44, 0.62), 12, 70, '#fff', 5); H.dust(c, E.X[1], win(s, 0.56, 0.9), 90); } }
    ],
    B: [
      { name: 'Meteor dive', dur: 2.4, sp: true, hit: 0.56, react: 'launch', body: function (s) { return { y: -70 * bump(s, 0.08, 0.56), x: 30 * bump(s, 0.42, 0.9) }; },
        over: function (c, s) { var k = bump(s, 0.38, 0.6); if (k > 0) for (var i = 0; i < 9; i++) flame(c, 40 + i * 9 - 60 * (1 - win(s, 0.4, 0.56)), -180 + 150 * win(s, 0.4, 0.56) - i * 8, 30 * k, s * 5, i); boom(c, 170, -22, win(s, 0.55, 0.88), 128, FIRE); H.ringOut(c, 160, 0, win(s, 0.56, 1), 250, '255,255,255', 20); cracks(c, 60, 320, bump(s, 0.56, 1), '#ffc43a'); H.debris(c, 170, -6, win(s, 0.56, 1), 26, 140, '#b8a17a', 9); } },
      { name: 'Snatch and drop', dur: 3.0, keys: K('griffin', [[0.18, { bx: 16, by: -44, rot: 0.3, hx: 56, hy: -56, f1x: 68, f1y: -10, f2x: 52, f2y: -12, open: 0.9 }, 'in'], [0.3, { bx: 6, by: -60, rot: -0.3, f1x: 30, f1y: -16, f2x: 16, f2y: -14, hx: 36, hy: -96 }, 'out'], [0.66, { bx: 6, by: -60, rot: -0.3, f1x: 30, f1y: -16, f2x: 16, f2y: -14, hx: 36, hy: -96 }], [0.72, { rot: 0.1, f1x: 40, f1y: -40, f2x: 20, f2y: -30 }, 'in']]), hit: 0.19, react: 'taken', taken: 0.84,
        body: function (s) { return { y: -150 * ease.io(win(s, 0.24, 0.56)) * (1 - ease.io(win(s, 0.76, 1))), x: 80 * ease.io(win(s, 0.24, 0.62)) * (1 - ease.io(win(s, 0.76, 1))) }; },
        over: function (c, s, E) { var bx = 80 * ease.io(win(s, 0.24, 0.62)), by = -150 * ease.io(win(s, 0.24, 0.56)), gx = 56 + bx, gy = -40 + by; if (s > 0.19 && s < 0.68) soldier(c, gx, gy, 2.1, Math.sin(s * 34) * 0.5);
          var f = win(s, 0.68, 0.84); if (f > 0 && f < 1) soldier(c, lerp(gx, E.X[2], f), lerp(gy, -10, f * f), 2.1, f * 12); boom(c, E.X[2], -20, win(s, 0.84, 1), 104, SMOKE); H.ringOut(c, E.X[2], 0, win(s, 0.84, 1), 170, '255,255,255', 16); } },
      { name: 'Cyclone', dur: 2.8, keys: K('griffin', [[0.18, GFLY, 'out'], [0.84, GFLY]]), hit: 0.34, react: 'whirl',
        body: function (s) { var k = win(s, 0.18, 0.5); return { sx: k > 0 && k < 1 ? Math.cos(k * TAU * 2) || 0.05 : 1, y: -30 * bump(s, 0.18, 0.84) }; },
        over: function (c, s, E) { var g = ease.out(win(s, 0.26, 0.42)) * (1 - win(s, 0.82, 0.96)); if (g <= 0) return; var x = E.X[1] + Math.sin(s * 12) * 16; for (var i = 0; i < 13; i++) { c.globalAlpha = 0.85 * g; c.strokeStyle = i % 3 === 0 ? '#ffffff' : i % 3 === 1 ? '#d9e6f2' : '#b39a6a'; c.lineWidth = 8; var w = (12 + i * 9) * g; c.beginPath(); c.ellipse(x + Math.sin(s * 30 + i * 0.6) * 9, -4 - i * 19, w, 8 + i * 0.7, 0, (s * 50 + i) % TAU, (s * 50 + i) % TAU + 4.8); c.stroke(); } c.globalAlpha = 1;
          for (var j = 0; j < 20; j++) { var a = s * 26 + j, hh = rnd(j) * 230; dot(c, x + Math.cos(a) * (16 + hh * 0.45), -hh + Math.sin(a) * 9, 3 + rnd(j + 2) * 4, j % 2 ? '#e9e4d6' : '#8a6a3a', g); } } }
    ]
  };

  MOVES.golem = {
    A: [
      { name: 'Giant fist', dur: 1.8, a: true, hit: 0.64, react: 'flat', st: function (s) { return { heat: bump(s, 0.2, 0.85) }; }, fsz: function (s) { return 1 + 2.1 * bump(s, 0.2, 0.92); },
        over: function (c, s) { boom(c, 200, -26, win(s, 0.63, 0.92), 104, SMOKE); H.ringOut(c, 180, 0, win(s, 0.64, 1), 240, '255,190,90', 20); H.debris(c, 190, -6, win(s, 0.64, 1), 28, 140, '#868b93', 12); cracks(c, 80, 340, bump(s, 0.64, 1), '#ffa53a'); } },
      { name: 'Boulder hurl', dur: 2.2, keys: K('golem', [[0.2, { hy: -24, lean: 0.6, rx: 40, ry: -8, lx: 20, ly: -8 }, 'out'], [0.42, { hy: -44, lean: -0.3, rx: -4, ry: -122, lx: -24, ly: -116 }, 'out'], [0.52, { lean: -0.4, rx: -22, ry: -112, lx: -36, ly: -104, fx: 24, fy: -12 }], [0.62, { lean: 0.5, rx: 54, ry: -52, lx: 30, ly: -50, fx: 28, hx: 10 }, 'in'], [0.8, { lean: 0.45, rx: 50, ry: -30, lx: 26, ly: -30, fx: 28, hx: 10 }]]), hit: 0.76, react: 'flat',
        over: function (c, s, E) { var k = win(s, 0.6, 0.76), lift = ease.out(win(s, 0.2, 0.42)); var rock = function (x, y, r, rot) { var pts = []; for (var i = 0; i < 9; i++) { var a = i * TAU / 9 + rot, q = r * (0.82 + rnd(i) * 0.3); pts.push([x + Math.cos(a) * q, y + Math.sin(a) * q]); } path(c, pts, '#868b93'); path(c, [[x - r * 0.5, y - r * 0.2], [x, y + r * 0.1], [x + r * 0.45, y - r * 0.35]], '#ffa53a', 3); };
          if (s > 0.2 && s < 0.6) { var back = win(s, 0.44, 0.52); rock(lerp(lerp(70, -20, lift), -60, back), lerp(lerp(-10, -310, lift), -270, back), 84 * Math.min(1, lift * 1.6 + 0.3), s * 3); H.debris(c, 60, -4, win(s, 0.2, 0.44), 14, 70, '#6b5238', 8); }
          if (k > 0 && k < 1) { var p = fly({ x: 120, y: -200 }, { x: E.X[1], y: -30 }, k, 60); rock(p.x, p.y, 84, k * 9); }
          boom(c, E.X[1], -26, win(s, 0.76, 1), 112, SMOKE); H.debris(c, E.X[1], -10, win(s, 0.76, 1), 26, 170, '#868b93', 15); H.ringOut(c, E.X[1], 0, win(s, 0.76, 1), 180, '255,190,90', 18); } },
      { name: 'Thunder clap', dur: 1.9, keys: K('golem', [[0.36, { lean: -0.3, hy: -44, rx: 6, ry: -112, lx: -54, ly: -74 }, 'out'], [0.5, { lean: -0.34, rx: 0, ry: -118, lx: -58, ly: -70 }], [0.6, { lean: 0.32, hx: 12, rx: 50, ry: -62, lx: 50, ly: -56, fx: 28 }, 'in'], [0.82, { lean: 0.3, hx: 12, rx: 49, ry: -60, lx: 49, ly: -55, fx: 28 }]]), hit: 0.6, react: 'fly',
        over: function (c, s, E) { var m = { x: 118, y: -150 }; boom(c, m.x + 16, m.y, win(s, 0.59, 0.82), 70, GOLD); for (var i = 0; i < 6; i++) { var k = win(s, 0.6 + i * 0.03, 0.82 + i * 0.03); if (k > 0 && k < 1) crescent(c, m.x + k * 90, m.y + k * 50, 30 + k * 160, -0.85, 0.85, 22, i % 2 ? '#ffe27a' : '#ffffff', 1 - k); }
          for (var j = 0; j < 5; j++) bolt(c, m.x, m.y, E.X[j % 3] + (j - 2) * 14, -20 - j * 8, j * 17 + Math.floor(s * 40), bump(s, 0.6, 0.8)); } }
    ],
    B: [
      { name: 'Mountain quake', dur: 2.6, sp: true, hit: 0.58, react: 'launch', over: function (c, s, E) { for (var j = 0; j < 9; j++) { var at = 0.58 + j * 0.025, x = 90 + j * ((E.X[2] + 70 - 90) / 8), g = ease.back(win(s, at, at + 0.1)) * (1 - win(s, 0.88, 1)); spike(c, x, (60 + j * 19) * g, 24 + j * 1.6, j % 2 ? '#868b93' : '#656a74'); if (g > 0.5) path(c, [[x - 4, -8], [x, -(30 + j * 10) * g], [x + 5, -14]], '#ffa53a', 3); boom(c, x, -4, win(s, at, at + 0.22), 32, SMOKE); }
          boom(c, 100, -14, win(s, 0.57, 0.85), 92, FIRE); H.ringOut(c, 100, 0, win(s, 0.58, 1), 320, '255,190,90', 22); } },
      { name: 'Colossus stomp', dur: 2.8, keys: K('golem', [[0.2, { hy: -28, lean: 0.2, rx: 44, ry: -20, lx: -40, ly: -20 }, 'out'], [0.36, { hy: -40, lean: -0.1, rx: 46, ry: -100, lx: -46, ly: -100 }, 'back'], [0.5, { hy: -44, lean: -0.3, fx: 26, fy: -44, rx: 36, ry: -106, lx: -36, ly: -106 }, 'out'], [0.6, { hy: -28, lean: 0.24, fx: 34, fy: -4, rx: 46, ry: -24, lx: -26, ly: -24 }, 'in'], [0.82, { hy: -30, lean: 0.2, fx: 34 }]]), hit: 0.6, react: 'flat', st: function (s) { return { heat: bump(s, 0.15, 0.9) }; },
        body: function (s) { var g = 1 + 0.55 * ease.back(win(s, 0.1, 0.36)) * (1 - ease.io(win(s, 0.86, 1))); return { sx: g, sy: g }; },
        over: function (c, s) { glow(c, 0, -130, 190, '255,140,30', 0.55 * bump(s, 0.1, 0.5)); boom(c, 120, -12, win(s, 0.6, 0.9), 130, SMOKE); [0.6, 0.66, 0.72].forEach(function (t0) { H.ringOut(c, 100, 0, win(s, t0, t0 + 0.26), 370, '255,200,110', 22); }); H.debris(c, 130, -4, win(s, 0.6, 1), 34, 210, '#656a74', 15); cracks(c, -60, 390, bump(s, 0.6, 1), '#ffa53a'); } },
      { name: 'Volcano', dur: 2.8, sp: true, hit: 0.6, react: 'launch', under: function (c, s, E) { cracks(c, 40, E.X[2] + 80, bump(s, 0.57, 1), '#ff6a1c'); },
        over: function (c, s, E) { [[E.X[0] - 30, 0.6], [E.X[1] + 6, 0.66], [E.X[2] + 44, 0.72]].forEach(function (g, i) { var k = win(s, g[1], g[1] + 0.12) * (1 - win(s, 0.86, 0.98)), x = g[0]; if (k <= 0) return; var h = (170 + i * 30) * ease.out(k); glow(c, x, -h * 0.5, 80, '255,110,20', 0.7 * k);
              for (var j = 0; j < 34; j++) { var u = (rnd(j + i * 9) + s * 3.4) % 1; dot(c, x + (rnd(j + 3) - 0.5) * (30 + u * 46), -u * h, 7 + 12 * (1 - u), FIRE[u < 0.2 ? 0 : u < 0.55 ? 1 : 2], k * (1 - u * 0.4)); } path(c, [[x - 40, 3], [x - 14, -20 * k], [x + 14, -20 * k], [x + 40, 3]], '#4a3a3a');
              for (var m = 0; m < 6; m++) { var v = (s * 2.2 + rnd(m + i)) % 1; dot(c, x + (rnd(m + 5) - 0.5) * 180 * v, -h * 0.8 - 60 * Math.sin(v * Math.PI) + 150 * v * v, 8 * (1 - v * 0.6), FIRE[2], k); } }); } }
    ]
  };

  var UREAR = { bx: -12, by: -60, rot: -0.72, hx: 10, hy: -118, tilt: -0.1, f1x: 28, f1y: -66, f2x: 10, f2y: -54, r1x: -22, r2x: -28 };
  var UAIM = { bx: 8, by: -40, rot: 0.06, hx: 54, hy: -70, tilt: 0.95, f1x: 40, f1y: -3, r1x: -28, r2x: -36 };
  var RB = ['#e0486a', '#f09a3a', '#efd84a', '#59b96a', '#4a97d8', '#8a63c8'];
  MOVES.unicorn = {
    A: [
      { name: 'Rainbow beam', dur: 1.9, keys: K('unicorn', [[0.3, { bx: -10, by: -38, rot: -0.12, hx: 18, hy: -92, tilt: -0.1 }, 'out'], [0.46, UAIM, 'in'], [0.82, UAIM]]), hit: 0.54, react: 'fly',
        over: function (c, s, E) { var from = { x: 116, y: -92 }, to = { x: E.X[2] + 90, y: -36 }, ch = win(s, 0.1, 0.44); if (s < 0.46) { glow(c, from.x - 30, from.y - 40, 18 + 34 * ch, '255,240,160', ch); for (var i = 0; i < 12; i++) { var a = i * TAU / 12 + s * 14, r = 70 * (1 - ((s * 4 + rnd(i)) % 1)); sparkle(c, from.x - 30 + Math.cos(a) * r, from.y - 40 + Math.sin(a) * r, 6, RB[i % 6], ch); } }
          var on = win(s, 0.46, 0.54) * (1 - win(s, 0.78, 0.9)); if (on > 0) { var e = { x: lerp(from.x, to.x, win(s, 0.46, 0.56)), y: lerp(from.y, to.y, win(s, 0.46, 0.56)) }; RB.forEach(function (col, j) { c.globalAlpha = 0.92; path(c, [[from.x, from.y + (j - 2.5) * 3], [e.x, e.y + (j - 2.5) * 13 + Math.sin(s * 40 + j) * 3]], col, 13 * on); }); c.globalAlpha = on; path(c, [[from.x, from.y], [e.x, e.y]], '#fff', 14 * on); c.globalAlpha = 1; glow(c, from.x, from.y, 46, '255,255,255', on); boom(c, e.x - 30, e.y, (s * 5) % 1, 40, GOLD); } } },
      { name: 'Falling stars', dur: 2.1, keys: K('unicorn', [[0.3, { hx: 38, hy: -46, tilt: 1.2, by: -37 }, 'out'], [0.46, { hx: 14, hy: -108, tilt: -0.4, bx: -6, by: -46, rot: -0.2, f1x: 34, f1y: -34 }, 'back'], [0.82, { hx: 16, hy: -106, tilt: -0.35, by: -44, rot: -0.16, f1x: 32, f1y: -28 }]]), hit: 0.66, react: 'flat',
        over: function (c, s, E) { rays(c, 40, -176, win(s, 0.44, 0.62), 14, 80, '#fff2b0', 5); for (var i = 0; i < 11; i++) { var t0 = 0.46 + i * 0.032, k = win(s, t0, t0 + 0.18), to = { x: E.X[0] - 40 + rnd(i) * (E.X[2] - E.X[0] + 100), y: -6 }, from = { x: to.x - 120, y: -360 };
              if (k > 0 && k < 1) { var p = fly(from, to, ease.in(k), 0); path(c, [[p.x - 46, p.y - 92], [p.x, p.y]], RB[i % 6], 10); path(c, [[p.x - 24, p.y - 48], [p.x, p.y]], '#fff', 4); sparkle(c, p.x, p.y, 22, RB[i % 6], 1); sparkle(c, p.x, p.y, 11, '#fff', 1); }
              boom(c, to.x, -10, win(s, t0 + 0.18, t0 + 0.36), 40, GOLD); } } },
      { name: 'Lance gallop', dur: 1.8, keys: K('unicorn', [[0.24, { bx: -12, by: -38, hx: 26, hy: -46, tilt: 1.2, f1x: 34, f1y: -22 }, 'out'], [0.44, { by: -44, hx: 62, hy: -62, tilt: 1.35, f1x: 56, f1y: -24, f2x: 40, f2y: -30, r1x: -44, r2x: -50 }, 'in'], [0.66, { by: -42, hx: 62, hy: -60, tilt: 1.35, f1x: 44, r1x: -36 }]]), hit: 0.56, react: 'launch',
        body: function (s) { return { x: 150 * ease.in(win(s, 0.26, 0.6)) * (1 - ease.io(win(s, 0.72, 1))), y: -20 * bump(s, 0.3, 0.6) - 46 * bump(s, 0.72, 1) }; },
        over: function (c, s) { var x = 150 * ease.in(win(s, 0.26, 0.6)), k = bump(s, 0.34, 0.66); if (k > 0) RB.forEach(function (col, i) { c.globalAlpha = k * 0.85; path(c, [[x - 190, -40 - i * 13], [x - 40, -40 - i * 13]], col, 10); c.globalAlpha = 1; }); boom(c, 290, -72, win(s, 0.56, 0.84), 76, GOLD); rays(c, 290, -72, win(s, 0.55, 0.78), 16, 110, '#fff', 7); } }
    ],
    B: [
      { name: 'Rainbow sanctuary', dur: 2.8, sp: true, hit: 0.42, react: 'fly',
        under: function (c, s) { var g = ease.back(win(s, 0.38, 0.62)) * (1 - win(s, 0.86, 1)); if (g <= 0) return; RB.forEach(function (col, j) { c.globalAlpha = 0.55; c.strokeStyle = col; c.lineWidth = 17; c.beginPath(); c.arc(20, 0, (300 - j * 16) * g, Math.PI, TAU); c.stroke(); }); c.globalAlpha = 0.2; c.fillStyle = '#fff2b0'; c.beginPath(); c.arc(20, 0, 205 * g, Math.PI, TAU); c.fill(); c.globalAlpha = 1; },
        over: function (c, s) { boom(c, 30, -200, win(s, 0.38, 0.7), 80, GOLD); for (var i = 0; i < 30; i++) { var k = (s * 1.8 + rnd(i)) % 1; if (s > 0.4) sparkle(c, -200 + rnd(i + 2) * 430, -k * 200, 9, RB[i % 6], bump(s, 0.4, 1) * (1 - k)); } } },
      { name: 'Rainbow bridge', dur: 2.8, keys: K('unicorn', [[0.16, UREAR, 'back'], [0.3, { by: -46, rot: -0.3, f1x: 50, f1y: -34, f2x: 38, f2y: -40, r1x: -44, r2x: -50, hx: 46, hy: -88 }, 'in'], [0.56, { rot: 0.4, f1x: 50, f1y: -10, f2x: 40, f2y: -12, hx: 58, hy: -62, tilt: 0.9 }], [0.68, { bx: 4, hx: 40, hy: -56, tilt: 0.7 }, 'out']]), hit: 0.6, react: 'launch',
        body: function (s) { var k = win(s, 0.2, 0.6) * (1 - ease.io(win(s, 0.76, 1))); return { x: 220 * k, y: -Math.sin(win(s, 0.2, 0.6) * Math.PI) * 190 - 60 * bump(s, 0.76, 1) }; },
        under: function (c, s) { var k = win(s, 0.2, 0.6), al = 1 - win(s, 0.74, 0.96); if (k <= 0 || al <= 0) return; RB.forEach(function (col, j) { c.globalAlpha = al * 0.85; var pts = []; for (var i = 0; i <= 24; i++) { var u = k * i / 24; pts.push([220 * u - 20, -Math.sin(u * Math.PI) * 190 - 34 + j * 9]); } path(c, pts, col, 10); }); c.globalAlpha = 1; },
        over: function (c, s) { boom(c, 250, -26, win(s, 0.6, 0.92), 116, GOLD); rays(c, 250, -40, win(s, 0.6, 0.86), 18, 170, '#fff', 8); RB.forEach(function (col, i) { H.ringOut(c, 240, 0, win(s, 0.6 + i * 0.025, 0.86 + i * 0.025), 240, i % 2 ? '255,255,255' : '255,210,90', 14); }); } },
      { name: 'Prism storm', dur: 2.8, keys: K('unicorn', [[0.2, UREAR, 'back'], [0.82, UREAR]]), hit: 0.4, react: 'float',
        under: function (c, s) { var g = bump(s, 0.24, 0.94); if (g <= 0) return; for (var i = 0; i < 12; i++) { var a = i * TAU / 12 + s * 3.2; c.globalAlpha = 0.45 * g; path(c, [[34, -176], [34 + Math.cos(a - 0.09) * 520, -176 + Math.sin(a - 0.09) * 520], [34 + Math.cos(a + 0.09) * 520, -176 + Math.sin(a + 0.09) * 520]], RB[i % 6]); c.globalAlpha = 1; } },
        over: function (c, s, E) { glow(c, 34, -176, 90, '255,255,255', bump(s, 0.2, 0.9)); E.X.forEach(function (x, i) { for (var j = 0; j < 8; j++) { var a = j * TAU / 8 + s * 14, k = bump(s, 0.4 + i * 0.04, 0.9); sparkle(c, x + Math.cos(a) * 30, -50 - 60 * ease.out(win(s, 0.4, 0.6)) + Math.sin(a) * 30, 9, RB[j % 6], k); } bolt(c, 34, -176, x, -90, i * 31 + Math.floor(s * 30), bump(s, 0.4, 0.82), RB[(i * 2) % 6]); boom(c, x, -12, win(s, 0.82 + i * 0.03, 1), 56, GOLD); }); } }
    ]
  };

  var NHOLD = { lean: -0.16, head: -0.3, wx: 10, wy: -84, staff: -1.55, lx: -22, ly: -72, hy: -38 };
  var NPUSH = { lean: 0.34, hx: 10, wx: 34, wy: -52, staff: -0.3, lx: 26, ly: -56 };
  MOVES.necromancer = {
    A: [
      { name: 'Tide of the dead', dur: 2.2, keys: K('necromancer', [[0.28, NHOLD, 'out'], [0.44, NPUSH, 'in'], [0.82, NPUSH]]), hit: 0.62, react: 'knock', st: function (s) { return { power: bump(s, 0.05, 0.95) }; },
        under: function (c, s, E) { var k = win(s, 0.42, 0.92); if (k > 0 && k < 1) { var x = 40 + k * (E.X[2] + 90); c.globalAlpha = 0.55 * (1 - k * k); c.fillStyle = '#2fc46a'; c.beginPath(); c.moveTo(20, 2); c.quadraticCurveTo(x - 70, -40, x, -120); c.quadraticCurveTo(x + 62, -108, x + 40, -64); c.quadraticCurveTo(x + 70, -30, x + 30, 2); c.closePath(); c.fill(); c.globalAlpha = 1; } },
        over: function (c, s, E, t) { var k = win(s, 0.42, 0.92); if (k <= 0 || k >= 1) return; var front = 40 + k * (E.X[2] + 90); for (var i = 0; i < 13; i++) { var x = front - rnd(i) * 170, y = -12 - rnd(i + 3) * 92 + Math.sin(s * 26 + i) * 9; if (x < 20) continue; if (i % 3 === 0) H.skeleton(c, function (col) { return Art.C(col); }, x, 0.75 + rnd(i + 5) * 0.4, t + i); else ghost(c, x, y, 1.1 + rnd(i + 5) * 0.9, 1 - k * k, t + i); } } },
      { name: 'Hungry skulls', dur: 2.0, a: true, hit: 0.66, react: 'burn',
        over: function (c, s, E, t) { [[0, -130, 0.6], [1, -40, 0.63], [2, 70, 0.66], [0, -170, 0.7], [2, -90, 0.72]].forEach(function (q, i) { var k = win(s, q[2] - 0.05, q[2] + 0.18), from = { x: 68, y: -84 }, to = { x: E.X[q[0]], y: -34 }; if (k > 0 && k < 1) { var p = fly(from, to, k, -q[1]); for (var j = 5; j > 0; j--) { var r = fly(from, to, Math.max(0, k - j * 0.04), -q[1]); glow(c, r.x, r.y, 22 - j * 2.5, '110,255,150', 0.85 - j * 0.12); } disc(c, p.x, p.y, 14, '#e4ddc4'); dot(c, p.x - 5, p.y - 2, 3.6, '#123a1c'); dot(c, p.x + 5, p.y - 2, 3.6, '#123a1c'); path(c, [[p.x - 8, p.y + 12 + Math.sin(t * 30) * 4], [p.x + 8, p.y + 12 + Math.sin(t * 30) * 4]], '#e4ddc4', 5); } boom(c, to.x, to.y, win(s, q[2] + 0.18, q[2] + 0.38), 46, SOUL); }); } },
      { name: 'Grave fists', dur: 2.0, keys: K('necromancer', [[0.3, NHOLD, 'out'], [0.46, { hy: -22, lean: 0.34, wx: 26, wy: -26, staff: -1.5, lx: 22, ly: -10 }, 'in'], [0.8, { hy: -22, lean: 0.34, wx: 26, wy: -26, staff: -1.5, lx: 22, ly: -10 }]]), hit: 0.52, react: 'launch', st: function (s) { return { power: bump(s, 0.05, 0.95) }; },
        over: function (c, s, E) { cracks(c, 30, E.X[2] + 40, bump(s, 0.45, 0.95), '#4dff8a'); [[E.X[0] - 6, 0.48, 1], [E.X[1] + 4, 0.54, 1.45], [E.X[2] + 14, 0.6, 1.15]].forEach(function (h) { var k = ease.back(win(s, h[1], h[1] + 0.14)) * (1 - win(s, 0.86, 1)); if (k <= 0) return; var x = h[0], z = h[2], top = -96 * z * k; glow(c, x, top, 70 * z, '110,255,150', 0.6);
              path(c, [[x - 13 * z, 3], [x - 9 * z, top + 26 * z], [x + 9 * z, top + 26 * z], [x + 13 * z, 3]], '#cfe8c4'); disc(c, x, top + 14 * z, 19 * z, '#e4ddc4'); [-1.1, -0.45, 0.2, 0.85].forEach(function (a, i) { path(c, [[x + a * 14 * z, top + 6 * z], [x + a * 27 * z, top - 20 * z], [x + a * 19 * z, top - 34 * z + (i % 2) * 6]], '#e4ddc4', 8 * z); }); boom(c, x, -6, win(s, h[1], h[1] + 0.24), 40, SOUL); }); } }
    ],
    B: [
      { name: 'Claim three souls', dur: 3.2, keys: K('necromancer', [[0.16, NHOLD, 'out'], [0.3, NHOLD], [0.4, { lean: 0.2, wx: 30, wy: -66, staff: -0.8, lx: 30, ly: -64 }, 'in'], [0.6, { lean: -0.2, head: -0.2, wx: 4, wy: -82, staff: -1.5, lx: -18, ly: -76 }, 'io'], [0.86, NHOLD]]), hit: 0.4, react: 'undead', turn: 0.62, st: function (s) { return { power: bump(s, 0.05, 0.98) }; },
        under: function (c, s, E) { E.X.forEach(function (x, i) { var g = bump(s, 0.34 + i * 0.05, 0.86); if (g <= 0) return; c.save(); c.translate(x, 0); c.scale(1, 0.3); c.strokeStyle = 'rgba(80,255,140,' + g + ')'; c.lineWidth = 8; c.beginPath(); c.arc(0, 0, 34, 0, TAU); c.stroke(); c.restore(); glow(c, x, -30, 56, '110,255,150', g * 0.7); }); },
        over: function (c, s, E, t) { var me = { x: 30, y: -100 }; E.X.forEach(function (x, i) { var t0 = 0.26 + i * 0.07, out = win(s, t0, t0 + 0.14), back = win(s, t0 + 0.2, t0 + 0.34), at = { x: x, y: -46 };
              if (out > 0 && out < 1) { var p = fly(me, at, ease.io(out), 90); ghost(c, p.x, p.y, 2, 1, t + i, 1); }
              if (s > t0 + 0.14 && s < t0 + 0.34) { var pts = []; for (var j = 0; j <= 10; j++) { var u = j / 10, q = fly(at, me, u, 40); pts.push([q.x, q.y + Math.sin(u * 16 - s * 60) * 8]); } c.globalAlpha = 0.75; path(c, pts, '#8dffb0', 6); c.globalAlpha = 1; }
              if (back > 0 && back < 1) { var r = fly(at, me, back, 60); ghost(c, r.x, r.y, 1.2, 1, t + i, -1); disc(c, r.x, r.y - 24, 9, '#ff6a7a'); }
              boom(c, x, -36, win(s, 0.62 + i * 0.03, 0.82 + i * 0.03), 52, SOUL); }); var halo = bump(s, 0.5, 1); for (var k = 0; k < 5; k++) { var a = t * 3 + k * TAU / 5; ghost(c, Math.cos(a) * 82, -112 + Math.sin(a) * 26, 1.0, halo, t + k, Math.sin(a) > 0 ? -1 : 1); } } },
      { name: 'The Reaper', dur: 3.0, keys: K('necromancer', [[0.2, NHOLD, 'out'], [0.56, NHOLD], [0.66, NPUSH, 'in'], [0.86, NPUSH]]), hit: 0.66, react: 'fly', st: function (s) { return { power: bump(s, 0.05, 0.98) }; },
        under: function (c, s) { var g = ease.out(win(s, 0.16, 0.46)) * (1 - win(s, 0.86, 1)); if (g <= 0) return; var x = 40, y = -150 * g - 10, al = 0.95 * g; c.globalAlpha = al; glow(c, x, y - 70, 190, '60,200,110', 0.55);
          path(c, [[x - 30, 0], [x - 104, y - 10], [x - 66, y - 76], [x - 20, y - 120], [x + 40, y - 118], [x + 74, y - 70], [x + 86, y - 14], [x + 40, 0]], '#1c1430'); disc(c, x + 14, y - 78, 38, '#e4ddc4'); dot(c, x + 2, y - 84, 11, '#0c1f12', al); dot(c, x + 32, y - 84, 10, '#0c1f12', al); dot(c, x + 4, y - 84, 4, '#8dffb0', al); dot(c, x + 32, y - 84, 4, '#8dffb0', al); for (var i = 0; i < 5; i++) path(c, [[x - 4 + i * 9, y - 58], [x - 4 + i * 9, y - 46]], Art.ink, 3); c.globalAlpha = 1; },
        over: function (c, s, E) { var g = win(s, 0.26, 0.46) * (1 - win(s, 0.86, 1)); if (g <= 0) return; var sw = lerp(-2.3, 0.6, ease.in(win(s, 0.56, 0.68))), px = 120, py = -170, hx = px + Math.cos(sw) * 180, hy = py + Math.sin(sw) * 180; c.globalAlpha = g; path(c, [[px - Math.cos(sw) * 70, py - Math.sin(sw) * 70], [hx, hy]], '#4a3222', 13); c.save(); c.translate(hx, hy); c.rotate(sw); ink(c, 3); c.beginPath(); c.moveTo(0, -6); c.quadraticCurveTo(40, 50, -20, 130); c.quadraticCurveTo(10, 55, -18, 4); c.closePath(); c.fillStyle = '#dfe8e4'; c.fill(); c.stroke(); c.restore(); c.globalAlpha = 1;
          crescent(c, px, py, 230, -1.2, 1.1, 80, '#8dffb0', bump(s, 0.58, 0.84)); E.X.forEach(function (x, i) { boom(c, x, -36, win(s, 0.66 + i * 0.02, 0.9), 50, SOUL); var k = win(s, 0.68, 1); if (k > 0 && k < 1) ghost(c, x, -40 - 190 * k, 1.3, 1 - k, s * 9 + i, 1); }); } },
      { name: 'Ghost cyclone', dur: 3.0, keys: K('necromancer', [[0.2, NHOLD, 'out'], [0.84, NHOLD]]), hit: 0.42, react: 'whirl', st: function (s) { return { power: bump(s, 0.05, 0.98) }; },
        over: function (c, s, E, t) { var g = bump(s, 0.2, 0.96); if (g <= 0) return; var cx = lerp(30, E.X[1], ease.io(win(s, 0.24, 0.5))); for (var i = 0; i < 6; i++) { c.globalAlpha = 0.45 * g; c.strokeStyle = '#4dff8a'; c.lineWidth = 7; c.beginPath(); c.ellipse(cx, -10 - i * 34, 42 + i * 17, 12 + i * 2, 0, (s * 34 + i) % TAU, (s * 34 + i) % TAU + 4.4); c.stroke(); } c.globalAlpha = 1;
          for (var j = 0; j < 16; j++) { var a = s * 20 + j * 0.85, h = (j % 8) * 27 + rnd(j) * 20; ghost(c, cx + Math.cos(a) * (46 + h * 0.5), -18 - h + Math.sin(a) * 18, 0.8 + rnd(j + 2) * 0.7, g, t + j, Math.sin(a) > 0 ? -1 : 1); } boom(c, E.X[1], -40, win(s, 0.82, 1), 104, SOUL); } }
    ]
  };

  // ---- the blob draws its own shapes: a.hide(s) takes the rig off the field ----------------------
  function theJelly(c, st, x, y, rx, ry, lean, angry) { H.jelly(c, function (col) { return Art.C(col); }, st, x, y, rx, ry, lean, angry); }
  function theBit(c, st, x, y, rx, ry) { H.jellyBit(c, function (col) { return Art.C(col); }, st, x, y, rx, ry); }
  MOVES.blob = {
    A: [
      { name: 'Ten leeches', dur: 3.0, hit: 0.36, react: 'drain', hide: function (s) { return s > 0.14 && s < 0.86; },
        over: function (c, s, E, t) { var st = { t: t }; boom(c, 0, -34, win(s, 0.13, 0.3), 62, SLIME); if (s <= 0.14 || s >= 0.86) return;
          for (var i = 0; i < 10; i++) { var foe = i % 3, on = { x: E.X[foe] + (rnd(i) - 0.5) * 34, y: -14 - rnd(i + 4) * 52 }, go = win(s, 0.14 + i * 0.012, 0.34 + i * 0.012), home = ease.io(win(s, 0.68 + i * 0.008, 0.85)), p = go < 1 ? fly({ x: 0, y: -26 }, on, go, 70 + rnd(i + 2) * 80) : fly(on, { x: 0, y: -26 }, home, 60);
              var suck = go >= 1 && home <= 0 ? Math.sin(s * 70 + i * 2) : 0, size = 1 + (go >= 1 ? 0.7 * win(s, 0.36, 0.66) : 0);
              theBit(c, st, p.x, p.y, 17 * size * (1 + suck * 0.2), 14 * size * (1 - suck * 0.2));
              if (go >= 1 && home <= 0) for (var j = 0; j < 2; j++) { var k = (s * 4 + rnd(i + j * 7)) % 1; dot(c, lerp(on.x, p.x, k) + Math.sin(k * 9) * 4, on.y - 34 * (1 - k), 3.6, '#ff6a7a', bump(k, 0, 1)); } }
          for (var h = 0; h < 14; h++) { var u = (s * 2.4 + rnd(h)) % 1; if (s > 0.4 && s < 0.8) { var q = fly({ x: E.X[h % 3], y: -50 }, { x: 0, y: -40 }, u, 80); dot(c, q.x, q.y, 4 + rnd(h) * 3, '#9ae88a', bump(u, 0, 1)); } } } },
      { name: 'Frog tongue', dur: 2.2, hit: 0.34, react: 'taken', taken: 0.72,
        over: function (c, s, E, t) { var out = ease.in(win(s, 0.2, 0.34)) * (1 - ease.io(win(s, 0.44, 0.7))), tip = { x: lerp(20, E.X[1], out), y: lerp(-40, -36, out) };
          if (out > 0.02) { path(c, [[20, -44], [lerp(20, tip.x, 0.5), -76 * (1 - out) - 30], [tip.x, tip.y]], '#27603a', 19); path(c, [[20, -44], [lerp(20, tip.x, 0.5), -76 * (1 - out) - 30], [tip.x, tip.y]], '#7fdc72', 13); disc(c, tip.x, tip.y, 22, '#66c870'); }
          if (s > 0.34 && s < 0.72) soldier(c, tip.x, tip.y + 18, 2, Math.sin(s * 44) * 0.6); boom(c, E.X[1], -36, win(s, 0.33, 0.5), 46, SLIME); boom(c, 20, -40, win(s, 0.69, 0.92), 66, SLIME);
          var g = bump(s, 0.7, 0.98); if (g > 0) for (var i = 0; i < 9; i++) dot(c, -26 + rnd(i) * 70, -20 - ((s * 4 + rnd(i + 3)) % 1) * 60, 5, '#d8ff6a', g); } },
      { name: 'Acid cannon', dur: 2.0, hit: 0.64, react: 'burn', body: function (s) { var k = bump(s, 0.1, 0.5), r = bump(s, 0.5, 0.72); return { sx: 1 + 0.45 * k - 0.2 * r, sy: 1 + 0.25 * k + 0.1 * r, x: -26 * r }; },
        over: function (c, s, E) { for (var i = 0; i < 9; i++) { var t0 = 0.48 + i * 0.022, k = win(s, t0, t0 + 0.16), to = { x: E.X[0] - 30 + rnd(i) * (E.X[2] - E.X[0] + 66), y: -8 - rnd(i + 2) * 40 }, from = { x: 40, y: -48 };
              if (k > 0 && k < 1) { for (var j = 4; j >= 0; j--) { var p = fly(from, to, Math.max(0, k - j * 0.06), 50 + rnd(i + 4) * 60); disc(c, p.x, p.y, 17 - j * 3, j ? '#7fdc72' : '#a8f08a'); } }
              boom(c, to.x, to.y, win(s, t0 + 0.16, t0 + 0.34), 42, SLIME); var pool = win(s, t0 + 0.16, t0 + 0.24) * (1 - win(s, 0.9, 1)); if (pool > 0) { c.globalAlpha = 0.8 * pool; c.fillStyle = '#7fdc4a'; c.beginPath(); c.ellipse(to.x, 3, 34 * pool, 7, 0, 0, TAU); c.fill(); c.globalAlpha = 1; dot(c, to.x + Math.sin(s * 30 + i) * 16, -((s * 5 + rnd(i)) % 1) * 34, 4, '#d8ff6a', pool); } } } }
    ],
    B: [
      { name: 'Swallow and digest', dur: 4.2, hit: 0.34, react: 'hidden', hide: function (s) { return s > 0.02 && s < 0.97; },
        over: function (c, s, E, t) { if (s <= 0.02 || s >= 0.97) return; var st = { t: t }, grow = ease.back(win(s, 0.04, 0.18)), jump = win(s, 0.2, 0.34), shrink = ease.io(win(s, 0.86, 0.97)), land = E.X[1];
          var x = land * ease.io(jump) * (1 - shrink), y = -Math.sin(jump * Math.PI) * 210, big = 1 + 2.1 * grow - 2.1 * shrink, wob = Math.sin(s * 60) * 0.08 * bump(s, 0.34, 0.6) + Math.sin(s * 26) * 0.04;
          var sq = bump(s, 0.33, 0.42), rx = 36 * big * (1 + wob + sq * 0.35), ry = 31 * big * (1 - wob - sq * 0.4), cy = y - ry * 0.62;
          c.save(); c.translate(x, cy); c.scale(big, big); theJelly(c, st, 0, 0, rx / big, ry / big, 0, bump(s, 0.3, 0.7)); c.restore();
          var eaten = s >= 0.34 && s < 0.86, melt = win(s, 0.46, 0.74);
          if (eaten) E.X.forEach(function (fx, i) { var ix = x + (i - 1) * rx * 0.46 + Math.sin(s * 12 + i * 2) * 8, iy = cy + ry * 0.5 + Math.sin(s * 17 + i) * 7;
              c.save(); c.globalAlpha = 0.92 * (1 - win(s, 0.66, 0.74)); soldier(c, ix, iy - 6, 1.35, Math.sin(s * 14 + i * 2) * 0.8 * (1 - melt), Art.mix('#b3402f', '#6fbf4a', melt)); c.restore();
              var bone = win(s, 0.66, 0.74) * (1 - win(s, 0.8, 0.86)); if (bone > 0) { c.globalAlpha = bone; disc(c, ix, iy - 26, 9, '#e4ddc4'); dot(c, ix - 3, iy - 27, 2.4, Art.ink, bone); dot(c, ix + 3, iy - 27, 2.4, Art.ink, bone); path(c, [[ix - 10, iy - 6], [ix + 12, iy - 16]], '#e4ddc4', 5); c.globalAlpha = 1; }
              for (var j = 0; j < 7; j++) { var k = (s * 7 + rnd(i * 9 + j)) % 1; dot(c, ix + (rnd(j + i) - 0.5) * 34, iy - k * 56, (2 + rnd(j) * 3) * bump(s, 0.42, 0.8), '#e2ff5a', 1 - k); } });
          if (eaten) { c.globalAlpha = 0.3; c.fillStyle = '#58c850'; c.beginPath(); c.ellipse(x, cy + ry * 0.12, rx * 0.86, ry * 0.5, 0, 0, TAU); c.fill(); c.globalAlpha = 1; }
          boom(c, land, -16, win(s, 0.33, 0.52), 130, SLIME); H.ringOut(c, land, 0, win(s, 0.34, 0.6), 260, '120,230,120', 20);
          var burp = win(s, 0.78, 0.9); if (burp > 0 && burp < 1) for (var b = 0; b < 8; b++) { var v = fly({ x: x + rx * 0.5, y: cy }, { x: x + rx + 40 + rnd(b) * 90, y: -6 }, burp, 60 + rnd(b + 2) * 70); disc(c, v.x, v.y, 7, '#e4ddc4'); } } },
      { name: 'Slime tsunami', dur: 3.0, hit: 0.5, react: 'flat', hide: function (s) { return s > 0.2 && s < 0.82; }, body: function (s) { var k = bump(s, 0, 0.22); return { sx: 1 + 0.5 * k, sy: 1 - 0.35 * k }; },
        over: function (c, s, E, t) { var k = win(s, 0.2, 0.74), back = win(s, 0.74, 0.82); if (s <= 0.2 || s >= 0.82) return; var st = { t: t }, x = 10 + k * (E.X[2] + 40) * (1 - back), h = 210 * Math.sin(Math.min(1, k * 1.35) * Math.PI / 2) * (1 - 0.8 * win(s, 0.62, 0.82));
          c.globalAlpha = 0.9; c.fillStyle = '#4fae58'; ink(c, 3); c.beginPath(); c.moveTo(x - 190, 3); c.quadraticCurveTo(x - 80, -h * 0.35, x - 30, -h); c.quadraticCurveTo(x + 60, -h * 1.18, x + 84, -h * 0.62); c.quadraticCurveTo(x + 40, -h * 0.82, x + 30, -h * 0.55); c.quadraticCurveTo(x + 66, -h * 0.2, x + 96, 3); c.closePath(); c.fill(); c.stroke(); c.globalAlpha = 1;
          dot(c, x - 6, -h * 0.66, 13, '#fbfff6'); dot(c, x + 28, -h * 0.64, 13, '#fbfff6'); dot(c, x - 2, -h * 0.65, 6, Art.ink); dot(c, x + 32, -h * 0.63, 6, Art.ink);
          for (var i = 0; i < 16; i++) { var u = (s * 3 + rnd(i)) % 1; theBit(c, st, x + 60 + u * 90 * rnd(i + 1) - rnd(i + 2) * 190, -h * rnd(i + 3) - 60 * Math.sin(u * Math.PI) * 0.6, 7 * (1 - u) + 3, 6 * (1 - u) + 2); } boom(c, E.X[1], -20, win(s, 0.6, 0.86), 92, SLIME); } },
      { name: 'Spiked roller', dur: 2.8, hit: 0.46, react: 'launch', hide: function (s) { return s > 0.18 && s < 0.86; }, body: function (s) { var k = bump(s, 0, 0.2); return { sx: 1 + 0.3 * k, sy: 1 + 0.3 * k }; },
        over: function (c, s, E, t) { if (s <= 0.18 || s >= 0.86) return; var st = { t: t }, k = ease.in(win(s, 0.34, 0.62)), back = ease.io(win(s, 0.66, 0.86)), x = (E.X[2] + 40) * k * (1 - back), R = 34 + 40 * ease.back(win(s, 0.18, 0.32)) - 40 * back, rot = x / R * 2 - (s < 0.34 ? win(s, 0.2, 0.34) * 7 : 0), y = -R - 90 * bump(s, 0.66, 0.86);
          if (k > 0.05 && back <= 0) for (var i = 1; i <= 5; i++) dot(c, x - i * 26, y, R * (1 - i * 0.12), '#7fdc72', 0.34 - i * 0.05);
          var pts = []; for (var j = 0; j < 28; j++) { var a = j * TAU / 28 + rot, r = j % 2 ? R : R * (1.5 + 0.1 * Math.sin(s * 40 + j)); pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } path(c, pts, '#3f9a4a'); theJelly(c, st, x, y + R * 0.2, R * 0.86, R * 0.86, k * 8, 1);
          H.dust(c, x - 30, (s * 6) % 1, 60); boom(c, E.X[1], -34, win(s, 0.52, 0.74), 92, SLIME); cracks(c, 30, x, k * (1 - back), '#9ae88a'); } }
    ]
  };

  // ---- the stage -------------------------------------------------------------------------------
  // z: zoom so the whole move fits; ax: where the champion stands; foe: how far ahead the first enemy is
  var STAGE = { queen: { z: 0.72, ax: 120, foe: 180 }, dragon: { z: 0.68, ax: 135, foe: 230 }, king: { z: 0.72, ax: 130, foe: 170 }, cart: { z: 0.70, ax: 130, foe: 205 },
    griffin: { z: 0.68, ax: 125, foe: 190 }, golem: { z: 0.66, ax: 125, foe: 215 }, unicorn: { z: 0.68, ax: 125, foe: 230 }, necromancer: { z: 0.72, ax: 135, foe: 210 }, blob: { z: 0.72, ax: 125, foe: 190 } };
  var W = 480, HGT = 360, GROUND = 318, LOOP = 4.8, cast = {};
  function actors(type) {
    if (cast[type]) return cast[type];
    var sim = new F.Sim(F.levelConfig(8, 1), { noEvents: true, seed: 5 });
    var make = function (side, t) { var u = sim.makeUnit(side, t, 1, 0, false); u.state = 'go'; u.anim = 'idle'; u.phase = 0; u.champ = false; u.special = false; return u; };
    var u = make('ally', type); u.facing = 1; u.dir = 1;
    var foes = [0, 1, 2].map(function (i) { var f = make('enemy', 'spearman'); f.id = 11 + i * 7; f.phase = i * 1.7; return f; });
    return (cast[type] = { u: u, foes: foes });
  }
  // what an enemy does once struck; q is seconds since its blow landed
  function reaction(c, m, f, i, x, s, q, t) {
    var y = 0, face = -1, rot = 0, back = Math.max(0, 1 - Math.max(0, s - 0.9) / 0.1), al = 1;
    f.anim = 'idle'; f.state = 'go'; f.knocked = false; f.flash = 0; f.para = 0; f.t = 0;
    var r = m.react, k = Math.min(1, q / 0.5);
    if (q >= 0) {
      if (q < 0.18) f.flash = 0.18 - q;
      if (r === 'knock' || r === 'launch' || r === 'flat') {
        var push = r === 'launch' ? 56 : r === 'knock' ? 34 : 18, up = r === 'launch' ? 130 : r === 'knock' ? 30 : 0;
        x += push * ease.out(k) * back; y = -Math.sin(k * Math.PI) * up; if (r === 'launch' && k < 1) rot = k * TAU;
        if (s < 0.93) { if (r !== 'launch' || k >= 1) { f.state = 'getup'; f.knocked = true; f.t = 0; } if (r === 'flat') f.knocked = true; }
      } else if (r === 'fly' || r === 'float' || r === 'whirl') {
        var h = r === 'fly' ? Math.sin(Math.min(1, q / 0.9) * Math.PI) * 140 : (r === 'float' ? 110 : 150) * Math.min(1, q / 0.6) * (1 - win(s, 0.8, 0.9));
        y = -h; if (r === 'fly') { rot = Math.min(1, q / 0.9) * TAU; x += 44 * Math.sin(Math.min(1, q / 0.9) * Math.PI / 2) * back; }
        if (r === 'whirl') { rot = h > 5 ? q * 9 + i : 0; x += Math.sin(q * 7 + i * 2) * 46 * (h / 150); y += Math.cos(q * 7 + i * 2) * 14; }
        if (r === 'float') rot = Math.sin(q * 5 + i) * 0.5 * (h / 110);
      } else if (r === 'burn') { x += Math.sin(q * 46) * 3; f.flash = q < 1 ? 0.1 + 0.08 * Math.sin(q * 30) : 0; if (q > 0.9 && s < 0.93) { f.state = 'getup'; f.knocked = true; f.t = 0; } }
      else if (r === 'drain') { x += Math.sin(q * 40 + i) * 2; f.flash = 0.06 + 0.05 * Math.sin(q * 18); if (s > 0.68 && s < 0.93) { f.state = 'getup'; f.knocked = true; f.t = 0; } }
      else if (r === 'eat') { if (i === 0 && s < 0.93) return; }
      else if (r === 'taken') { if (i === (m.taken > 0.8 ? 0 : 1) && s < 0.95) return; }
      else if (r === 'hidden') { if (s < 0.93) return; al = win(s, 0.93, 1); }
      else if (r === 'undead') {
        var turned = win(s, m.turn + i * 0.03, m.turn + 0.06 + i * 0.03);
        if (turned <= 0) { y = -34 * Math.min(1, q / 0.5); x += Math.sin(q * 40 + i) * 3; f.flash = 0.08; }
        else { face = s > m.turn + 0.12 ? 1 : -1; x += 26 * win(s, m.turn + 0.14, 0.9); y = -Math.abs(Math.sin(q * 9 + i)) * 4; c.filter = 'sepia(1) hue-rotate(65deg) saturate(2.6) brightness(0.95)'; glow(c, x, -30, 40, '110,255,150', 0.6); }
      }
    }
    f.facing = face; f.dir = face;
    c.save(); c.translate(x, y); if (rot) { c.translate(0, -30); c.rotate(rot); c.translate(0, 30); } c.globalAlpha = al;
    Art.drawUnit(c, f, 0, 0, t); c.restore(); c.filter = 'none';
    if (r === 'undead' && q >= 0 && face === 1) { dot(c, x + 8, y - 35, 2.6, '#8dffb0'); }
  }
  // one frame of move `slot` (A or B) number n (1 to 3) at time t. The same t always draws the same frame.
  function draw(c, type, slot, n, t) {
    var S = STAGE[type], m = MOVES[type][slot][n - 1], A = actors(type), u = A.u, tt = t % LOOP;
    var q = tt - 0.35, live = q >= 0 && q < m.dur, s = live ? q / m.dur : 0, E = { X: [0, 1, 2].map(function (i) { return S.foe + i * 40; }) };
    var after = q >= m.dur ? 1 : 0;
    var stx = { a: -1, sp: -1, smash: -1, range: 150 };
    if (live) {
      if (m.keys) stx.pose = H.kf(s, m.keys); else if (m.a) stx.a = s; else if (m.sp) stx.sp = s;
      var ex = m.st ? m.st(s) : null; if (ex) for (var key in ex) stx[key] = ex[key];
      if (m.hs || m.fsz) { if (!stx.pose) stx.pose = null; }
      if (m.hs) stx.pose = queenSmashPose(s, stx, m.hs(s));
      if (m.fsz) stx.pose = punchPose(s, m.fsz(s));
    }
    u.stx = stx; u.anim = 'idle'; u.level = 1;
    c.save();
    var g = c.createLinearGradient(0, 0, 0, HGT); g.addColorStop(0, '#9fcbe6'); g.addColorStop(0.8, '#f1e6c4'); c.fillStyle = g; c.fillRect(0, 0, W, HGT);
    c.fillStyle = '#7fb266'; c.fillRect(0, GROUND, W, HGT - GROUND); c.fillStyle = '#6a9a55'; c.fillRect(0, GROUND, W, 4);
    var since = live ? (s - m.hit) * m.dur : after ? (1 - m.hit) * m.dur + (q - m.dur) : -1;
    if (live && since >= 0 && since < 0.34) c.translate(Math.sin(since * 90) * 7 * (1 - since / 0.34), Math.cos(since * 70) * 6 * (1 - since / 0.34));
    c.translate(S.ax, GROUND); c.scale(S.z, S.z);
    if (live && m.under) { c.save(); m.under(c, s, E, t); c.restore(); }
    A.foes.forEach(function (f, i) { reaction(c, m, f, i, E.X[i], live ? s : 0, live ? since - i * 0.04 : -1, t); });
    if (!(live && m.hide && m.hide(s))) {
      var b = live && m.body ? m.body(s) : null;
      c.save(); if (b) { c.translate(b.x || 0, b.y || 0); if (b.rot) { c.translate(0, -80); c.rotate(b.rot); c.translate(0, 80); } c.scale(b.sx === undefined ? 1 : b.sx, b.sy === undefined ? 1 : b.sy); }
      Art.drawUnit(c, u, 0, 0, t); c.restore();
    }
    if (live && m.over) { c.save(); m.over(c, s, E, t); c.restore(); }
    c.restore();
  }
  // two moves keep the rig's own timing and only swell a weapon: these hand the rig its pose with the size added
  function queenSmashPose(s, stx, hs) {
    var smash = s < 0.5 ? s / 0.5 : 1, p;
    stx.smash = s < 0.62 ? smash : -1; if (s >= 0.62) stx.sp = win(s, 0.62, 1);
    p = s < 0.62 ? H.kf(smash, Art.champ.smashKeys) : H.kf(win(s, 0.62, 1), Art.champ.upKeys);
    p.hs = hs; return p;
  }
  function punchPose(s, fsz) { var p = H.kf(s, Art.champ.punchKeys); p.fs = fsz; return p; }

  Object.keys(MOVES).forEach(function (type) { ['A', 'B'].forEach(function (slot) { MOVES[type][slot].forEach(function (m, i) { m.dur = F.MOVES.set[type][slot][i][0]; }); }); });

  // in the game: the champion, its move and the move's name, at screen point sx, sy. Returns false when no move is playing.
  function play(c, u, sx, sy, t) {
    if (!u.move || !(u.mvT > 0) || u.smashT > 0 || u.state !== 'go') return false;
    var m = MOVES[u.type][u.move.tier][u.move.n], s = clamp(1 - u.mvT / u.mvDur), face = (u.facing || u.dir) < 0 ? -1 : 1, f = u.scale / F.UNITS[u.type].scale;
    var d = Math.max(120, Math.abs(u.mvX - u.x) / f), E = { X: [d - 34, d, d + 34] };
    var stx = { a: -1, sp: -1, smash: -1 };
    if (m.keys) stx.pose = H.kf(s, m.keys); else if (m.a) stx.a = s; else if (m.sp) stx.sp = s;
    var ex = m.st ? m.st(s) : null; if (ex) for (var key in ex) stx[key] = ex[key];
    if (m.hs) stx.pose = queenSmashPose(s, stx, m.hs(s));
    if (m.fsz) stx.pose = punchPose(s, m.fsz(s));
    var effect = function (fn) { if (!fn) return; c.save(); c.translate(sx, sy); c.scale(face * f, f); fn(c, s, E, t); c.restore(); };
    effect(m.under);
    if (!(m.hide && m.hide(s))) {
      var b = m.body ? m.body(s) : null;
      c.save();
      if (b) { c.translate(sx, sy); c.scale(face, 1); c.translate((b.x || 0) * f, (b.y || 0) * f); if (b.rot) { c.translate(0, -80 * f); c.rotate(b.rot); c.translate(0, 80 * f); } c.scale(b.sx === undefined ? 1 : b.sx, b.sy === undefined ? 1 : b.sy); c.scale(face, 1); c.translate(-sx, -sy); }
      u.stx = stx; Art.drawUnit(c, u, sx, sy, t); u.stx = null; c.restore();
    }
    effect(m.over);
    c.save(); c.font = 'bold 13px Georgia, serif'; c.textAlign = 'center'; c.lineWidth = 3; c.strokeStyle = Art.ink; c.fillStyle = u.move.tier === 'B' ? '#ffd75a' : '#ffffff';
    var label = u.move.tier + (u.move.n + 1) + ' ' + m.name; var ly = sy - 100 * u.scale * 1.3 - 45 + (u.fly ? Art.flyY(u, t) : 0); c.strokeText(label, sx, ly); c.fillText(label, sx, ly); c.restore();
    return true;
  }

  Art.moves = { W: W, H: HGT, LOOP: LOOP, types: Object.keys(MOVES), list: MOVES, draw: draw, play: play };
})();
