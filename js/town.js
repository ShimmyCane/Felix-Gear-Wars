// The Settled Valley (Campaign Four prototype). Separate from the gear game.
//
// Isometric town, drawn with Canvas 2D. Each object is a small voxel model, baked per facing
// (four 90-degree turns) into sprite layers and cached on first use. A building under
// construction is the same model drawn only up to the current layer. Turns cross-fade over one
// second. Builders walk, mine stone from a rock, carry it, and work with a hammer or a pick.
// Finished and building sites breathe with a small scale at draw time. No image files, no 3-D
// engine. Drawing only: the simple rules in this file are for the prototype.
(function () {
  'use strict';

  // ---- Grid and projection. Units: one cell is 64 wide and 32 tall on screen. ----
  const N = 12;                 // cells per side
  const TW = 64, TH = 32;       // a cell on screen (2:1)
  const S = 10;                 // voxels across one cell
  const HW = TW / (2 * S);      // half the width of one voxel on screen (3.2)
  const HH = TH / (2 * S);      // half the height of one voxel's top (1.6)
  const VS = HW;                // one voxel up the screen (3.2)
  const HMAX = 12;              // the tallest model, in voxels
  const CANVAS_W = 2 * S * HW + 8;
  const CANVAS_OY = HMAX * VS + 4;
  const CANVAS_H = CANVAS_OY + 2 * S * HH + 4;
  const CANVAS_AX = CANVAS_W / 2;
  const CANVAS_AY = CANVAS_OY + S * HH;         // the cell's centre, on the ground
  const SPRITE_Q = Math.min(2, window.devicePixelRatio || 1);
  const TURN_TIME = 1.0;                        // seconds for one 90-degree turn

  function toView(x, y, f) {            // world cell coordinates -> view coordinates
    switch (f & 3) {
      case 0: return [x, y];
      case 1: return [y, N - x];
      case 2: return [N - x, N - y];
      default: return [N - y, x];
    }
  }
  function toWorld(vx, vy, f) {         // view coordinates -> world coordinates
    switch (f & 3) {
      case 0: return [vx, vy];
      case 1: return [N - vy, vx];
      case 2: return [N - vx, N - vy];
      default: return [vy, N - vx];
    }
  }
  function iso(vx, vy) { return [(vx - vy) * TW / 2, (vx + vy) * TH / 2]; }

  function rotVox(v, f) {               // a voxel in a model's own footprint, turned to facing f
    const m = S - 1;
    switch (f & 3) {
      case 0: return v;
      case 1: return { x: v.y, y: m - v.x, z: v.z, c: v.c };
      case 2: return { x: m - v.x, y: m - v.y, z: v.z, c: v.c };
      default: return { x: m - v.y, y: v.x, z: v.z, c: v.c };
    }
  }

  // ---- Colours ----
  const C = {
    cream: 0xf3e6c8, roof: 0xb9472f, darkRoof: 0x6b3b2c, stone: 0xd6c9ad, wood: 0xa86a3c,
    barnWood: 0xb9643a, dark: 0x4a2e1e, glass: 0x8fc3d9, hay: 0xe4c25a, trunk: 0x7a4b2a,
    leaf: 0x4f9a4a, leaf2: 0x7cb34b, pants: 0x35405a, shirt: 0x3d6fb0, skin: 0xf0c49a,
    hat: 0xe08a3c, crate: 0xc08a4c, planks: 0xdcae72, carry: 0x9a9a92,
    rock: 0x9c9a94, rockDark: 0x6e6c68, steel: 0xb8bcc2, handle: 0x8a5a2e
  };
  function shade(c, f) {
    const r = Math.min(255, ((c >> 16) & 255) * f) | 0;
    const g = Math.min(255, ((c >> 8) & 255) * f) | 0;
    const b = Math.min(255, (c & 255) * f) | 0;
    return 'rgb(' + r + ',' + g + ',' + b + ')';
  }
  function hash2(x, y, seed) {
    let h = (x * 374761393 + y * 668265263 + (seed || 0) * 2246822519) | 0;
    h = (h ^ (h >>> 13)) * 1274126177;
    return ((h ^ (h >>> 16)) >>> 0) / 4294967295;
  }

  // ---- Voxel models: a map of cells, so a later box overwrites an earlier one. ----
  function Vox() { this.map = new Map(); }
  Vox.prototype.set = function (x, y, z, c) { this.map.set(x + ',' + y + ',' + z, { x: x, y: y, z: z, c: c }); };
  Vox.prototype.box = function (x0, y0, z0, x1, y1, z1, c) {
    for (let z = z0; z < z1; z++) for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) this.set(x, y, z, c);
    return this;
  };
  Vox.prototype.ell = function (cx, cy, cz, rx, ry, rz, c) {
    for (let z = Math.floor(cz - rz); z <= cz + rz; z++)
      for (let y = Math.floor(cy - ry); y <= cy + ry; y++)
        for (let x = Math.floor(cx - rx); x <= cx + rx; x++) {
          const dx = (x + 0.5 - cx) / rx, dy = (y + 0.5 - cy) / ry, dz = (z + 0.5 - cz) / rz;
          if (dx * dx + dy * dy + dz * dz <= 1) this.set(x, y, z, c);
        }
    return this;
  };
  Vox.prototype.list = function () { return Array.from(this.map.values()); };

  // A builder or miner. leg: 's' stands, 0 or 1 is a stride. tool: 'none', 'hammer' or 'pick'.
  // arm: 1 raises the tool. carry: a stone on the back.
  function personVox(leg, carry, tool, arm) {
    const v = new Vox();
    const stride = leg === '1' ? 1 : 0;
    if (leg === 's') {
      v.box(4, 4, 0, 5, 5, 4, C.pants);
      v.box(5, 4, 0, 6, 5, 4, C.pants);
    } else {
      v.box(4, 4 + stride, 0, 5, 5 + stride, 4, C.pants);
      v.box(5, 4 + (1 - stride), 0, 6, 5 + (1 - stride), 4, C.pants);
    }
    v.box(4, 4, 4, 6, 6, 8, C.shirt);                   // body
    v.box(3, 4, 4, 4, 6, 7, C.shirt);                   // left arm, down
    v.box(4, 4, 8, 6, 6, 10, C.skin);                   // head
    v.box(4, 4, 10, 6, 6, 11, C.hat);
    if (carry) v.box(4, 2, 5, 6, 4, 8, C.carry);        // a stone on the back
    if (tool === 'none') {
      v.box(6, 4, 4, 7, 6, 7, C.shirt);                 // right arm, down
    } else {
      const up = arm === 1;
      const zTop = up ? 10 : 7;
      v.box(6, 4, up ? 7 : 4, 7, 6, zTop, C.shirt);     // right arm, raised or down
      if (tool === 'hammer') {
        v.box(7, 4, zTop - 1, 8, 5, zTop, C.handle);    // handle
        v.box(7, 3, zTop, 8, 6, zTop + 1, C.steel);     // head
      } else {
        v.box(7, 4, zTop - 1, 8, 5, zTop, C.handle);    // pick handle
        v.box(6, 3, zTop, 9, 6, zTop + 1, C.steel);     // pick head
      }
    }
    return v;
  }

  function buildVox(key) {
    const v = new Vox();
    if (key === 'house') {
      v.box(1, 1, 0, 9, 9, 5, C.cream);
      for (let k = 0; k < 4; k++) v.box(1 + k, 1 + k, 5 + k, 9 - k, 9 - k, 6 + k, C.roof);
      v.box(4, 8, 0, 6, 9, 3, C.dark);                  // door
      v.box(1, 4, 2, 2, 6, 4, C.glass);                 // window
    } else if (key === 'mill') {
      v.box(1, 1, 0, 9, 9, 5, C.stone);
      v.box(3, 3, 5, 7, 7, 8, C.stone);
      for (let k = 0; k < 2; k++) v.box(3 + k, 3 + k, 8 + k, 7 - k, 7 - k, 9 + k, C.roof);
      v.box(9, 3, 2, 10, 7, 8, C.wood);                 // sails
      v.box(8, 4, 1, 9, 6, 2, C.dark);                  // door
    } else if (key === 'barn') {
      v.box(0, 1, 0, 10, 9, 4, C.barnWood);
      for (let k = 0; k < 3; k++) v.box(k, 1 + k, 4 + k, 10 - k, 9 - k, 5 + k, C.darkRoof);
      v.box(4, 8, 0, 6, 9, 3, C.dark);
      v.box(7, 1, 0, 9, 3, 2, C.hay);
    } else if (key === 'crate') {
      v.box(2, 2, 0, 8, 8, 4, C.crate);
      v.box(2, 2, 4, 8, 8, 5, C.planks);
    } else if (key === 'rock') {
      v.ell(4, 4, 2, 3, 3, 2, C.rock);
      v.ell(6.5, 5.5, 1.2, 2, 2, 1.2, C.rockDark);
    } else if (key === 'tree0' || key === 'tree1') {
      v.box(4, 4, 0, 6, 6, 5, C.trunk);
      v.ell(5, 5, 8, 3.5, 3.5, 3, key === 'tree0' ? C.leaf : C.leaf2);
    } else if (key.indexOf('person') === 0) {
      // person-<leg>-<carry>-<tool>-<arm>
      const p = key.split('-');
      return personVox(p[1], p[2] === '1', p[3], parseInt(p[4], 10)).list();
    }
    return v.list();
  }

  const modelCache = {};
  function model(key) {
    let m = modelCache[key];
    if (m) return m;
    const vox = buildVox(key);
    let top = 0;
    for (const v of vox) if (v.z + 1 > top) top = v.z + 1;
    m = { vox: vox, top: top };
    modelCache[key] = m;
    return m;
  }

  // ---- Baking: draw the first k layers of a model at one facing into a canvas. Cached. ----
  function drawCube(g, ox, oy, v) {
    const cx = ox + (v.x - v.y) * HW;
    const cy = oy + (v.x + v.y + 1) * HH - (v.z + 1) * VS;
    const c = v.c;
    g.beginPath(); g.moveTo(cx, cy - HH); g.lineTo(cx + HW, cy); g.lineTo(cx, cy + HH); g.lineTo(cx - HW, cy); g.closePath();
    paint(g, shade(c, 1.12));
    g.beginPath(); g.moveTo(cx - HW, cy); g.lineTo(cx, cy + HH); g.lineTo(cx, cy + HH + VS); g.lineTo(cx - HW, cy + VS); g.closePath();
    paint(g, shade(c, 0.86));
    g.beginPath(); g.moveTo(cx, cy + HH); g.lineTo(cx + HW, cy); g.lineTo(cx + HW, cy + VS); g.lineTo(cx, cy + HH + VS); g.closePath();
    paint(g, shade(c, 0.66));
  }
  function paint(g, col) { g.fillStyle = col; g.fill(); g.strokeStyle = col; g.lineWidth = 0.35; g.stroke(); }

  const sprites = new Map();
  function sprite(key, f, k) {
    const id = key + '|' + (f & 3) + '|' + k;
    let cv = sprites.get(id);
    if (cv) return cv;
    const m = model(key);
    cv = document.createElement('canvas');
    cv.width = Math.ceil(CANVAS_W * SPRITE_Q);
    cv.height = Math.ceil(CANVAS_H * SPRITE_Q);
    const g = cv.getContext('2d');
    g.setTransform(SPRITE_Q, 0, 0, SPRITE_Q, 0, 0);
    const vs = m.vox.map(function (v) { return rotVox(v, f); })
      .filter(function (v) { return v.z < k; })
      .sort(function (a, b) { return (a.x + a.y) - (b.x + b.y) || a.z - b.z; });
    for (const v of vs) drawCube(g, CANVAS_AX, CANVAS_OY, v);
    sprites.set(id, cv);
    return cv;
  }

  // ---- Ground: painted once per facing ----
  const GRASS = [0x9fcf7a, 0xa8d683, 0x94c46f];
  const grounds = [];
  const GX = N * TW / 2 + 4, GY = 4;
  function buildGround(f) {
    const cv = document.createElement('canvas');
    cv.width = N * TW + 8; cv.height = N * TH + 8;
    const g = cv.getContext('2d');
    for (let cy = 0; cy < N; cy++) for (let cx = 0; cx < N; cx++) {
      const pts = [[cx, cy], [cx + 1, cy], [cx + 1, cy + 1], [cx, cy + 1]].map(function (p) {
        const vv = toView(p[0], p[1], f), s = iso(vv[0], vv[1]);
        return [GX + s[0], GY + s[1]];
      });
      g.beginPath();
      pts.forEach(function (p, i) { if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); });
      g.closePath();
      const base = (cx <= 2 && cy <= 2) ? 0xd7b98a : GRASS[Math.floor(hash2(cx, cy, 3) * 3)];
      g.fillStyle = shade(base, 1); g.fill();
      g.strokeStyle = shade(base, 0.97); g.lineWidth = 0.6; g.stroke();
    }
    return cv;
  }
  for (let f = 0; f < 4; f++) grounds.push(buildGround(f));

  // ---- The town ----
  const TYPES = {
    house: { name: 'House', model: 'house', cost: { wood: 3, stone: 1 } },
    mill: { name: 'Mill', model: 'mill', cost: { wood: 2, stone: 3 } },
    barn: { name: 'Barn', model: 'barn', cost: { wood: 4 } }
  };
  const STOCK = { x: 1, y: 1 };          // the stockpile cell (a crate on dirt)
  const WANT_STONE = 4;                  // mine when the stone in stock is below this

  const state = {
    t: 0,
    facing: 0,
    turn: null,                          // { from, to, t } while a 90-degree turn runs
    stock: { wood: 10, stone: 3 },
    selected: 'house',
    buildings: [],
    trees: [],
    rocks: [],
    builders: [],
    nextId: 1
  };

  function occupied(cx, cy) {
    if (cx === STOCK.x && cy === STOCK.y) return true;
    for (const t of state.trees) if (t.cx === cx && t.cy === cy) return true;
    for (const r of state.rocks) if (r.cx === cx && r.cy === cy) return true;
    for (const b of state.buildings) if (b.cx === cx && b.cy === cy) return true;
    return false;
  }
  function placeBuilding(type, cx, cy) {
    if (cx < 0 || cy < 0 || cx >= N || cy >= N || occupied(cx, cy)) return null;
    const b = { id: state.nextId++, type: type, cx: cx, cy: cy, cost: TYPES[type].cost,
      delivered: {}, claimed: {}, done: false };
    state.buildings.push(b);
    return b;
  }
  function progressOf(b) {
    let total = 0, got = 0;
    for (const m in b.cost) { total += b.cost[m]; got += (b.delivered[m] || 0); }
    return total ? got / total : 1;
  }

  function makeWorld() {
    // Stone outcrops close to the stockpile, so a miner's trip is short.
    state.rocks.push({ id: state.nextId++, cx: 4, cy: 1, left: 6, miner: null });
    state.rocks.push({ id: state.nextId++, cx: 1, cy: 5, left: 6, miner: null });
    for (let cy = 0; cy < N; cy++) for (let cx = 0; cx < N; cx++) {
      if (cx <= 2 && cy <= 2) continue;
      if (occupied(cx, cy)) continue;
      if (hash2(cx, cy, 11) < 0.12) state.trees.push({ cx: cx, cy: cy, key: hash2(cx, cy, 12) < 0.5 ? 'tree0' : 'tree1' });
    }
  }

  function makeBuilder(hx, hy) {
    return { x: hx, y: hy, hx: hx, hy: hy, goal: null, phase: 'idle', job: null, carry: null,
      moving: false, workT: 0 };
  }
  state.builders.push(makeBuilder(2.6, 0.6), makeBuilder(0.6, 2.6));

  function findBuildJob() {
    for (const b of state.buildings) {
      if (b.done) continue;
      for (const m in b.cost) {
        const remaining = b.cost[m] - (b.delivered[m] || 0) - (b.claimed[m] || 0);
        if (remaining > 0 && state.stock[m] > 0) {
          state.stock[m]--;
          b.claimed[m] = (b.claimed[m] || 0) + 1;
          return { kind: 'build', site: b, mat: m };
        }
      }
    }
    return null;
  }
  function findMineJob(bl) {
    if (state.stock.stone >= WANT_STONE) return null;
    for (const r of state.rocks) {
      if (r.miner === null && r.left > 0) { r.miner = bl.id; return { kind: 'mine', rock: r }; }
    }
    return null;
  }

  function stepBuilder(bl, dt) {
    // Timed work: hammering at a site, or picking at a rock.
    if (bl.phase === 'work' || bl.phase === 'mine') {
      bl.workT -= dt;
      bl.moving = false;
      if (bl.workT > 0) return;
      if (bl.phase === 'work') {
        const s = bl.job.site, m = bl.job.mat;
        s.delivered[m] = (s.delivered[m] || 0) + 1;
        s.claimed[m] = Math.max(0, (s.claimed[m] || 0) - 1);
        bl.carry = null; bl.job = null; bl.phase = 'idle';
        let finished = true;
        for (const k in s.cost) if ((s.delivered[k] || 0) < s.cost[k]) finished = false;
        if (finished) s.done = true;
      } else {
        const r = bl.job.rock;
        r.left--;
        bl.carry = 'stone'; bl.phase = 'mine_back';
        bl.goal = { x: STOCK.x + 0.5, y: STOCK.y + 0.5 };
        if (r.left <= 0) { state.rocks.splice(state.rocks.indexOf(r), 1); }
        else r.miner = null;
        bl.job = null;
      }
      return;
    }
    if (!bl.goal) {
      if (bl.phase === 'idle' || bl.phase === 'home') {
        const job = findBuildJob() || findMineJob(bl);
        if (job && job.kind === 'build') {
          bl.job = job; bl.phase = 'fetch';
          bl.goal = { x: STOCK.x + 0.5 + (bl.hx - 0.5) * 0.3, y: STOCK.y + 0.5 + (bl.hy - 0.5) * 0.3 };
        } else if (job && job.kind === 'mine') {
          bl.job = job; bl.phase = 'mine_go';
          bl.goal = { x: job.rock.cx + 0.5, y: job.rock.cy + 0.5 };
        } else if (bl.phase !== 'home' && (bl.x !== bl.hx || bl.y !== bl.hy)) {
          bl.phase = 'home'; bl.goal = { x: bl.hx, y: bl.hy };
        }
      }
      if (!bl.goal) { bl.moving = false; return; }
    }
    const dx = bl.goal.x - bl.x, dy = bl.goal.y - bl.y;
    const dist = Math.sqrt(dx * dx + dy * dy);
    const step = 1.8 * dt;
    if (dist <= step) {
      bl.x = bl.goal.x; bl.y = bl.goal.y; bl.goal = null; bl.moving = false;
      arrive(bl);
    } else {
      bl.x += dx / dist * step; bl.y += dy / dist * step; bl.moving = true;
    }
  }

  function arrive(bl) {
    if (bl.phase === 'fetch') {
      bl.carry = bl.job.mat; bl.phase = 'deliver';
      bl.goal = { x: bl.job.site.cx + 0.5, y: bl.job.site.cy + 0.5 };
    } else if (bl.phase === 'deliver') {
      bl.phase = 'work'; bl.workT = 1.2;
    } else if (bl.phase === 'mine_go') {
      bl.phase = 'mine'; bl.workT = 2.0;
    } else if (bl.phase === 'mine_back') {
      state.stock.stone++;
      bl.carry = null; bl.phase = 'idle';
    } else if (bl.phase === 'home') {
      bl.phase = 'idle';
    }
  }

  function update(dt) {
    state.t += dt;
    if (state.turn) {
      state.turn.t += dt;
      if (state.turn.t >= TURN_TIME) state.turn = null;
    }
    for (const bl of state.builders) stepBuilder(bl, dt);
  }

  // ---- Drawing ----
  let canvas, ctx, dpr = 1, Z = 1, TX = 0, TY = 0;

  function layout() {
    const w = window.innerWidth, h = window.innerHeight;
    dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    canvas.style.width = w + 'px'; canvas.style.height = h + 'px';
    const gridW = N * TW, top = 44, gridH = N * TH + top + 6;
    const availH = h - 150;
    Z = Math.min((w * 0.94) / gridW, availH / gridH);
    TX = w / 2;
    TY = availH / 2 - (gridH * Z) / 2 + top * Z;
  }

  function cellIso(cx, cy, f) {          // a cell's centre, in units, for facing f
    const vv = toView(cx + 0.5, cy + 0.5, f);
    return iso(vv[0], vv[1]);
  }

  function drawAnchored(g, cv, sx, sy, scale, alpha) {   // ground centre of the sprite at (sx, sy)
    g.save();
    if (alpha !== undefined) g.globalAlpha = alpha;
    if (scale && scale !== 1) { g.translate(sx, sy); g.scale(1, scale); g.translate(-sx, -sy); }
    g.drawImage(cv, sx - CANVAS_AX, sy - CANVAS_AY, CANVAS_W, CANVAS_H);
    g.restore();
  }

  function drawPlot(g, cx, cy, f, alpha) {
    const pts = [[cx, cy], [cx + 1, cy], [cx + 1, cy + 1], [cx, cy + 1]].map(function (p) {
      const vv = toView(p[0], p[1], f), s = iso(vv[0], vv[1]);
      return s;
    });
    g.save(); g.globalAlpha = alpha;
    g.beginPath(); pts.forEach(function (p, i) { if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }); g.closePath();
    g.fillStyle = 'rgba(255,240,200,0.55)'; g.fill();
    g.setLineDash([3, 3]); g.strokeStyle = '#8a6a3a'; g.lineWidth = 1.2; g.stroke(); g.setLineDash([]);
    g.restore();
  }

  // A builder's pose: a walk cycle when moving, a hammer while building, a pick while mining.
  function poseKey(bl) {
    const carry = bl.carry ? 1 : 0;
    if (bl.phase === 'work') return 'person-s-' + carry + '-hammer-' + (Math.floor(state.t * 3) % 2);
    if (bl.phase === 'mine') return 'person-s-0-pick-' + (Math.floor(state.t * 2) % 2);
    if (bl.moving) return 'person-' + (Math.floor(state.t * 5) % 2) + '-' + carry + '-none-0';
    return 'person-s-' + carry + '-none-0';
  }

  // Everything on the ground for facing f, drawn with alpha. Ground is drawn separately.
  function drawItems(g, f, alpha) {
    const items = [];
    const depth = function (cx, cy) { const v = toView(cx + 0.5, cy + 0.5, f); return v[0] + v[1]; };
    for (const t of state.trees) items.push({ d: depth(t.cx, t.cy), draw: function () {
      const s = cellIso(t.cx, t.cy, f); drawAnchored(g, sprite(t.key, f, HMAX), s[0], s[1], 1, alpha);
    } });
    for (const r of state.rocks) items.push({ d: depth(r.cx, r.cy), draw: function () {
      const s = cellIso(r.cx, r.cy, f); drawAnchored(g, sprite('rock', f, HMAX), s[0], s[1], 1, alpha);
    } });
    items.push({ d: depth(STOCK.x, STOCK.y), draw: function () {
      const s = cellIso(STOCK.x, STOCK.y, f); drawAnchored(g, sprite('crate', f, 5), s[0], s[1], 1, alpha);
    } });
    for (const b of state.buildings) items.push({ d: depth(b.cx, b.cy), draw: function () {
      const p = progressOf(b);
      if (!b.done && p <= 0) { drawPlot(g, b.cx, b.cy, f, alpha); return; }
      const s = cellIso(b.cx, b.cy, f);
      const m = model(TYPES[b.type].model);
      const k = b.done ? m.top : Math.max(1, Math.ceil(p * m.top));
      const breath = 1 + 0.012 * Math.sin(state.t * 2.1 + b.id * 1.7);
      drawAnchored(g, sprite(TYPES[b.type].model, f, k), s[0], s[1], breath, alpha);
    } });
    for (const bl of state.builders) {
      const vv = toView(bl.x, bl.y, f), s = iso(vv[0], vv[1]);
      const key = poseKey(bl);
      items.push({ d: vv[0] + vv[1], draw: function () { drawAnchored(g, sprite(key, f, HMAX), s[0], s[1], 1, alpha); } });
    }
    items.sort(function (a, b) { return a.d - b.d; });
    for (const it of items) it.draw();
  }

  function drawGround(g, f, alpha) {
    g.save(); g.globalAlpha = alpha; g.drawImage(grounds[f], -GX, -GY); g.restore();
  }

  function draw() {
    const g = ctx;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = '#f4ead6';
    g.fillRect(0, 0, canvas.width, canvas.height);
    g.setTransform(dpr * Z, 0, 0, dpr * Z, dpr * TX, dpr * TY);
    if (state.turn) {
      // A 90-degree turn: the old view fades out while the new one fades in, both on a smooth curve.
      const u = Math.min(1, state.turn.t / TURN_TIME);
      const e = 0.5 - 0.5 * Math.cos(Math.PI * u);
      drawGround(g, state.turn.from, 1);
      drawGround(g, state.turn.to, e);
      drawItems(g, state.turn.from, 1 - e);
      drawItems(g, state.turn.to, e);
    } else {
      drawGround(g, state.facing, 1);
      drawItems(g, state.facing, 1);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }

  function tapToCell(px, py) {           // a screen point (css px) -> a world cell
    const ux = (px - TX) / Z, uy = (py - TY) / Z;
    const a = ux / (TW / 2), b = uy / (TH / 2);
    const vx = (a + b) / 2, vy = (b - a) / 2;
    const w = toWorld(vx, vy, state.facing);
    return { cx: Math.floor(w[0]), cy: Math.floor(w[1]) };
  }

  // ---- UI ----
  function setText() {
    const el = document.getElementById('status');
    if (!el) return;
    let done = 0, sites = 0;
    for (const b of state.buildings) { if (b.done) done++; else sites++; }
    el.textContent = 'Wood ' + state.stock.wood + ' · Stone ' + state.stock.stone +
      ' · Buildings ' + done + (sites ? ' · Building ' + sites : '');
  }

  function turn(d) {
    if (state.turn) return false;
    const to = (state.facing + d + 4) % 4;
    state.turn = { from: state.facing, to: to, t: 0 };
    state.facing = to;
    return true;
  }
  function choose(type) {
    state.selected = type;
    document.querySelectorAll('[data-type]').forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-type') === type ? 'true' : 'false');
    });
  }
  function tapCell(cx, cy) {
    if (cx < 0 || cy < 0 || cx >= N || cy >= N) return false;
    return !!placeBuilding(state.selected, cx, cy);
  }

  let manual = false;

  function setup() {
    canvas = document.getElementById('view');
    ctx = canvas.getContext('2d');
    makeWorld();
    layout();
    window.addEventListener('resize', layout);
    canvas.addEventListener('pointerdown', function (e) {
      const r = canvas.getBoundingClientRect();
      const c = tapToCell(e.clientX - r.left, e.clientY - r.top);
      tapCell(c.cx, c.cy);
      setText();
    });
    document.querySelectorAll('[data-type]').forEach(function (btn) {
      btn.addEventListener('click', function () { choose(btn.getAttribute('data-type')); });
    });
    document.querySelectorAll('[data-turn]').forEach(function (btn) {
      btn.addEventListener('click', function () { turn(parseInt(btn.getAttribute('data-turn'), 10)); });
    });
    choose('house');
    let last = performance.now(), fps = 60;
    function frame(now) {
      const dt = Math.min(0.05, Math.max(0.001, (now - last) / 1000));
      last = now;
      fps = fps * 0.9 + (1 / dt) * 0.1;
      if (!manual) { update(dt); draw(); setText(); }
      const fe = document.getElementById('fps');
      if (fe && Math.round(now / 500) % 2 === 0) fe.textContent = Math.round(fps) + ' fps';
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // Hooks for headless tests and captures. manual: the page stops its own clock.
  window.C4 = {
    state: state,
    N: N,
    turn: turn,
    choose: choose,
    tapCell: tapCell,
    setManual: function (on) { manual = !!on; },
    step: function (dt) { update(dt); draw(); setText(); },
    advance: function (sec) { const steps = Math.round(sec * 30); for (let i = 0; i < steps; i++) update(1 / 30); },
    cellOfScreen: function (px, py) { return tapToCell(px, py); },
    sprites: function () { return sprites.size; }
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup);
  else setup();
})();
