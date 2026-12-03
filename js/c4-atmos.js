// Campaign 4 atmosphere: drawn only, it changes nothing in the rules (all of it follows the game clock S.t, so pause stops it).
//   shadows   with High-resolution buildings on: every building, tree, rock and person casts a soft shadow away from the (abstract) sun
//   clouds    a few drifting over the valley, with their shadows moving over the ground
//   birds     small flocks crossing the valley, with a flap and a shadow
//   caravan   the market caravan as a walking unit: where it is on the road and whether it is stopped to trade
// create(env) gets what it needs from the game: env.toScreen(cx, cy) -> [x, y], env.FOOT(o), env.D (data), env.gridN().
(function (root) {
  'use strict';
  var CARAVAN_SECS = 14, ATMOS_KEY = 'fgw.c4.atmos';
  function atmosOn() { try { return localStorage.getItem(ATMOS_KEY) !== '0'; } catch (e) { return true; } }
  function setAtmos(on) { try { localStorage.setItem(ATMOS_KEY, on ? '1' : '0'); } catch (e) { /* ignore */ } }
  function rnd(i, k) { var h = Math.imul(i * 2654435761 + k * 40503 + 12345, 2246822519) >>> 0; h = Math.imul(h ^ (h >>> 15), 3266489917) >>> 0; return ((h ^ (h >>> 13)) >>> 0) / 4294967296; }
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }

  // convex hull of [x, y] points (monotone chain)
  function hull(pts) {
    pts = pts.slice().sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    function cross(o, a, b) { return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); }
    var lo = [], up = [], i;
    for (i = 0; i < pts.length; i++) { while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], pts[i]) <= 0) lo.pop(); lo.push(pts[i]); }
    for (i = pts.length - 1; i >= 0; i--) { while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], pts[i]) <= 0) up.pop(); up.push(pts[i]); }
    lo.pop(); up.pop(); return lo.concat(up);
  }

  function create(env) {
    var D = env.D;
    // the sun: east to west across the day. The shadow falls away from it: long in the morning and the evening, short at noon, none at night.
    function sun(S) {
      var year = D.WORK.year, night = D.WORK.nightLength, phase = (S.t % year) / year, nightFrom = (year - night) / year;
      if (phase >= nightFrom) return null;
      var dayP = phase / nightFrom, dx = 1 - 2 * dayP;                 // +1 at sunrise (shadows to the right), -1 at sunset
      return { dayP: dayP, dx: dx, len: 0.45 + 0.55 * Math.abs(dx) };
    }

    // ---- shadows ----
    // base: the world points of the foot (cells) ; heightPx: the object's height on screen (before zoom); drawn as the hull of the foot and the foot moved along the shadow.
    function shadowOf(ctx, sn, base, heightPx, alpha) {
      var off = [heightPx * 0.85 * sn.dx * sn.len, heightPx * 0.30 * sn.len];
      var pts = [];
      base.forEach(function (p) { var q = env.toScreen(p[0], p[1]); pts.push(q); pts.push([q[0] + off[0], q[1] + off[1]]); });
      var h = hull(pts);
      ctx.beginPath(); h.forEach(function (p, n) { if (n) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.closePath();
      ctx.fillStyle = 'rgba(24,36,14,' + alpha + ')'; ctx.fill();
    }
    function ring(cx, cy, r, n) { var out = []; for (var i = 0; i < n; i++) { var a = i / n * Math.PI * 2; out.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return out; }
    function shadows(ctx, S, hi, vs, onScreen) {
      var sn = sun(S);
      if (!sn || !hi) return;
      var alpha = 0.16 + 0.1 * (1 - Math.abs(sn.dx)) * 0.0 + 0.04 * Math.abs(sn.dx);
      S.buildings.forEach(function (b) {
        var f = env.FOOT(b), top = hi.top(b.type, b.stage || 1);
        if (!top || !onScreen(b.cx + f.w / 2, b.cy + f.h / 2, 3)) return;
        shadowOf(ctx, sn, [[b.cx, b.cy], [b.cx + f.w, b.cy], [b.cx + f.w, b.cy + f.h], [b.cx, b.cy + f.h]], top * vs, alpha);
      });
      S.trees.forEach(function (t) {
        if (t.phase <= 0 || !onScreen(t.cx + 0.5, t.cy + 0.5, 1)) return;
        var top = hi.top('tree-' + (t.variant || 'round'), 1), k = t.sapling ? 0.35 + 0.3 * (t.phase - 1) : 1;
        if (top) shadowOf(ctx, sn, ring(t.cx + 0.5, t.cy + 0.5, 0.26 * k, 8), top * vs * k, alpha);
      });
      S.rocks.forEach(function (r) {
        if (r.phase <= 0 || !onScreen(r.cx + 0.5, r.cy + 0.5, 1)) return;
        var top = hi.top('rock', 1);
        if (top) shadowOf(ctx, sn, ring(r.cx + 0.5, r.cy + 0.5, 0.22, 8), top * vs, alpha);
      });
    }
    // a small shadow for a person standing at world (cx, cy)
    function personShadow(ctx, S, cx, cy, vs) {
      var sn = sun(S); if (!sn) return;
      shadowOf(ctx, sn, ring(cx, cy, 0.09, 6), 22 * vs, 0.18);
    }

    // ---- clouds: world position drifting along +x, drawn above the valley ----
    var CLOUDS = [];
    for (var i = 0; i < 7; i++) {
      var puffs = [], n = 4 + Math.floor(rnd(i, 1) * 3);
      for (var k = 0; k < n; k++) puffs.push({ x: (k - (n - 1) / 2) * 26 + (rnd(i, 10 + k) - 0.5) * 12, y: (rnd(i, 20 + k) - 0.5) * 10, rx: 30 + rnd(i, 30 + k) * 22, ry: 15 + rnd(i, 40 + k) * 9 });
      CLOUDS.push({ x0: rnd(i, 2), y0: rnd(i, 3), v: 0.09 + rnd(i, 4) * 0.06, s: 0.8 + rnd(i, 5) * 0.9, puffs: puffs });
    }
    function cloudPos(c, S) {
      var N = env.gridN(), span = N + 10;
      var x = (((c.x0 * span + c.v * S.t) % span) + span) % span - 5, y = c.y0 * N;
      return { x: x, y: y };
    }
    function cloudShadows(ctx, S, Z) {
      if (!sun(S)) return;
      CLOUDS.forEach(function (c) {
        var p = cloudPos(c, S), q = env.toScreen(p.x, p.y);
        ctx.fillStyle = 'rgba(24,40,24,0.07)';
        c.puffs.forEach(function (u) { ctx.beginPath(); ctx.ellipse(q[0] + u.x * c.s * 0.9, q[1] + u.y * 0.4, u.rx * c.s * 0.9, u.ry * c.s * 0.42, 0, 0, Math.PI * 2); ctx.fill(); });
      });
    }
    function clouds(ctx, S, Z) {
      var a = clamp(1.15 - 0.55 * Z, 0, 1) * 0.9;
      if (a <= 0.02) return;
      var night = !sun(S);
      CLOUDS.forEach(function (c) {
        var p = cloudPos(c, S), q = env.toScreen(p.x, p.y), cy = q[1] - 150;
        ctx.save(); ctx.globalAlpha = a * (night ? 0.45 : 1);
        c.puffs.forEach(function (u) {                                     // the shaded underside
          ctx.fillStyle = night ? '#6b7494' : '#c9d6e8';
          ctx.beginPath(); ctx.ellipse(q[0] + u.x * c.s, cy + u.y * c.s + 5 * c.s, u.rx * c.s, u.ry * c.s * 0.9, 0, 0, Math.PI * 2); ctx.fill();
        });
        c.puffs.forEach(function (u) {
          ctx.fillStyle = night ? '#9aa2bd' : '#ffffff';
          ctx.beginPath(); ctx.ellipse(q[0] + u.x * c.s, cy + u.y * c.s, u.rx * c.s, u.ry * c.s, 0, 0, Math.PI * 2); ctx.fill();
        });
        ctx.restore();
      });
    }

    // ---- birds: small flocks flying across, a flap each ----
    var FLOCKS = [];
    for (var f = 0; f < 4; f++) {
      var m = 3 + Math.floor(rnd(f, 50) * 3), flock = [];
      for (var b = 0; b < m; b++) flock.push({ dx: (b % 2 ? 1 : -1) * Math.ceil(b / 2) * 0.55, dy: Math.ceil(b / 2) * 0.35, ph: rnd(f * 7 + b, 60) * 6.28 });
      FLOCKS.push({ u0: rnd(f, 51), y0: 0.15 + rnd(f, 52) * 0.7, v: 0.55 + rnd(f, 53) * 0.35, alt: 70 + rnd(f, 54) * 50, birds: flock, dir: f % 2 ? -1 : 1 });
    }
    function birds(ctx, S, Z) {
      var a = clamp(1.6 - 0.35 * Z, 0, 1);
      if (a <= 0.05) return;
      var N = env.gridN(), span = N + 12, day = !!sun(S);
      FLOCKS.forEach(function (fl) {
        var u = (((fl.u0 * span + fl.v * S.t) % span) + span) % span - 6, x = fl.dir > 0 ? u : N - u, y = fl.y0 * N + 1.2 * Math.sin(S.t * 0.3 + fl.u0 * 9);
        fl.birds.forEach(function (bd) {
          var q = env.toScreen(x + bd.dx * fl.dir, y + bd.dy), by = q[1] - fl.alt + Math.sin(S.t * 2.4 + bd.ph) * 3, flap = Math.sin(S.t * 11 + bd.ph) * 4.2;
          if (day) { ctx.fillStyle = 'rgba(24,36,14,0.12)'; ctx.beginPath(); ctx.ellipse(q[0], q[1], 4.5, 1.8, 0, 0, Math.PI * 2); ctx.fill(); }
          ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = day ? '#2b2118' : '#161a2a'; ctx.lineWidth = 1.7; ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(q[0] - 6, by - flap); ctx.quadraticCurveTo(q[0] - 3, by - 2 - flap * 0.2, q[0], by); ctx.quadraticCurveTo(q[0] + 3, by - 2 - flap * 0.2, q[0] + 6, by - flap); ctx.stroke();
          ctx.restore();
        });
      });
    }

    // ---- the market caravan: in from the road, a stop to trade in front of the market, then on ----
    function caravanAt(c, t) {
      var u = (t - c.t) / CARAVAN_SECS;
      if (u < 0 || u >= 1 || c.cx == null) return null;
      var x0 = c.cx - 7, x1 = c.cx, x2 = c.cx + 9, y = c.cy + (c.h || 2) + 0.5;
      var x, moving = true;
      if (u < 0.36) x = x0 + (x1 - x0) * (u / 0.36);
      else if (u < 0.64) { x = x1; moving = false; }
      else x = x1 + (x2 - x1) * ((u - 0.64) / 0.36);
      return { x: x, y: y, moving: moving };
    }
    return { sun: sun, shadows: shadows, personShadow: personShadow, cloudShadows: cloudShadows, clouds: clouds, birds: birds, caravanAt: caravanAt, CARAVAN_SECS: CARAVAN_SECS };
  }
  root.C4ATMOS = { create: create, on: atmosOn, set: setAtmos };
})(typeof globalThis !== 'undefined' ? globalThis : this);
