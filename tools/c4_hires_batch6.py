"""Hi-res drawings, batch 6 (the last of the queue): the oil press, the brass works and the rune tower (three stages each), the rubble heap and the stockpile crate.
Forty voxels to the cell, 80 across for a two-by-two, 40 for the crate. +y lit.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, brick_wall, gable_roof, cone, grass_ground, tufts, smoke_states, smoke_frame, chimney, gear_pose)  # noqa: E402
from c4_hires_chain import board_wall, fence_line, timber_floor  # noqa: E402
from c4_hires_homes import plaster_wall, door_cut, window  # noqa: E402
from c4_hires_works import cobbles  # noqa: E402
from c4_hires_batch3 import cart as plain_cart  # noqa: E402

Z0 = 3
PAL.update({'oilG': '#e8b838', 'oilG2': '#f4d060', 'oilD': '#b88a20', 'brassA': '#d9a63a', 'brassB': '#f0c860', 'brassC': '#a87a28', 'runeB': '#6ab8ff', 'runeB2': '#b8e0ff', 'runeD': '#2a4a7a',
            'slateR': '#4a4e5a', 'slateR2': '#3e424e', 'slateR3': '#585d6a', 'char2': '#2a2624', 'ash': '#7a756e', 'burnt': '#3a2c26', 'dust': '#cfc6b4', 'dust2': '#e2dccd',
            'hot': '#ff6a2a', 'tyre': '#5a5e6a', 'sack': '#d4c6a4', 'sack2': '#b8a888', 'tarp': '#4f78b8', 'tarp2': '#3f6498', 'iron2': '#8a8f9a', 'stoneM': '#9a968a'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

B6_PROMPTS = {
    'oilpress': {
        'original': 'A two-by-two oil press: a wooden shed, a steel press, golden jars of oil by the door, storybook folk style.',
        'expanded': ('A two-by-two oil press at forty voxels to the cell (80 across), three stages. A timber shed with a thatched roof, open at the front on a big wooden screw press '
                     'whose capstan arms turn in a circle, oil dripping into a basin, golden jars of oil in a rack and barrels of honey by the door.'),
        'tiers': ['Stage 1, the Oil Press: the shed, one press, jars and honey barrels.',
                  'Stage 2, the Double Press: a longer shed, a second press and a bigger jar rack.',
                  'Stage 3, the Oil Mill: a loft, a third press and a cart of jars.'],
        'moving': ['the press arms turn (press)', 'oil drips (press)']},
    'brassworks': {
        'original': 'A two-by-two brass works: stone walls, a dark roof, a heap of golden brass fittings, a brick furnace stack, storybook folk style.',
        'expanded': ('A two-by-two brass works at forty voxels to the cell (80 across), three stages. Grey stone walls under a slate roof, a tall brick furnace stack with a glowing mouth, '
                     'a crucible that pours molten brass, a gear that turns on the wall, heaps of golden fittings and cogs by the door and a trough of water.'),
        'tiers': ['Stage 1, the Brass Works: one furnace, a turning gear, fittings.',
                  'Stage 2, the Foundry: a second furnace and a bigger heap.',
                  'Stage 3, the Brass Mill: a loft, a third gear and a cart of fittings.'],
        'moving': ['the furnace glows (glow)', 'the gear turns (gear)', 'the stack smokes (work)']},
    'runetower': {
        'original': 'A two-by-two rune tower: a tall stone tower with a dark roof, a slit window glowing blue, a rune stone in the yard, storybook folk style.',
        'expanded': ('A two-by-two rune tower at forty voxels to the cell (80 across), three stages. A tall round stone tower with a dark slate cone, slit windows that glow blue, '
                     'a ring of standing rune stones in the yard whose carved runes pulse, and little blue sparks that drift upward from the tower top.'),
        'tiers': ['Stage 1, the Rune Tower: the tower and one rune stone.',
                  'Stage 2, the Rune Circle: a taller tower and a ring of four stones.',
                  'Stage 3, the Rune Spire: the tallest tower with a balcony and a ring of six stones.'],
        'moving': ['the windows and runes glow (glow)', 'sparks drift up (glow)']},
    'rubble': {
        'original': 'A heap of stones and broken planks over a two by two cell footprint.',
        'expanded': ('A two-by-two rubble heap at forty voxels to the cell (80 across). A ruined building\'s tumbled stones, broken beams and splintered planks, black burnt patches, '
                     'a cracked doorframe, ash, and a few weeds already growing through. Dust lifts from it slowly while it is cleared.'),
        'tiers': ['Rubble: one stage.'],
        'moving': ['dust lifts (dust)']},
    'crate': {
        'original': 'The stockpile: one wooden crate with a plank lid.',
        'expanded': ('The stockpile at forty voxels (one cell). A stack of wooden crates with plank lids and rope, sacks of grain, a barrel, a pile of planks and a blue tarp pulled over one crate.'),
        'tiers': ['The Stockpile: one stage.'],
        'moving': []},
}
DISPLAY = {'oilpress': 'Oil press', 'brassworks': 'Brass works', 'runetower': 'Rune tower', 'rubble': 'Rubble', 'crate': 'Stockpile crate'}
TIER_NAMES = {'oilpress': ['The Oil Press', 'The Double Press', 'The Oil Mill'], 'brassworks': ['The Brass Works', 'The Foundry', 'The Brass Mill'],
              'runetower': ['The Rune Tower', 'The Rune Circle', 'The Rune Spire']}


def meta(sp, key, t, descs):
    P = B6_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][min(t, len(P['tiers'])) - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


def tri_glow(sp, x0, x1, y, z0, z1, prefix='glow', pal=None):
    pal = pal or {'A': ('glow3', 'glow'), 'B': ('glow', 'glow2'), 'C': ('glow2', 'glow')}
    for key, (c1, c2) in pal.items():
        for x in range(x0, x1):
            for z in range(z0, z1):
                sp.box(x, y, z, x + 1, y + 1, z + 1, c1 if (x + z) % 3 else c2, prefix + key)
    sp.mark_state(*[prefix + k for k in pal])


# ------------------------------------------------------------------ the oil press

def build_oilpress(t):
    sp = Spec('oilpress4x-t%d' % t, 'Oil press, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 141 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 20, 601 + t)
    x1 = 46 if t < 2 else 58
    zw = Z0 + 14
    Wb = Raster()
    board_wall(Wb, 8, 8, Z0, x1, 12, zw, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=1, fill='wood')
    board_wall(Wb, 8, 8, Z0, 12, 32, zw, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=1, fill='wood')
    sp.raster(Wb)
    for px in range(14, x1 + 1, 14):
        sp.box(px, 30, Z0, px + 2, 32, zw, 'wood2')
    sp.box(8, 30, zw - 2, x1 + 2, 32, zw, 'wood')
    top = zw
    if t >= 3:
        U = Raster()
        board_wall(U, 8, 8, zw, x1, 32, zw + 9, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=0, fill='wood')
        for z in range(zw + 3, zw + 7):
            for x in range(24, 34):
                U.erase(x, 31, z)
        sp.raster(U)
        sp.box(26, 32, zw + 8, 28, 40, zw + 9, 'wood2')
        sp.box(27, 38, zw + 2, 28, 40, zw + 8, 'rope')
        top = zw + 9
    Rr = Raster()
    gable_roof(Rr, 7, 7, x1 + 2, 33, top, pitch=1.0, overhang=1, cols=('thatch', 'thatch2', 'thatch'), gable_fill='wood2')
    sp.raster(Rr)
    # the presses: a basin and a big wooden screw with capstan arms in four poses
    presses = [(24, 20)] + ([(40 if x1 < 50 else 44, 20)] if t >= 2 else []) + ([(56, 20)] if t >= 3 else [])
    presses = [(24, 20)] + ([(38, 20)] if t >= 2 else []) + ([(52, 20)] if t >= 3 else [])
    for (px, py) in presses:
        sp.box(px - 6, py - 6, Z0, px + 6, py + 6, Z0 + 3, 'wood2')
        sp.disc(px, py, Z0 + 3, 5, 5, 'oilD', 'body', 1)
        sp.box(px - 1, py - 1, Z0 + 3, px + 1, py + 1, Z0 + 18, 'iron2')
        sp.box(px - 6, py - 2, Z0 + 14, px - 4, py + 2, Z0 + 16, 'wood2')
        sp.box(px + 4, py - 2, Z0 + 14, px + 6, py + 2, Z0 + 16, 'wood2')
        sp.box(px - 6, py - 2, Z0 + 3, px - 4, py + 2, Z0 + 14, 'wood2')
        sp.box(px + 4, py - 2, Z0 + 3, px + 6, py + 2, Z0 + 14, 'wood2')
    for k in range(4):
        R = Raster()
        for (px, py) in presses:
            a = math.radians(k * 22.5)
            for s_ in (1, -1):
                for r_ in range(1, 8):
                    x, y = int(round(px + math.cos(a) * r_ * s_)), int(round(py + math.sin(a) * r_ * s_))
                    R.set(x, y, Z0 + 18, col('wood3'))
                    R.set(x, y, Z0 + 19, col('wood3'))
        sp.raster(R, 'arm%d' % k)
        D = Raster()
        for (px, py) in presses:
            for j in range(3):
                D.set(px + j - 1 + (k % 2), py + 6, Z0 + 4 - ((k + j) % 3), col('oilG2'))
        sp.raster(D, 'drip%d' % k)
    sp.mark_state('arm0', 'arm1', 'arm2', 'arm3', 'drip0', 'drip1', 'drip2', 'drip3')
    # jars of golden oil on a rack, barrels of honey
    nj = {1: 6, 2: 9, 3: 12}[t]
    sp.box(10, 44, Z0, 10 + (nj + 1) * 4 // 2 + 6, 48, Z0 + 2, 'wood2')
    for k in range(nj):
        jx, jy = 12 + (k % 6) * 4, 44 + (k // 6) * 4
        sp.ell(jx + 1.5, jy + 1.5, Z0 + 4, 1.9, 1.9, 2.4, 'oilG' if k % 2 else 'oilG2')
        sp.box(jx + 1, jy + 1, Z0 + 6, jx + 2, jy + 2, Z0 + 8, 'wood3')
    for k in range(3):
        sp.disc(56 + k * 7, 46, Z0, 3.4, 3.4, 'wood2', 'body', 8)
        sp.disc(56 + k * 7, 46, Z0 + 8, 2.8, 2.8, 'honey' if 'honey' in PAL else 'oilG', 'body', 1)
    if t >= 3:
        plain_cart(sp, 44, 58, 16, 9, ('oilG', 'oilG2', 'oilG'))
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 40, 4, 76, h=7)
    fence_line(sp, 76, 40, 76, 76, h=7)
    base = {'arm0': (0, 0, 0), 'drip0': (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(base), True)
    sp.anim('press', 8, 3, 'The press arms turn and the oil drips.', lambda f: {'arm%d' % ((f // 2) % 4): (0, 0, 0), 'drip%d' % (f % 4): (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The press at work: the arms turn and the oil drips.', lambda f: {'arm%d' % ((f // 2) % 4): (0, 0, 0), 'drip%d' % (f % 4): (0, 0, 0)}, True)
    return meta(sp, 'oilpress', t, ['The Oil Press: a thatched shed open on a wooden screw press, jars of golden oil and honey barrels.',
                                    'The Double Press: a longer shed, a second press and more jars.',
                                    'The Oil Mill: a loft, a third press and a cart of jars.'])


# ------------------------------------------------------------------ the brass works

def build_brassworks(t):
    sp = Spec('brassworks4x-t%d' % t, 'Brass works, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 151 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 20, 611 + t)
    x1 = 50 if t < 2 else 60
    zw = Z0 + 14
    W = Raster()
    brick_wall(W, 8, 10, Z0, x1, 34, zw, stone=('stone', 'stone2', 'stone3'))
    door_cut(W, x1 - 12, 33, Z0, 8, 11)
    sp.raster(W)
    top = zw
    if t >= 3:
        U = Raster()
        board_wall(U, 8, 12, zw, x1, 32, zw + 9, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=0, fill='wood')
        sp.raster(U)
        top = zw + 9
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, top, pitch=1.0, overhang=2, cols=('slateR', 'slateR2', 'slateR3'), gable_fill='stone')
    sp.raster(Rr)
    mouths = []

    def furnace(fx):
        sp.box(fx, 34, Z0, fx + 14, 44, Z0 + 18, 'brick')
        for z in range(Z0 + 2, Z0 + 18, 4):
            sp.box(fx - 1, 33, z, fx + 15, 45, z + 1, 'stone3')
        sp.box(fx + 4, 43, Z0 + 4, fx + 10, 44, Z0 + 11, 'dark')
        chimney(sp, fx + 4, 36, 6, 34 + (9 if t >= 3 else 0))
        mouths.append((fx + 4, fx + 10))
    furnace(10)
    if t >= 2:
        furnace(28)
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('hot', 'glow3'), 'C': ('glow', 'glow2')}.items():
        for (xa, xb) in mouths:
            for x in range(xa, xb):
                for z in range(Z0 + 4, Z0 + 11):
                    sp.box(x, 43, z, x + 1, 44, z + 1, c1 if (x + z) % 3 else c2, 'glow' + key)
    sp.mark_state('glowA', 'glowB', 'glowC')
    srcs = [(16, 42, Z0 + 38 + (9 if t >= 3 else 0))] + ([(34, 42, Z0 + 38 + (9 if t >= 3 else 0))] if t >= 2 else [])
    smoke_states(sp, srcs, ages=6, rise=2.8, drift=(1.0, 0.1), r0=1.6, grow=0.5)
    # gears turning on the wall: poses of one brass gear (more gears at later stages), a crucible pouring
    gears = [(x1 - 18, 38)] + ([(x1 - 6, 30)] if t >= 3 else [])
    for k in range(4):
        G = Raster()
        for (gx, gz) in gears:
            gear_pose(G, gx, gz, 35, 7, 8, k * 11.25, thick=2, body='brassA', hub='iron2')
        sp.raster(G, 'gear%d' % k)
    sp.mark_state('gear0', 'gear1', 'gear2', 'gear3')
    sp.box(40, 46, Z0, 42, 48, Z0 + 14, 'iron2')
    sp.box(40, 46, Z0 + 13, 54, 48, Z0 + 14, 'iron2')
    sp.ell(52, 47, Z0 + 10, 3, 3, 3.4, 'iron')
    for k in range(3):
        P_ = Raster()
        for j in range(4 + k):
            P_.set(52, 47 + ((j + k) % 2), Z0 + 7 - j, col('hot') if j % 2 else col('glow2'))
        sp.raster(P_, 'pour%d' % k)
    sp.mark_state('pour0', 'pour1', 'pour2')
    sp.box(48, 44, Z0, 56, 52, Z0 + 3, 'stone2')
    # heaps of brass fittings and cogs, a trough
    nh = {1: 6, 2: 9, 3: 12}[t]
    for k in range(nh):
        sp.ell(10 + (k % 6) * 4, 52 + (k // 6) * 4, Z0 + 1.8, 2.4, 2.2, 2.0, 'brassA' if k % 2 else 'brassB')
    for k in range(3):
        sp.disc(12 + k * 6, 66, Z0, 3, 3, 'brassC', 'body', 1)
        sp.disc(12 + k * 6, 66, Z0, 1, 1, 'dark', 'body', 1)
    sp.box(60, 56, Z0, 72, 60, Z0 + 3, 'wood2')
    sp.box(61, 57, Z0 + 1, 71, 59, Z0 + 3, 'water')
    if t >= 3:
        plain_cart(sp, 54, 62, 16, 9, ('brassA', 'brassB', 'brassA'))
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 46, 4, 76, h=7)
    fence_line(sp, 76, 46, 76, 76, h=7)
    sm = lambda f: smoke_frame(f, 6, 'sm', 2, 3)
    base = {'glowA': (0, 0, 0), 'gear0': (0, 0, 0), 'pour0': (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(base), True)
    sp.anim('glow', 6, 4, 'The furnace mouth glows and breathes.', lambda f: {'glow' + 'ABCBAC'[f % 6]: (0, 0, 0), 'gear0': (0, 0, 0), 'pour0': (0, 0, 0)}, True)
    sp.anim('gear', 4, 3, 'The gear turns.', lambda f: {'glowA': (0, 0, 0), 'gear%d' % (f % 4): (0, 0, 0), 'pour0': (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The brass works at work: the furnace breathes, the gear turns, the crucible pours and the stack smokes.',
            lambda f: dict({'glow' + 'ABCBABCB'[f % 8]: (0, 0, 0), 'gear%d' % (f % 4): (0, 0, 0), 'pour%d' % ((f // 2) % 3): (0, 0, 0)}, **sm(f)), True)
    return meta(sp, 'brassworks', t, ['The Brass Works: a stone works with a glowing furnace stack, a turning gear, a pouring crucible and heaps of fittings.',
                                      'The Foundry: a second furnace and a bigger heap.',
                                      'The Brass Mill: a loft, a third gear and a cart of fittings.'])


# ------------------------------------------------------------------ the rune tower

def round_tower(sp, cx, cy, r, h, z0, slit_z=()):
    for k in range(h):
        rr = r + (1 if k >= h - 2 else 0)
        sp.disc(cx, cy, z0 + k, rr, rr, 'stone' if (k // 3) % 2 else 'stone2', 'body', 1)
    R = Raster()
    for k in range(2, h - 2):
        for a in range(0, 360, 9):
            if hf(a, k, 17) > .78:
                R.set(int(cx + math.cos(math.radians(a)) * r), int(cy + math.sin(math.radians(a)) * r), z0 + k, col('stone3'))
    sp.raster(R)


def build_runetower(t):
    sp = Spec('runetower4x-t%d' % t, 'Rune tower, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 4, 76, 76, 161 + t)
    tufts(sp, lambda x, y: x < 3 or x > 77 or y < 3 or y > 77, 14, 621 + t)
    h = {1: 40, 2: 52, 3: 64}[t]
    r = {1: 9, 2: 10, 3: 11}[t]
    cx, cy = 40, 26
    round_tower(sp, cx, cy, r, h, Z0)
    # a dark door and a stair-step plinth
    sp.box(cx - 3, int(cy + r) - 1, Z0, cx + 3, int(cy + r) + 1, Z0 + 11, 'dark')
    sp.box(cx - 5, int(cy + r), Z0, cx + 5, int(cy + r) + 3, Z0 + 2, 'stone3')
    # slit windows that glow blue in three looks
    slits = [Z0 + 14, Z0 + 26] + ([Z0 + 38] if t >= 2 else []) + ([Z0 + 50] if t >= 3 else [])
    pal = {'A': ('runeB', 'runeB2'), 'B': ('runeB2', 'runeB'), 'C': ('runeB', 'runeB')}
    for key, (c1, c2) in pal.items():
        for sz in slits:
            for z in range(sz, sz + 6):
                sp.box(cx - 1, int(cy + r) - 1 + (1 if False else 0), z, cx + 1, int(cy + r) + 1, z + 1, c1 if z % 2 else c2, 'glow' + key)
    for sz in slits:
        sp.box(cx - 2, int(cy + r) - 1, sz - 1, cx + 2, int(cy + r) + 1, sz, 'stone3')
        sp.box(cx - 2, int(cy + r) - 1, sz + 6, cx + 2, int(cy + r) + 1, sz + 7, 'stone3')
    sp.mark_state('glowA', 'glowB', 'glowC')
    # a balcony at the top (stage 3) and a dark slate cone
    zt = Z0 + h
    if t >= 3:
        sp.disc(cx, cy, zt - 4, r + 4, r + 4, 'stone3', 'body', 2)
        for i in range(24):
            a = 2 * math.pi * i / 24
            x, y = int(cx + math.cos(a) * (r + 3)), int(cy + math.sin(a) * (r + 3))
            sp.box(x, y, zt - 2, x + 1, y + 1, zt + 2, 'stone3')
    R = Raster()
    cone(R, cx, cy, zt, r + 2.5, 18, cols=('slateR', 'slateR2', 'slateR3'), overhang=1)
    sp.raster(R)
    sp.box(cx, cy, zt + 18, cx + 1, cy + 1, zt + 26, 'iron2')
    sp.box(cx - 1, cy, zt + 22, cx + 3, cy + 1, zt + 26, 'runeB', 'glowA') if False else None
    # sparks drifting up from the tower top: three poses
    for k in range(3):
        S_ = Raster()
        for j in range(5):
            a = j * 1.3 + k * .7
            S_.set(int(cx + math.cos(a) * (3 + j)), int(cy + math.sin(a) * (3 + j)), zt + 20 + j * 3 + k * 2, col('runeB2' if j % 2 else 'runeB'))
        sp.raster(S_, 'spark%d' % k)
    sp.mark_state('spark0', 'spark1', 'spark2')
    # rune stones standing in the yard, each with a carved glowing rune
    n = {1: 1, 2: 4, 3: 6}[t]
    ring = [(40, 58)] if t == 1 else [(14 + k * 16, 56 + (5 if k % 2 else 0)) for k in range(n if t == 2 else 6)]
    if t == 3:
        ring = [(12, 52), (28, 60), (52, 60), (68, 52), (20, 44), (60, 44)]
    for (sx, sy) in ring:
        sp.box(sx - 3, sy - 2, Z0, sx + 3, sy + 2, Z0 + 12, 'stoneM')
        sp.box(sx - 2, sy - 2, Z0 + 12, sx + 2, sy + 2, Z0 + 14, 'stone3')
        sp.box(sx - 1, sy - 1, Z0 + 14, sx + 1, sy + 1, Z0 + 15, 'stone3')
    for key, (c1, c2) in pal.items():
        for (sx, sy) in ring:
            for (dx, dz) in ((0, 3), (0, 4), (0, 5), (0, 6), (-1, 5), (1, 5), (-1, 8), (1, 8), (0, 9)):
                sp.box(sx + dx, sy + 2, Z0 + dz, sx + dx + 1, sy + 3, Z0 + dz + 1, c1 if (dx + dz) % 2 else c2, 'glow' + key)
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=6)
    base = {'glowA': (0, 0, 0), 'spark0': (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(base), True)
    sp.anim('glow', 6, 3, 'The windows and runes glow in turn.', lambda f: {'glow' + 'ABCBAC'[f % 6]: (0, 0, 0), 'spark0': (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The scholars at work: the windows and runes glow and sparks drift up from the tower.', lambda f: {'glow' + 'ABCBABCB'[f % 8]: (0, 0, 0), 'spark%d' % ((f // 2) % 3): (0, 0, 0)}, True)
    return meta(sp, 'runetower', t, ['The Rune Tower: a round stone tower with a slate cone, blue-glowing slit windows and one rune stone.',
                                     'The Rune Circle: a taller tower and a ring of four rune stones.',
                                     'The Rune Spire: the tallest tower with a balcony and a ring of six stones.'])


# ------------------------------------------------------------------ the rubble heap

def build_rubble():
    sp = Spec('rubble4x-t1', 'Rubble', 80)
    grass_ground(sp)
    # burnt ground
    B = Raster()
    for y in range(8, 72):
        for x in range(8, 72):
            d = math.hypot(x - 40, y - 40)
            if d < 30 + hf(x, y, 701) * 4:
                B.set(x, y, 2, col('burnt') if hf(x, y, 702) > .45 else col('ash'))
    sp.raster(B)
    R = Raster()
    # tumbled stones, heaped toward the middle
    for i in range(110):
        a = hf(i, 1, 703) * math.tau if hasattr(math, 'tau') else hf(i, 1, 703) * 6.283
        d = hf(i, 2, 704) ** 0.8 * 26
        cx, cy = 40 + math.cos(a) * d, 38 + math.sin(a) * d * 0.9
        h_ = max(1, int(7 - d / 4 + hf(i, 3, 705) * 3))
        w_ = 2 + int(hf(i, 4, 706) * 3)
        c = ('stone', 'stone2', 'stone3', 'stoneM')[int(hf(i, 5, 707) * 4) % 4]
        sp.box(int(cx - w_), int(cy - w_), Z0, int(cx + w_), int(cy + w_), Z0 + h_, c)
    # broken beams, splintered planks, a cracked door frame
    for i in range(7):
        a = hf(i, 6, 708) * 6.283
        x0, y0 = 40 + math.cos(a) * 8, 38 + math.sin(a) * 8
        L = 12 + int(hf(i, 7, 709) * 10)
        for k in range(L):
            x, y = int(x0 + math.cos(a + 0.5) * k * 0.9), int(y0 + math.sin(a + 0.5) * k * 0.9)
            R.set(x, y, Z0 + 5 + (k // 4) % 3, col('wood2' if i % 2 else 'wood3'))
            R.set(x + 1, y, Z0 + 5 + (k // 4) % 3, col('wood2' if i % 2 else 'wood3'))
    for k in range(12):
        sp.box(52 + (k % 4), 24 + (k // 4) * 2, Z0 + 6 + (k % 3), 56 + (k % 4), 26 + (k // 4) * 2, Z0 + 7 + (k % 3), 'planks')
    sp.box(24, 50, Z0, 26, 52, Z0 + 16, 'wood2')
    sp.box(24, 50, Z0 + 14, 34, 52, Z0 + 16, 'wood2')
    sp.box(24, 50, Z0 + 14, 26, 52, Z0 + 16, 'burnt')
    sp.raster(R)
    for i in range(14):
        x, y = int(10 + hf(i, 8, 710) * 60), int(10 + hf(i, 9, 711) * 60)
        sp.box(x, y, Z0, x + 1, y + 1, Z0 + 3, 'green')
        sp.box(x, y, Z0 + 3, x + 1, y + 1, Z0 + 4, 'petal' if i % 5 == 0 else 'green2')
    # dust lifting in three ages
    for k in range(3):
        D = Raster()
        for j in range(8):
            a = j * .9 + k * .5
            D.set(int(40 + math.cos(a) * (5 + j * 2)), int(38 + math.sin(a) * (4 + j * 1.6)), Z0 + 10 + j + k * 3, col('dust' if (j + k) % 2 else 'dust2'))
        sp.raster(D, 'dust%d' % k)
    sp.mark_state('dust0', 'dust1', 'dust2')
    sp.anim('idle', 1, 1, 'Lies still.', lambda f: {'dust0': (0, 0, 0)}, True)
    sp.anim('dust', 6, 2, 'Dust lifts slowly from the heap.', lambda f: {'dust%d' % (f % 3): (0, 0, 0)}, True)
    sp.anim('work', 6, 2, 'Being cleared: dust lifts from the heap.', lambda f: {'dust%d' % (f % 3): (0, 0, 0)}, True)
    return meta(sp, 'rubble', 1, ['The Rubble: tumbled stones, broken beams and planks, burnt ground, a cracked door frame and a few weeds.'])


# ------------------------------------------------------------------ the stockpile crate (one cell)

def build_crate():
    sp = Spec('crate4x-t1', 'Stockpile crate', 40)
    sp.box(0, 0, 0, 40, 40, 2, 'grass')
    D = Raster()
    for y in range(4, 36):
        for x in range(4, 36):
            if math.hypot(x - 20, y - 20) < 17:
                D.set(x, y, 2, col('path2') if hf(x, y, 721) > .3 else col('path'))
    sp.raster(D)

    def crate(x, y, z, w=10, d=10, h=9):
        sp.box(x, y, z, x + w, y + d, z + h, 'crate')
        for (a, b, c_, e) in ((0, 0, w, 1), (0, d - 1, w, d), (0, 0, 1, d), (w - 1, 0, w, d)):
            sp.box(x + a, y + b, z, x + c_, y + e, z + h, 'wood2')
        sp.box(x, y, z + h - 1, x + w, y + d, z + h, 'planks')
        sp.box(x + 1, y + d // 2, z + 1, x + w - 1, y + d // 2 + 1, z + h - 1, 'wood3')
    crate(8, 8, 3)
    crate(20, 8, 3, 10, 10, 8)
    crate(12, 10, 12, 10, 9, 7)
    sp.box(7, 7, 11, 19, 19, 12, 'tarp') if False else None
    # sacks of grain, a barrel, planks, a tarp over the second crate, a rope coil
    for k in range(3):
        sp.ell(10 + k * 5, 26, 5, 2.8, 2.6, 3.0, 'sack' if k % 2 else 'sack2')
    sp.ell(14, 31, 5, 2.6, 2.4, 2.8, 'sack2')
    sp.disc(30, 28, 3, 4.2, 4.2, 'wood2', 'body', 9)
    sp.disc(30, 28, 12, 3.6, 3.6, 'wood', 'body', 1)
    sp.box(28, 24, 12, 33, 32, 13, 'iron2') if False else None
    for k in range(4):
        sp.box(22, 14 + k * 0 + 12, 3 + k * 2, 36, 17 + 12, 5 + k * 2, 'planks' if k % 2 else 'wood') if False else None
    for k in range(4):
        sp.box(5, 31, 3 + k, 22, 35, 4 + k, 'planks' if k % 2 else 'wood')
    for k in range(5):
        a = k * 1.2
    sp.box(19, 7, 11, 31, 19, 12, 'tarp')
    sp.box(19, 7, 12, 31, 8, 13, 'tarp2')
    sp.box(19, 18, 12, 31, 19, 13, 'tarp2')
    sp.disc(34, 14, 3, 2.4, 2.4, 'rope', 'body', 2)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.meta = {'description': 'The stockpile: stacked crates with plank lids, sacks of grain, a barrel, planks, a blue tarp and a coil of rope.', 'prompt_original': B6_PROMPTS['crate']['original'],
               'prompt': B6_PROMPTS['crate']['expanded'], 'tier': 1, 'adds': B6_PROMPTS['crate']['tiers']}
    return sp
