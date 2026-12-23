// Felix Gear Wars: the champions' drawings. Each champion is a jointed rig posed by keyframes:
// anticipation, strike, impact, follow-through, recovery, with capes, tails, manes and wings that lag behind.
// Loaded after art.js, it fills Art.DRAW. It draws only; no rule lives here.
//
// The clocks a drawing is given (see Art.drawUnit):
//   st.a      attack, 0..1 (-1 when not attacking). The hit or shot lands at about 0.63.
//   st.sp     special, 0..1 (-1 when none)
//   st.smash  the Mushroom Queen's hammer swing, 0..1; it lands at 1
(function () {
  'use strict';
  var Art = globalThis.Art, K = Art.kit, DRAW = Art.DRAW, TAU = Math.PI * 2;
  var circ = K.circ, poly = K.poly, fs = K.fillStroke, lerp = K.lerp;

  // ---- motion -------------------------------------------------------------------------------
  var EASE = {
    io: function (t) { return t * t * (3 - 2 * t); },
    in: function (t) { return t * t * t; },                                   // gathers speed: strikes
    out: function (t) { return 1 - Math.pow(1 - t, 3); },                     // settles: windups
    back: function (t) { var u = t - 1; return 1 + u * u * (2.9 * u + 1.9); }, // overshoots and returns: follow-through
    lin: function (t) { return t; }
  };
  // keys: [[time, pose, ease-into-this-key], ...]. A key only names what changes from the first (rest) pose.
  function kf(x, keys) {
    var base = keys[0][1], full = function (p) { var o = {}, n; for (n in base) o[n] = base[n]; for (n in p) o[n] = p[n]; return o; };
    if (x <= keys[0][0]) return full({});
    for (var i = 1; i < keys.length; i++) {
      if (x <= keys[i][0]) {
        var p = full(keys[i - 1][1]), q = full(keys[i][1]), t = EASE[keys[i][2] || 'io']((x - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])), o = {}, n;
        for (n in base) o[n] = p[n] + (q[n] - p[n]) * t;
        return o;
      }
    }
    return full(keys[keys.length - 1][1]);
  }
  function clamp(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function win(x, a, b) { return clamp((x - a) / (b - a)); }        // 0 before a, 1 after b
  function bump(x, a, b) { return x <= a || x >= b ? 0 : Math.sin((x - a) / (b - a) * Math.PI); }
  function rnd(i) { var v = Math.sin(i * 127.1 + 3.7) * 43758.5453; return v - Math.floor(v); }

  // ---- joints and shapes --------------------------------------------------------------------
  function P(x, y) { return { x: x, y: y }; }
  function polar(p, a, l) { return P(p.x + Math.cos(a) * l, p.y + Math.sin(a) * l); }
  function mid(a, b, t) { return P(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t); }
  // the middle joint of a two-bone limb that reaches for a target; returns [joint, end]
  function ik(root, tgt, l1, l2, bend) {
    var dx = tgt.x - root.x, dy = tgt.y - root.y, d = Math.max(Math.abs(l1 - l2) + 0.01, Math.min(Math.hypot(dx, dy), l1 + l2 - 0.01)), base = Math.atan2(dy, dx);
    var ang = base + bend * Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))));
    var j = polar(root, ang, l1);
    return [j, polar(root, base, d)];
  }
  function shade(col, t) { return Art.mix(col, '#1a0d18', t === undefined ? 0.28 : t); }
  function light(col, t) { return Art.mix(col, '#ffffff', t === undefined ? 0.35 : t); }
  function ink(c, w) { c.strokeStyle = Art.ink; c.lineWidth = w || Art.lw * 0.62; }
  // a tapered bone: wider at one end than the other, lit on top and shadowed underneath
  function limb(c, a, b, wa, wb, col) {
    var an = Math.atan2(b.y - a.y, b.x - a.x), h = Math.PI / 2;
    c.beginPath(); c.arc(a.x, a.y, wa / 2, an + h, an - h + TAU); c.arc(b.x, b.y, wb / 2, an - h, an + h); c.closePath();
    ink(c); fs(c, col);
    var s = Math.cos(an) < 0 ? -1 : 1;                                     // the shadow stays on the underside
    var nx = -Math.sin(an) * s, ny = Math.cos(an) * s;
    c.beginPath(); c.moveTo(a.x + nx * wa * 0.24, a.y + ny * wa * 0.24); c.lineTo(b.x + nx * wb * 0.24, b.y + ny * wb * 0.24);
    c.strokeStyle = shade(col); c.lineWidth = Math.min(wa, wb) * 0.34; c.lineCap = 'round'; c.stroke(); ink(c);
  }
  function ball(c, x, y, r, col) {                                         // a shaded round joint
    ink(c); circ(c, x, y, r, col);
    c.beginPath(); c.arc(x, y, r * 0.66, 0.15, Math.PI * 0.95); c.strokeStyle = shade(col); c.lineWidth = r * 0.42; c.stroke(); ink(c);
  }
  function shape(c, pts, col) { ink(c); poly(c, pts, col); }
  function blobPath(c, pts) {                                              // a smooth closed outline through the points
    var n = pts.length, i, m = mid(pts[n - 1], pts[0], 0.5); c.beginPath(); c.moveTo(m.x, m.y);
    for (i = 0; i < n; i++) { var q = mid(pts[i], pts[(i + 1) % n], 0.5); c.quadraticCurveTo(pts[i].x, pts[i].y, q.x, q.y); }
    c.closePath();
  }
  // a tapering chain of points (tail, neck, mane): drawn as one smooth body
  function tube(c, pts, w0, w1, col) {
    var n = pts.length, L = [], R = [], i;
    for (i = 0; i < n; i++) {
      var p = pts[Math.max(0, i - 1)], q = pts[Math.min(n - 1, i + 1)], an = Math.atan2(q.y - p.y, q.x - p.x), w = lerp(w0, w1, i / (n - 1)) / 2;
      L.push(P(pts[i].x - Math.sin(an) * w, pts[i].y + Math.cos(an) * w)); R.unshift(P(pts[i].x + Math.sin(an) * w, pts[i].y - Math.cos(an) * w));
    }
    var all = L.concat(R); ink(c); c.beginPath(); c.moveTo(all[0].x, all[0].y);
    for (i = 1; i < all.length - 1; i++) { var m = mid(all[i], all[i + 1], 0.5); c.quadraticCurveTo(all[i].x, all[i].y, m.x, m.y); }
    c.lineTo(all[all.length - 1].x, all[all.length - 1].y); c.closePath(); fs(c, col);
  }
  // ---- effects ------------------------------------------------------------------------------
  function glow(c, x, y, r, rgb, al) {
    if (al <= 0.01 || r <= 0) return;
    var g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(' + rgb + ',' + clamp(al) + ')'); g.addColorStop(1, 'rgba(' + rgb + ',0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
  }
  // the smear a fast weapon leaves: between where its ends were and where they are
  function smear(c, inner, outer, rgb, al) {
    if (al <= 0.02 || outer.length < 2) return;
    c.save(); var n = outer.length;
    for (var i = 1; i < n; i++) {
      c.globalAlpha = al * (i / n); c.fillStyle = 'rgb(' + rgb + ')'; c.beginPath();
      c.moveTo(outer[i - 1].x, outer[i - 1].y); c.lineTo(outer[i].x, outer[i].y); c.lineTo(inner[i].x, inner[i].y); c.lineTo(inner[i - 1].x, inner[i - 1].y); c.closePath(); c.fill();
    }
    c.restore();
  }
  function burst(c, x, y, k, r, col) {                                     // the flash of an impact; k runs 0..1
    if (k <= 0 || k >= 1) return;
    c.save(); c.translate(x, y); c.globalAlpha = 1 - k * k; var R = r * (0.45 + 0.8 * EASE.out(k));
    c.beginPath(); for (var i = 0; i < 16; i++) { var an = i * TAU / 16 + 0.2, rr = i % 2 ? R * 0.38 : R * (0.75 + 0.35 * rnd(i)); c.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); }
    c.closePath(); c.fillStyle = col || '#fff6c8'; c.fill(); c.restore();
  }
  function debris(c, x, y, k, n, spread, col, size) {                      // chips and stones thrown up, falling back
    if (k <= 0 || k >= 1) return;
    c.save(); c.globalAlpha = 1 - k * k * k;
    for (var i = 0; i < n; i++) {
      var an = -Math.PI * (0.1 + 0.8 * rnd(i + 1)), v = spread * (0.45 + rnd(i + 9));
      var px = x + Math.cos(an) * v * k, py = y + Math.sin(an) * v * k + spread * 1.5 * k * k, s = (size || 3) * (0.6 + rnd(i + 20));
      c.save(); c.translate(px, Math.min(py, 1)); c.rotate(k * 9 + i); c.beginPath(); c.rect(-s / 2, -s / 2, s, s); ink(c, 1); c.fillStyle = col; c.fill(); c.stroke(); c.restore();
    }
    c.restore();
  }
  function dust(c, x, k, w) {
    if (k <= 0 || k >= 1) return;
    c.save(); c.globalAlpha = 0.6 * (1 - k); c.fillStyle = '#cbb894';
    for (var i = -3; i <= 3; i++) { c.beginPath(); c.arc(x + i * w * (0.18 + 0.2 * k), -3 - 7 * k * rnd(i + 5), 4 + 7 * k * (0.6 + rnd(i + 8)), 0, TAU); c.fill(); }
    c.restore();
  }
  function ringOut(c, x, y, k, r, rgb, w) {
    if (k <= 0 || k >= 1) return;
    c.save(); c.globalAlpha = 1 - k; c.strokeStyle = 'rgb(' + rgb + ')'; c.lineWidth = (w || 6) * (1 - k) + 1;
    c.beginPath(); c.ellipse(x, y, r * EASE.out(k), r * 0.3 * EASE.out(k), 0, 0, TAU); c.stroke(); c.restore();
  }
  function sparkle(c, x, y, s, col, al) {
    c.save(); c.globalAlpha = clamp(al); c.fillStyle = col; c.beginPath();
    for (var i = 0; i < 8; i++) { var an = i * Math.PI / 4, rr = i % 2 ? s * 0.28 : s; c.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr); }
    c.closePath(); c.fill(); c.restore();
  }
  // a cape or cloak hanging from two shoulder points, its hem rippling and trailing behind the movement
  function cape(c, st, top, len, drag, col, lining) {
    var t = st.t, n = 6, edge = [], back = [], i;
    for (i = 1; i <= n; i++) {
      var k = i / n, wave = Math.sin(t * 6 - k * 4.2) * (1.5 + drag * 0.12) * k;
      back.push(P(top.x - 6 - (12 + drag) * k * k - wave * 1.6, top.y + len * k - drag * 0.45 * k * k + wave));
      edge.push(P(top.x + 2 - (drag * 0.5) * k * k - wave * 0.5, top.y + len * k * 0.96 - drag * 0.2 * k * k));
    }
    ink(c); c.beginPath(); c.moveTo(top.x + 3, top.y); back.forEach(function (p) { c.lineTo(p.x, p.y); });
    for (i = n - 1; i >= 0; i--) c.lineTo(edge[i].x, edge[i].y); c.closePath(); fs(c, col);
    c.beginPath(); c.moveTo(top.x - 2, top.y + 4); for (i = 0; i < n; i++) c.lineTo(lerp(back[i].x, edge[i].x, 0.45), lerp(back[i].y, edge[i].y, 0.45));
    c.strokeStyle = lining || shade(col); c.lineWidth = 2.6; c.stroke(); ink(c);
  }
  // a head in three-quarter profile: brow, nose, eye, chin
  function face(c, st, h, r, look) {
    var skin = st.F(st.pal.skin);
    c.save(); c.translate(h.x, h.y); c.rotate(look || 0); ink(c);
    c.beginPath(); c.moveTo(-r * 0.95, -r * 0.2); c.quadraticCurveTo(-r * 0.9, -r * 1.12, 0, -r * 1.05); c.quadraticCurveTo(r * 0.85, -r, r * 0.9, -r * 0.3);
    c.lineTo(r * 1.22, r * 0.18); c.lineTo(r * 0.84, r * 0.3); c.quadraticCurveTo(r * 0.82, r * 0.95, r * 0.2, r * 1.05); c.quadraticCurveTo(-r * 0.7, r * 0.9, -r * 0.95, -r * 0.2); c.closePath(); fs(c, skin);
    var blink = Math.sin(st.t * 1.7) > 0.985;
    c.fillStyle = Art.ink; if (blink) c.fillRect(r * 0.25, -r * 0.14, r * 0.42, 1.2); else { c.beginPath(); c.ellipse(r * 0.46, -r * 0.1, r * 0.11, r * 0.15, 0, 0, TAU); c.fill(); }
    c.beginPath(); c.moveTo(r * 0.22, -r * 0.42); c.lineTo(r * 0.76, -r * 0.34); c.lineWidth = 1.3; c.stroke();   // brow
    c.beginPath(); c.moveTo(r * 0.42, r * 0.56); c.lineTo(r * 0.74, r * 0.52); c.stroke();                        // mouth
    c.restore(); ink(c);
  }
  function boot(c, ankle, col) {
    ink(c); c.beginPath(); c.moveTo(ankle.x - 4.5, ankle.y - 4); c.lineTo(ankle.x + 3, ankle.y - 4); c.quadraticCurveTo(ankle.x + 11, ankle.y - 2, ankle.x + 10, ankle.y + 3); c.lineTo(ankle.x - 5, ankle.y + 3); c.closePath(); fs(c, col);
  }
  // a walk: each foot traces a step, the hips rise and fall
  function stride(st, rest, off, len, lift) {
    if (!st.walk) return rest;
    var ph = st.w + off; return P(rest.x + Math.cos(ph) * len, rest.y - Math.max(0, Math.sin(ph)) * lift);
  }

  // ======================================================================================
  // KING: a long sword, a heavy cape. Attack: draw back, step in, cleave. Special: rally.
  // ======================================================================================
  var KING_REST = { hx: 0, hy: -34, lean: 0.05, head: 0, fx: 9, fy: -3, bx: -9, by: -3, wx: 14, wy: -42, sw: -1.15, lx: 8, ly: -36, two: 0 };
  var KING_ATK = [[0, KING_REST],
    [0.3, { hx: -5, hy: -33, lean: -0.2, head: -0.1, wx: -4, wy: -74, sw: -2.5, two: 1, fx: 7 }, 'out'],
    [0.46, { hx: -7, hy: -32, lean: -0.28, head: -0.12, wx: -10, wy: -76, sw: -2.95, two: 1, fx: 14, fy: -9 }, 'io'],
    [0.63, { hx: 9, hy: -28, lean: 0.42, head: 0.16, wx: 30, wy: -38, sw: 0.45, two: 1, fx: 24, fy: -3, bx: -13 }, 'in'],
    [0.78, { hx: 11, hy: -27, lean: 0.5, head: 0.2, wx: 28, wy: -28, sw: 1.15, two: 1, fx: 24, bx: -13 }, 'out'],
    [1, {}, 'io']];
  var KING_RALLY = [[0, KING_REST],
    [0.18, { hy: -28, lean: 0.3, head: 0.25, wx: 20, wy: -30, sw: 0.7, two: 1 }, 'out'],
    [0.42, { hy: -38, lean: -0.18, head: -0.28, wx: 8, wy: -92, sw: -1.55, two: 0, lx: -16, ly: -74, fx: 13, bx: -13 }, 'back'],
    [0.82, { hy: -38, lean: -0.14, head: -0.24, wx: 9, wy: -91, sw: -1.5, lx: -18, ly: -70, fx: 13, bx: -13 }, 'io'],
    [1, {}, 'io']];
  function kingPose(st) {
    var p = st.sp >= 0 ? kf(st.sp, KING_RALLY) : st.a >= 0 ? kf(st.a, KING_ATK) : kf(0, KING_ATK);
    if (st.a < 0 && st.sp < 0) { p.hy += Math.sin(st.t * 2.2) * 0.8; p.wy += Math.sin(st.t * 2.2 - 0.6) * 1.2; }
    return p;
  }
  DRAW.king = function (c, st) {
    var p = st.pose || kingPose(st), F = st.F, robe = F('#6d2a86'), gold = F('#e9bb42'), fur = F('#ece6da'), steel = F('#cfd8e6'), skin = F(st.pal.skin), hose = F('#3b3252'), leather = F('#5a3a24'), mail = F('#8f97a8');
    var hip = P(p.hx, p.hy), up = -Math.PI / 2 + p.lean, chest = polar(hip, up, 26), neck = polar(hip, up, 31), headAt = polar(neck, up + p.head * 0.6, 8);
    var sF = P(chest.x + 5, chest.y + 1), sB = P(chest.x - 6, chest.y);
    var vel = st.a >= 0 ? (kingPose(st).hx - kf(Math.max(0, st.a - 0.12), KING_ATK).hx) : 0, rally = st.sp >= 0 ? bump(st.sp, 0.25, 1) : 0;
    if (rally) glow(c, p.hx, -52, 70, '255,214,90', 0.55 * rally);
    cape(c, st, P(neck.x - 3, neck.y + 2), 56, (st.walk ? 12 : 0) + vel * 1.4 + rally * 22, F('#a8243c'), F('#6e1428'));
    var wrist = P(p.wx, p.wy), tip = polar(wrist, p.sw, 50), lh = p.two > 0.5 ? polar(wrist, p.sw, -5) : P(p.lx, p.ly);
    var back = ik(sB, lh, 15, 14, 1); limb(c, sB, back[0], 8, 6.5, shade(robe, 0.3)); limb(c, back[0], back[1], 6.5, 5, shade(mail, 0.2));
    [[-4, stride(st, P(p.bx, p.by), Math.PI, 8, 6), true], [4, stride(st, P(p.fx, p.fy), 0, 8, 6), false]].forEach(function (lg) {
      var root = P(hip.x + lg[0], hip.y + 1), j = ik(root, lg[1], 17, 17, -1), col = lg[2] ? shade(hose, 0.25) : hose;
      limb(c, root, j[0], 10, 7.5, col); limb(c, j[0], j[1], 7.5, 5.5, col); limb(c, mid(j[0], j[1], 0.45), j[1], 7.6, 6.4, leather); ball(c, j[0].x, j[0].y, 3, F('#b9a24a')); boot(c, j[1], leather);
    });
    // the robe: shoulders, waist, a skirt that swings with the legs
    var waist = polar(hip, up, 7), swing = vel * 0.5 + (st.walk ? Math.sin(st.w) * 2 : 0);
    shape(c, [sB.x - 4, sB.y - 1, neck.x, neck.y - 2, sF.x + 4, sF.y - 2, sF.x + 3, chest.y + 9, waist.x + 7, waist.y, hip.x + 13 + swing, hip.y + 15, hip.x + 3, hip.y + 11, hip.x - 13 - swing, hip.y + 16, waist.x - 8, waist.y, sB.x - 3, chest.y + 9], robe);
    c.beginPath(); c.moveTo(neck.x + 3, neck.y + 3); c.lineTo(waist.x + 3, waist.y); c.lineTo(hip.x + 3, hip.y + 11); c.strokeStyle = gold; c.lineWidth = 2.6; c.stroke(); ink(c);
    limb(c, P(waist.x - 8, waist.y), P(waist.x + 8, waist.y), 4.5, 4.5, gold); ball(c, waist.x + 5, waist.y, 2.6, F('#c8354c'));
    tube(c, [P(sB.x - 6, sB.y + 3), P(neck.x, neck.y + 4), P(sF.x + 6, sF.y + 2)], 8, 8, fur);
    [-3, 3, 8].forEach(function (d) { c.fillStyle = Art.ink; c.fillRect(neck.x + d - 1, neck.y + 3, 1.6, 3); });
    // head, beard that follows, crown
    face(c, st, headAt, 8.4, p.head);
    var bw = Math.sin(st.t * 3) - vel * 0.25;
    shape(c, [headAt.x - 2, headAt.y + 3, headAt.x + 8, headAt.y + 4, headAt.x + 7 + bw, headAt.y + 14, headAt.x + 2 + bw * 1.6, headAt.y + 19, headAt.x - 2 + bw, headAt.y + 11], fur);
    c.save(); c.translate(headAt.x, headAt.y); c.rotate(p.head);
    shape(c, [-8, -6, -10, -18, -4.5, -12, 0, -21, 4.5, -12, 10, -18, 8.5, -6], gold); ink(c); circ(c, 0, -9, 1.8, F('#c8354c')); c.restore();
    // the sword, its smear, and the sword arm over everything
    if (st.a > 0.45 && st.a < 0.85) {
      var inn = [], out = [];
      for (var i = 7; i >= 0; i--) { var q = kf(Math.max(0.46, st.a - i * 0.022), KING_ATK), w = P(q.wx, q.wy); inn.push(polar(w, q.sw, 20)); out.push(polar(w, q.sw, 52)); }
      smear(c, inn, out, '255,250,225', 0.85 * (1 - win(st.a, 0.72, 0.85)));
    }
    var sw = p.sw, pom = polar(wrist, sw, -9), guard = polar(wrist, sw, 5);
    limb(c, pom, guard, 3.6, 3.6, leather); ball(c, pom.x, pom.y, 2.6, gold);
    shape(c, [guard.x - Math.sin(sw) * 3.4, guard.y + Math.cos(sw) * 3.4, tip.x - Math.cos(sw) * 8 - Math.sin(sw) * 2.6, tip.y - Math.sin(sw) * 8 + Math.cos(sw) * 2.6, tip.x, tip.y, tip.x - Math.cos(sw) * 8 + Math.sin(sw) * 2.6, tip.y - Math.sin(sw) * 8 - Math.cos(sw) * 2.6, guard.x + Math.sin(sw) * 3.4, guard.y - Math.cos(sw) * 3.4], steel);
    c.beginPath(); c.moveTo(guard.x, guard.y); c.lineTo(tip.x - Math.cos(sw) * 6, tip.y - Math.sin(sw) * 6); c.strokeStyle = '#ffffff'; c.lineWidth = 1.2; c.stroke(); ink(c);
    limb(c, polar(guard, sw + Math.PI / 2, 8), polar(guard, sw - Math.PI / 2, 8), 3.6, 3.6, gold);
    var arm = ik(sF, wrist, 15, 14, 1); limb(c, sF, arm[0], 9, 7, robe); limb(c, arm[0], arm[1], 7, 5.4, mail); ball(c, arm[0].x, arm[0].y, 3.2, gold); ball(c, sF.x, sF.y, 5.4, gold); ball(c, arm[1].x, arm[1].y, 3.6, skin);
    if (p.two > 0.5) ball(c, lh.x, lh.y, 3.4, skin);
    if (st.a >= 0) { burst(c, 52, -16, win(st.a, 0.61, 0.9), 20); debris(c, 50, -2, win(st.a, 0.63, 1), 9, 34, F('#b8a17a'), 2.6); dust(c, 24, win(st.a, 0.6, 1), 30); }
    if (rally) {
      var s = st.sp;
      burst(c, tip.x, tip.y, win(s, 0.38, 0.75), 26, '#ffe58a');
      ringOut(c, hip.x, 0, win(s, 0.4, 0.9), 78, '255,204,60', 8); ringOut(c, hip.x, 0, win(s, 0.56, 1), 78, '255,236,150', 6);
      for (var j = 0; j < 14; j++) { var k = (s * 2.2 + rnd(j)) % 1; sparkle(c, -50 + rnd(j + 3) * 100, -8 - k * 80, 3.4, '#ffe27a', rally * (1 - k)); }
    }
  };

  // ======================================================================================
  // MUSHROOM QUEEN. Attack: a full overarm throw. Special: a two-handed sledgehammer smash.
  // ======================================================================================
  var Q_REST = { hx: 0, hy: -36, lean: 0.03, head: 0, fx: 9, fy: -3, bx: -10, by: -3, wx: -2, wy: -50, ham: -2.45, lx: 14, ly: -44, two: 0, hop: 0 };
  var Q_THROW = [[0, Q_REST],
    [0.3, { hx: -6, hy: -34, lean: -0.22, head: -0.08, lx: -22, ly: -66, fx: 6 }, 'out'],
    [0.46, { hx: -7, hy: -33, lean: -0.3, lx: -20, ly: -76, fx: 14, fy: -11 }, 'io'],
    [0.62, { hx: 8, hy: -33, lean: 0.28, head: 0.08, lx: 26, ly: -66, fx: 22, bx: -12 }, 'in'],
    [0.78, { hx: 10, hy: -31, lean: 0.42, head: 0.14, lx: 22, ly: -34, fx: 22, bx: -13, by: -7 }, 'out'],
    [1, {}, 'io']];
  // the hammer: heave it off the shoulder, rise onto the toes, hop, and drive it into the ground
  var Q_SMASH = [[0, { hx: 0, hy: -36, lean: 0.03, head: 0, fx: 9, fy: -3, bx: -10, by: -3, wx: -2, wy: -50, ham: -2.45, lx: 6, ly: -46, two: 1, hop: 0 }],
    [0.22, { hy: -28, lean: 0.24, head: 0.12, wx: 8, wy: -36, ham: -3.0, fx: 13, bx: -13 }, 'out'],
    [0.55, { hx: -6, hy: -41, lean: -0.34, head: -0.22, wx: -6, wy: -90, ham: -2.55, fx: 11, bx: -12 }, 'out'],
    [0.7, { hx: -5, hy: -43, lean: -0.38, head: -0.2, wx: -8, wy: -92, ham: -2.85, fx: 16, fy: -14, hop: 9 }, 'io'],
    [1, { hx: 11, hy: -24, lean: 0.55, head: 0.22, wx: 32, wy: -30, ham: 0.56, fx: 26, bx: -16, by: -3, hop: 0 }, 'in']];
  var Q_UP = [[0, Q_SMASH[4][1]], [0.3, { hy: -26, lean: 0.5 }, 'out'], [1, { hx: 0, hy: -36, lean: 0.03, head: 0, fx: 9, bx: -10, wx: -2, wy: -50, ham: -2.45, two: 0 }, 'io']];
  function queenPose(st) {
    if (st.smash >= 0) return kf(st.smash, Q_SMASH);
    if (st.sp >= 0) return kf(st.sp, Q_UP);
    var p = kf(st.a >= 0 ? st.a : 0, Q_THROW);
    if (st.a < 0) { p.hy += Math.sin(st.t * 2) * 0.9; p.lx += Math.sin(st.t * 2) * 1; p.ly += Math.sin(st.t * 2 - 1) * 1.6; }
    return p;
  }
  function shroom(c, F, x, y, s, rot) {
    c.save(); c.translate(x, y); c.rotate(rot || 0); c.scale(s, s); ink(c, 1.4 / s * 1.3);
    c.beginPath(); c.moveTo(-3, 1); c.quadraticCurveTo(-4, 10, -2, 11); c.lineTo(3, 11); c.quadraticCurveTo(4, 8, 3, 1); c.closePath(); fs(c, F('#f1e6cc'));
    c.beginPath(); c.moveTo(-10, 2); c.quadraticCurveTo(-9, -10, 0, -10); c.quadraticCurveTo(10, -10, 11, 2); c.quadraticCurveTo(0, 5, -10, 2); c.closePath(); fs(c, F('#c93a34'));
    c.fillStyle = '#fff'; [[-4, -4, 2], [3, -6, 1.6], [6, -1, 1.4]].forEach(function (d) { c.beginPath(); c.arc(d[0], d[1], d[2], 0, TAU); c.fill(); }); c.restore(); ink(c);
  }
  DRAW.queen = function (c, st) {
    var p = st.pose || queenPose(st), F = st.F, gown = F('#b06a96'), under = F('#e8d9c4'), gold = F('#d3a640'), skin = F(st.pal.skin), hose = F('#41477a'), leather = F('#5a3a24'), wood = F('#7a4e28'), red = F('#b9322e'), cream = F('#efe3c8');
    c.save(); c.translate(0, -p.hop);
    var hip = P(p.hx, p.hy), up = -Math.PI / 2 + p.lean, chest = polar(hip, up, 27), neck = polar(hip, up, 32), headAt = polar(neck, up + p.head * 0.5, 8.5);
    var sF = P(chest.x + 4, chest.y + 2), sB = P(chest.x - 6, chest.y + 1), swinging = st.smash >= 0 || (st.sp >= 0 && st.sp < 0.7) || (!!st.pose && p.two > 0.5);
    var drag = (st.walk ? 10 : 0) + (st.smash >= 0 ? 16 * win(st.smash, 0.7, 1) : 0) + (st.a >= 0 ? 12 * bump(st.a, 0.45, 1) : 0);
    cape(c, st, P(neck.x - 4, neck.y + 3), 54, drag, F('#5f7a3a'), F('#40542a'));
    var wrist = P(p.wx, p.wy), headC = polar(wrist, p.ham, 36);
    var two = swinging, lhand = two ? polar(wrist, p.ham, 11) : P(p.lx, p.ly);
    var la = ik(sB, lhand, 15, 14, two ? 1 : 1); limb(c, sB, la[0], 8, 6, shade(gown, 0.25)); limb(c, la[0], la[1], 6, 4.6, shade(skin, 0.15));
    [[-4, stride(st, P(p.bx, p.by), Math.PI, 8, 6), true], [4, stride(st, P(p.fx, p.fy), 0, 8, 6), false]].forEach(function (lg) {
      var root = P(hip.x + lg[0], hip.y + 2), j = ik(root, lg[1], 18, 18, -1), col = lg[2] ? shade(hose, 0.25) : hose;
      limb(c, root, j[0], 10, 7, col); limb(c, j[0], j[1], 7, 5, col); limb(c, mid(j[0], j[1], 0.4), j[1], 7.4, 6, leather); ball(c, j[0].x, j[0].y, 2.8, gold); boot(c, j[1], leather);
    });
    // bodice and a split skirt whose panels swing on their own
    var waist = polar(hip, up, 8), sway = (st.walk ? Math.sin(st.w) * 3 : 0) - drag * 0.35, fk = stride(st, P(p.fx, p.fy), 0, 8, 6);
    shape(c, [waist.x - 8, waist.y - 2, waist.x + 2, waist.y + 2, hip.x - 2 + sway, hip.y + 24, hip.x - 17 + sway * 1.5, hip.y + 21], shade(gown, 0.12));
    shape(c, [waist.x - 2, waist.y - 2, waist.x + 8, waist.y - 1, lerp(hip.x, fk.x, 0.65) + 8, hip.y + 19, lerp(hip.x, fk.x, 0.45) - 1, hip.y + 22], gown);
    shape(c, [sB.x - 2, sB.y - 2, neck.x, neck.y - 1, sF.x + 4, sF.y - 2, sF.x + 4, sF.y + 9, waist.x + 7, waist.y, waist.x - 8, waist.y, sB.x - 1, sB.y + 10], gown);
    shape(c, [neck.x - 2, neck.y + 1, neck.x + 6, neck.y + 1, waist.x + 4, waist.y - 1, waist.x, waist.y - 1], under);
    limb(c, P(waist.x - 8, waist.y), P(waist.x + 8, waist.y), 4.5, 4.5, gold); ball(c, waist.x + 4, waist.y, 2.8, F('#4f9a5a'));
    // head: hair that streams behind, the mushroom cap that bounces a beat late
    var lag = st.smash >= 0 ? (st.smash - queenLag(st)) : 0;
    var hw = Math.sin(st.t * 5) * 1.5;
    tube(c, [P(headAt.x - 4, headAt.y - 3), P(headAt.x - 11 - drag * 0.3, headAt.y + 5 + hw), P(headAt.x - 13 - drag * 0.7, headAt.y + 15 - drag * 0.3 - hw), P(headAt.x - 12 - drag, headAt.y + 24 - drag * 0.7 + hw)], 11, 2, F('#8a4a2a'));
    face(c, st, headAt, 8.6, p.head);
    var bounce = st.a >= 0 ? bump(st.a, 0.6, 0.95) * 0.16 : st.sp >= 0 ? Math.sin(st.sp * 18) * 0.14 * (1 - st.sp) : Math.sin(st.t * 2) * 0.02;
    c.save(); c.translate(headAt.x - 1, headAt.y - 7); c.rotate(p.head * 0.8 - bounce - lag * 0.2); ink(c);
    c.beginPath(); c.moveTo(-17, 1); c.bezierCurveTo(-16, -17 - bounce * 20, 14, -20 - bounce * 20, 18, 0); c.quadraticCurveTo(1, -5, -17, 1); c.closePath(); fs(c, red);
    c.beginPath(); c.moveTo(-12, -6); c.quadraticCurveTo(-4, -15, 7, -12); c.strokeStyle = light(red, 0.3); c.lineWidth = 2.4; c.stroke(); ink(c);
    c.fillStyle = cream; [[-9, -5, 2.6], [2, -10, 3], [11, -4, 2]].forEach(function (d) { c.beginPath(); c.arc(d[0], d[1], d[2], 0, TAU); c.fill(); });
    shape(c, [-6, -13, -7, -20, -3, -16, 0, -22, 3, -16, 7, -20, 6, -13], gold); c.restore();
    // the sledgehammer and the hammer arm
    if (st.smash > 0.7) {
      var inn = [], out = [];
      for (var i = 7; i >= 0; i--) { var q = kf(Math.max(0.7, st.smash - i * 0.035), Q_SMASH), w = P(q.wx, q.wy); inn.push(polar(w, q.ham, 24)); out.push(polar(w, q.ham, 47)); }
      smear(c, inn, out, '255,170,160', 0.8);
    }
    var butt = polar(wrist, p.ham, -6);
    limb(c, butt, headC, 4.2, 4.2, wood); ball(c, butt.x, butt.y, 2.8, gold);
    c.save(); c.translate(headC.x, headC.y); c.rotate(p.ham); c.scale(p.hs || 1, p.hs || 1); ink(c);
    c.beginPath(); c.moveTo(-7, -15); c.quadraticCurveTo(0, -18, 8, -15); c.quadraticCurveTo(14, 0, 8, 15); c.quadraticCurveTo(0, 18, -7, 15); c.quadraticCurveTo(-10, 0, -7, -15); c.closePath(); fs(c, red);
    c.fillStyle = cream; [[0, -9, 2.8], [5, 4, 3], [-3, 9, 2], [-2, -1, 1.8]].forEach(function (d) { c.beginPath(); c.arc(d[0], d[1], d[2], 0, TAU); c.fill(); });
    limb(c, P(-8, -5), P(-8, 5), 4, 4, gold); c.restore();
    var ra = ik(sF, wrist, 15, 14, 1); limb(c, sF, ra[0], 9, 6.6, gown); limb(c, ra[0], ra[1], 6.6, 4.8, skin); ball(c, sF.x, sF.y, 5, gold); ball(c, ra[0].x, ra[0].y, 3, skin); ball(c, ra[1].x, ra[1].y, 3.5, skin);
    if (two) ball(c, la[1].x, la[1].y, 3.5, skin);
    // the mushroom in her free hand, until it leaves at the top of the throw
    else if (st.smash < 0 && !(st.a > 0.6 && st.a < 0.9)) shroom(c, F, la[1].x + 1, la[1].y - 6, 0.75, -0.2);
    c.restore();
    if (st.a > 0.6 && st.a < 0.9) { var k = win(st.a, 0.6, 0.9); for (var m = 0; m < 3; m++) sparkle(c, 30 + k * 26 - m * 8, -68 + m * 3, 4 - m, '#ffd9d0', 1 - k); }
    var land = st.smash > 0.985 ? 0.02 : st.sp >= 0 ? st.sp : -1;
    if (land >= 0) {
      var ix = 62;
      burst(c, ix, -8, win(land, 0, 0.5) + 0.01, 46, '#fff2b0');
      ringOut(c, ix, 0, win(land, 0, 0.75) + 0.02, 74, '190,110,255', 10); ringOut(c, ix, 0, win(land, 0.12, 1), 92, '255,255,255', 6);
      debris(c, ix, -2, win(land, 0, 1) + 0.03, 16, 62, F('#9a8058'), 4.2); dust(c, ix, win(land, 0, 1) + 0.02, 62);
      for (var s = 0; s < 7; s++) shroom(c, F, ix + (s - 3) * 18 * EASE.out(win(land, 0, 0.6)), -6 - Math.sin(clamp(land * 1.3) * Math.PI) * (16 + 20 * rnd(s)), 0.55 * (1 - win(land, 0.6, 1)), land * 8 + s);
      c.save(); c.strokeStyle = Art.ink; c.lineWidth = 2; c.globalAlpha = 1 - win(land, 0.6, 1);
      [-1, -0.45, 0.4, 1].forEach(function (d, i) { c.beginPath(); c.moveTo(ix, 0); c.lineTo(ix + d * 24, 2 + (i % 2) * 3); c.lineTo(ix + d * 44, -1 + (i % 3) * 2); c.stroke(); }); c.restore(); ink(c);
    }
  };
  function queenLag(st) { return Math.max(0, st.smash - 0.1); }

  // ======================================================================================
  // DRAGON: jointed wings, a whipping tail, an S-curved neck. Attack: inhale and breathe. Special: chomp.
  // ======================================================================================
  var D_REST = { nx: 36, ny: -74, cx: 34, cy: -44, tilt: 0.04, jaw: 0.1, body: 0, rot: 0 };
  var D_BREATH = [[0, D_REST],
    [0.35, { nx: 10, ny: -92, cx: 40, cy: -66, tilt: -0.5, jaw: 0.15, body: -6, rot: -0.14 }, 'out'],
    [0.5, { nx: 7, ny: -94, cx: 40, cy: -70, tilt: -0.55, jaw: 0.3, body: -8, rot: -0.17 }, 'io'],
    [0.63, { nx: 56, ny: -60, cx: 24, cy: -62, tilt: 0.18, jaw: 0.95, body: 7, rot: 0.1 }, 'in'],
    [0.9, { nx: 54, ny: -57, cx: 24, cy: -58, tilt: 0.22, jaw: 0.85, body: 5, rot: 0.08 }, 'io'],
    [1, {}, 'io']];
  var D_CHOMP = [[0, D_REST],
    [0.25, { nx: 2, ny: -96, cx: 38, cy: -76, tilt: -0.45, jaw: 0.75, body: -12, rot: -0.22 }, 'out'],
    [0.4, { nx: 84, ny: -30, cx: 46, cy: -78, tilt: 0.5, jaw: 1.05, body: 18, rot: 0.2 }, 'in'],
    [0.45, { nx: 86, ny: -27, cx: 46, cy: -76, tilt: 0.52, jaw: 0, body: 19, rot: 0.2 }, 'in'],
    [0.62, { nx: 34, ny: -92, cx: 52, cy: -50, tilt: -0.75, jaw: 0.05, body: -2, rot: -0.08 }, 'io'],
    [0.78, { nx: 40, ny: -88, cx: 50, cy: -48, tilt: -0.55, jaw: 0.35 }, 'io'],
    [1, {}, 'io']];
  function wing(c, st, root, flap, col, mem) {                 // shoulder, elbow, wrist, three fingers and the skin between
    var a1 = -2.05 - flap * 0.75, el = polar(root, a1, 30), wr = polar(el, a1 - 0.55 + flap * 0.5 + Math.sin(st.t * 6.5 - 1.1) * 0.25, 30);
    var tips = [polar(wr, a1 - 0.35 + flap * 0.55, 34), polar(wr, a1 - 1.15 + flap * 0.35, 33), polar(wr, a1 - 1.95 + flap * 0.2, 28)];
    ink(c); c.beginPath(); c.moveTo(root.x, root.y); c.lineTo(el.x, el.y); c.lineTo(wr.x, wr.y); c.lineTo(tips[0].x, tips[0].y);
    for (var i = 1; i < 3; i++) { var m = mid(tips[i - 1], tips[i], 0.5), q = mid(m, wr, 0.32); c.quadraticCurveTo(q.x, q.y, tips[i].x, tips[i].y); }
    var tail = P(root.x - 22, root.y + 8), m2 = mid(tips[2], tail, 0.5); c.quadraticCurveTo(m2.x + 6, m2.y - 4, tail.x, tail.y); c.closePath(); fs(c, mem);
    tips.forEach(function (t) { limb(c, wr, t, 3.4, 1.2, col); });
    limb(c, root, el, 9, 6, col); limb(c, el, wr, 6, 4.5, col); ball(c, el.x, el.y, 3, col);
    shape(c, [wr.x - 2, wr.y, wr.x + 3, wr.y - 10, wr.x + 5, wr.y - 1], st.F('#efe6d0'));
  }
  function dragonHead(c, st, at, tilt, jaw, G, G2) {
    var F = st.F, horn = F('#e8dcc0');
    c.save(); c.translate(at.x, at.y); c.rotate(tilt); c.scale(st.hs || 1, st.hs || 1);
    limb(c, P(-4, -7), P(-20, -19), 5, 1, horn); limb(c, P(2, -9), P(-10, -25), 4.5, 1, horn);
    c.save(); c.rotate(jaw * 0.62);                       // the lower jaw hinges open
    shape(c, [-8, 1, 6, 3, 26, 3, 24, 7, 6, 10, -6, 8], G2);
    for (var i = 0; i < 4; i++) shape(c, [8 + i * 4.5, 3, 10 + i * 4.5, -1, 12 + i * 4.5, 3], '#fff');
    c.restore();
    if (jaw > 0.25) glow(c, 8, 4, 14, '255,150,40', jaw);
    c.save(); c.rotate(-jaw * 0.24);
    shape(c, [-11, -3, -6, -10, 4, -11, 12, -6, 26, -5, 30, -1, 27, 3, 6, 3, -6, 5], G);
    for (var j = 0; j < 5; j++) shape(c, [8 + j * 4, 3, 10 + j * 4, 7.5, 12 + j * 4, 3], '#fff');
    ink(c); circ(c, 2, -5, 3.4, F('#ffd73a')); c.fillStyle = Art.ink; c.fillRect(2.6, -7.6, 1.5, 5.4);
    c.beginPath(); c.moveTo(-3, -9.5); c.lineTo(8, -7); c.lineWidth = 2.2; c.stroke(); ink(c); circ(c, 25, -2.6, 1.2, Art.ink);
    c.restore(); c.restore(); ink(c);
  }
  DRAW.dragon = function (c, st) {
    var chomp = st.sp >= 0, p = st.pose || (chomp ? kf(st.sp, D_CHOMP) : kf(st.a >= 0 ? st.a : 0, D_BREATH)), F = st.F;
    var G = F('#2f7d4a'), G2 = F('#b7cf7a'), mem = F('#a8402f'), far = F('#7a2b25');
    var flap = Math.sin(st.t * 6.5), lift = -flap * 3.5 + Math.sin(st.t * 2) * 1.5;
    if (st.a < 0 && !chomp) { p.nx += Math.sin(st.t * 2.2) * 2; p.ny += Math.sin(st.t * 2.2 - 0.8) * 2.5; }
    var bx = p.body, by = -42 + lift;
    if (chomp && st.sp > 0.45) glow(c, bx, by, 72, '255,120,30', 0.5 * win(st.sp, 0.55, 0.75));
    if (chomp) c.translate(Math.max(0, (st.spx || 0) - 100) * bump(st.sp, 0.2, 0.75), 16 * bump(st.sp, 0.2, 0.75));   // it swoops out to its prey and back
    c.save(); c.translate(bx, by); c.rotate(p.rot); c.translate(-bx, -by);
    wing(c, st, P(bx - 2, by - 10), Math.sin(st.t * 6.5 - 0.5), shade(G, 0.3), far);
    var tail = [P(bx - 22, by)], i;
    for (i = 1; i <= 7; i++) tail.push(P(bx - 22 - i * 10.5, by + Math.sin(st.t * 4.2 - i * 0.75) * (2 + i * 1.5) + i * i * 0.35 - p.body * i * 0.12 - i * 2));
    tube(c, tail, 19, 3, G);
    var tp = tail[7], tq = tail[6], ta = Math.atan2(tp.y - tq.y, tp.x - tq.x);
    c.save(); c.translate(tp.x, tp.y); c.rotate(ta); shape(c, [-2, 0, 6, -8, 17, 0, 6, 8], mem); c.restore();
    var leg = function (root, fwd, col) {
      var foot = P(root.x + fwd + Math.sin(st.t * 3 + fwd) * 2 + (chomp ? 8 * bump(st.sp, 0.2, 0.6) : 0), root.y + 24 + Math.cos(st.t * 3 + fwd) * 1.5), j = ik(root, foot, 15, 15, fwd > 0 ? 1 : -1);
      limb(c, root, j[0], 14, 8, col); limb(c, j[0], j[1], 8, 5, col);
      [-0.1, 0.5, 1.1].forEach(function (an) { var t = polar(j[1], an, 8); limb(c, j[1], t, 3.4, 1.4, col); limb(c, t, polar(t, an + 0.7, 3.4), 1.6, 0.6, F('#efe6d0')); });
    };
    leg(P(bx - 10, by + 4), -2, shade(G, 0.3)); leg(P(bx + 18, by + 4), 4, shade(G, 0.3));
    // chest and hips; the chest swells on the inhale
    var breathe = st.a >= 0 && !chomp ? bump(st.a, 0.05, 0.66) * 4 : Math.sin(st.t * 2.2) * 0.8;
    ink(c); blobPath(c, [P(bx - 28, by - 4), P(bx - 12, by - 17), P(bx + 12, by - 19 - breathe), P(bx + 30, by - 6), P(bx + 22, by + 13 + breathe), P(bx - 4, by + 15), P(bx - 24, by + 8)]); fs(c, G);
    c.beginPath(); c.moveTo(bx + 29, by - 4); c.quadraticCurveTo(bx + 16, by + 18 + breathe, bx - 18, by + 10); c.quadraticCurveTo(bx + 6, by + 6, bx + 29, by - 4); c.closePath(); fs(c, G2);
    for (i = 0; i < 5; i++) { var rx = bx - 14 + i * 7; c.beginPath(); c.moveTo(rx, by + 11 - i); c.quadraticCurveTo(rx + 3, by + 7 - i, rx + 3, by + 3 - i); c.lineWidth = 1.2; c.stroke(); }
    leg(P(bx - 16, by + 6), -5, G); leg(P(bx + 12, by + 7), 6, G);
    // neck: a curve from chest to skull
    var n0 = P(bx + 20, by - 9), n3 = P(p.nx, p.ny + lift), n1 = P(p.cx, p.cy + lift), neck = [];
    for (i = 0; i <= 8; i++) { var t = i / 8; neck.push(mid(mid(n0, n1, t), mid(n1, n3, t), t)); }
    for (i = 1; i < 8; i += 1) { var a = neck[i - 1], b = neck[i + 1], an = Math.atan2(b.y - a.y, b.x - a.x) - Math.PI / 2, w = lerp(10, 6, i / 8); var o = polar(neck[i], an, w); shape(c, [o.x - 3, o.y + 1, o.x + Math.cos(an) * 8 - 3, o.y + Math.sin(an) * 8, o.x + 4, o.y], mem); }
    tube(c, neck, 21, 12, G);
    c.beginPath(); c.moveTo(neck[0].x + 6, neck[0].y + 4); for (i = 1; i < 8; i++) c.lineTo(neck[i].x + 4, neck[i].y + 3); c.strokeStyle = G2; c.lineWidth = 4; c.stroke(); ink(c);
    if (chomp && st.sp > 0.6 && st.sp < 0.9) { var g = 1 - win(st.sp, 0.6, 0.9), q = neck[Math.max(0, Math.min(8, Math.round(g * 8)))]; ink(c); circ(c, q.x, q.y, 11, G); }   // the meal going down
    for (i = 0; i < 4; i++) shape(c, [bx - 20 + i * 9, by - 15 - i, bx - 18 + i * 9, by - 27 - i, bx - 11 + i * 9, by - 17 - i], mem);
    dragonHead(c, st, n3, p.tilt, p.jaw, G, G2);
    wing(c, st, P(bx + 6, by - 12), flap, G, mem);
    // the breath: a churning stream of fire and smoke from the open mouth
    var mouth = polar(n3, p.tilt + p.jaw * 0.2, 27);
    if (!chomp && st.a > 0.55) {
      var on = win(st.a, 0.55, 0.68), off = 1 - win(st.a, 0.9, 1), reach = Math.max(70, st.range * 0.55);
      glow(c, mouth.x + 20, mouth.y + 6, 44, '255,150,40', 0.7 * on * off);
      for (i = 0; i < 46; i++) {
        var k = (rnd(i) + st.t * 2.6) % 1; if (k > on) continue;
        var spread = (rnd(i + 50) - 0.5) * (6 + 34 * k), fx = mouth.x + k * reach, fy = mouth.y + k * k * 24 + spread * 0.7 + Math.sin(st.t * 22 + i) * 2;
        c.globalAlpha = off * (1 - k * k * 0.85);
        c.fillStyle = k < 0.2 ? '#fff7c2' : k < 0.45 ? '#ffc43a' : k < 0.75 ? '#f46a1f' : '#6b4a46';
        c.beginPath(); c.arc(fx, fy, 2.5 + 8.5 * Math.sin(Math.min(1, k * 1.15) * Math.PI * 0.8), 0, TAU); c.fill();
      }
      c.globalAlpha = 1;
    }
    if (chomp) { burst(c, mouth.x - 6, mouth.y, win(st.sp, 0.44, 0.7), 30, '#ffffff'); debris(c, mouth.x - 6, mouth.y, win(st.sp, 0.45, 0.85), 10, 36, F('#c8542f'), 3.4); }
    c.restore();
  };

  // ======================================================================================
  // GOLEM: boulders held together by a glowing core. Attack: a haymaker. Special: a two-fisted quake.
  // ======================================================================================
  var G_REST = { hx: 0, hy: -36, lean: 0.06, fx: 16, fy: -4, bx: -17, by: -4, rx: 34, ry: -30, lx: -28, ly: -30 };
  var G_PUNCH = [[0, G_REST],
    [0.34, { hx: -7, hy: -34, lean: -0.22, rx: -22, ry: -92, lx: 26, ly: -52 }, 'out'],
    [0.48, { hx: -9, hy: -33, lean: -0.28, rx: -30, ry: -86, lx: 28, ly: -54, fx: 24, fy: -12 }, 'io'],
    [0.64, { hx: 12, hy: -28, lean: 0.48, rx: 58, ry: -16, lx: -32, ly: -48, fx: 30, fy: -4, bx: -20 }, 'in'],
    [0.8, { hx: 13, hy: -27, lean: 0.52, rx: 56, ry: -12, lx: -30, ly: -44, fx: 30, bx: -20 }, 'out'],
    [1, {}, 'io']];
  var G_QUAKE = [[0, G_REST],
    [0.14, { hy: -26, lean: 0.3, rx: 36, ry: -18, lx: -30, ly: -18 }, 'out'],
    [0.36, { hy: -46, lean: -0.22, rx: 14, ry: -128, lx: -10, ly: -124, fx: 14, fy: -16, bx: -16, by: -14 }, 'out'],
    [0.48, { hy: -48, lean: -0.26, rx: 4, ry: -130, lx: -20, ly: -122, fx: 14, fy: -20, bx: -16, by: -18 }, 'io'],
    [0.58, { hy: -21, lean: 0.62, rx: 50, ry: -8, lx: 30, ly: -8, fx: 25, bx: -24 }, 'in'],
    [0.76, { hy: -23, lean: 0.56, rx: 49, ry: -9, lx: 29, ly: -9, fx: 25, bx: -24 }, 'out'],
    [1, {}, 'io']];
  function rock(c, st, x, y, rx, ry, rot, col, seed) {
    var pts = [], i, n = 8; for (i = 0; i < n; i++) { var an = i * TAU / n, k = 0.86 + 0.24 * rnd(seed * 13 + i); pts.push(P(Math.cos(an) * rx * k, Math.sin(an) * ry * k)); }
    c.save(); c.translate(x, y); c.rotate(rot || 0); ink(c);
    c.beginPath(); pts.forEach(function (p, j) { if (j) c.lineTo(p.x, p.y); else c.moveTo(p.x, p.y); }); c.closePath(); fs(c, col);
    c.beginPath(); c.moveTo(pts[0].x, pts[0].y); c.lineTo(pts[1].x, pts[1].y); c.lineTo(pts[2].x, pts[2].y); c.lineTo(pts[3].x, pts[3].y); c.lineTo(pts[3].x * 0.4, pts[3].y * 0.35); c.lineTo(pts[0].x * 0.5, pts[0].y * 0.35); c.closePath(); c.fillStyle = shade(col, 0.25); c.fill();
    c.beginPath(); c.moveTo(pts[5].x * 0.82, pts[5].y * 0.82); c.lineTo(pts[6].x * 0.85, pts[6].y * 0.85); c.lineTo(pts[7].x * 0.8, pts[7].y * 0.8); c.strokeStyle = light(col, 0.3); c.lineWidth = 2; c.stroke(); c.restore(); ink(c);
  }
  DRAW.golem = function (c, st) {
    var quake = st.sp >= 0, p = st.pose || (quake ? kf(st.sp, G_QUAKE) : kf(st.a >= 0 ? st.a : 0, G_PUNCH)), F = st.F;
    var stone = F('#868b93'), dk = F('#656a74'), moss = F('#5f8f3c'), core = 0.55 + 0.45 * Math.sin(st.t * 3);
    var heat = quake ? bump(st.sp, 0.1, 0.9) : st.a >= 0 ? bump(st.a, 0.2, 0.85) * 0.5 : 0;
    if (st.a < 0 && !quake) { p.hy += Math.sin(st.t * 1.6) * 1.4; p.ry += Math.sin(st.t * 1.6 - 0.8) * 2; p.ly += Math.sin(st.t * 1.6 - 0.8) * 2; }
    var hip = P(p.hx, p.hy), up = -Math.PI / 2 + p.lean, chest = polar(hip, up, 30), head = polar(hip, up + 0.04, 56);
    var sF = P(chest.x + 14, chest.y - 4), sB = P(chest.x - 17, chest.y - 5);
    var shake = quake && st.sp > 0.58 && st.sp < 0.74 ? Math.sin(st.sp * 180) * 2 : 0;
    c.save(); c.translate(shake, 0);
    var armr = function (sh, hand, col, seed) {
      var j = ik(sh, hand, 30, 30, 1), elbow = j[0], fist = j[1];
      if (heat > 0.05) { c.beginPath(); c.moveTo(sh.x, sh.y); c.lineTo(elbow.x, elbow.y); c.lineTo(fist.x, fist.y); c.strokeStyle = 'rgba(255,160,40,' + heat + ')'; c.lineWidth = 5; c.stroke(); ink(c); }
      var a1 = Math.atan2(elbow.y - sh.y, elbow.x - sh.x), a2 = Math.atan2(fist.y - elbow.y, fist.x - elbow.x), m1 = mid(sh, elbow, 0.56), m2 = mid(elbow, fist, 0.45);
      rock(c, st, m1.x, m1.y, 14, 9.5, a1, col, seed); rock(c, st, m2.x, m2.y, 15, 11, a2, col, seed + 1); ball(c, elbow.x, elbow.y, 5.5, shade(col, 0.2));
      var big = seed === 9 ? (p.fs || 1) : 1; rock(c, st, fist.x, fist.y, 17 * big, 15.5 * big, a2, col, seed + 2);
      for (var k = -1; k <= 1; k++) { var t = polar(polar(fist, a2, 9), a2 + Math.PI / 2, k * 7); rock(c, st, t.x, t.y, 5, 4, a2, shade(col, 0.1), seed + 4 + k); }
      rock(c, st, sh.x, sh.y, 15, 13, a1 * 0.3, col, seed + 8);
      return fist;
    };
    var backFist = armr(sB, P(p.lx, p.ly), dk, 3);
    [[-9, stride(st, P(p.bx, p.by), Math.PI, 7, 7), dk, 20], [9, stride(st, P(p.fx, p.fy), 0, 7, 7), stone, 31]].forEach(function (lg) {
      var root = P(hip.x + lg[0], hip.y), j = ik(root, lg[1], 19, 19, -1), m1 = mid(root, j[0], 0.5), m2 = mid(j[0], j[1], 0.5);
      rock(c, st, m1.x, m1.y, 13, 10, Math.atan2(j[0].y - root.y, j[0].x - root.x), lg[2], lg[3]); rock(c, st, m2.x, m2.y, 13, 9, Math.atan2(j[1].y - j[0].y, j[1].x - j[0].x), lg[2], lg[3] + 1);
      ball(c, j[0].x, j[0].y, 5, shade(lg[2], 0.2)); rock(c, st, j[1].x + 4, j[1].y, 14, 7, 0, lg[2], lg[3] + 2);
    });
    glow(c, chest.x, chest.y + 6, 34, '255,140,30', 0.5 * core + heat);
    rock(c, st, hip.x, hip.y - 3, 19, 12, p.lean, dk, 40);
    rock(c, st, chest.x - 1, chest.y, 31, 25, p.lean, stone, 41);
    ink(c); circ(c, chest.x + 7, chest.y + 3, 6.5, F('#ffb02e')); circ(c, chest.x + 7, chest.y + 3, 3, '#fff3c0');
    c.beginPath(); c.moveTo(chest.x + 2, chest.y - 1); c.lineTo(chest.x - 8, chest.y - 9); c.lineTo(chest.x - 14, chest.y - 4); c.moveTo(chest.x + 6, chest.y + 9); c.lineTo(chest.x + 1, chest.y + 19); c.moveTo(chest.x + 13, chest.y + 1); c.lineTo(chest.x + 22, chest.y - 5);
    c.strokeStyle = 'rgba(255,' + Math.round(150 + 80 * heat) + ',50,' + (0.6 + 0.4 * core) + ')'; c.lineWidth = 2.2; c.stroke(); ink(c);
    var look = head.y + Math.sin(st.t * 1.6 - 1.4) * 1.2;
    rock(c, st, head.x + 4, look, 14, 12, p.lean * 0.5, stone, 50);
    rock(c, st, head.x + 7, look - 6, 15, 4.5, p.lean * 0.5 + 0.08, dk, 51);
    glow(c, head.x + 11, look, 12, '255,170,40', 0.5 + heat * 0.5); c.fillStyle = '#ffd25a'; c.fillRect(head.x + 4, look - 2, 5, 3); c.fillRect(head.x + 12, look - 2, 4, 3);
    rock(c, st, sB.x + 2, sB.y - 11, 11, 4, -0.3, moss, 60); rock(c, st, chest.x - 14, chest.y - 17, 10, 4.5, -0.4, moss, 61);
    for (var v = 0; v < 2; v++) { var vx = chest.x - 16 + v * 8, sw = Math.sin(st.t * 2.4 + v * 2) * 3; c.beginPath(); c.moveTo(vx, chest.y - 14); c.quadraticCurveTo(vx - 4 + sw, chest.y, vx - 2 + sw * 1.6, chest.y + 12 + v * 6); c.strokeStyle = moss; c.lineWidth = 2.4; c.stroke(); ink(c); }
    var fist = armr(sF, P(p.rx, p.ry), stone, 9);
    c.restore();
    if (!quake && st.a >= 0) {
      if (st.a > 0.5 && st.a < 0.75) { var inn = [], out = []; for (var i = 6; i >= 0; i--) { var q = kf(Math.max(0.48, st.a - i * 0.022), G_PUNCH), h = P(q.rx, q.ry); inn.push(P(h.x, h.y - 10)); out.push(P(h.x, h.y + 10)); } smear(c, inn, out, '225,220,205', 0.6); }
      burst(c, fist.x + 6, fist.y + 2, win(st.a, 0.62, 0.9), 30); debris(c, fist.x, -2, win(st.a, 0.64, 1), 12, 42, stone, 4.5); dust(c, fist.x, win(st.a, 0.63, 1), 44);
    }
    if (quake && st.sp > 0.57) {
      var s = st.sp, run = win(s, 0.57, 0.84), reach = Math.max(120, st.range * 1.0), j;
      burst(c, 46, -6, win(s, 0.57, 0.78), 44); ringOut(c, 40, 0, win(s, 0.58, 0.9), 96, '255,190,90', 10);
      c.beginPath(); c.moveTo(42, 1); for (j = 1; j <= 8; j++) { if (j / 8 > run) break; c.lineTo(42 + reach * j / 8, 1 + (j % 2 ? -4 : 3)); }
      c.strokeStyle = Art.ink; c.lineWidth = 3.4; c.stroke(); c.strokeStyle = 'rgba(255,150,40,' + (1 - win(s, 0.8, 1)) + ')'; c.lineWidth = 1.4; c.stroke(); ink(c);
      for (j = 0; j < 6; j++) {                                            // spikes of rock burst up one after another, travelling forward
        var at = j / 6, k = bump(s, 0.59 + at * 0.2, 0.83 + at * 0.2); if (k <= 0) continue;
        var x = 56 + at * reach, h = (18 + j * 4) * Math.min(1, k * 1.5);
        shape(c, [x - 9, 2, x - 3, -h * 0.75, x + 2, -h, x + 5, -h * 0.55, x + 10, 2], j % 2 ? stone : dk);
        debris(c, x, -2, win(s, 0.6 + at * 0.2, 0.9 + at * 0.1), 5, 26, stone, 3.4);
      }
      dust(c, 60 + run * reach * 0.6, win(s, 0.6, 1), 70);
    }
  };

  // ======================================================================================
  // shared: a four-legged body (griffin, unicorn)
  // ======================================================================================
  function beastLeg(c, root, foot, l1, l2, bend, w, col, end) {
    var j = ik(root, foot, l1, l2, bend);
    limb(c, root, j[0], w, w * 0.56, col); limb(c, j[0], j[1], w * 0.56, w * 0.4, col); ball(c, j[0].x, j[0].y, w * 0.24, col);
    end(j[1], j[0]);
  }
  function featherWing(c, st, root, flap, col, tip) {
    var a1 = -2.1 - flap * 0.7, el = polar(root, a1, 24), wr = polar(el, a1 - 0.5 + flap * 0.45 + Math.sin(st.t * 7.5 - 1) * 0.22, 26), i;
    var feather = function (p, an, len, w, fc) { var e = polar(p, an, len), m = polar(p, an, len * 0.55), l = polar(m, an - Math.PI / 2, w), r = polar(m, an + Math.PI / 2, w); ink(c, 1.2); c.beginPath(); c.moveTo(p.x, p.y); c.quadraticCurveTo(l.x, l.y, e.x, e.y); c.quadraticCurveTo(r.x, r.y, p.x, p.y); c.closePath(); fs(c, fc); ink(c); };
    for (i = 0; i < 6; i++) feather(mid(el, wr, i / 6), 2.55 + flap * 0.55 - i * 0.1, 30 + i * 2, 6, i % 2 ? tip : shade(tip, 0.08));
    for (i = 0; i < 5; i++) feather(wr, a1 - 0.2 - i * 0.36 + flap * (0.5 - i * 0.08), 42 - i * 3.5, 5.5, i % 2 ? tip : shade(tip, 0.1));
    for (i = 0; i < 4; i++) feather(mid(root, el, i / 4), 2.5 + flap * 0.4, 24, 6.5, col);
    limb(c, root, el, 10, 7, col); limb(c, el, wr, 7, 4.5, col); ball(c, el.x, el.y, 3, col);
  }

  // ======================================================================================
  // GRIFFIN. Attack: rear back and rake with both talons. Special: the dive.
  // ======================================================================================
  var GR_REST = { bx: 0, by: -46, rot: -0.04, f1x: 18, f1y: -10, f2x: 8, f2y: -12, hx: 34, hy: -74, tilt: 0.05, open: 0.08, fold: 0 };
  var GR_RAKE = [[0, GR_REST],
    [0.32, { bx: -10, by: -56, rot: -0.55, f1x: 26, f1y: -80, f2x: 16, f2y: -68, hx: 14, hy: -102, tilt: -0.35, open: 0.6 }, 'out'],
    [0.47, { bx: -12, by: -58, rot: -0.62, f1x: 20, f1y: -92, f2x: 30, f2y: -82, hx: 12, hy: -106, tilt: -0.3, open: 0.8 }, 'io'],
    [0.64, { bx: 14, by: -42, rot: 0.16, f1x: 62, f1y: -24, f2x: 44, f2y: -40, hx: 52, hy: -64, tilt: 0.3, open: 0.5 }, 'in'],
    [0.8, { bx: 15, by: -40, rot: 0.24, f1x: 44, f1y: -8, f2x: 56, f2y: -16, hx: 50, hy: -58, tilt: 0.34, open: 0.25 }, 'out'],
    [1, {}, 'io']];
  var GR_DIVE = [[0, GR_REST],
    [0.3, { bx: -30, by: -108, rot: -0.45, hx: -2, hy: -148, tilt: -0.2, f1x: -12, f1y: -86, f2x: -22, f2y: -84, open: 0.7 }, 'out'],
    [0.4, { bx: -30, by: -114, rot: 0.3, hx: 4, hy: -128, tilt: 0.55, f1x: -30, f1y: -88, f2x: -38, f2y: -92, fold: 1 }, 'io'],
    [0.56, { bx: 34, by: -40, rot: 0.55, hx: 74, hy: -36, tilt: 0.55, f1x: 72, f1y: -6, f2x: 56, f2y: -4, fold: 0.6, open: 0.9 }, 'in'],
    [0.7, { bx: 38, by: -36, rot: -0.1, hx: 70, hy: -68, tilt: -0.05, f1x: 66, f1y: -4, f2x: 48, f2y: -6, open: 0.4 }, 'out'],
    [1, {}, 'io']];
  DRAW.griffin = function (c, st) {
    var dive = st.sp >= 0, p = st.pose || (dive ? kf(st.sp, GR_DIVE) : kf(st.a >= 0 ? st.a : 0, GR_RAKE)), F = st.F;
    var lion = F('#b8843a'), far = F('#8a5f2a'), white = F('#e9e4d6'), brown = F('#7a4f2c'), beak = F('#e0a82e'), claw = F('#2e2620');
    var flap = Math.sin(st.t * 7.5) * (1 - p.fold), lift = -flap * 4.5;
    var B = P(p.bx, p.by + lift), cr = Math.cos(p.rot), sr = Math.sin(p.rot), at = function (x, y) { return P(B.x + x * cr - y * sr, B.y + x * sr + y * cr); };
    var head = P(p.hx, p.hy + lift + Math.sin(st.t * 7.5 - 1) * 1.5);
    if (dive && st.sp > 0.38 && st.sp < 0.66) {                            // speed lines behind the dive
      c.save(); c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 3;
      for (var s = 0; s < 6; s++) { var q = at(-20 - rnd(s) * 30, -26 + s * 11); c.globalAlpha = 0.8 * bump(st.sp, 0.38, 0.66); c.beginPath(); c.moveTo(q.x, q.y); c.lineTo(q.x - 36 - 20 * rnd(s + 2), q.y - 30 - 16 * rnd(s + 2)); c.stroke(); }
      c.restore();
    }
    var spread = lerp(flap, -1.15, p.fold);
    featherWing(c, st, at(2, -10), spread * 0.9 - 0.1, shade(brown, 0.25), shade(white, 0.3));
    var tail = [at(-28, -2)], i; for (i = 1; i <= 6; i++) tail.push(P(tail[0].x - i * 8, tail[0].y - i * i * 0.55 + Math.sin(st.t * 5 - i * 0.8) * i * 1.3));
    tube(c, tail, 8, 3.4, lion); var tt = tail[6]; tube(c, [tt, P(tt.x - 7, tt.y - 2 + Math.sin(st.t * 5 - 6) * 2), P(tt.x - 14, tt.y - 6)], 11, 1, brown);
    var paw = function (col) { return function (e) { [-0.2, 0.45, 1.1].forEach(function (an) { var t = polar(e, an, 6); limb(c, e, t, 5, 3, col); limb(c, t, polar(t, an + 0.6, 3), 1.8, 0.6, claw); }); }; };
    var talon = function (col) { return function (e, k) {
      var base = Math.atan2(e.y - k.y, e.x - k.x), grab = p.open;
      [-0.7 - grab * 0.4, 0, 0.7 + grab * 0.4].forEach(function (d) { var t = polar(e, base + d, 9); limb(c, e, t, 4, 2.6, col); limb(c, t, polar(t, base + d + 1.0 - grab, 7), 2.8, 0.6, claw); });
      limb(c, e, polar(e, base + 2.6, 6), 3.4, 1, claw);
    }; };
    var trail = stride(st, P(-6, 24), 0, 6, 5);
    beastLeg(c, at(-18, 6), at(-20 + trail.x * 0.4 + Math.sin(st.t * 3) * 2, 26), 15, 15, -1, 14, far, paw(far));
    beastLeg(c, at(20, 6), P(p.f2x, p.f2y + lift), 17, 18, 1, 11, shade(beak, 0.2), talon(shade(beak, 0.2)));
    ink(c); blobPath(c, [at(-32, -4), at(-18, -15), at(6, -13), at(26, -17), at(34, -2), at(22, 13), at(0, 9), at(-24, 12)]); fs(c, lion);
    c.beginPath(); var h1 = at(-20, 2), h2 = at(-6, 0), h3 = at(-22, 11); c.moveTo(h1.x, h1.y); c.quadraticCurveTo(h2.x, h2.y, h3.x, h3.y); c.lineWidth = 1.4; c.stroke(); ink(c);
    beastLeg(c, at(-24, 4), at(-30 + trail.x + Math.sin(st.t * 3 + 1.5) * 2, 28), 16, 16, -1, 16, lion, paw(lion));
    tube(c, [at(24, -6), mid(at(34, -20), head, 0.3), head], 22, 13, white);
    var ruff = at(28, -2); [-0.5, 0.15, 0.8, 1.5].forEach(function (an, j) { tube(c, [ruff, polar(ruff, an + 1.2 + Math.sin(st.t * 6 + j) * 0.1, 8), polar(ruff, an + 1.3 + Math.sin(st.t * 6 + j) * 0.15, 16)], 10, 1, white); });
    c.save(); c.translate(head.x, head.y); c.rotate(p.tilt);
    tube(c, [P(-4, -5), P(-15, -13), P(-26, -12 + Math.sin(st.t * 8) * 2)], 8, 1, white); tube(c, [P(-6, 0), P(-17, -4), P(-27, 0 + Math.sin(st.t * 8 - 1) * 2)], 7, 1, white);
    ball(c, 0, 0, 10.5, white);
    c.save(); c.rotate(p.open * 0.5); shape(c, [6, 3, 18, 5, 14, 8, 5, 8], shade(beak, 0.2)); c.restore();
    c.save(); c.rotate(-p.open * 0.18); ink(c); c.beginPath(); c.moveTo(6, -6); c.quadraticCurveTo(22, -8, 23, 3); c.quadraticCurveTo(23, 8, 19, 8); c.quadraticCurveTo(19, 2, 7, 3); c.closePath(); fs(c, beak); c.restore();
    ink(c); circ(c, 3, -3, 3.2, F('#ffc21f')); circ(c, 4, -3, 1.5, Art.ink); c.beginPath(); c.moveTo(-2, -8); c.lineTo(9, -5); c.lineWidth = 2.4; c.stroke(); ink(c);
    c.restore();
    var lead = P(p.f1x, p.f1y + lift);
    beastLeg(c, at(26, 2), lead, 19, 20, 1, 13, beak, talon(beak));
    featherWing(c, st, at(10, -12), spread, brown, white);
    var hitAt = dive ? [0.54, 0.8, st.sp] : [0.62, 0.9, st.a];
    if (hitAt[2] > hitAt[0] - 0.04 && hitAt[2] < hitAt[1]) {
      var k = win(hitAt[2], hitAt[0] - 0.04, hitAt[1]);
      c.save(); c.globalAlpha = 1 - k; c.strokeStyle = '#ffffff';
      for (i = -1; i <= 1; i++) { c.lineWidth = 3.6 - Math.abs(i); c.beginPath(); c.moveTo(lead.x - 16, lead.y - 30 + i * 9); c.quadraticCurveTo(lead.x + 24, lead.y - 12 + i * 9, lead.x + 4, lead.y + 16 + i * 8); c.stroke(); }
      c.restore(); ink(c);
      burst(c, lead.x + 10, lead.y, win(hitAt[2], hitAt[0], hitAt[1]), dive ? 40 : 22);
    }
    if (dive) { dust(c, 66, win(st.sp, 0.56, 0.95), 56); debris(c, 66, -2, win(st.sp, 0.56, 0.95), 12, 46, F('#b8a17a'), 3.6); ringOut(c, 66, 0, win(st.sp, 0.56, 0.9), 62, '255,255,255', 7);
      for (i = 0; i < 9; i++) { var ft = win(st.sp, 0.56, 1); if (ft > 0 && ft < 1) { c.globalAlpha = 1 - ft; var fx = 46 + (rnd(i) - 0.5) * 90 * EASE.out(ft), fy = -30 - rnd(i + 4) * 46 * EASE.out(ft) + 30 * ft * ft; c.save(); c.translate(fx, fy); c.rotate(ft * 6 + i); ink(c, 1); c.beginPath(); c.ellipse(0, 0, 6, 2.2, 0, 0, TAU); fs(c, white); c.restore(); c.globalAlpha = 1; } } }
  };

  // ======================================================================================
  // UNICORN. Attack: toss the head and loose a bolt from the horn. Special: rear up and heal.
  // ======================================================================================
  var U_REST = { bx: 0, by: -40, rot: 0, hx: 34, hy: -74, tilt: 0.32, f1x: 22, f1y: -3, f2x: 12, f2y: -3, r1x: -22, r1y: -3, r2x: -30, r2y: -3 };
  var U_BOLT = [[0, U_REST],
    [0.32, { bx: -8, by: -38, rot: -0.1, hx: 30, hy: -44, tilt: 1.2, f1x: 30, f1y: -18 }, 'out'],
    [0.46, { bx: -10, by: -37, rot: -0.12, hx: 28, hy: -42, tilt: 1.3, f1x: 24, f1y: -22 }, 'io'],
    [0.63, { bx: 12, by: -42, rot: 0.06, hx: 58, hy: -78, tilt: 0.1, f1x: 42, f1y: -3, r1x: -26, r2x: -34 }, 'in'],
    [0.8, { bx: 11, by: -42, rot: 0.02, hx: 50, hy: -86, tilt: -0.15, f1x: 36 }, 'out'],
    [1, {}, 'io']];
  var U_REAR = [[0, U_REST],
    [0.14, { by: -33, hx: 36, hy: -52, tilt: 0.8 }, 'out'],
    [0.38, { bx: -12, by: -60, rot: -0.75, hx: 10, hy: -118, tilt: -0.1, f1x: 28, f1y: -66, f2x: 10, f2y: -54, r1x: -22, r2x: -28 }, 'back'],
    [0.55, { bx: -11, by: -61, rot: -0.78, hx: 12, hy: -120, tilt: -0.2, f1x: 22, f1y: -52, f2x: 24, f2y: -70, r1x: -22, r2x: -28 }, 'io'],
    [0.72, { bx: -12, by: -60, rot: -0.74, hx: 10, hy: -117, tilt: -0.05, f1x: 30, f1y: -70, f2x: 8, f2y: -50, r1x: -22, r2x: -28 }, 'io'],
    [0.86, { by: -35, hx: 38, hy: -60, tilt: 0.5 }, 'in'],
    [1, {}, 'io']];
  var RAINBOW = ['#e0486a', '#f09a3a', '#efd84a', '#59b96a', '#4a97d8', '#8a63c8'];
  DRAW.unicorn = function (c, st) {
    var heal = st.sp >= 0, p = st.pose || (heal ? kf(st.sp, U_REAR) : kf(st.a >= 0 ? st.a : 0, U_BOLT)), F = st.F;
    var coat = F('#e8e4ee'), far = F('#b9b3c8'), hoof = F('#8a7aa0'), i;
    if (st.a < 0 && !heal) { p.hy += Math.sin(st.t * 2) * 1.5; p.tilt += Math.sin(st.t * 1.3) * 0.08; }
    var bob = st.walk ? Math.abs(Math.sin(st.w)) * -3 : Math.sin(st.t * 2) * 0.6;
    var B = P(p.bx, p.by + bob), cr = Math.cos(p.rot), sr = Math.sin(p.rot), at = function (x, y) { return P(B.x + x * cr - y * sr, B.y + x * sr + y * cr); };
    var head = P(p.hx, p.hy + bob), glowK = heal ? bump(st.sp, 0.15, 0.95) : st.a >= 0 ? bump(st.a, 0.1, 0.8) : 0.15;
    if (heal && st.sp > 0.3) {                                             // the rainbow arches over the friends around it
      var sweep = EASE.out(win(st.sp, 0.34, 0.66)), fade = 1 - win(st.sp, 0.8, 1);
      c.save(); c.lineCap = 'round';
      RAINBOW.forEach(function (col, j) { c.globalAlpha = 0.8 * fade; c.strokeStyle = col; c.lineWidth = 6; c.beginPath(); c.arc(8, -6, 108 - j * 5.6, Math.PI, Math.PI + Math.PI * sweep); c.stroke(); });
      c.restore(); glow(c, 0, -50, 90, '255,235,170', 0.45 * glowK);
    }
    var hoofAt = function (col) { return function (e, k) { var an = Math.atan2(e.y - k.y, e.x - k.x); limb(c, e, polar(e, an, 6), 6, 8.5, col); }; };
    var f1 = stride(st, P(p.f1x, p.f1y), 0, 10, 10), f2 = stride(st, P(p.f2x, p.f2y), Math.PI, 10, 10), r1 = stride(st, P(p.r1x, p.r1y), Math.PI * 1.5, 10, 9), r2 = stride(st, P(p.r2x, p.r2y), Math.PI * 0.5, 10, 9);
    beastLeg(c, at(17, 2), f2, 20, 20, 1, 11, far, hoofAt(shade(hoof, 0.3))); beastLeg(c, at(-18, 0), r2, 20, 20, -1, 13, far, hoofAt(shade(hoof, 0.3)));
    var rump = at(-29, -8);
    RAINBOW.forEach(function (col, j) {
      var pts = [rump], n; for (n = 1; n <= 5; n++) pts.push(P(rump.x - n * (6.5 + j * 0.4) - (st.walk ? n : 0), rump.y + n * n * (1.2 + j * 0.12) - j * 1.2 * n * 0.5 + Math.sin(st.t * 4.5 - n * 0.9 + j * 0.5) * n * 1.2 - glowK * n * 3));
      tube(c, pts, 6, 0.8, F(col));
    });
    ink(c); blobPath(c, [at(-31, -8), at(-14, -18), at(6, -12), at(24, -17), at(31, -2), at(18, 11), at(-4, 8), at(-24, 13)]); fs(c, coat);
    c.beginPath(); var m1 = at(-24, 0), m2 = at(-8, -4), m3 = at(-18, 11); c.moveTo(m1.x, m1.y); c.quadraticCurveTo(m2.x, m2.y, m3.x, m3.y); c.strokeStyle = far; c.lineWidth = 2; c.stroke(); ink(c);
    beastLeg(c, at(-22, 2), r1, 20, 20, -1, 15, coat, hoofAt(hoof));
    var nb = at(20, -8), nm = mid(nb, head, 0.55); nm = P(nm.x - 5, nm.y - 4);
    tube(c, [nb, nm, head], 22, 11, coat);
    c.save(); c.translate(head.x, head.y); c.rotate(p.tilt);
    shape(c, [-6, -5, -8, -18, 0, -8], coat); shape(c, [-1, -7, 0, -20, 5, -7], coat);
    ink(c); blobPath(c, [P(-9, -6), P(4, -9), P(14, -3), P(24, 3), P(21, 10), P(10, 8), P(-4, 8), P(-10, 2)]); fs(c, coat);
    circ(c, 22, 4, 1.2, Art.ink); c.beginPath(); c.moveTo(16, 8); c.lineTo(22, 8); c.lineWidth = 1.2; c.stroke(); ink(c);
    circ(c, 3, -2, 2.6, F('#4a2f7a')); circ(c, 3.8, -2.8, 0.8, '#fff'); c.beginPath(); c.moveTo(-1, -5.5); c.lineTo(7, -5); c.lineWidth = 1.6; c.stroke(); ink(c);
    shape(c, [4, -8, 15, -36, 10, -7], F('#f2cf5a'));
    for (i = 1; i < 4; i++) { c.beginPath(); c.moveTo(4.5 + i * 1.7, -8 - i * 6); c.lineTo(10.5 + i * 0.6, -10 - i * 6); c.lineWidth = 1.2; c.stroke(); } ink(c);
    glow(c, 15, -36, 10 + glowK * 20, '255,240,160', 0.35 + glowK * 0.65);
    c.restore();
    RAINBOW.forEach(function (col, j) {                                    // the mane, strand by strand down the neck
      var k = j / 6, root = mid(mid(head, nm, k), mid(nm, nb, k), k); root = P(root.x - 4, root.y - 7);
      var w = Math.sin(st.t * 5.5 - j * 0.8) * 3;
      tube(c, [root, P(root.x - 10, root.y + 1 + w * 0.5 - glowK * 4), P(root.x - 19 - glowK * 6, root.y + 8 + w - glowK * 10), P(root.x - 24 - glowK * 10, root.y + 17 + w * 1.6 - glowK * 18)], 8, 0.8, F(col));
    });
    var fl = P(head.x - 2, head.y - 8); tube(c, [fl, P(fl.x + 9, fl.y + 1), P(fl.x + 12, fl.y + 9 + Math.sin(st.t * 6) * 1.5)], 6, 0.8, F(RAINBOW[0]));
    beastLeg(c, at(23, 4), f1, 21, 21, 1, 12, coat, hoofAt(hoof));
    var tipAt = P(head.x + Math.cos(p.tilt) * 15 + Math.sin(p.tilt) * 36, head.y + Math.sin(p.tilt) * 15 - Math.cos(p.tilt) * 36);
    if (!heal && st.a > 0.6) { var k2 = win(st.a, 0.6, 1); burst(c, tipAt.x, tipAt.y, k2, 24, '#fff3a8'); for (i = 0; i < 8; i++) sparkle(c, tipAt.x + k2 * (30 + rnd(i) * 40), tipAt.y + (rnd(i + 3) - 0.5) * 36 * k2, 4.5, RAINBOW[i % 6], 1 - k2); }
    if (heal) {
      burst(c, tipAt.x, tipAt.y, win(st.sp, 0.36, 0.7), 34, '#fff3a8'); ringOut(c, -8, 0, win(st.sp, 0.4, 0.95), 100, '150,235,160', 9);
      for (i = 0; i < 18; i++) { var kk = (st.sp * 2 + rnd(i)) % 1, al = glowK * (1 - kk); var x = -84 + rnd(i + 7) * 180, y = -6 - kk * 70; c.globalAlpha = al; c.fillStyle = '#4fd070'; c.fillRect(x - 1.6, y - 5, 3.2, 10); c.fillRect(x - 5, y - 1.6, 10, 3.2); c.globalAlpha = 1; }
      dust(c, 20, win(st.sp, 0.84, 1), 40);
    }
  };

  // ======================================================================================
  // NECROMANCER. Attack: whirl the staff and hurl a soul bolt. Special: raise the dead.
  // ======================================================================================
  var N_REST = { hx: 0, hy: -32, lean: 0.1, head: 0.05, wx: 17, wy: -40, staff: -1.42, lx: -2, ly: -38 };
  var N_CAST = [[0, N_REST],
    [0.34, { hx: -6, lean: -0.2, head: -0.1, wx: -12, wy: -66, staff: -2.45, lx: 22, ly: -58 }, 'out'],
    [0.48, { hx: -7, lean: -0.24, wx: -16, wy: -62, staff: -2.75, lx: 26, ly: -60 }, 'io'],
    [0.63, { hx: 10, hy: -30, lean: 0.36, head: 0.1, wx: 34, wy: -48, staff: -0.22, lx: -18, ly: -46 }, 'in'],
    [0.8, { hx: 10, hy: -30, lean: 0.38, wx: 33, wy: -44, staff: 0.02, lx: -20, ly: -40 }, 'out'],
    [1, {}, 'io']];
  var N_RAISE = [[0, N_REST],
    [0.25, { hy: -36, lean: -0.16, head: -0.3, wx: 10, wy: -84, staff: -1.55, lx: -22, ly: -72 }, 'out'],
    [0.38, { hy: -37, lean: -0.2, head: -0.34, wx: 9, wy: -88, staff: -1.62, lx: -24, ly: -76 }, 'io'],
    [0.48, { hy: -22, lean: 0.34, head: 0.22, wx: 26, wy: -26, staff: -1.5, lx: 22, ly: -10 }, 'in'],
    [0.68, { hy: -26, lean: 0.2, wx: 24, wy: -32, staff: -1.5, lx: 26, ly: -40 }, 'io'],
    [0.84, { hy: -33, lean: -0.05, head: -0.1, lx: 24, ly: -74 }, 'io'],
    [1, {}, 'io']];
  function skeleton(c, F, x, k, t) {                                       // a skeleton clawing out of the ground
    if (k <= 0) return;
    var bone = F('#dfd8bf'), h = 36 * EASE.out(k), top = -h;
    c.save(); c.beginPath(); c.rect(x - 30, -90, 60, 91); c.clip();
    limb(c, P(x, 6), P(x, top + 14), 4, 4, bone);
    for (var i = 0; i < 3; i++) { c.beginPath(); c.ellipse(x, top + 17 + i * 5, 7 - i, 2.2, 0, 0, TAU); ink(c, 1.4); c.stroke(); }
    var w = Math.sin(t * 14 + x) * 4;
    [-1, 1].forEach(function (s) { var sh = P(x + s * 6, top + 16), el = P(x + s * 14, top + 10 - w * s), hand = P(x + s * 17, top - 3 + w * s); limb(c, sh, el, 3, 2.4, bone); limb(c, el, hand, 2.4, 2, bone); [-0.5, 0, 0.5].forEach(function (a) { limb(c, hand, polar(hand, -Math.PI / 2 + a + s * 0.3, 5), 1.8, 0.8, bone); }); });
    ball(c, x, top + 6, 7, bone); c.fillStyle = '#7dff9a'; c.fillRect(x - 4, top + 4, 3, 3); c.fillRect(x + 2, top + 4, 3, 3);
    c.restore(); shape(c, [x - 13, 1, x - 6, -4, x, -1, x + 7, -5, x + 13, 1], F('#6b5238'));
  }
  DRAW.necromancer = function (c, st) {
    var raise = st.sp >= 0, p = st.pose || (raise ? kf(st.sp, N_RAISE) : kf(st.a >= 0 ? st.a : 0, N_CAST)), F = st.F;
    var robe = F('#392a55'), dk = F('#251b3a'), trim = F('#7a5cab'), bone = F('#e4ddc4'), skin = F('#b9bfa8'), wood = F('#4a3222'), soul = '110,255,150', i;
    if (st.a < 0 && !raise) { p.hy += Math.sin(st.t * 1.8) * 1.6; p.wy += Math.sin(st.t * 1.8 - 0.7) * 1.5; p.ly += Math.sin(st.t * 2.3) * 3; }
    var power = st.power !== undefined ? st.power : raise ? bump(st.sp, 0.1, 0.95) : st.a >= 0 ? bump(st.a, 0.1, 0.8) : 0.2;
    if (raise && st.sp > 0.46) {
      var fade = 1 - win(st.sp, 0.86, 1), grow = EASE.out(win(st.sp, 0.46, 0.62));
      c.save(); c.translate(12, 0); c.scale(1, 0.28); c.strokeStyle = 'rgba(' + soul + ',' + 0.9 * fade + ')'; c.lineWidth = 6; c.beginPath(); c.arc(0, 0, 80 * grow, 0, TAU); c.stroke(); c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 56 * grow, 0, TAU); c.stroke();
      for (i = 0; i < 8; i++) { var an = i * TAU / 8 + st.t * 1.5; c.beginPath(); c.moveTo(Math.cos(an) * 56 * grow, Math.sin(an) * 56 * grow); c.lineTo(Math.cos(an + 0.45) * 80 * grow, Math.sin(an + 0.45) * 80 * grow); c.stroke(); }
      c.restore(); glow(c, 12, -10, 90 * grow, soul, 0.35 * fade); ink(c);
    }
    var wisp = function (j, front) { var an = st.t * 2.4 + j * TAU / 3; if ((Math.sin(an) > 0) !== front) return; var x = Math.cos(an) * 30, y = -52 + Math.sin(an) * 9 + Math.sin(st.t * 3 + j) * 6; for (var t = 3; t >= 0; t--) glow(c, Math.cos(an - t * 0.25) * 30, -52 + Math.sin(an - t * 0.25) * 9 + Math.sin(st.t * 3 + j) * 6, 8 - t * 1.4, soul, 0.8 - t * 0.18); c.fillStyle = '#e8ffe8'; c.beginPath(); c.arc(x, y, 2.2, 0, TAU); c.fill(); };
    for (i = 0; i < 3; i++) wisp(i, false);
    var hip = P(p.hx, p.hy), up = -Math.PI / 2 + p.lean, chest = polar(hip, up, 24), neck = polar(hip, up, 30), headAt = polar(neck, up + p.head * 0.5, 7);
    var sF = P(chest.x + 4, chest.y + 1), sB = P(chest.x - 5, chest.y);
    var drag = (st.walk ? 12 : 0) + power * 14;
    cape(c, st, P(neck.x - 3, neck.y + 2), -neck.y - 6, drag, dk, F('#161028'));
    var la = ik(sB, P(p.lx, p.ly), 14, 14, 1); limb(c, sB, la[0], 8, 7, shade(robe, 0.3)); limb(c, la[0], la[1], 7, 9, shade(robe, 0.3));
    var claw = function (h, an, col) { ball(c, h.x, h.y, 2.6, col); [-0.55, -0.1, 0.35, 0.8].forEach(function (d, j) { var k = polar(h, an + d, 5), e = polar(k, an + d + 0.6 + Math.sin(st.t * 5 + j) * 0.2 - power * 0.6, 4.5); limb(c, h, k, 2.2, 1.6, col); limb(c, k, e, 1.6, 0.7, col); }); };
    claw(la[1], Math.atan2(la[1].y - la[0].y, la[1].x - la[0].x), skin);
    if (power > 0.3) glow(c, la[1].x, la[1].y - 2, 14, soul, power * 0.8);
    var f1 = stride(st, P(9, -3), 0, 7, 5), f2 = stride(st, P(-8, -3), Math.PI, 7, 5); boot(c, f2, F('#1c1428')); boot(c, f1, F('#1c1428'));
    var hem = [], n = 7; for (i = 0; i <= n; i++) { var x = lerp(hip.x + 16, hip.x - 18 - drag * 0.6, i / n); hem.push(P(x, -5 - (i % 2) * 6 + Math.sin(st.t * 4.5 + i * 1.4) * 2.4 - (i / n) * drag * 0.35)); }
    ink(c); c.beginPath(); c.moveTo(sB.x - 3, sB.y); c.quadraticCurveTo(neck.x, neck.y - 4, sF.x + 5, sF.y - 1); c.quadraticCurveTo(hip.x + 6, hip.y - 6, hem[0].x, hem[0].y);
    for (i = 1; i <= n; i++) c.lineTo(hem[i].x, hem[i].y); c.quadraticCurveTo(hip.x - 8, hip.y - 4, sB.x - 3, sB.y); c.closePath(); fs(c, robe);
    for (i = 1; i < n; i += 2) { c.beginPath(); c.moveTo(lerp(hip.x, hem[i].x, 0.25), hip.y); c.quadraticCurveTo(lerp(hip.x, hem[i].x, 0.6), hip.y + 12, hem[i].x, hem[i].y); c.strokeStyle = dk; c.lineWidth = 2.4; c.stroke(); } ink(c);
    var waist = polar(hip, up, 6); limb(c, P(waist.x - 7, waist.y), P(waist.x + 8, waist.y), 3.6, 3.6, F('#8a6a3a'));
    ball(c, waist.x + 2, waist.y + 8, 3.4, bone); c.fillStyle = Art.ink; c.fillRect(waist.x + 1, waist.y + 7, 1.4, 1.4); c.fillRect(waist.x + 3.4, waist.y + 7, 1.4, 1.4);
    // the hood: a dark hollow with two cold eyes
    c.save(); c.translate(headAt.x, headAt.y); c.rotate(p.head); ink(c);
    c.beginPath(); c.moveTo(-10, 8); c.quadraticCurveTo(-18, -10, -2, -16); c.quadraticCurveTo(-11 - drag * 0.2, -15, -17 - drag * 0.4, -5 + Math.sin(st.t * 3) * 2); c.quadraticCurveTo(-4, -16, 10, -10); c.quadraticCurveTo(15, -2, 10, 9); c.closePath(); fs(c, robe);
    c.beginPath(); c.ellipse(3, -1, 7.6, 8.6, 0.15, 0, TAU); fs(c, F('#120c1e'));
    glow(c, 6, -2, 9 + power * 5, soul, 0.5 + power * 0.5); c.fillStyle = '#c8ffd4'; c.beginPath(); c.ellipse(4, -2, 1.7, 1.1, 0.3, 0, TAU); c.ellipse(9, -2, 1.5, 1, -0.3, 0, TAU); c.fill();
    c.beginPath(); c.moveTo(-9, 8); c.quadraticCurveTo(0, 13, 11, 8); c.strokeStyle = trim; c.lineWidth = 2.6; c.stroke(); ink(c); c.restore();
    var wrist = P(p.wx, p.wy), tip = polar(wrist, p.staff, 40), butt = polar(wrist, p.staff, -34);
    if (st.a > 0.45 && st.a < 0.8 && !raise) { var inn = [], out = []; for (i = 7; i >= 0; i--) { var q = kf(Math.max(0.46, st.a - i * 0.022), N_CAST), w = P(q.wx, q.wy); inn.push(polar(w, q.staff, 24)); out.push(polar(w, q.staff, 46)); } smear(c, inn, out, '150,255,180', 0.55); }
    limb(c, butt, mid(butt, tip, 0.5), 3, 4, wood); limb(c, mid(butt, tip, 0.5), tip, 4, 3.4, wood);
    [-1, 1].forEach(function (s) { limb(c, polar(tip, p.staff, -6), polar(polar(tip, p.staff + s * 1.2, 11), p.staff, 3), 3, 1.2, wood); });
    glow(c, tip.x, tip.y, 16 + power * 16, soul, 0.4 + power * 0.6);
    c.save(); c.translate(tip.x, tip.y); c.rotate(p.staff + Math.PI / 2); ball(c, 0, -5, 7, bone);
    var jawDrop = power * 4; shape(c, [-4.5, 0 + jawDrop, 4.5, 0 + jawDrop, 3, 4 + jawDrop, -3, 4 + jawDrop], bone);
    c.fillStyle = '#123a1c'; c.beginPath(); c.arc(-2.6, -5, 2, 0, TAU); c.arc(2.6, -5, 2, 0, TAU); c.fill(); c.fillStyle = '#9dffb4'; c.fillRect(-3.2, -5.6, 1.4, 1.4); c.fillRect(2, -5.6, 1.4, 1.4); c.restore(); ink(c);
    var ra = ik(sF, wrist, 14, 14, 1); limb(c, sF, ra[0], 9, 7.5, robe); limb(c, ra[0], ra[1], 7.5, 9.5, robe); ball(c, ra[1].x, ra[1].y, 3.6, skin);
    for (i = 0; i < 3; i++) wisp(i, true);
    if (!raise && st.a > 0.6) { var k = win(st.a, 0.6, 1); burst(c, tip.x + 4, tip.y, k, 26, '#c8ffd4'); for (i = 0; i < 12; i++) glow(c, tip.x + k * (26 + rnd(i) * 44), tip.y + (rnd(i + 5) - 0.5) * 44 * k, 7 * (1 - k) + 1, soul, 1 - k); }
    if (raise) {
      burst(c, 30, -4, win(st.sp, 0.47, 0.72), 34, '#c8ffd4');
      [[-52, 0.56], [58, 0.52], [96, 0.6], [-90, 0.64]].forEach(function (s) { skeleton(c, F, s[0], win(st.sp, s[1], s[1] + 0.22) * (1 - win(st.sp, 0.93, 1)), st.t); });
      for (i = 0; i < 16; i++) { var kk = (st.sp * 2.4 + rnd(i)) % 1; glow(c, -70 + rnd(i + 2) * 164, -4 - kk * 62, 5, soul, power * (1 - kk)); }
    }
  };

  // ======================================================================================
  // FELIX THE CART. Attack: coil on the springs and ram. Special: a wheelie, then a charge.
  // ======================================================================================
  var C_REST = { x: 0, lift: 0, rot: 0, squash: 0, lance: 0, brow: 0 };
  var C_RAM = [[0, C_REST],
    [0.36, { x: -15, lift: -3, rot: -0.1, squash: 0.16, lance: -7, brow: 1 }, 'out'],
    [0.48, { x: -17, lift: -4, rot: -0.12, squash: 0.2, lance: -9, brow: 1 }, 'io'],
    [0.63, { x: 26, lift: 2, rot: 0.1, squash: -0.14, lance: 13, brow: 1 }, 'in'],
    [0.75, { x: 20, lift: 9, rot: -0.09, squash: 0.08, lance: 2 }, 'out'],
    [0.88, { x: 8, rot: 0.04, squash: -0.03 }, 'io'],
    [1, {}, 'io']];
  var C_CHARGE = [[0, C_REST],
    [0.2, { x: -28, rot: 0.08, squash: 0.22, lance: -8, brow: 1 }, 'out'],
    [0.36, { x: -26, lift: 4, rot: -0.42, squash: -0.1, lance: 6, brow: 1 }, 'back'],
    [0.56, { x: 44, lift: 2, rot: -0.1, squash: -0.16, lance: 16, brow: 1 }, 'in'],
    [0.68, { x: 52, lift: 14, rot: 0.14, squash: 0.06, lance: 8, brow: 1 }, 'out'],
    [0.8, { x: 40, rot: -0.04, squash: 0.14 }, 'in'],
    [1, {}, 'io']];
  DRAW.cart = function (c, st) {
    var charge = st.sp >= 0, p = st.pose || (charge ? kf(st.sp, C_CHARGE) : kf(st.a >= 0 ? st.a : 0, C_RAM)), F = st.F;
    var wood = F('#9a6a38'), dk = F('#64421f'), iron = F('#6f7686'), steel = F('#cdd4e2'), gold = F('#e0b042'), i;
    var rumble = st.walk ? Math.sin(st.w * 2.3) * 1.6 : Math.sin(st.t * 3) * 0.6, spin = p.x * 0.09 + (st.walk ? st.w * 0.9 : 0) + (charge ? st.sp * 30 * bump(st.sp, 0.1, 0.8) : 0);
    var fast = charge ? bump(st.sp, 0.36, 0.72) : st.a >= 0 ? bump(st.a, 0.48, 0.74) : 0;
    if (fast > 0.1) { c.save(); c.strokeStyle = '#ffffff'; c.lineWidth = 3; for (i = 0; i < 5; i++) { c.globalAlpha = fast * 0.8; c.beginPath(); c.moveTo(p.x - 48 - rnd(i) * 10, -14 - i * 14); c.lineTo(p.x - 92 - rnd(i + 4) * 30, -14 - i * 14); c.stroke(); } c.restore(); ink(c); }
    var wheel = function (x, y, r) {
      ink(c); c.beginPath(); c.arc(x, y, r, 0, TAU); fs(c, dk); c.beginPath(); c.arc(x, y, r - 4, 0, TAU); fs(c, wood);
      c.save(); c.translate(x, y); c.rotate(spin); for (var k = 0; k < 8; k++) { limb(c, P(0, 0), polar(P(0, 0), k * TAU / 8, r - 5), 3, 2.4, dk); ink(c, 1); circ(c, Math.cos(k * TAU / 8) * (r - 2), Math.sin(k * TAU / 8) * (r - 2), 1.1, steel); }
      if (fast > 0.3) { c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 2; for (var s = 0; s < 3; s++) { c.beginPath(); c.arc(0, 0, r * 0.55, s * 2.1, s * 2.1 + 1.1); c.stroke(); } }
      c.restore(); ball(c, x, y, 4.6, iron);
    };
    c.save(); c.translate(p.x - 24, -p.lift); c.rotate(p.rot); c.translate(24, 0);   // it pivots on its back wheel
    wheel(-12, -17, 15); wheel(32, -17, 15);                                        // the far wheels
    var sq = p.squash, top = -62 + sq * 30 + rumble, bot = -24 + sq * 6, w = 40 * (1 + sq * 0.5);
    [-22, 24].forEach(function (x) { c.beginPath(); c.moveTo(x, -18); for (var k = 1; k <= 5; k++) c.lineTo(x + (k % 2 ? 4 : -4), -18 + (bot + 2 + 18) * k / 5); c.strokeStyle = iron; c.lineWidth = 2.4; c.stroke(); ink(c); });
    var flag = P(-28, top), fh = P(-30 - p.x * 0.08 - p.rot * 16, top - 40);
    limb(c, flag, fh, 4, 2.6, dk);
    var drag = 1 + fast; ink(c); c.beginPath(); c.moveTo(fh.x, fh.y);
    for (i = 1; i <= 6; i++) c.lineTo(fh.x - i * 5 * drag, fh.y + i * 1.1 + Math.sin(st.t * 11 - i) * i * 0.7);
    for (i = 6; i >= 0; i--) c.lineTo(fh.x - i * 5 * drag, fh.y + 16 - i * 1.1 + Math.sin(st.t * 11 - i) * i * 0.7);
    c.closePath(); fs(c, F('#b92f42')); ball(c, fh.x, fh.y - 2, 2.8, gold);
    // the helmet rides on its own spring
    var hb = top - 2 - Math.abs(p.lift) * 0.4 + (charge ? -bump(st.sp, 0.6, 0.85) * 12 : st.a >= 0 ? -bump(st.a, 0.66, 0.92) * 8 : 0);
    ink(c); c.beginPath(); c.arc(0, hb, 18, Math.PI, TAU); c.closePath(); fs(c, steel); limb(c, P(-19, hb), P(19, hb), 4.6, 4.6, iron);
    tube(c, [P(0, hb - 18), P(-10 - fast * 8, hb - 27 + Math.sin(st.t * 8) * 2), P(-22 - fast * 16, hb - 22 + Math.sin(st.t * 8 - 1) * 3)], 9, 1, F('#b92f42'));
    for (i = 0; i < 2; i++) { var ly = top + 12 + i * 18, tip = 66 + p.lance - i * 4; limb(c, P(26, ly), P(tip, ly + 3), 4.4, 3.6, dk); shape(c, [tip - 2, ly - 2, tip + 15, ly + 3, tip - 2, ly + 8], steel); limb(c, P(tip - 3, ly - 2), P(tip - 3, ly + 8), 3, 3, gold); }
    ink(c); c.beginPath(); c.moveTo(-w + 3, top); c.quadraticCurveTo(0, top - 3, w - 3, top); c.lineTo(w + 2, bot); c.quadraticCurveTo(0, bot + 5 + sq * 14, -w - 2, bot); c.closePath(); fs(c, wood);
    for (i = 1; i < 4; i++) { var y = lerp(top, bot, i / 4); c.beginPath(); c.moveTo(-w + 2, y); c.quadraticCurveTo(0, y - 1 + sq * 8, w - 2, y); c.strokeStyle = shade(wood, 0.4); c.lineWidth = 1.8; c.stroke(); } ink(c);
    [-w + 5, w - 5].forEach(function (x) { limb(c, P(x, top + 1), P(x, bot - 1), 5, 5, iron); for (var k = 0; k < 3; k++) circ(c, x, lerp(top + 6, bot - 6, k / 2), 1.2, steel); });
    var ey = lerp(top, bot, 0.34), blink = Math.sin(st.t * 1.9) > 0.98;
    [3, 22].forEach(function (x) { ink(c); c.beginPath(); c.ellipse(x, ey, 6.4, blink ? 1 : 6.8 - p.brow * 1.6, 0, 0, TAU); fs(c, '#ffffff'); if (!blink) circ(c, x + 2, ey + 0.6, 2.6, Art.ink); });
    c.beginPath(); c.moveTo(-5, ey - 11 - p.brow); c.lineTo(9, ey - 9 + p.brow * 3); c.moveTo(30, ey - 11 - p.brow); c.lineTo(16, ey - 9 + p.brow * 3); c.lineWidth = 3; c.stroke(); ink(c);
    if (fast > 0.3) { c.beginPath(); c.ellipse(13, ey + 13, 9, 6.5, 0, 0, TAU); fs(c, F('#5a1f22')); c.fillStyle = '#fff'; c.fillRect(7, ey + 7.6, 12, 3); }
    else { c.beginPath(); c.arc(13, ey + 7, 8.5, 0.2, Math.PI - 0.2); c.lineWidth = 2.4; c.stroke(); ink(c); }
    wheel(-22, -18, 19); wheel(24, -18, 19);
    c.restore();
    if (!charge && st.a >= 0) { burst(c, p.x + 80, -34, win(st.a, 0.6, 0.88), 26); debris(c, p.x + 76, -28, win(st.a, 0.63, 1), 9, 32, wood, 3.4); dust(c, p.x - 30, win(st.a, 0.45, 0.9), 40); }
    if (charge) {
      dust(c, -34, win(st.sp, 0.3, 0.75), 50); dust(c, 26, win(st.sp, 0.68, 1), 70);
      burst(c, p.x + 82, -32, win(st.sp, 0.52, 0.8), 42); debris(c, p.x + 70, -20, win(st.sp, 0.54, 0.95), 14, 54, wood, 4);
      if (fast > 0.2) for (i = 0; i < 9; i++) sparkle(c, p.x - 40 - rnd(i) * 36, -2 - rnd(i + 3) * 10, 3.4, '#ffc43a', fast);
      ringOut(c, p.x + 30, 0, win(st.sp, 0.66, 1), 74, '255,255,255', 8);
    }
  };

  // ======================================================================================
  // BLOB: a soft body that squashes, stretches and jiggles. Attack: a whip-fist. Special: burst and rejoin.
  // ======================================================================================
  var B_REST = { rx: 31, ry: 26, x: 0, arm: 0, ah: 0, lean: 0 };
  var B_LASH = [[0, B_REST],
    [0.34, { rx: 27, ry: 34, x: -9, arm: -0.1, ah: 0.8, lean: -12 }, 'out'],
    [0.48, { rx: 26, ry: 36, x: -11, arm: -0.12, ah: 1, lean: -15 }, 'io'],
    [0.63, { rx: 40, ry: 19, x: 10, arm: 1.08, ah: 0.25, lean: 18 }, 'in'],
    [0.76, { rx: 28, ry: 31, x: 3, arm: 0.45, ah: 0.1, lean: -7 }, 'out'],
    [0.88, { rx: 34, ry: 23, x: 0, arm: 0.1, lean: 3 }, 'io'],
    [1, {}, 'io']];
  function jelly(c, F, st, x, y, rx, ry, lean, k) {
    var G = F('#55b860'), pts = [], n = 14, i;
    for (i = 0; i < n; i++) {
      var an = i * TAU / n, w = 1 + Math.sin(st.t * 5 + i * 1.7) * 0.04 + Math.sin(st.t * 8 - i * 2.3) * 0.02, sy = Math.sin(an), flat = sy > 0 ? 0.55 : 1;
      pts.push(P(x + Math.cos(an) * rx * w * (sy > 0.3 ? 1.1 : 1) + lean * Math.max(0, -sy), y + sy * ry * w * flat));
    }
    ink(c); blobPath(c, pts); fs(c, G);
    c.save(); blobPath(c, pts); c.clip();
    c.fillStyle = 'rgba(20,70,45,0.32)'; c.beginPath(); c.ellipse(x - rx * 0.2, y + ry * 0.55, rx * 1.15, ry * 0.55, 0, 0, TAU); c.fill();
    glow(c, x + lean * 0.4, y - ry * 0.2, rx * 0.9, '190,255,170', 0.55);
    for (i = 0; i < 7; i++) { var rise = (st.t * 0.25 + rnd(i)) % 1; c.fillStyle = 'rgba(220,255,220,0.7)'; c.beginPath(); c.arc(x + (rnd(i + 3) - 0.5) * rx * 1.5 + lean * rise, y + ry * 0.4 - rise * ry * 1.2, 1.4 + rnd(i + 6) * 3, 0, TAU); c.fill(); }
    c.restore();
    c.beginPath(); c.ellipse(x - rx * 0.36 + lean * 0.6, y - ry * 0.56, rx * 0.24, ry * 0.14, -0.5, 0, TAU); c.fillStyle = 'rgba(255,255,255,0.75)'; c.fill();
    var blink = Math.sin(st.t * 2.1) > 0.97;
    [-7, 12].forEach(function (dx) { var ex = x + dx + lean * 0.55, eyy = y - ry * 0.12; ink(c); c.beginPath(); c.ellipse(ex, eyy, 4.6, blink ? 1 : 5.6 - k * 2, 0, 0, TAU); fs(c, '#fbfff6'); if (!blink) circ(c, ex + 1.4, eyy + 0.5, 2.4, Art.ink); });
    c.beginPath(); c.moveTo(x - 12 + lean * 0.55, y - ry * 0.38 - 2); c.lineTo(x - 2 + lean * 0.55, y - ry * 0.38 + k * 3); c.moveTo(x + 18 + lean * 0.55, y - ry * 0.38 - 2); c.lineTo(x + 8 + lean * 0.55, y - ry * 0.38 + k * 3); c.lineWidth = 2; c.stroke(); ink(c);
    c.beginPath(); c.ellipse(x + 3 + lean * 0.5, y + ry * 0.2, 5 + k * 4, 2 + k * 5, 0, 0, TAU); fs(c, F('#1f4a30'));
  }
  DRAW.blob = function (c, st) {
    var F = st.F, G = F('#55b860'), i;
    if (st.sp >= 0) {
      var s = st.sp;
      if (s < 0.26) { var w = win(s, 0, 0.26), shake = Math.sin(s * 150) * 3 * w; jelly(c, F, st, shake, -20 - 8 * w, 31 + 11 * w, 26 + 12 * w, shake, w); return; }
      var out = EASE.out(win(s, 0.26, 0.48)), back = EASE.in(win(s, 0.68, 0.86)), whole = win(s, 0.8, 1);
      burst(c, 0, -28, win(s, 0.26, 0.46), 54, '#c8ffb0'); ringOut(c, 0, 0, win(s, 0.27, 0.6), 90, '110,220,120', 9);
      for (i = 0; i < 10; i++) {                                           // ten bits fly out, hop, and stream home
        var tx = (i - 4.5) * 19, x = tx * out * (1 - back), hop = s < 0.48 ? Math.sin(win(s, 0.26, 0.48) * Math.PI) * (36 + rnd(i) * 36) : Math.abs(Math.sin((s - 0.48) * 24 + i)) * 12;
        if (whole > 0.5) break;
        var sq = 1 + Math.sin((s - 0.48) * 48 + i * 2) * 0.18;
        jellyBit(c, F, st, x, -8 - hop * (1 - back * 0.6), 9 * sq, 8 / sq);
        if (s < 0.5) for (var d = 1; d < 3; d++) { ink(c, 1); circ(c, x * (1 - d * 0.18), -10 - hop * (1 - d * 0.22), 3.4 - d, G); }
      }
      if (whole > 0) { var j = Math.sin(whole * 14) * (1 - whole) * 0.35; jelly(c, F, st, 0, -20, 31 * (0.3 + 0.7 * Math.min(1, whole * 1.6)) * (1 + j), 26 * (0.3 + 0.7 * Math.min(1, whole * 1.6)) * (1 - j), 0, 0); }
      return;
    }
    var p = kf(st.a >= 0 ? st.a : 0, B_LASH);
    if (st.a < 0) { p.rx += Math.sin(st.t * 3) * 1.8; p.ry -= Math.sin(st.t * 3) * 1.8; p.lean = Math.sin(st.t * 1.5) * 3; }
    if (st.walk) { var h = Math.abs(Math.sin(st.w)); p.rx -= h * 5 - 2; p.ry += h * 6 - 2; p.lean += 6; }
    var y = -p.ry * 0.62 - (st.walk ? Math.abs(Math.sin(st.w)) * 8 : 0);
    if (p.arm > 0.02 || p.ah > 0.02) {                                     // the whip arm: it curls back, then snaps out long
      var root = P(p.x + 8, y - p.ry * 0.3), end = P(root.x - 26 * p.ah + p.arm * 62, root.y - 34 * p.ah + p.arm * 12), bend = P((root.x + end.x) / 2 - 6 * p.ah, Math.min(root.y, end.y) - 14 - 8 * p.ah), arm = [];
      for (i = 0; i <= 7; i++) { var t = i / 7; arm.push(mid(mid(root, bend, t), mid(bend, end, t), t)); }
      tube(c, arm, 16, 7, G); var fist = 9 + p.arm * 5 + p.ah * 2; ink(c); circ(c, end.x, end.y, fist, G); c.beginPath(); c.arc(end.x - fist * 0.3, end.y - fist * 0.35, fist * 0.3, 0, TAU); c.fillStyle = 'rgba(255,255,255,0.6)'; c.fill();
    }
    jelly(c, F, st, p.x, y, p.rx, p.ry, p.lean, st.a >= 0 ? bump(st.a, 0.2, 0.85) : 0);
    if (st.a >= 0) {
      burst(c, p.x + 78, y - 6, win(st.a, 0.61, 0.88), 26, '#e6ffd0');
      var k = win(st.a, 0.63, 1); if (k > 0 && k < 1) for (i = 0; i < 10; i++) { c.globalAlpha = 1 - k; ink(c, 1); circ(c, p.x + 74 + (rnd(i) - 0.3) * 56 * k, y - 6 - Math.sin(k * Math.PI) * 30 * rnd(i + 2) + 24 * k * k, 2 + rnd(i + 5) * 3, G); c.globalAlpha = 1; }
    }
  };
  function jellyBit(c, F, st, x, y, rx, ry) {
    ink(c, 1.4); c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, TAU); fs(c, F('#66c870'));
    c.fillStyle = 'rgba(255,255,255,0.7)'; c.beginPath(); c.arc(x - rx * 0.35, y - ry * 0.4, rx * 0.22, 0, TAU); c.fill();
    c.fillStyle = Art.ink; c.beginPath(); c.arc(x - 1.5, y - 1, 1.3, 0, TAU); c.arc(x + 3.5, y - 1, 1.3, 0, TAU); c.fill();
  }
  DRAW.blobling = function (c, st) {        // one of the blob's bits: it hops, and snaps forward to bite
    var k = st.a >= 0 ? bump(st.a, 0.3, 0.9) : 0, hop = st.walk ? Math.abs(Math.sin(st.w * 1.4)) * 8 : Math.abs(Math.sin(st.t * 3)) * 1.5, sq = Math.sin(st.t * 8) * 0.08 + k * 0.3;
    jellyBit(c, st.F, st, k * 10, -7 - hop - k * 5, 8.5 * (1 + sq), 7 * (1 - sq * 0.6));
  };

  // for the move picker (champ_moves.js): the motion helpers, effects and rest poses
  Art.champ = { kf: kf, win: win, bump: bump, clamp: clamp, rnd: rnd, EASE: EASE, ink: ink, fs: fs, shade: shade, light: light, ball: ball, limb: limb, tube: tube, blobPath: blobPath,
    glow: glow, burst: burst, debris: debris, dust: dust, ringOut: ringOut, sparkle: sparkle, jelly: jelly, jellyBit: jellyBit, skeleton: skeleton, shroom: shroom,
    smashKeys: Q_SMASH, upKeys: Q_UP, punchKeys: G_PUNCH,
    rest: { queen: Q_REST, dragon: D_REST, king: KING_REST, cart: C_REST, griffin: GR_REST, golem: G_REST, unicorn: U_REST, necromancer: N_REST } };
})();
