// Campaign 4: high-resolution buildings (40 voxels to the cell, so 80 across a two-by-two building).
// Shown only when the setting "High-resolution buildings" is on and the player is zoomed right in. The drawings are made by
// tools/make_c4_hires.py and live in js/c4-hires-data.js, which is loaded only when the setting is on (it is large).
// This file draws; it never changes a rule. The faces are drawn the same way as js/c4-art.js, so a high-res sprite sits on the same
// anchor as the low-res one.
(function (root) {
  'use strict';
  var ART = root.C4ART;
  var DATA = null, loading = false, failed = false, waiting = [];
  // Animation follows the game's own clock (t is the sim time, so a paused game stands still and a fast game plays fast). At normal speed the
  // drawn rates are slowed to PACE so the valley feels pastoral; at 4x and 8x, whole frames are skipped (STRIDE) so the art does not have to be redrawn as often.
  var PACE = 0.4, speed = 1;
  function stride() { return speed >= 8 ? 3 : speed >= 4 ? 2 : 1; }
  function frameAt(fps, frames, t) {
    var i = Math.floor(t * fps * PACE), st = stride();
    if (st > 1) i = Math.floor(i / st) * st;
    return i % frames;
  }
  var Q = 3;                                   // sprite pixels to a unit on screen: sharp even when zoomed in
  var CACHE_MAX = 160;

  function load(cb) {
    if (DATA) { if (cb) cb(); return; }
    if (cb) waiting.push(cb);
    if (loading || failed) return;
    loading = true;
    var s = document.createElement('script');
    s.src = 'js/c4-hires-data.js';
    s.onload = function () { DATA = root.C4HIRES_DATA || null; loading = false; waiting.splice(0).forEach(function (f) { f(); }); };
    s.onerror = function () { loading = false; failed = true; };
    document.head.appendChild(s);
  }
  function has(type) { return !!(DATA && DATA[type]); }

  // ---- Voxels from the packed parts: a voxel for each tag (poses overlap), the later part wins when drawn ----
  var geoCache = {};
  function geo(type, stage) {
    var tiers = DATA[type].tiers, tier = tiers[Math.min(stage, tiers.length) - 1], id = tier.id;
    if (geoCache[id]) return geoCache[id];
    var map = new Map(), n = 0, tags = tier.tags;
    tier.parts.forEach(function (p) {
      var c = p[7], t = tags[p[8]];
      if (p[0] === 0) {
        for (var z = p[3]; z < p[6]; z++) for (var y = p[2]; y < p[5]; y++) for (var x = p[1]; x < p[4]; x++)
          map.set(x + ',' + y + ',' + z + ',' + t, { x: x, y: y, z: z, c: c, t: t, n: n++ });
      } else {
        var cx = p[1], cy = p[2], cz = p[3], rx = p[4], ry = p[5], rz = p[6];
        for (var z2 = Math.max(0, Math.floor(cz - rz)); z2 <= cz + rz; z2++)
          for (var y2 = Math.max(0, Math.floor(cy - ry)); y2 <= cy + ry; y2++)
            for (var x2 = Math.max(0, Math.floor(cx - rx)); x2 <= cx + rx; x2++) {
              var dx = (x2 + 0.5 - cx) / rx, dy = (y2 + 0.5 - cy) / ry, dz = (z2 + 0.5 - cz) / rz;
              if (dx * dx + dy * dy + dz * dz <= 1) map.set(x2 + ',' + y2 + ',' + z2 + ',' + t, { x: x2, y: y2, z: z2, c: c, t: t, n: n++ });
            }
      }
    });
    var tagIndex = {}; tags.forEach(function (t, i) { tagIndex[t] = i; });
    return (geoCache[id] = { base: Array.from(map.values()), tier: tier, tagIndex: tagIndex });
  }

  // The voxels showing for a pose: `offs` maps a tag to its [dx, dy, dz]. A tag with no entry stays put.
  function posed(g, offs) {
    var seen = new Map();
    g.base.forEach(function (v) {
      var o = offs[v.t], x = v.x, y = v.y, z = v.z;
      if (o) { x += o[0]; y += o[1]; z += o[2]; }
      if (x < 0 || y < 0 || z < 0 || x >= 80 || y >= 80) return;
      var k = x + 80 * (y + 80 * z), cur = seen.get(k);
      if (!cur || v.n >= cur.n) seen.set(k, { x: x, y: y, z: z, c: v.c, n: v.n });
    });
    return Array.from(seen.values());
  }
  function animOffs(tier, name, frame) {
    var A = tier.anims[name] || tier.anims.idle, out = {};
    if (!A) return out;
    Object.keys(A.o).forEach(function (t) { var s = A.o[t]; out[t] = s[Math.min(frame, s.length - 1)]; });
    return out;
  }
  var HIDE = [0, 0, -999];
  // The farm's beds follow the farm's work. Each game plot is a block of four beds, and every change sweeps across them one bed after another
  // (FARM_SWEEP sim seconds for the four): sown (bare to sprout), then low green and tall green as it grows, then ripe, then cut to stubble.
  // After the rest the beds are bare, ploughed furrows again. Nothing moves for its own sake: no wind, only the work and the weather of the crop.
  var FARM_SWEEP = 4;
  function bedStage(plot, k) {
    var d = k * FARM_SWEEP / 4, t = plot.t || 0;
    switch (plot.ph) {
      case 'sprout': return t >= d ? 'sprout' : 'bare';
      case 'grow': return t < d ? 'sprout' : (plot.f < 0.5 ? 'low' : 'tall');
      case 'ripe': return t >= d ? 'ripe' : 'tall';
      case 'rest': return t >= d ? 'stub' : 'ripe';
      default: return 'bare';
    }
  }
  function farmBeds(plots) {
    var out = [];
    for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) {
      var plot = plots[(j >> 1) * 2 + (i >> 1)] || { ph: 'bare' };
      out.push(bedStage(plot, (j & 1) * 2 + (i & 1)));
    }
    return out;
  }
  var BED_TAGS = { sprout: ['sp'], low: ['gb'], tall: ['gb', 'gt'], ripe: ['rb', 'rt'], stub: ['st'] };
  function farmOffs(tier, beds) {
    var o = {};
    tier.state.forEach(function (t) { o[t] = HIDE; });
    beds.forEach(function (stage, n) { (BED_TAGS[stage] || []).forEach(function (sfx) { o['p' + n + sfx] = [0, 0, 0]; }); });
    return o;
  }

  // The tavern: guests sit at the seats the sim says are taken. Each seat has its own beat; a merry room cheers together.
  // Mirrors tools/c4_hires_chain.py (seat_pose, quiet_state).
  var QUIET = ['eat', 'drink', 'sit', 'drink', 'eat', 'sit'];
  function seatTags(o, n, face, state, k) {
    var q = 'q' + n, up = [0, 0, 0], l = up, r = up, body = up;
    if (state === 'eat') l = [0, -face, [0, 3, 0, 3][k % 4]];
    else if (state === 'drink') r = [0, -face * [0, 2, 3, 3, 2, 0][k % 6], [0, 3, 6, 6, 3, 0][k % 6]];
    else if (state === 'cheer') { l = [0, 0, [6, 8, 6, 8][k % 4]]; r = [0, 0, [8, 6, 8, 6][k % 4]]; body = [0, 0, [0, 1, 0, 1][k % 4]]; }
    o[q] = body; o[q + 'l'] = l; o[q + 'r'] = r;
  }
  function barOffs(tier, ex, beat) {
    var o = animOffs(tier, 'smoke', beat % 8);                 // the windows glow and the chimneys smoke; no guests
    (ex.seats || []).forEach(function (n) {
      var face = tier.seats && tier.seats[n] ? tier.seats[n].face : 1;
      seatTags(o, n, face, ex.merry ? ((beat + n) % 2 === 0 ? 'cheer' : 'drink') : QUIET[(beat + n * 2) % 6], ex.merry ? beat + n : beat);
    });
    if (ex.door) { o.door = [-6, 0, 0]; o.doorGlow = [0, 0, 0]; }
    return o;
  }

  // The valley can be turned in quarter steps: a voxel in a footprint of W by H voxels, turned to facing f (the same rule as rotVox in js/c4-art.js).
  function rotated(vox, f, W, H) {
    f &= 3; if (!f) return vox;
    return vox.map(function (v) {
      var x, y;
      if (f === 1) { x = (H - 1) - v.y; y = v.x; } else if (f === 2) { x = (W - 1) - v.x; y = (H - 1) - v.y; } else { x = v.y; y = (W - 1) - v.x; }
      return { x: x, y: y, z: v.z, c: v.c, n: v.n };
    });
  }

  // ---- Baking: only the faces that show, neighbours of one colour in one path ----
  function shadeCss(c, f) {
    return 'rgb(' + Math.min(255, ((c >> 16) & 255) * f | 0) + ',' + Math.min(255, ((c >> 8) & 255) * f | 0) + ',' + Math.min(255, (c & 255) * f | 0) + ')';
  }
  function bake(vox, w, h, f) {
    var res = 40, G = ART.geom(res), hw = G.hw, hh = G.hh, vs = G.vs;
    f = f || 0;
    vox = rotated(vox, f, res * w, res * h);
    var quarter = (f & 1) === 1, vw = quarter ? h : w, vh = quarter ? w : h, SX = res * vw, SY = res * vh;
    var top = 0; vox.forEach(function (v) { if (v.z + 1 > top) top = v.z + 1; });
    var width = (vw + vh) * ART.TW / 2 + 8, oy = Math.ceil(top * vs) + 4, ay = oy + (SX + SY) / 2 * hh, hgt = Math.ceil(oy + (SX + SY) * hh + 4), ox = SY * hw + 4;
    var cv = document.createElement('canvas');
    cv.width = Math.ceil(width * Q); cv.height = Math.ceil(hgt * Q);
    var g = cv.getContext('2d');
    g.setTransform(Q, 0, 0, Q, 0, 0);
    var has = new Set(vox.map(function (v) { return v.x + 80 * (v.y + 80 * v.z); }));
    var at = function (x, y, z) { return has.has(x + 80 * (y + 80 * z)); };
    var faces = [];
    vox.forEach(function (v) {
      var P = function (i, j, k) { return [ox + ((v.x + i) - (v.y + j)) * hw, oy + ((v.x + i) + (v.y + j)) * hh - (v.z + k) * vs]; };
      var d = v.x + v.y;
      if (!at(v.x, v.y, v.z + 1)) faces.push({ d: d, z: v.z, o: 1, pts: [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], col: shadeCss(v.c, 1.12) });
      if (!at(v.x, v.y + 1, v.z)) faces.push({ d: d, z: v.z, o: 0, pts: [P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], col: shadeCss(v.c, 0.86) });
      if (!at(v.x + 1, v.y, v.z)) faces.push({ d: d, z: v.z, o: 0, pts: [P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], col: shadeCss(v.c, 0.66) });
    });
    faces.sort(function (a, b) { return (a.d - b.d) || (a.z - b.z) || (a.o - b.o); });
    var run = null;
    function flush() {
      if (!run) return;
      g.fillStyle = run.col; g.fill(run.path);
      g.strokeStyle = run.col; g.lineWidth = 0.1; g.stroke(run.path);
      run = null;
    }
    faces.forEach(function (f) {
      if (!run || run.col !== f.col) { flush(); run = { col: f.col, path: new Path2D() }; }
      run.path.moveTo(f.pts[0][0], f.pts[0][1]);
      for (var i = 1; i < f.pts.length; i++) run.path.lineTo(f.pts[i][0], f.pts[i][1]);
      run.path.closePath();
    });
    flush();
    cv.dw = width; cv.dh = hgt; cv.ax = ox + (SX - SY) / 2 * hw; cv.ay = ay; cv.top = top;   // the footprint's centre (see c4-art.js)
    return cv;
  }

  // ---- The sprite for a building now. Returns a canvas, or null while it is still being drawn (the caller draws the low-res one). ----
  var sprites = new Map(), pending = [], busy = false, lastFor = {};
  var SMALL = { 'tree-round': 1, 'tree-pine': 1, 'tree-birch': 1, 'tree-bush': 1, 'rock': 1, 'crate': 1, 'caravan': 1 };
  function bakeNow(key, slot, g, offs, w, h, rot) {
    sprites.set(key, bake(posed(g, offs), w, h, rot)); lastFor[slot] = key;
    if (sprites.size > CACHE_MAX) sprites.delete(sprites.keys().next().value);
    return sprites.get(key);
  }
  function pump() {
    if (busy || !pending.length) return;
    busy = true;
    setTimeout(function () {
      var job = pending.shift();
      try { sprites.set(job.key, bake(posed(job.g, job.offs), job.w, job.h, job.rot)); lastFor[job.slot] = job.key; } catch (e) { /* skip */ }
      if (sprites.size > CACHE_MAX) sprites.delete(sprites.keys().next().value);
      busy = false; pump();
    }, 0);
  }
  // type: the building type; stage 1 to 3; working: whether it is at work; t: the game clock; phases: a farm's plots.
  function sprite(type, stage, w, h, working, t, phases, rot) {
    rot = (rot || 0) & 3;
    if (!has(type)) return null;
    var g = geo(type, stage), tier = g.tier, A = DATA[type].anims, name = working && A.work ? A.work : A.idle, frame = 0, key;
    var beds = null;
    if (type === 'bar') {
      var ex = phases || {}, beat = frameAt(3, 6, t);
      key = type + '|' + stage + '|' + w + 'x' + h + '|' + (ex.seats || []).join(',') + '|' + beat + '|' + (ex.merry ? 1 : 0) + '|' + (ex.door ? 1 : 0) + '|' + rot;
    } else if (type === 'farm') {
      beds = farmBeds(phases || []);
      key = type + '|' + stage + '|' + w + 'x' + h + '|' + beds.join(',') + '|' + rot;
    } else {
      var an = tier.anims[name] || tier.anims.idle;
      frame = an ? frameAt(an.fps, an.frames, t) : 0;
      key = type + '|' + stage + '|' + w + 'x' + h + '|' + name + '|' + frame + '|' + rot;
      if (SMALL[type] && !working && type !== 'caravan') { frame = 0; key = type + '|' + stage + '|' + w + 'x' + h + '|' + name + '|0|' + rot; }
    }
    var slot = type + '|' + stage + '|' + w + 'x' + h;
    var c = sprites.get(key);
    if (c) { lastFor[slot] = key; return c; }
    if (SMALL[type]) return bakeNow(key, slot, g, animOffs(tier, name, frame), w, h, rot);      // trees and rocks are small: draw at once
    if (!pending.some(function (j) { return j.key === key; })) {
      pending.push({ key: key, slot: slot, g: g, w: w, h: h, rot: rot, offs: type === 'farm' ? farmOffs(tier, beds) : type === 'bar' ? barOffs(tier, phases || {}, frameAt(3, 6, t)) : animOffs(tier, name, frame) });
      pump();
    }
    return lastFor[slot] ? sprites.get(lastFor[slot]) || null : null;
  }

  // ---- Villagers: three models (man, woman, child) whose colours come from the wardrobe, and a pose from the key ----
  var HAIR = { dark: 0x2a1a10, fair: 0xe8c878, red: 0xa8462a }, CLOTH = { green: 0x4f8a3a, blue: 0x3e6aa0, brown: 0x8a6a3a };
  var personGeo = {};
  function mixRgb(a, b, t) { var o = 0; [16, 8, 0].forEach(function (sh) { o |= Math.floor(((a >> sh) & 255) * (1 - t) + ((b >> sh) & 255) * t) << sh; }); return o; }
  // The hat of a trade (man's or woman's), from the table the tool wrote; none for a plain villager.
  function hatOf(role, sex, kid) {
    if (kid) return 'cap';
    var h = DATA.villager.hats && DATA.villager.hats[role];
    return h ? h[sex === 'f' ? 1 : 0] : null;
  }
  function slotColours(role, sex, kid, hair, cloth) {
    var w = (ART.ROLE[role] || ART.ROLE.none), plain = role === 'none' || !role;
    var shirt = kid ? 0xf0b850 : (plain && cloth ? CLOTH[cloth] : w.shirt);
    var hat = kid ? 0xe0583a : (plain && hair ? HAIR[hair] : w.hat);
    return { shirt: shirt, hat: hat, pants: w.pants, apron: w.apron || shirt, skirt: mixRgb(shirt, w.pants, 0.45), hair: HAIR[hair] || 0x4a2e1e, kidshirt: 0xf0b850 };
  }
  function personModel(model, pal, tagsKey) {
    var id = tagsKey;
    if (personGeo[id]) return personGeo[id];
    var tags = model.tags, map = new Map(), n = 0;
    model.parts.forEach(function (p) {
      var c = typeof p[7] === 'string' ? pal[p[7].slice(1)] : p[7], t = tags[p[8]];
      if (p[0] === 0) {
        for (var z = p[3]; z < p[6]; z++) for (var y = p[2]; y < p[5]; y++) for (var x = p[1]; x < p[4]; x++) map.set(x + ',' + y + ',' + z + ',' + t, { x: x, y: y, z: z, c: c, t: t, n: n++ });
      }
    });
    return (personGeo[id] = { base: Array.from(map.values()) });
  }
  var STRIDE = 3, ARM_UP = 6;
  // The stroke of each tool, for the two poses of a work cycle (arm 1 then arm 0): [dy, dz] of the right arm and tool, and how the body leans.
  var STROKE = {
    axe: [[-2, 7], [3, 0]], pick: [[-2, 7], [3, 0]], hammer: [[-1, 6], [3, 0]], hoe: [[-2, 5], [4, -1]], sickle: [[-1, 3], [4, 0]],
    saw: [[-3, 2], [3, 2]], peel: [[-2, 2], [4, 2]], rod: [[-4, 5], [2, 1]], bow: [[-3, 3], [2, 3]], shears: [[0, 3], [0, 0]], bottle: [[0, 5], [0, 2]], pail: [[0, 3], [0, 0]], stick: [[0, 5], [0, 0]]
  };
  function person(key, belly) {
    belly = belly || 0;
    var rawKey = key; key = key + '|b' + belly;
    var c = sprites.get(key);
    if (c) return c;
    if (!DATA || !DATA.villager) return null;
    var f = rawKey.split('-');              // person-leg-carry-tool-arm-role-star-sex-kid-hair-cloth
    var leg = f[1] || 's', carry = f[2] === '1', tool = f[3] || 'none', arm = +f[4] || 0, role = f[5] || 'none', star = f[6] === '1', sex = f[7] || 'm', kid = f[8] === '1', hair = f[9] || '', cloth = f[10] || '';
    var model = DATA.villager[kid ? 'kid' : sex === 'f' ? 'woman' : 'adult'];
    var pal = slotColours(role, sex, kid, hair, cloth);
    var g = personModel(model, pal, (kid ? 'k' : sex) + '|' + role + '|' + hair + '|' + cloth);
    var o = {};
    if (leg === '0' || leg === '1') { var s = leg === '0' ? STRIDE : -STRIDE; o.legA = [0, s, 0]; o.legB = [0, -s, 0]; o.armL = [0, -(s >> 1), 0]; }
    var st = STROKE[tool], pose = st ? st[arm === 1 ? 0 : 1] : [0, 0];
    var up = arm === 1 ? ARM_UP : 0;
    o.armR = st ? [0, pose[0], pose[1]] : [0, 0, up];
    var hasTool = !!DATA.villager.adult.tags.filter(function (t) { return t === 'tool_' + tool; }).length;
    var all = model.tags, hide = {};
    all.forEach(function (t) { if (t.indexOf('tool_') === 0 || t === 'star' || t === 'pack' || t === 'sack' || t === 'apron' || t.indexOf('belly') === 0 || t.indexOf('hat_') === 0) hide[t] = [0, 0, -999]; });
    var hs = hatOf(role, sex, kid); if (hs) hide['hat_' + hs] = [0, 0, 0];
    if (belly > 0 && sex === 'f' && !kid) hide['belly' + Math.min(3, belly)] = [0, 0, 0];
    if (hasTool) hide['tool_' + tool] = st ? [0, pose[0], pose[1]] : [0, 0, up];
    if (star) hide.star = [0, 0, 0];
    if (ART.ROLE[role] && ART.ROLE[role].apron && !kid) hide.apron = [0, 0, 0];
    if (carry) { hide[(ART.ROLE[role] && ART.ROLE[role].sack) ? 'sack' : 'pack'] = [0, 0, 0]; o.armL = [0, 3, 1]; o.armR = [0, 3, 1]; if (hasTool) hide['tool_' + tool] = [0, 3, 1]; }
    var offs = {}; Object.keys(hide).forEach(function (k) { offs[k] = hide[k]; }); Object.keys(o).forEach(function (k) { offs[k] = o[k]; });
    var sp = bake(posed(g, offs), 1, 1, 0);
    sprites.set(key, sp);
    if (sprites.size > CACHE_MAX) sprites.delete(sprites.keys().next().value);
    return sp;
  }

  // How tall a drawing is, in voxels (for the shadows it casts).
  var topCache = {};
  function topOf(type, stage) {
    if (!has(type)) return 0;
    var k = type + '|' + stage;
    if (topCache[k] != null) return topCache[k];
    var g = geo(type, stage), m = 0; g.base.forEach(function (v) { if (v.z + 1 > m) m = v.z + 1; });
    return (topCache[k] = m);
  }
  root.C4HI = { top: topOf, farmBeds: farmBeds, frameAt: frameAt, setSpeed: function (n) { speed = n || 1; }, person: person, load: load, has: has, sprite: sprite, ready: function () { return !!DATA; } };
})(typeof globalThis !== 'undefined' ? globalThis : this);
