"""Hi-res drawings, batch 5 of the queue: the cart house and the hospital (three stages each), the market, the trading post and the keep (one stage each).
Forty voxels to the cell, 80 across, +y lit.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, brick_wall, gable_roof, cone, grass_ground, tufts, smoke_states, smoke_frame, chimney)  # noqa: E402
from c4_hires_chain import board_wall, fence_line, timber_floor  # noqa: E402
from c4_hires_homes import plaster_wall, door_cut, window  # noqa: E402
from c4_hires_works import cobbles  # noqa: E402
from c4_hires_batch3 import cart as plain_cart  # noqa: E402

Z0 = 3
PAL.update({'awnR': '#c8323a', 'awnW': '#f6f1e0', 'awnB': '#4f78b8', 'awnY': '#f4c542', 'canvas': '#e8dcc0', 'canvas2': '#d4c6a4', 'coinG': '#f4c542', 'coinG2': '#ffe28a',
            'crossR': '#c8323a', 'sheet': '#f6f1e0', 'sheet2': '#e2dccd', 'canopy': '#4f9a4a', 'canopy2': '#3f7a3a', 'slateR': '#4a4e5a', 'slateR2': '#3e424e', 'slateR3': '#585d6a',
            'banner': '#c8323a', 'banner2': '#f4c542', 'skin': '#f0c49a', 'tyre': '#5a5e6a', 'hay': '#e4c25a'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

B5_PROMPTS = {
    'market': {
        'original': 'A counting house with a striped awning, crates of goods and a weighing scale on an open square, storybook folk style.',
        'expanded': ('A two-by-two market (the bank) at forty voxels to the cell (80 across), one stage. An open cobbled square with three stalls under striped red, blue and gold awnings, '
                     'crates and sacks of goods, a big weighing scale whose pans swing as coins are counted, a coin table, bunting that flutters between poles and a covered caravan wagon waiting at the edge.'),
        'tiers': ['The Market: one stage (the market has no tiers; more markets bring more caravans).'],
        'moving': ['the scale swings (scale)', 'the bunting flutters (scale)', 'coins glint (scale)']},
    'cart': {
        'original': 'A two-wheeled wooden cart with a bed of timber, side rails and a load of hay, storybook folk style.',
        'expanded': ('A two-by-two cart house at forty voxels to the cell (80 across), three stages. A wheelwright\'s open timber shed with a thatched roof, a half-built cart on trestles, '
                     'spoked wheels that turn on a stand, a rack of rims and iron tyres, a small forge fire for the tyres and a finished cart loaded with hay outside.'),
        'tiers': ['Stage 1, the Cart House: the shed, a cart on trestles, a wheel stand and a finished cart.',
                  'Stage 2, the Wheelwright: a longer shed, a second cart and a rack of rims.',
                  'Stage 3, the Cart Works: a loft, a third cart, a stack of iron tyres and a tyre fire.'],
        'moving': ['the wheel turns (wheel)', 'the tyre fire glows and smokes (work)']},
    'trading': {
        'original': 'A two-by-two trading post: a planked square, two stalls with striped awnings, crates and a steel scale, storybook folk style.',
        'expanded': ('A two-by-two trading post at forty voxels to the cell (80 across), one stage. A plank-floored square with a small timber counter house, a hanging sign that swings, '
                     'two stalls under striped awnings, crates, barrels and a steel scale that swings. (It is an old building that no longer trades; the market took its work.)'),
        'tiers': ['The Trading Post: one stage.'],
        'moving': ['the sign swings (sign)', 'the scale swings (scale)']},
    'hospital': {
        'original': 'A two-by-two hospital: cream walls, a red roof, a glowing window with a cross, a dark door and a bed under a green canopy in the yard, storybook folk style.',
        'expanded': ('A two-by-two hospital at forty voxels to the cell (80 across), three stages. A cream plaster hall under a red roof with a red cross over the door, glowing windows, '
                     'a bed with white sheets under a green canopy in the yard, a herb bed and a lamp on a post that glows. A chimney smokes softly.'),
        'tiers': ['Stage 1, the Sick House: the hall, a cross, a bed under a canopy.',
                  'Stage 2, the Infirmary: a longer hall, a second canopy bed and a herb bed.',
                  'Stage 3, the Hospital: an upper ward with windows and a third bed.'],
        'moving': ['the windows and lamp glow (lamp)', 'the canopies sway (work)']},
    'keep': {
        'original': 'A two-by-two keep: stone walls, a dark battlement roof, two small towers and a dark gate, storybook folk style.',
        'expanded': ('A two-by-two keep at forty voxels to the cell (80 across), one stage. A grey stone gatehouse wall with a dark gate and a raised portcullis, battlements along the top, '
                     'two round corner towers with slate cones, a squat stone keep behind them, red-and-gold banners that flutter and a watchman who walks the battlement.'),
        'tiers': ['The Keep: one stage.'],
        'moving': ['the banners flutter (flag)', 'a watchman walks the wall (watch)']},
}
DISPLAY = {'market': 'Market', 'cart': 'Cart house', 'trading': 'Trading post', 'hospital': 'Hospital', 'keep': 'Keep'}
TIER_NAMES = {'cart': ['The Cart House', 'The Wheelwright', 'The Cart Works'], 'hospital': ['The Sick House', 'The Infirmary', 'The Hospital']}


def meta(sp, key, t, descs):
    P = B5_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][min(t, len(P['tiers'])) - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


def glow3(sp, boxes, prefix='glow'):
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('glow', 'glow2'), 'C': ('glow2', 'glow')}.items():
        for (x, y, z) in boxes:
            sp.box(x, y, z, x + 1, y + 1, z + 1, c1 if (x + z) % 3 else c2, prefix + key)
    sp.mark_state(prefix + 'A', prefix + 'B', prefix + 'C')


def stall(sp, x, y, w, awn, goods, tag='body'):
    """A stall facing +y: a counter, two poles and a striped awning."""
    sp.box(x, y, Z0, x + w, y + 5, Z0 + 5, 'wood2')
    sp.box(x, y, Z0 + 5, x + w, y + 5, Z0 + 6, 'wood3')
    for px in (x, x + w - 1):
        sp.box(px, y + 5, Z0, px + 1, y + 6, Z0 + 15, 'wood2')
        sp.box(px, y, Z0, px + 1, y + 1, Z0 + 15, 'wood2')
    for k in range(w):
        sp.box(x + k, y - 1, Z0 + 15 + (0), x + k + 1, y + 7, Z0 + 16, awn[(k // 2) % 2])
    for k, cc in enumerate(goods):
        sp.box(x + 1 + k * 3, y + 1, Z0 + 6, x + 3 + k * 3, y + 4, Z0 + 8 + (k % 2), cc)


def spoked(R, cx, cz, y, r, rot_deg, spokes=8, thick=2, rim='wood2', spoke='wood', hub='iron'):
    """A wheel in the x-z plane at depth y: a rim, spokes and a hub, turned by rot_deg."""
    n = int(r * 8)
    for i in range(n * 2):
        a = 2 * math.pi * i / (n * 2)
        for dr in (0, 1):
            x, z = int(round(cx + math.cos(a) * (r - dr))), int(round(cz + math.sin(a) * (r - dr)))
            for dy in range(thick):
                R.set(x, y + dy, z, col(rim))
    for s in range(spokes):
        a = math.radians(rot_deg + s * 360.0 / spokes)
        for k in range(1, int(r)):
            x, z = int(round(cx + math.cos(a) * k)), int(round(cz + math.sin(a) * k))
            for dy in range(thick):
                R.set(x, y + dy, z, col(spoke))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dy in range(thick):
                R.set(int(cx) + dx, y + dy, int(cz) + dz, col(hub))


def cart_model(sp, x, y, w=20, d=10, load='hay', wheel_tag=None):
    """A finished two-wheeled cart standing with its bed along x."""
    sp.box(x, y, Z0 + 4, x + w, y + d, Z0 + 5, 'planks')
    for (a, b, c_, e) in ((0, 0, w, 1), (0, d - 1, w, d), (0, 0, 1, d), (w - 1, 0, w, d)):
        sp.box(x + a, y + b, Z0 + 5, x + c_, y + e, Z0 + 8, 'wood2')
    sp.box(x + w, y + d // 2 - 1, Z0 + 5, x + w + 8, y + d // 2 + 1, Z0 + 6, 'wood3')
    R = Raster()
    for wy in (y - 2, y + d + 1):
        spoked(R, x + w // 2, Z0 + 4, wy, 4.5, 15, 8, 2)
    sp.raster(R)
    if load == 'hay':
        sp.box(x + 1, y + 1, Z0 + 5, x + w - 1, y + d - 1, Z0 + 11, 'hay')
        sp.box(x + 3, y + 2, Z0 + 11, x + w - 3, y + d - 2, Z0 + 13, 'straw')


# ------------------------------------------------------------------ the market

def build_market():
    sp = Spec('market4x-t1', 'Market', 80)
    grass_ground(sp)
    cobbles(sp, 4, 4, 76, 76, 101)
    tufts(sp, lambda x, y: x < 3 or x > 77 or y < 3 or y > 77, 14, 501)
    stall(sp, 8, 8, 20, ('awnR', 'awnW'), ('crate', 'meat', 'crate', 'yellowC' if 'yellowC' in PAL else 'straw', 'crate'))
    stall(sp, 32, 8, 20, ('awnB', 'awnW'), ('crate', 'greenR' if 'greenR' in PAL else 'green', 'crate', 'bread', 'crate'))
    stall(sp, 56, 8, 18, ('awnY', 'awnR'), ('crate', 'wheat', 'crate', 'crate'))
    # crates and sacks
    for k in range(4):
        sp.box(10 + k * 6, 28, Z0, 15 + k * 6, 33, Z0 + 5, 'crate')
        sp.box(10 + k * 6, 28, Z0 + 4, 15 + k * 6, 33, Z0 + 5, 'wood3')
    for k in range(3):
        sp.ell(62 + k * 4, 30, Z0 + 3, 3, 3, 3.4, 'canvas' if k % 2 else 'canvas2')
    # the big scale in the middle of the square: pans swing
    sp.box(35, 42, Z0, 39, 46, Z0 + 4, 'wood2')
    sp.box(36, 43, Z0 + 4, 38, 45, Z0 + 24, 'iron2')
    sp.box(24, 43, Z0 + 24, 50, 45, Z0 + 26, 'iron2', 'scale')
    for sx in (24, 49):
        sp.box(sx, 43, Z0 + 14, sx + 1, 45, Z0 + 24, 'rope', 'scale')
        sp.disc(sx + 0.5, 44, Z0 + 12, 4, 4, 'steel' if 'steel' in PAL else 'iron2', 'scale', 2)
    sp.box(26, 43, Z0 + 14, 31, 45, Z0 + 15, 'coinG', 'scale')
    sp.box(44, 43, Z0 + 14, 48, 45, Z0 + 15, 'wood', 'scale')
    # a coin table with coins that glint
    sp.box(10, 50, Z0, 26, 58, Z0 + 5, 'wood2')
    sp.box(10, 50, Z0 + 5, 26, 58, Z0 + 6, 'wood3')
    for k in range(5):
        sp.disc(12 + k * 3, 54, Z0 + 6, 1.4, 1.4, 'coinG', 'body', 1 + k % 3)
    for k in range(2):
        sp.box(13 + k * 6, 53, Z0 + 9, 14 + k * 6, 54, Z0 + 10, 'coinG2', 'scale') if False else None
    # bunting between poles
    for px in (6, 74):
        sp.box(px, 66, Z0, px + 1, 67, Z0 + 20, 'wood2')
    for k in range(14):
        x = 8 + k * 5
        z = Z0 + 18 - int(4 * math.sin(math.pi * k / 13.0))
        sp.box(x, 66, z, x + 1, 67, z + 1, 'rope', 'bunt')
        sp.box(x, 66, z - 3, x + 3, 67, z, ('awnR', 'awnY', 'awnB', 'awnW')[k % 4], 'bunt')
    # the caravan wagon at the edge
    sp.box(50, 50, Z0 + 4, 74, 62, Z0 + 5, 'planks')
    for k in range(10):
        rr = 5.5 * math.sqrt(max(0.0, 1 - ((k - 5) / 5.5) ** 2))
        sp.box(51, int(56 - rr), Z0 + 5 + k, 73, int(56 + rr) + 1, Z0 + 6 + k, 'canvas' if k % 2 else 'canvas2') if False else None
    for z in range(6):
        w_ = [6, 5, 4, 3, 2, 1][z]
        sp.box(50, 56 - w_, Z0 + 5 + z + 3, 74, 56 + w_, Z0 + 6 + z + 3, 'canvas' if z % 2 else 'canvas2')
    sp.box(50, 50, Z0 + 5, 51, 62, Z0 + 8, 'wood2')
    sp.box(73, 50, Z0 + 5, 74, 62, Z0 + 8, 'wood2')
    R = Raster()
    for wy in (48, 62):
        for wx in (56, 68):
            spoked(R, wx, Z0 + 4, wy, 5, 10, 8, 2)
    sp.raster(R)
    sp.box(40, 55, Z0 + 5, 50, 57, Z0 + 6, 'wood3')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=6)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    pans = [0, 1, 2, 1, 0, -1, -2, -1]
    sp.anim('scale', 8, 3, 'The pans of the scale swing, and the bunting flutters.', lambda f: {'scale': (0, 0, pans[f % 8]), 'bunt': (0, 0, WAVE[(f + 2) % 8])}, True)
    sp.anim('work', 8, 3, 'The market at work: the scale swings and the bunting flutters.', lambda f: {'scale': (0, 0, pans[f % 8]), 'bunt': (0, 0, WAVE[(f + 2) % 8])}, True)
    return meta(sp, 'market', 1, ['The Market: a cobbled square with striped stalls, crates, a big swinging scale, a coin table, bunting and a caravan wagon.'])


# ------------------------------------------------------------------ the trading post

def build_trading():
    sp = Spec('trading4x-t1', 'Trading post', 80)
    grass_ground(sp)
    timber_floor_area = Raster()
    for y in range(4, 76):
        for x in range(4, 76):
            timber_floor_area.set(x, y, 2, col('planks' if (x // 4 + y // 12) % 2 else 'wood'))
    sp.raster(timber_floor_area)
    tufts(sp, lambda x, y: x < 3 or x > 77, 10, 511)
    # the counter house
    W = Raster()
    board_wall(W, 8, 8, Z0, 44, 26, Z0 + 12, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=1, fill='wood')
    door_cut(W, 22, 25, Z0, 8, 10)
    sp.raster(W)
    wins = [(x, 25, z) for (x, z) in window(sp, 34, 25, Z0 + 4, 6, 6, shutters=True)]
    Rr = Raster()
    gable_roof(Rr, 8, 8, 44, 26, Z0 + 12, pitch=1.0, overhang=2, cols=('roof', 'roof2', 'roof3'), gable_fill='wood2')
    sp.raster(Rr)
    glow3(sp, wins)
    # a hanging sign that swings
    sp.box(44, 26, Z0 + 10, 46, 28, Z0 + 16, 'wood2')
    sp.box(44, 26, Z0 + 15, 56, 28, Z0 + 16, 'wood2')
    sp.box(48, 26, Z0 + 10, 54, 27, Z0 + 15, 'awnY', 'sign')
    sp.box(50, 27, Z0 + 11, 52, 28, Z0 + 14, 'dark', 'sign')
    stall(sp, 8, 36, 20, ('awnR', 'awnW'), ('crate', 'wheat', 'crate', 'bread', 'crate'))
    stall(sp, 34, 36, 20, ('awnB', 'awnW'), ('crate', 'greenR' if 'greenR' in PAL else 'green', 'crate', 'meat'))
    for k in range(4):
        sp.box(58 + (k % 2) * 8, 36 + (k // 2) * 7, Z0, 63 + (k % 2) * 8, 41 + (k // 2) * 7, Z0 + 5, 'crate')
    for k in range(3):
        sp.disc(12 + k * 8, 62, Z0, 3.6, 3.6, 'wood2', 'body', 8)
        sp.disc(12 + k * 8, 62, Z0 + 8, 3.0, 3.0, 'wood', 'body', 1)
    # the steel scale
    sp.box(54, 56, Z0, 60, 62, Z0 + 3, 'wood2')
    sp.box(56, 58, Z0 + 3, 58, 60, Z0 + 18, 'iron2')
    sp.box(46, 58, Z0 + 18, 68, 60, Z0 + 19, 'iron2', 'scale')
    for sx in (46, 67):
        sp.box(sx, 58, Z0 + 13, sx + 1, 60, Z0 + 18, 'rope', 'scale')
        sp.disc(sx + 0.5, 59, Z0 + 11, 3.4, 3.4, 'steel' if 'steel' in PAL else 'iron2', 'scale', 2)
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=6)
    swing = [0, 1, 2, 1, 0, -1, -2, -1]
    base = {'glowA': (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(base), True)
    sp.anim('sign', 8, 3, 'The sign swings on its bracket.', lambda f: dict(base, sign=(swing[f % 8], 0, 0)), True)
    sp.anim('scale', 8, 3, 'The scale pans swing.', lambda f: dict(base, scale=(0, 0, swing[f % 8])), True)
    sp.anim('work', 8, 3, 'The post at work: the sign swings, the scale swings and the window glows.', lambda f: {'glow' + 'ABAC'[f % 4]: (0, 0, 0), 'sign': (swing[f % 8], 0, 0), 'scale': (0, 0, swing[(f + 3) % 8])}, True)
    return meta(sp, 'trading', 1, ['The Trading Post: a plank square with a counter house, a swinging sign, two stalls, crates, barrels and a steel scale.'])


# ------------------------------------------------------------------ the cart house

def build_cart(t):
    sp = Spec('cart4x-t%d' % t, 'Cart house, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 111 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 20, 521 + t)
    x1 = 46 if t < 2 else 56
    zw = Z0 + 14
    # an open shed: posts, a back wall, a thatched roof
    Wb = Raster()
    board_wall(Wb, 8, 8, Z0, x1, 12, zw, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=1, fill='wood')
    sp.raster(Wb)
    for px in range(8, x1 + 1, 12):
        sp.box(px, 30, Z0, px + 2, 32, zw, 'wood2')
        sp.box(px, 8, Z0, px + 2, 10, zw, 'wood2')
    sp.box(8, 30, zw - 2, x1 + 2, 32, zw, 'wood')
    top = zw
    if t >= 3:
        U = Raster()
        board_wall(U, 8, 8, zw, x1, 32, zw + 9, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=0, fill='wood')
        for z in range(zw + 3, zw + 7):
            for x in range(22, 32):
                U.erase(x, 31, z)
        sp.raster(U)
        top = zw + 9
    Rr = Raster()
    gable_roof(Rr, 7, 7, x1 + 2, 33, top, pitch=1.0, overhang=1, cols=('thatch', 'thatch2', 'thatch'), gable_fill='wood2')
    sp.raster(Rr)
    chimney(sp, x1 - 6, 10, 4, 24 + (9 if t >= 3 else 0))
    smoke_states(sp, [(x1 - 4, 12, Z0 + 26 + (9 if t >= 3 else 0))], ages=6, rise=2.4, drift=(0.8, 0.1), r0=1.4, grow=0.4)
    # a half-built cart on trestles inside the shed (the bed, one wheel off)
    sp.box(12, 16, Z0, 14, 18, Z0 + 4, 'wood2')
    sp.box(30, 16, Z0, 32, 18, Z0 + 4, 'wood2')
    sp.box(11, 14, Z0 + 4, 33, 24, Z0 + 5, 'planks')
    for k in range(3):
        sp.box(11 + k * 11, 14, Z0 + 5, 12 + k * 11, 24, Z0 + 8, 'wood2')
    # the wheel stand: a spoked wheel in four poses
    for k in range(4):
        R = Raster()
        spoked(R, 38 if t < 2 else 46, Z0 + 11, 20, 8, k * 11.25, 8, 2)
        sp.raster(R, 'wh%d' % k)
    sp.mark_state('wh0', 'wh1', 'wh2', 'wh3')
    sp.box(36 if t < 2 else 44, 20, Z0, 38 if t < 2 else 46, 24, Z0 + 11, 'wood2')
    # a rack of rims leaning at the side wall, a stack of tyres
    for k in range(4):
        sp.disc(14 + k * 3, 12, Z0 + 1, 5, 1.3, 'wood', 'body', 2) if False else None
        R2 = Raster()
        spoked(R2, 14, Z0 + 6, 12 + k * 2, 5, 0, 0, 1, 'wood', 'wood', 'wood')
        sp.raster(R2)
    for k in range(3 if t < 3 else 5):
        sp.disc(x1 - 10, 22, Z0 + k * 2, 5, 5, 'tyre', 'body', 1)
        sp.disc(x1 - 10, 22, Z0 + k * 2, 3.6, 3.6, 'dirt', 'body', 1) if False else None
    # glow of a small tyre fire in front
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('hot' if 'hot' in PAL else 'glow3', 'glow3'), 'C': ('glow', 'glow2')}.items():
        for k in range(8):
            a = k * math.pi / 4
            x, y = int(60 + math.cos(a) * 3), int(50 + math.sin(a) * 3)
            sp.box(x, y, Z0 + 1, x + 2, y + 2, Z0 + 3 + (k % 2), c1 if k % 2 else c2, 'glow' + key)
    sp.mark_state('glowA', 'glowB', 'glowC')
    sp.disc(60, 50, Z0, 6, 6, 'stone2', 'body', 1)
    # finished carts outside
    cart_model(sp, 10, 44, 20, 10, 'hay')
    if t >= 2:
        cart_model(sp, 10, 62, 20, 10, 'none')
    if t >= 3:
        cart_model(sp, 40, 62, 20, 10, 'hay')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 40, 4, 76, h=7)
    fence_line(sp, 76, 40, 76, 76, h=7)
    wheel = lambda f: {'wh%d' % (f % 4): (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict({'glowA': (0, 0, 0)}, **wheel(0)), True)
    sp.anim('wheel', 4, 3, 'The wheel turns on its stand.', lambda f: dict({'glowA': (0, 0, 0)}, **wheel(f)), True)
    sp.anim('work', 8, 3, 'The wheelwright at work: the wheel turns, the tyre fire glows and the chimney smokes.',
            lambda f: dict({'glow' + 'ABCBABCB'[f % 8]: (0, 0, 0)}, **wheel(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'cart', t, ['The Cart House: an open timber shed with a half-built cart, a turning wheel and a finished cart outside.',
                                'The Wheelwright: a longer shed, a second cart and a rack of rims.',
                                'The Cart Works: a loft, a third cart and a stack of iron tyres.'])


# ------------------------------------------------------------------ the hospital

def bed(sp, x, y, tag='body', canopy=True):
    sp.box(x, y, Z0, x + 12, y + 7, Z0 + 3, 'wood2')
    sp.box(x + 1, y + 1, Z0 + 3, x + 11, y + 6, Z0 + 5, 'sheet')
    sp.box(x + 1, y + 1, Z0 + 5, x + 4, y + 6, Z0 + 6, 'sheet2')
    if canopy:
        for (px, py) in ((x, y), (x + 11, y), (x, y + 6), (x + 11, y + 6)):
            sp.box(px, py, Z0 + 3, px + 1, py + 1, Z0 + 14, 'wood2')
        for k in range(14):
            sp.box(x - 1 + k * 1 if k < 13 else x + 12, y - 1, Z0 + 14, x + k + 0, y + 8, Z0 + 15, 'canopy' if k % 2 else 'canopy2', tag)
        sp.box(x - 1, y - 1, Z0 + 14, x + 13, y + 8, Z0 + 15, 'canopy', tag)
        for k in range(14):
            sp.box(x - 1 + k, y + 7, Z0 + 11, x + k, y + 8, Z0 + 14, 'canopy' if k % 2 else 'canopy2', tag)


def build_hospital(t):
    sp = Spec('hospital4x-t%d' % t, 'Hospital, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 42, 76, 76, 121 + t)
    tufts(sp, lambda x, y: y < 40 or x < 3 or x > 77, 20, 531 + t)
    x1 = 46 if t < 2 else 54
    zw = Z0 + 13
    W = Raster()
    plaster_wall(W, 8, 8, Z0, x1, 32, zw)
    door_cut(W, 13, 31, Z0, 8, 11)
    sp.raster(W)
    wins = []
    for wx in (30, 38):
        wins += [(x, 31, z) for (x, z) in window(sp, wx, 31, Z0 + 5, 6, 6, shutters=False)]
    # a white board with a red cross by the door
    sp.box(19, 31, Z0 + 3, 26, 32, Z0 + 12, 'sheet')
    for (dx, dz) in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (0, -2), (0, 2), (-2, 0), (2, 0)):
        sp.box(22 + dx, 32, Z0 + 7 + dz, 23 + dx, 33, Z0 + 8 + dz, 'crossR')
    top = zw
    if t >= 3:
        U = Raster()
        timber_floor(U, 8, 8, x1, 32, zw, 10, 10)
        sp.raster(U)
        for wx in (14, 24, 34, 44):
            wins += [(x, 32, z) for (x, z) in window(sp, wx, 32, zw + 2, 4, 5)]
        top = zw + 10
    Rr = Raster()
    gable_roof(Rr, 8, 8, x1, 32, top, pitch=1.0, overhang=2, cols=('roof', 'roof2', 'roof3'), gable_fill='cream')
    sp.raster(Rr)
    glow3(sp, wins)
    chimney(sp, x1 - 6, 10, 4, 28 + (10 if t >= 3 else 0))
    smoke_states(sp, [(x1 - 4, 12, Z0 + 30 + (10 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # beds under canopies in the yard, a herb bed, a lamp on a post
    bed(sp, 8, 40, 'canopy')
    if t >= 2:
        bed(sp, 26, 40, 'canopy')
    if t >= 3:
        bed(sp, 44, 40, 'canopy')
    H = Raster()
    for y in range(56, 68):
        for x in range(8, 30):
            H.set(x, y, 2, col('soil2'))
    for y in range(58, 66, 2):
        for x in range(10, 28):
            if hf(x, y, 5) > .25:
                H.set(x, y, 3, col('herb') if (x // 3) % 2 else col('herb2'))
                if hf(x, y, 6) > .6:
                    H.set(x, y, 4, col('lavender') if 'lavender' in PAL else col('petal'))
    sp.raster(H)
    sp.box(60, 54, Z0, 62, 56, Z0 + 20, 'wood2')
    sp.box(58, 52, Z0 + 20, 64, 58, Z0 + 21, 'dark')
    for key, (c1, c2) in {'A': ('lantern', 'glow2'), 'B': ('glow2', 'lantern'), 'C': ('glow', 'glow2')}.items():
        sp.box(59, 53, Z0 + 16, 63, 57, Z0 + 20, c1, 'lamp' + key)
    sp.mark_state('lampA', 'lampB', 'lampC')
    sp.box(66, 58, Z0, 76, 62, Z0 + 3, 'wood3')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 42, 4, 76, h=7)
    fence_line(sp, 76, 42, 76, 76, h=7)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'glowA': (0, 0, 0), 'lampA': (0, 0, 0)}, True)
    sp.anim('lamp', 6, 3, 'The lamp and the windows glow softly.', lambda f: {'glow' + 'ABCBAC'[f % 6]: (0, 0, 0), 'lamp' + 'ABCBAC'[f % 6]: (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The hospital at work: the lamp and windows glow, the canopies sway and the chimney smokes.',
            lambda f: dict({'glow' + 'ABCBABCB'[f % 8]: (0, 0, 0), 'lamp' + 'ABCBABCB'[f % 8]: (0, 0, 0), 'canopy': (WAVE[f % 8], 0, 0)}, **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'hospital', t, ['The Sick House: a cream hall with a red cross, glowing windows, a bed under a canopy and a herb bed.',
                                    'The Infirmary: a longer hall, a second canopy bed.',
                                    'The Hospital: an upper ward with windows and a third bed.'])


# ------------------------------------------------------------------ the keep

def tower(sp, cx, cy, r, h, cone_h=14):
    for k in range(h):
        rr = r + (1 if k >= h - 2 else 0)
        sp.disc(cx, cy, Z0 + k, rr, rr, 'stone' if (k // 3) % 2 else 'stone2', 'body', 1)
    # crenels round the top
    for i in range(16):
        if i % 2 == 0:
            a = 2 * math.pi * i / 16
            x, y = int(cx + math.cos(a) * (r + 1)), int(cy + math.sin(a) * (r + 1))
            sp.box(x, y, Z0 + h, x + 2, y + 2, Z0 + h + 3, 'stone3')
    # slit windows
    sp.box(int(cx) - 1, int(cy + r), Z0 + 8, int(cx) + 1, int(cy + r) + 1, Z0 + 14, 'dark')


def build_keep():
    sp = Spec('keep4x-t1', 'Keep', 80)
    grass_ground(sp)
    cobbles(sp, 8, 8, 72, 72, 131)
    tufts(sp, lambda x, y: x < 3 or x > 77 or y < 3 or y > 77, 16, 541)
    # the squat keep behind
    W = Raster()
    brick_wall(W, 18, 8, Z0, 62, 36, Z0 + 26, stone=('stone', 'stone2', 'stone3'))
    sp.raster(W)
    for k in range(11):
        sp.box(18 + k * 4, 8, Z0 + 26, 20 + k * 4, 10, Z0 + 29, 'stone3')
        sp.box(18 + k * 4, 34, Z0 + 26, 20 + k * 4, 36, Z0 + 29, 'stone3')
    for k in range(7):
        sp.box(18, 8 + k * 4, Z0 + 26, 20, 10 + k * 4, Z0 + 29, 'stone3')
        sp.box(60, 8 + k * 4, Z0 + 26, 62, 10 + k * 4, Z0 + 29, 'stone3')
    for wx in (26, 38, 50):
        for z in range(Z0 + 14, Z0 + 20):
            sp.box(wx, 35, z, wx + 2, 36, z + 1, 'dark')
    sp.box(18, 8, Z0 + 26, 62, 36, Z0 + 27, 'wood2')
    # the front curtain wall with a gate and a raised portcullis; battlements; the wall walk
    Wf = Raster()
    brick_wall(Wf, 8, 60, Z0, 72, 68, Z0 + 16, stone=('stone', 'stone2', 'stone3'))
    for z in range(Z0, Z0 + 12):
        for x in range(33, 47):
            for y in range(60, 68):
                Wf.erase(x, y, z)
    sp.raster(Wf)
    sp.box(32, 60, Z0 + 12, 48, 68, Z0 + 16, 'stone3')
    for k in range(7):
        sp.box(8 + k * 4, 66, Z0 + 16, 10 + k * 4, 68, Z0 + 19, 'stone3')
        sp.box(46 + k * 4, 66, Z0 + 16, 48 + k * 4, 68, Z0 + 19, 'stone3')
    sp.box(8, 60, Z0 + 16, 72, 66, Z0 + 17, 'wood2')
    for k in range(5):
        sp.box(34 + k * 3, 66, Z0 + 3, 35 + k * 3, 67, Z0 + 12, 'iron2')
    sp.box(33, 66, Z0 + 9, 47, 67, Z0 + 10, 'iron2')
    sp.box(33, 66, Z0 + 5, 47, 67, Z0 + 6, 'iron2')
    # side walls
    Ws = Raster()
    brick_wall(Ws, 8, 36, Z0, 14, 62, Z0 + 14, stone=('stone', 'stone2', 'stone3'))
    brick_wall(Ws, 66, 36, Z0, 72, 62, Z0 + 14, stone=('stone', 'stone2', 'stone3'))
    sp.raster(Ws)
    # two round towers at the front corners with slate cones
    for cx in (12, 68):
        tower(sp, cx, 64, 8, 24)
        R = Raster()
        cone(R, cx, 64, Z0 + 24, 9.5, 16, cols=('slateR', 'slateR2', 'slateR3'), overhang=1)
        sp.raster(R)
    # banners: red and gold on poles that flutter
    for (bx, cc, cc2) in ((26, 'banner', 'banner2'), (54, 'banner', 'banner2')):
        sp.box(bx, 20, Z0 + 29, bx + 1, 21, Z0 + 45, 'wood2')
        sp.box(bx + 1, 20, Z0 + 38, bx + 10, 21, Z0 + 44, cc, 'flag')
        sp.box(bx + 1, 20, Z0 + 40, bx + 10, 21, Z0 + 42, cc2, 'flag')
    sp.box(12, 63, Z0 + 40, 13, 64, Z0 + 50, 'wood2')
    sp.box(13, 63, Z0 + 46, 20, 64, Z0 + 50, 'banner', 'flag')
    # a watchman on the wall walk: three poses along the wall
    for k in range(4):
        x = 20 + k * 6
        sp.box(x, 62, Z0 + 17, x + 2, 64, Z0 + 22, 'blueC' if 'blueC' in PAL else 'awnB', 'watch%d' % k)
        sp.box(x, 62, Z0 + 22, x + 2, 64, Z0 + 24, 'skin', 'watch%d' % k)
        sp.box(x - 0, 62, Z0 + 24, x + 2, 64, Z0 + 25, 'iron2', 'watch%d' % k)
        sp.box(x + 2, 63, Z0 + 17, x + 3, 64, Z0 + 28, 'wood3', 'watch%d' % k)
    sp.mark_state('watch0', 'watch1', 'watch2', 'watch3')
    # barrels and a rack of spears in the yard
    sp.box(24, 44, Z0, 26, 46, Z0 + 12, 'wood2')
    sp.box(42, 44, Z0, 44, 46, Z0 + 12, 'wood2')
    sp.box(24, 44, Z0 + 6, 44, 46, Z0 + 7, 'wood')
    for k in range(5):
        sp.box(26 + k * 3, 45, Z0 + 1, 27 + k * 3, 46, Z0 + 14, 'wood3')
        sp.box(26 + k * 3, 45, Z0 + 14, 27 + k * 3, 46, Z0 + 16, 'iron2')
    sp.disc(54, 46, Z0, 3.8, 3.8, 'wood2', 'body', 7)
    sp.disc(54, 46, Z0 + 7, 3.2, 3.2, 'wood', 'body', 1)
    pace = [0, 1, 2, 3, 3, 2, 1, 0]
    fl = [0, 1, 1, 0, -1, -1, 0, 0]
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'watch0': (0, 0, 0)}, True)
    sp.anim('flag', 8, 3, 'The banners flutter.', lambda f: {'watch0': (0, 0, 0), 'flag': (fl[f % 8], 0, 0)}, True)
    sp.anim('watch', 8, 3, 'A watchman walks the wall.', lambda f: {'watch%d' % pace[f % 8]: (0, 0, 0), 'flag': (fl[f % 8], 0, 0)}, True)
    sp.anim('work', 8, 3, 'The watch at work: the watchman walks the wall and the banners flutter.', lambda f: {'watch%d' % pace[f % 8]: (0, 0, 0), 'flag': (fl[(f + 2) % 8], 0, 0)}, True)
    return meta(sp, 'keep', 1, ['The Keep: a stone gatehouse wall and two round towers with slate cones in front of a squat keep, with banners and a watchman.'])
