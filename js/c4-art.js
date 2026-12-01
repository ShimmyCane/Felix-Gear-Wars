// Campaign 4 drawing: the same voxel models and sprite baking as js/town.js (copied, so the town
// prototype stays as it is), plus the bakery, sawmill, log and plank. Drawing only: no rules here.
(function (root) {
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

  function rotVox(v, f, size) {         // a voxel in a model's own footprint (size cells across), turned to facing f
    const m = S * (size || 1) - 1;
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
    } else if (key === 'bakery') {
      v.box(1, 1, 0, 9, 9, 5, C.stone);
      v.box(6, 6, 5, 8, 8, 9, C.stone);                   // oven chimney
      v.box(6, 6, 9, 8, 8, 10, C.dark);
      v.box(4, 8, 0, 6, 9, 3, C.dark);                    // door
      for (let k = 0; k < 2; k++) v.box(1 + k, 1 + k, 5 + k, 9 - k, 9 - k, 6 + k, C.roof);
    } else if (key === 'sawmill') {
      v.box(0, 1, 0, 10, 9, 4, C.wood);                   // open shed
      v.box(0, 1, 4, 10, 9, 5, C.darkRoof);
      v.box(7, 3, 0, 9, 7, 6, C.steel);                   // blade frame
      v.box(0, 4, 0, 2, 6, 3, C.planks);                  // stack of planks
    } else if (key === 'log') {
      v.box(1, 4, 0, 9, 6, 3, C.wood);
      v.box(8, 4, 0, 9, 6, 3, C.trunk);
    } else if (key === 'plank') {
      v.box(2, 3, 0, 8, 7, 1, C.planks);
    } else if (key === 'cottage') {
      v.box(1, 1, 0, 9, 9, 5, C.cream);
      for (let k = 0; k < 4; k++) v.box(1 + k, 1 + k, 5 + k, 9 - k, 9 - k, 6 + k, C.roof);
      v.box(4, 8, 0, 6, 9, 3, C.dark);
      v.box(7, 1, 2, 8, 2, 4, C.glass);                   // two windows
      v.box(1, 4, 2, 2, 6, 4, C.glass);
    } else if (key === 'longhouse') {
      v.box(0, 1, 0, 10, 9, 4, C.barnWood);
      for (let k = 0; k < 3; k++) v.box(k, 1 + k, 4 + k, 10 - k, 9 - k, 5 + k, C.roof);
      v.box(3, 8, 0, 5, 9, 3, C.dark);
      v.box(6, 8, 0, 8, 9, 3, C.dark);                    // two doors, two families
    } else if (key === 'courtyard') {
      v.box(0, 0, 0, 10, 10, 4, C.stone);                 // a ring of rooms
      v.box(3, 3, 0, 7, 7, 4, C.grass || C.leaf);         // the yard
      for (let k = 0; k < 3; k++) v.box(k, 0 + k, 4 + k, 10 - k, 10 - k, 5 + k, C.roof);
    } else if (key === 'manor') {
      v.box(0, 0, 0, 10, 10, 6, C.stone);
      v.box(2, 2, 6, 8, 8, 8, C.cream);
      for (let k = 0; k < 3; k++) v.box(2 + k, 2 + k, 8 + k, 8 - k, 8 - k, 9 + k, C.roof);
      v.box(4, 9, 0, 6, 10, 3, C.dark);                   // great door
    } else if (key === 'fishery') {
      v.box(1, 1, 0, 9, 9, 3, C.wood);                    // the drying shed
      v.box(1, 1, 3, 9, 9, 4, C.darkRoof);
      v.box(6, 6, 0, 10, 10, 1, C.glass);                 // the pond
      v.box(7, 2, 3, 8, 3, 8, C.wood);                    // net poles
    } else if (key === 'tailor') {
      v.box(1, 1, 0, 9, 9, 4, C.cream);
      for (let k = 0; k < 3; k++) v.box(1 + k, 1 + k, 4 + k, 9 - k, 9 - k, 5 + k, C.roof);
      v.box(7, 6, 0, 9, 8, 3, C.cloth || C.glass);       // cloth in the window
    } else if (key === 'apothecary') {
      v.box(1, 1, 0, 9, 9, 4, C.stone);
      for (let k = 0; k < 2; k++) v.box(1 + k, 1 + k, 4 + k, 9 - k, 9 - k, 5 + k, C.darkRoof);
      v.box(6, 7, 1, 8, 8, 3, C.leaf);                   // herbs by the door
      v.box(3, 1, 0, 5, 2, 3, C.dark);
    } else if (key === 'farm') {
      v.box(0, 0, 0, 10, 10, 1, C.hay);                     // the field
      for (let k = 0; k < 4; k++) v.box(1 + 2 * k, 1, 1, 2 + 2 * k, 3, 3, C.hay);   // grain
      v.box(6, 5, 1, 9, 9, 5, C.barnWood);                // shed
      v.box(6, 5, 5, 9, 9, 6, C.darkRoof);
    } else if (key === 'store') {
      v.box(1, 1, 0, 9, 9, 3, C.planks);                  // the stockpile floor
      v.box(2, 2, 3, 5, 5, 6, C.crate);
      v.box(5, 4, 3, 8, 7, 5, C.crate);
    } else if (key.indexOf('person') === 0) {
      // person-<leg>-<carry>-<tool>-<arm>
      const p = key.split('-');
      return personVox(p[1], p[2] === '1', p[3], parseInt(p[4], 10)).list();
    }
    return v.list();
  }

  // A model for a footprint of size x size cells: each voxel of the one-cell model becomes size x size voxels,
  // so a 2 x 2 building has a 20 x 20 voxel footprint (ten voxels per cell, as the rest of the art).
  const modelCache = {};
  function model(key, size) {
    size = size || 1;
    const id = key + '@' + size;
    let m = modelCache[id];
    if (m) return m;
    let vox = buildVox(key);
    if (size > 1) {
      const out = [];
      for (const v of vox) for (let dx = 0; dx < size; dx++) for (let dy = 0; dy < size; dy++)
        out.push({ x: v.x * size + dx, y: v.y * size + dy, z: v.z, c: v.c });
      vox = out;
    }
    let top = 0;
    for (const v of vox) if (v.z + 1 > top) top = v.z + 1;
    m = { vox: vox, top: top, size: size };
    modelCache[id] = m;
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
  // A sprite for a footprint of size x size cells. Its own anchor (ax, ay), size (dw, dh) and the
  // footprint's centre on the ground are stored on the canvas, so the page draws it in the right place.
  function sprite(key, f, k, size) {
    size = size || 1;
    const id = key + '|' + (f & 3) + '|' + k + '|' + size;
    let cv = sprites.get(id);
    if (cv) return cv;
    const m = model(key, size);
    const w = size === 1 ? CANVAS_W : 2 * S * size * HW + 8;
    const ay = CANVAS_OY + S * size * HH;
    const h = Math.ceil(ay + S * size * HH + 4);
    cv = document.createElement('canvas');
    cv.width = Math.ceil(w * SPRITE_Q);
    cv.height = Math.ceil(h * SPRITE_Q);
    const g = cv.getContext('2d');
    g.setTransform(SPRITE_Q, 0, 0, SPRITE_Q, 0, 0);
    const vs = m.vox.map(function (v) { return rotVox(v, f, size); })
      .filter(function (v) { return v.z < k; })
      .sort(function (a, b) { return (a.x + a.y) - (b.x + b.y) || a.z - b.z; });
    for (const v of vs) drawCube(g, w / 2, CANVAS_OY, v);
    cv.dw = w; cv.dh = h; cv.ax = w / 2; cv.ay = ay;
    sprites.set(id, cv);
    return cv;
  }

  root.C4ART = { N: N, TW: TW, TH: TH, HW: HW, HH: HH, VS: VS, CANVAS_W: CANVAS_W, CANVAS_H: CANVAS_H,
    CANVAS_AX: CANVAS_AX, CANVAS_AY: CANVAS_AY, SPRITE_Q: SPRITE_Q, model: model, sprite: sprite, iso: iso,
    shade: shade, hash2: hash2, C: C };
})(typeof globalThis !== 'undefined' ? globalThis : this);
