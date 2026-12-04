// Campaign 4 drawing: the same voxel models and sprite baking as js/town.js (copied, so the town
// prototype stays as it is), plus the bakery, sawmill, log and plank. Drawing only: no rules here.
(function (root) {
  'use strict';
  // ---- Grid and projection. Units: one cell is 64 wide and 32 tall on screen. ----
  const N = 16;                 // cells per side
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

  function rotVox(v, f, W, H) {         // a voxel in a model's own footprint (W by H voxels), turned to facing f (as the valley turns)
    switch (f & 3) {
      case 0: return v;
      case 1: return { x: (H - 1) - v.y, y: v.x, z: v.z, c: v.c };
      case 2: return { x: (W - 1) - v.x, y: (H - 1) - v.y, z: v.z, c: v.c };
      default: return { x: v.y, y: (W - 1) - v.x, z: v.z, c: v.c };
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
  // Wardrobe per role: the colours of the shirt, hat and trousers, and an apron or a sack when the job has one.
  const ROLE = {
    none:        { shirt: 0x8a7a66, hat: 0x4a3a2a, pants: 0x35405a },
    builder:     { shirt: 0xe0782a, hat: 0xf2d13a, pants: 0x35405a },       // hi-vis and a yellow hard hat
    farmer:      { shirt: 0x6d9a3a, hat: 0xd9b45a, pants: 0x5a4a30, apron: 0x8a6a3a },   // green smock, straw hat
    baker:       { shirt: 0xf5f0e6, hat: 0xf5f0e6, pants: 0x3f3f47, apron: 0xd8d2c0 },   // white coat and cap
    miller:      { shirt: 0xe9e2cf, hat: 0x9d8c72, pants: 0x6b5a48, apron: 0xc8bca0 },   // flour-white
    woodcutter:  { shirt: 0xb83c2e, hat: 0x3d2f22, pants: 0x3d3a40 },                    // red check shirt
    quarrier:    { shirt: 0x7d7f84, hat: 0x5d5f63, pants: 0x3f3f47 },
    sawyer:      { shirt: 0x6a4a2e, hat: 0x3a2a1c, pants: 0x3a3a3a, apron: 0x4a3420 },
    fisher:      { shirt: 0x3e7fa6, hat: 0x2b5a78, pants: 0x35405a },
    hunter:      { shirt: 0x7a5a32, hat: 0x3d5a2a, pants: 0x4d3d2a },
    cowherd:     { shirt: 0xc9a77a, hat: 0x6b4a2a, pants: 0x5c4a3a },
    cheesemaker: { shirt: 0xfbf3dc, hat: 0xfbf3dc, pants: 0x4a4a52, apron: 0xf0e6b8 },
    courier:     { shirt: 0x8c7a5a, hat: 0x6b5a3a, pants: 0x4a4540, sack: true },
    mason:       { shirt: 0x9a9a92, hat: 0xb8a070, pants: 0x4a4a52, apron: 0x7a7a72 },   // grey stone dust and a leather apron
    wheelwright: { shirt: 0x7a5a32, hat: 0x3a2a1c, pants: 0x3a3028, apron: 0x5a4028 },
    trader:      { shirt: 0xb0503a, hat: 0x3a2a1c, pants: 0x3a3028, apron: 0xe0c070 },
    tailor:      { shirt: 0x7a4a9a, hat: 0x4a2e6a, pants: 0x3a3050, apron: 0x9a7ab8 },
    apothecary:  { shirt: 0x3f7a5a, hat: 0x2a5a3e, pants: 0x2a4a3e, apron: 0xe8e0c8 },
    'charcoal burner': { shirt: 0x4a4035, hat: 0x2a2620, pants: 0x3a3530 },
    miner:       { shirt: 0x6b6e74, hat: 0xe8c040, pants: 0x3f3f47 },                 // helmet with a lamp
    ironsmith:   { shirt: 0x5a2e22, hat: 0x2a1a14, pants: 0x2f2a28, apron: 0x3a2a22 },
    'pig keeper': { shirt: 0x9a7a52, hat: 0x6b5a3a, pants: 0x5a4a32, apron: 0x7a6040 },
    herbalist:   { shirt: 0x5f8f5f, hat: 0x8a6a3a, pants: 0x4a5a3a, apron: 0x6e8e4e },
    beekeeper:   { shirt: 0xf2f2e8, hat: 0xf2f2e8, pants: 0x4a4a4a },                  // a white veil
    butcher:     { shirt: 0xf2eee6, hat: 0xf2eee6, pants: 0x4a3a32, apron: 0xc8523a },
    chandler:    { shirt: 0xd9c7a0, hat: 0x8a6a3a, pants: 0x4a3a2a, apron: 0xf0e8cc },
    shepherd:    { shirt: 0x7a8a5a, hat: 0xd9b45a, pants: 0x5a4a32, apron: 0x6a5a3a },
    weaver:      { shirt: 0x4f6aa0, hat: 0x2f4a80, pants: 0x35405a, apron: 0xe8e0cc },
    barkeep:     { shirt: 0xb8603a, hat: 0xb8603a, pants: 0x3a2a1a, apron: 0xf0e8d8 },
    teacher:     { shirt: 0x3a5a8a, hat: 0x2a3a5a, pants: 0x2a2f3f },
    clerk:       { shirt: 0x4a4a52, hat: 0x2a2a30, pants: 0x3a3a42 },
    brewer:      { shirt: 0x8a5a2a, hat: 0x5a3a1a, pants: 0x3a2a1a, apron: 0xc8a040 },
    healer:      { shirt: 0xf2f2ea, hat: 0xf2f2ea, pants: 0x4a5a5a, apron: 0xd8e0d8 },
    guard:       { shirt: 0x6a6a74, hat: 0x4a4a52, pants: 0x3a3a42, apron: 0x5a4a32 },
    pressman:    { shirt: 0xb08a4a, hat: 0x6b5a3a, pants: 0x4a3a2a, apron: 0x8a6a3a },
    brassmaker:  { shirt: 0xb0883a, hat: 0x4a3a2a, pants: 0x3a3028, apron: 0x6a5030 },
    'rune scholar': { shirt: 0x3a3a6a, hat: 0x2a2a4a, pants: 0x2a2a3a, apron: 0x5a5a8a },
    'poultry keeper': { shirt: 0x9a8a5a, hat: 0x8a6a3a, pants: 0x4a3a2a, apron: 0x6a5a3a },
    forester: { shirt: 0x3f6a3a, hat: 0x2a4a2a, pants: 0x3a3028, apron: 0x5a4a30 }
  };
  C.star = 0xf4c542;                                   // the specialist's star (one voxel above the head)

  // The tool in hand for each job, and its head: [x0, y0, dz0, x1, y1, dz1, colour] relative to the hand.
  const TOOL = {
    hammer:  { handle: 1, head: [-1, -1, 0, 1, 2, 1, 'steel'] },
    pick:    { handle: 1, head: [-2, -1, 0, 2, 2, 1, 'steel'] },
    axe:     { handle: 1, head: [-1, -2, 0, 2, 0, 2, 'steel'] },
    hoe:     { handle: 1, head: [-1, -2, -1, 2, 1, 0, 'steel'] },
    sickle:  { handle: 0, head: [-1, 0, 0, 1, 2, 1, 'steel'] },
    peel:    { handle: 1, head: [-1, -2, -1, 2, 2, 0, 'wood'] },
    saw:     { handle: 1, head: [-2, 0, 0, 2, 1, 1, 'steel'] },
    rod:     { handle: 0, head: [0, 0, 0, 1, 1, 4, 'wood'] },
    bow:     { handle: 0, head: [1, -2, 0, 2, 2, 2, 'wood'] },
    stick:   { handle: 1, head: [0, 0, -2, 1, 1, 1, 'wood'] },
    pail:    { handle: 0, head: [-1, 0, -2, 1, 1, -1, 'steel'] },
    shears:  { handle: 0, head: [-1, 0, 0, 2, 1, 1, 'steel'] },
    bottle:  { handle: 0, head: [0, 0, 0, 1, 1, 2, 'glass'] }
  };
  // Which role works which building, and the tool that role carries.
  const ROLE_OF = { farm: 'farmer', barn: 'farmer', mill: 'miller', bakery: 'baker', sawmill: 'sawyer', fishery: 'fisher',
    hunting: 'hunter', pasture: 'cowherd', cheesemaker: 'cheesemaker', tailor: 'tailor', apothecary: 'apothecary', store: 'courier',
    hospital: 'healer', keep: 'guard', oilpress: 'pressman', brassworks: 'brassmaker', runetower: 'rune scholar', trading: 'trader', coop: 'poultry keeper', forester: 'forester',
    brewery: 'brewer', smithy: 'ironsmith', forge: 'ironsmith', charcoal: 'charcoal burner', mine: 'miner', mason: 'mason', sty: 'pig keeper',
    herbs: 'herbalist', apiary: 'beekeeper', counting: 'clerk', school: 'teacher', cart: 'wheelwright', market: 'trader', bar: 'barkeep' };
  const TOOL_OF = { farmer: 'hoe', miller: 'none', baker: 'peel', sawyer: 'saw', fisher: 'rod', hunter: 'bow', cowherd: 'stick',
    cheesemaker: 'pail', tailor: 'shears', apothecary: 'bottle', carrier: 'none', builder: 'hammer', woodcutter: 'axe', quarrier: 'pick', none: 'none',
    courier: 'none', mason: 'hammer', wheelwright: 'saw', trader: 'none', barkeep: 'none', butcher: 'none', chandler: 'none', shepherd: 'stick', weaver: 'none', healer: 'none', guard: 'stick', pressman: 'stick', brassmaker: 'hammer', 'rune scholar': 'none', 'poultry keeper': 'stick', forester: 'sickle', brewer: 'stick', ironsmith: 'hammer', 'charcoal burner': 'stick', miner: 'pick', 'pig keeper': 'stick', herbalist: 'sickle', beekeeper: 'none', teacher: 'none', clerk: 'none' };

  // A builder or worker. leg: 's' stands, 0 or 1 is a stride. tool: a TOOL name or 'none'. arm: 1 raises the tool.
  // carry: a load on the back. role: the wardrobe. star: a specialist's star above the head.
  // Genetic looks: hair and the colour of clothing (people with no job wear these).
  const HAIR = { dark: 0x2a1a10, fair: 0xe8c878, red: 0xa8462a };
  const CLOTH = { green: 0x4f8a3a, blue: 0x3e6aa0, brown: 0x8a6a3a };
  function personVox(leg, carry, tool, arm, role, star, sex, kid, hair, cloth) {
    const v = new Vox();
    const w = ROLE[role] || ROLE.none;
    const plain = role === 'none' || !role;
    const shirt = kid ? 0xf0b850 : (plain && cloth ? CLOTH[cloth] : w.shirt);
    const hat = kid ? 0xe0583a : (plain && hair ? HAIR[hair] : w.hat), pants = w.pants;
    const stride = leg === '1' ? 1 : 0;
    if (kid) {
      // a child: shorter legs, a brighter shirt, no tool
      v.box(4, 4, 0, 5, 5, 2, pants);
      v.box(5, 4, 0, 6, 5, 2, pants);
    } else if (sex === 'f') {
      // a woman: a skirt over the legs, and her hair under a head cloth
      v.box(3, 3, 0, 7, 7, 3, shirt === w.shirt ? 0x8a3a6a : pants);
      v.box(4, 4, 3, 6, 6, 4, shirt);
    } else if (leg === 's') {
      v.box(4, 4, 0, 5, 5, 4, pants);
      v.box(5, 4, 0, 6, 5, 4, pants);
    } else {
      v.box(4, 4 + stride, 0, 5, 5 + stride, 4, pants);
      v.box(5, 4 + (1 - stride), 0, 6, 5 + (1 - stride), 4, pants);
    }
    v.box(4, 4, 4, 6, 6, 8, shirt);                     // body
    if (w.apron) v.box(4, 3, 3, 6, 4, 7, w.apron);      // apron on the front
    v.box(3, 4, 4, 4, 6, 7, shirt);                     // left arm, down
    v.box(4, 4, 8, 6, 6, 10, C.skin);                   // head
    v.box(4, 4, 10, 6, 6, 11, hat);
    if (star) v.set(5, 5, 11, C.star);                  // a specialist's star: one voxel above the head
    if (carry) {
      if (w.sack) v.box(4, 2, 4, 6, 4, 8, 0x9c7a46);   // a sack on the back
      else v.box(4, 2, 5, 6, 4, 8, C.carry);           // a stone on the back
    }
    if (!TOOL[tool]) {
      v.box(6, 4, 4, 7, 6, 7, shirt);                   // right arm, down
    } else {
      const up = arm === 1;
      const zTop = up ? 10 : 7;
      v.box(6, 4, up ? 7 : 4, 7, 6, zTop, shirt);       // right arm, raised or down
      const t = TOOL[tool];
      if (t.handle) v.box(7, 4, zTop - 1, 8, 5, zTop, C.handle);
      const h = t.head, col = h[6] === 'steel' ? C.steel : h[6] === 'wood' ? C.handle : h[6] === 'glass' ? C.glass : C.handle;
      v.box(7 + h[0], 4 + h[1], zTop - 1 + h[2], 8 + h[3], 4 + h[4], zTop - 1 + h[5], col);
    }
    return v;
  }
  // The key that names a person's look: pose, load, tool, arm, role and star. Used by the page and the showcase.
  function personKey(o) {
    return ['person', o.leg || 's', o.carry ? 1 : 0, o.tool || 'none', o.arm || 0, o.role || 'none', o.star ? 1 : 0, o.sex || 'm', o.kid ? 1 : 0, o.hair || '', o.cloth || ''].join('-');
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
    } else if (key === 'caravan') {                        // the market caravan, one cell long (drawn two long): wagon, ox, driver and a merchant, heading +x
      v.box(0, 2, 2, 6, 8, 3, C.planks);
      v.box(0, 2, 3, 6, 3, 4, C.wood); v.box(0, 7, 3, 6, 8, 4, C.wood);
      v.box(0, 3, 4, 6, 7, 6, 0xe8dcc0); v.box(1, 4, 6, 5, 6, 7, 0xd4c6a4);
      for (const [wx, wy] of [[1, 1], [4, 1], [1, 8], [4, 8]]) v.box(wx, wy, 0, wx + 2, wy + 1, 2, C.handle);
      v.box(6, 4, 2, 7, 6, 3, C.handle);
      v.box(7, 3, 2, 10, 7, 5, 0x8a5a3c); v.box(9, 4, 4, 10, 6, 6, 0x6b4a30);
      v.box(7, 3, 0, 8, 4, 2, 0x6b4a30); v.box(7, 6, 0, 8, 7, 2, 0x6b4a30); v.box(9, 3, 0, 10, 4, 2, 0x6b4a30); v.box(9, 6, 0, 10, 7, 2, 0x6b4a30);
      v.box(5, 4, 4, 6, 6, 7, 0x4f78b8); v.box(5, 4, 7, 6, 6, 8, 0xe0c060);
      v.box(7, 8, 0, 8, 9, 3, 0x35405a); v.box(7, 8, 3, 8, 9, 6, 0xc8523a); v.box(7, 8, 6, 8, 9, 7, C.skin);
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
      return personVox(p[1], p[2] === '1', p[3], parseInt(p[4], 10), p[5] || 'none', p[6] === '1', p[7] || 'm', p[8] === '1', p[9] || '', p[10] || '').list();
    }
    return v.list();
  }

  // A model for a footprint of size x size cells: each voxel of the one-cell model becomes size x size voxels,
  // so a 2 x 2 building has a 20 x 20 voxel footprint (ten voxels per cell, as the rest of the art).
  // The page's voxels per cell for buildings: 10 (low) or 30 (high). People and props stay at 10.
  // People are drawn at half the size they were (their 10-voxel model on a 20-voxel grid, in the middle of the cell): the valley was crowded.
  const CREATURE_SCALE = 2;
  function isPerson(key) { return key.indexOf('person') === 0; }
  let RES = 10;
  function setRes(r) { RES = r === 30 ? 30 : 10; }
  function geom(res) { const hw = TW / (2 * res), hh = TH / (2 * res); return { hw: hw, hh: hh, vs: hw }; }

  // A designed building: its boxes (from js/c4-building-art.js) become voxels at this resolution. Only the shell is
  // kept (a voxel with an open side); at 30 voxels per cell the wall, roof and plank colours get a little speckle.
  function designVox(id, res) {
    const d = root.C4BUILDINGS && root.C4BUILDINGS[id];
    if (!d) return null;
    const pal = root.C4PALETTE || {}, tex = root.C4TEXTURED || [];
    const k = res / 10, cells = new Map();
    for (const b of d.boxes) {
      for (let x = Math.round(b[0] * k); x < Math.round(b[3] * k); x++)
        for (let y = Math.round(b[1] * k); y < Math.round(b[4] * k); y++)
          for (let z = Math.round(b[2] * k); z < Math.round(b[5] * k); z++)
            cells.set(x + ',' + y + ',' + z, { x: x, y: y, z: z, name: b[6] });
    }
    const out = [];
    const dirs = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
    for (const c of cells.values()) {
      const open = dirs.some(function (q) { return !cells.has((c.x + q[0]) + ',' + (c.y + q[1]) + ',' + (c.z + q[2])); });
      if (!open) continue;
      let col = parseInt(pal[c.name] || 'b8bcc2', 16);
      if (res >= 30 && tex.indexOf(c.name) >= 0) {
        const h = (Math.imul(c.x, 73856093) ^ Math.imul(c.y, 19349663) ^ Math.imul(c.z, 83492791)) & 0xffff;
        const sh = 0.92 + (h % 16) / 100;
        const r = Math.min(255, Math.floor(((col >> 16) & 255) * sh)), g = Math.min(255, Math.floor(((col >> 8) & 255) * sh)),
          bl = Math.min(255, Math.floor((col & 255) * sh));
        col = (r << 16) | (g << 8) | bl;
      }
      out.push({ x: c.x, y: c.y, z: c.z, c: col });
    }
    return out;
  }

  const modelCache = {};
  // One design axis (ds cells) laid out over n cells: a stretch repeats each voxel, a squeeze keeps one in every k.
  function remapAxis(c, n, ds) {
    if (n === ds) return [c];
    if (n > ds) { const k = n / ds, o = []; for (let d = 0; d < k; d++) o.push(c * k + d); return o; }
    return [Math.floor(c * n / ds)];
  }
  // A model for a footprint of w by h cells (w and h default to size, a square).
  function model(key, w, h, res) {
    w = w || 1; h = h || w;
    const designed = !!(root.C4BUILDINGS && root.C4BUILDINGS[key]);
    res = isPerson(key) ? 10 * CREATURE_SCALE : designed ? (res || RES) : 10;
    const id = key + '@' + w + 'x' + h + '@' + res;
    let m = modelCache[id];
    if (m) return m;
    let vox;
    if (designed) {
      const ds = root.C4BUILDINGS[key].size || 1;             // the design's own footprint, in cells
      vox = designVox(key, res);
      if (w !== ds || h !== ds) {
        const seen = new Map(), out = [];
        for (const v of vox) for (const x of remapAxis(v.x, w * res, ds * res)) for (const y of remapAxis(v.y, h * res, ds * res)) {
          const k = x + ',' + y + ',' + v.z;
          if (!seen.has(k)) { seen.set(k, true); out.push({ x: x, y: y, z: v.z, c: v.c }); }
        }
        vox = out;
      }
    } else {
      vox = buildVox(key);
      if (isPerson(key)) { const sh = 5 * (CREATURE_SCALE - 1); vox = vox.map(function (v) { return { x: v.x + sh, y: v.y + sh, z: v.z, c: v.c }; }); }
      else if (w > 1 || h > 1) {
        const out = [];
        for (const v of vox) for (let dx = 0; dx < w; dx++) for (let dy = 0; dy < h; dy++)
          out.push({ x: v.x * w + dx, y: v.y * h + dy, z: v.z, c: v.c });
        vox = out;
      }
    }
    let top = 0;
    for (const v of vox) if (v.z + 1 > top) top = v.z + 1;
    m = { vox: vox, top: top, w: w, h: h, res: res };
    modelCache[id] = m;
    return m;
  }

  // ---- Baking: one voxel as three faces, in the given geometry. ----
  function drawCube(g, ox, oy, v, G) {
    const cx = ox + (v.x - v.y) * G.hw;
    const cy = oy + (v.x + v.y + 1) * G.hh - (v.z + 1) * G.vs;
    const c = v.c;
    g.beginPath(); g.moveTo(cx, cy - G.hh); g.lineTo(cx + G.hw, cy); g.lineTo(cx, cy + G.hh); g.lineTo(cx - G.hw, cy); g.closePath();
    paint(g, shade(c, 1.12));
    g.beginPath(); g.moveTo(cx - G.hw, cy); g.lineTo(cx, cy + G.hh); g.lineTo(cx, cy + G.hh + G.vs); g.lineTo(cx - G.hw, cy + G.vs); g.closePath();
    paint(g, shade(c, 0.86));
    g.beginPath(); g.moveTo(cx, cy + G.hh); g.lineTo(cx + G.hw, cy); g.lineTo(cx + G.hw, cy + G.vs); g.lineTo(cx, cy + G.hh + G.vs); g.closePath();
    paint(g, shade(c, 0.66));
  }
  function paint(g, col) { g.fillStyle = col; g.fill(); g.strokeStyle = col; g.lineWidth = 0.35; g.stroke(); }

  const sprites = new Map();
  // A sprite for a footprint of size x size cells at a resolution. Its own anchor (ax, ay), size (dw, dh) and the
  // footprint's centre on the ground are stored on the canvas, so the page draws it in the right place.
  function sprite(key, f, k, w, h, res) {
    w = w || 1; h = h || w;
    const designed = !!(root.C4BUILDINGS && root.C4BUILDINGS[key]);
    res = isPerson(key) ? 10 * CREATURE_SCALE : designed ? (res || RES) : 10;
    const id = key + '|' + (f & 3) + '|' + k + '|' + w + 'x' + h + '|' + res;
    let cv = sprites.get(id);
    if (cv) return cv;
    const m = model(key, w, h, res);
    const G = geom(res);
    const quarter = (f & 1) === 1;                       // a quarter turn swaps the footprint's width and depth on screen
    const vw = quarter ? h : w, vh = quarter ? w : h;     // the footprint as it shows, in cells
    const SX = res * vw, SY = res * vh;                  // voxels across it
    const width = (vw + vh) * TW / 2 + 8;                // on screen, a cell is TW wide along each side
    const oy = Math.ceil(m.top * G.vs) + 4;              // room for the tallest voxel
    const ay = oy + (SX + SY) / 2 * G.hh;
    const hgt = Math.ceil(oy + (SX + SY) * G.hh + 4);
    cv = document.createElement('canvas');
    cv.width = Math.ceil(width * SPRITE_Q);
    cv.height = Math.ceil(hgt * SPRITE_Q);
    const g = cv.getContext('2d');
    g.setTransform(SPRITE_Q, 0, 0, SPRITE_Q, 0, 0);
    const vs = m.vox.map(function (v) { return rotVox(v, f, res * w, res * h); })
      .filter(function (v) { return v.z < k; })
      .sort(function (a, b) { return (a.x + a.y) - (b.x + b.y) || a.z - b.z; });
    const ox = SY * G.hw + 4;                            // the footprint's far corner sits at the left edge
    for (const v of vs) drawCube(g, ox, oy, v, G);
    // the anchor is the footprint's centre on the ground: (SX/2, SY/2) in voxels. Its x is (SX - SY)/2 cells' worth from
    // the far corner, which is only zero for a square footprint (a 1x2 hut was drawn half a cell off, swinging side to side as the valley turned)
    cv.dw = width; cv.dh = hgt; cv.ax = ox + (SX - SY) / 2 * G.hw; cv.ay = ay;
    sprites.set(id, cv);
    return cv;
  }

  root.C4ART = { N: N, TW: TW, TH: TH, HW: HW, HH: HH, VS: VS, CANVAS_W: CANVAS_W, CANVAS_H: CANVAS_H,
    CANVAS_AX: CANVAS_AX, CANVAS_AY: CANVAS_AY, SPRITE_Q: SPRITE_Q, model: model, sprite: sprite, iso: iso,
    setRes: setRes, designVox: designVox, geom: geom, personKey: personKey, ROLE: ROLE, TOOL: TOOL, ROLE_OF: ROLE_OF, TOOL_OF: TOOL_OF,
    shade: shade, hash2: hash2, C: C };
})(typeof globalThis !== 'undefined' ? globalThis : this);
