"""Hi-res drawings, batch 2 of the queue (research/reimagine-queue.md): the tailor, the apothecary, the sheepfold, the cotton weaver and the chicken coop
(three stages each), and the sheep and the chicken (each its own rig, used in the sheepfold and the coop). Forty voxels to the cell, 80 across, +y lit.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, lerp, solid_round, brick_wall, gable_roof, cone, grass_ground, tufts, smoke_states, smoke_frame,  # noqa: E402
                          chimney, gear_pose)
from c4_hires_chain import board_wall, fence_line, timber_floor, barrel  # noqa: E402
from c4_hires_homes import plaster_wall, door_cut, window, glow_tags, washing_line  # noqa: E402
from c4_hires_works import cobbles  # noqa: E402

Z0 = 3
PAL.update({'purple': '#9a7ab8', 'purple2': '#7a5a9a', 'purple3': '#b494d0', 'indigo': '#3f5a9a', 'indigo2': '#2f4a80', 'indigo3': '#5a78b8', 'wool': '#f3efe4', 'wool2': '#e2dccd',
            'sheepF': '#5a4a40', 'hen2': '#c98a3e', 'hen3': '#8a5a3c', 'egg': '#f6ecd8', 'yarnR': '#c8323a', 'yarnB': '#4f78b8', 'yarnY': '#f4c542', 'yarnG': '#4f9a4a',
            'bottleG': '#4f9a6a', 'bottleB': '#4f78b8', 'bottleR': '#c8523a', 'herb': '#5fae48', 'herb2': '#8fc46a', 'lavender': '#9a7ac8', 'thread': '#e85d8a'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

SHOP_PROMPTS = {
    'tailor': {
        'original': 'A two-by-two tailor workshop: cream walls, a purple roof, purple cloth hanging in the front window, a bolt of cloth on a rack, storybook folk style.',
        'expanded': ('A two-by-two tailor workshop at forty voxels to the cell (80 across), three stages. Cream plaster walls under a purple tiled roof, purple cloth hanging in the front window, '
                     'a rack of cloth bolts by the door, and a fenced yard with lines of cloth drying in the breeze and a spool of thread.'),
        'tiers': ['Stage 1, the Tailor: the workshop, a window of cloth, a rack of bolts, two drying lines.',
                  'Stage 2, the Dye House: a bigger workshop, dye vats of colour, three lines.',
                  'Stage 3, the Fine Tailor: an upper floor with a dressmaker\'s figure at the window, a cart of bolts.'],
        'moving': ['the cloth in the window and on the lines (cloth)', 'the window glows (hearth)']},
    'apothecary': {
        'original': 'A two-by-two apothecary: stone walls, a green tiled roof, glass bottles in the window, a gold hanging sign, storybook folk style.',
        'expanded': ('A two-by-two apothecary at forty voxels to the cell (80 across), three stages. Grey stone walls under a green tiled roof, a window of coloured glass bottles, a gold hanging sign '
                     'that swings, a walled herb garden with beds of herbs and lavender, herbs hung to dry, and a copper pot that bubbles over a fire by the door.'),
        'tiers': ['Stage 1, the Apothecary: the shop, a gold sign, a herb bed, a bubbling pot.',
                  'Stage 2, the Herb House: a bigger shop, more beds, a drying rack.',
                  'Stage 3, the Great Apothecary: an upper floor, a glass greenhouse, more bottles.'],
        'moving': ['the sign swings (sign)', 'the pot bubbles and steams (pot)', 'herbs sway (herbs)']},
    'sheepfold': {
        'original': 'Sheep eat feed and give wool (no drawing yet: a plain block).',
        'expanded': ('A two-by-two sheepfold at forty voxels to the cell (80 across), three stages. A low stone-and-hurdle fold on a grassy slope, a shepherd\'s shelter, a hay rack, '
                     'and woolly sheep with dark faces that graze, bleat and shake their tails, and bales of wool by the gate.'),
        'tiers': ['Stage 1, the Sheepfold: a hurdle fold, a lean-to shelter, three sheep and a hay rack.',
                  'Stage 2, the Wool Fold: a stone wall round the fold, four sheep and a shearing stool.',
                  'Stage 3, the Great Fold: a shearing shed, five sheep and a cart of wool bales.'],
        'moving': ['the sheep graze and shake their tails (sheep)']},
    'weaver': {
        'original': 'Two wool make a cloth (no drawing yet: a plain block).',
        'expanded': ('A two-by-two cotton weaver at forty voxels to the cell (80 across), three stages. A plaster workshop under an indigo roof with its front open on a big loom: '
                     'warp threads, a cloth beam and a shuttle that runs across. A spinning wheel turns outside, wool bales stand by the wall and skeins of coloured yarn hang on a rack.'),
        'tiers': ['Stage 1, the Weaver: the workshop, a loom, a spinning wheel, wool bales.',
                  'Stage 2, the Dye Loft: a second loom and a rack of dyed yarn.',
                  'Stage 3, the Loom Hall: an upper floor, a third loom and a cart of cloth.'],
        'moving': ['the shuttle runs across the loom (loom)', 'the spinning wheel turns (wheel)']},
    'coop': {
        'original': 'A two-by-two chicken coop: a low wooden coop with a red-brown roof, cream nest boxes and a dark pop door, storybook folk style.',
        'expanded': ('A two-by-two chicken coop at forty voxels to the cell (80 across), three stages. A raised wooden henhouse with a ramp, a pop door, nest boxes and a red-brown roof, '
                     'a fenced run of scratched earth with a feeder trough, hay and a basket that eggs appear in, and hens and a rooster that peck, flap and scratch.'),
        'tiers': ['Stage 1, the Coop: the henhouse, a run, four hens and a rooster.',
                  'Stage 2, the Big Coop: a second run, six hens, a hay shed.',
                  'Stage 3, the Poultry Yard: a loft coop with a dovecote, eight hens, a wall round the yard.'],
        'moving': ['the hens peck and flap (hens)', 'an egg appears in the basket (eggs)']},
    'sheep': {'original': 'Sheep in the sheepfold (no drawing yet).',
              'expanded': 'A sheep at forty voxels to the cell: a round woolly body of curls, a dark face with ears, thin dark legs and a short tail. It stands, walks, grazes and bleats.',
              'moving': ['grazes', 'walks']},
    'chicken': {'original': 'Hens in the coop (first pass: a few cream blocks).',
                'expanded': 'A hen at forty voxels to the cell: a rounded body in white or brown feathers, a small head with a red comb and yellow beak, tail feathers, wings, thin yellow legs. It pecks, flaps and scratches.',
                'moving': ['pecks', 'flaps', 'scratches']},
}
DISPLAY = {'tailor': 'Tailor', 'apothecary': 'Apothecary', 'sheepfold': 'Sheepfold', 'weaver': 'Cotton weaver', 'coop': 'Chicken coop'}
TIER_NAMES = {'tailor': ['The Tailor', 'The Dye House', 'The Fine Tailor'], 'apothecary': ['The Apothecary', 'The Herb House', 'The Great Apothecary'],
              'sheepfold': ['The Sheepfold', 'The Wool Fold', 'The Great Fold'], 'weaver': ['The Weaver', 'The Dye Loft', 'The Loom Hall'], 'coop': ['The Coop', 'The Big Coop', 'The Poultry Yard']}


def meta(sp, key, t, descs):
    P = SHOP_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][t - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


def shell(sp, t, x0, x1, y0, y1, wall, roof, tall=12, door_x=None, door_w=8, glow=True, shutters=True, win_xs=None):
    """A two-by-two shop: walls, a door, windows, an upper floor at stage 3, a roof."""
    zw = Z0 + tall
    W = Raster()
    if wall == 'stone':
        brick_wall(W, x0, y0, Z0, x1, y1, zw, stone=('stone', 'stone2', 'stone3'))
    else:
        plaster_wall(W, x0, y0, Z0, x1, y1, zw)
    dx = door_x if door_x is not None else (x0 + x1) // 2
    door_cut(W, dx, y1 - 1, Z0, door_w, 11)
    sp.raster(W)
    wins = []
    for wx in (win_xs or [x0 + 4, x1 - 10]):
        wins += [(x, y1 - 1, z) for (x, z) in window(sp, wx, y1 - 1, Z0 + 5, 6, 6, shutters=shutters)]
    ztop = zw
    if t >= 3:
        U = Raster()
        timber_floor(U, x0, y0, x1, y1, zw, 11, 10)
        sp.raster(U)
        for wx in (x0 + 4, dx - 2, x1 - 9):
            wins += [(x, y1, z) for (x, z) in window(sp, wx, y1, zw + 3, 4, 5)]
        ztop = zw + 11
    Rr = Raster()
    gable_roof(Rr, x0, y0, x1, y1, ztop, pitch=1.0, overhang=2, cols=roof, gable_fill='cream' if wall != 'stone' else 'stone')
    sp.raster(Rr)
    if glow:
        glow_tags(sp, wins)
    return {'ztop': ztop, 'zw': zw, 'dx': dx, 'wins': wins}


# ------------------------------------------------------------------ the tailor

def build_tailor(t):
    sp = Spec('tailor4x-t%d' % t, 'Tailor, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 6, 44, 74, 76, 13)
    tufts(sp, lambda x, y: y < 42 or x < 4 or x > 76, 22, 191 + t)
    x1 = 44 if t < 2 else 50
    info = shell(sp, t, 8, x1, 10, 38, 'plaster', ('purple', 'purple2', 'purple3'), door_x=24)
    chimney(sp, 12, 12, 5, 28 + (11 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 30 + (11 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # purple cloth hanging in the front window and a rack of bolts by the door
    for k in range(5):
        sp.box(12 + k, 38, Z0 + 3, 13 + k, 39, Z0 + 11 - (k % 2), 'purple' if k % 2 else 'purple3', 'cloth')
    sp.box(33, 40, Z0, 35, 42, Z0 + 18, 'wood2')
    sp.box(41, 40, Z0, 43, 42, Z0 + 18, 'wood2')
    for lv in (7, 13):
        sp.box(33, 40, Z0 + lv, 43, 42, Z0 + lv + 1, 'wood')
    for k, cc in enumerate(('purple', 'indigo', 'yarnR', 'purple3', 'yarnY')):
        sp.box(34 + k * 2, 40, Z0 + 8 + (k % 2) * 6, 36 + k * 2, 42, Z0 + 12 + (k % 2) * 6, cc)
    # drying lines with cloth in the yard, a spool of thread
    n_lines = {1: 2, 2: 3, 3: 3}[t]
    for k in range(n_lines):
        washing_line(sp, 8 + k * 2, 36 + k * 2, 50 + k * 8, Z0, 'cloth')
    sp.disc(60, 50, Z0, 4, 4, 'wood3', 'body', 2)
    sp.disc(60, 50, Z0 + 2, 2.6, 2.6, 'thread', 'body', 7)
    sp.disc(60, 50, Z0 + 9, 4, 4, 'wood3', 'body', 1)
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 44, 4, 76, h=7)
    fence_line(sp, 76, 44, 76, 76, h=7)
    if t >= 2:
        for k, (vx, cc) in enumerate(((56, 'indigo'), (64, 'purple'), (72, 'yarnR'))):
            sp.disc(vx, 24, Z0, 4.4, 4.4, 'wood2', 'body', 6)
            sp.disc(vx, 24, Z0 + 5, 3.6, 3.6, cc, 'body', 1)
            sp.disc(vx, 24, Z0 + 6, 4.6, 4.6, 'iron', 'body', 1)
    if t >= 3:
        # a dressmaker's figure at the window of the upper floor, and a cart of bolts
        sp.box(24, 38, Z0 + 12, 26, 40, Z0 + 20, 'wood2')
        sp.ell(25, 39, Z0 + 22, 2.6, 2.6, 3.4, 'purple')
        sp.box(52, 52, Z0 + 3, 66, 61, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 14, 1), (0, 8, 14, 9), (0, 0, 1, 9), (13, 0, 14, 9)):
            sp.box(52 + a, 52 + b, Z0 + 4, 52 + c_, 52 + d, Z0 + 7, 'wood2')
        for wx in (55, 63):
            for wy in (51.0, 62.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
        for k, cc in enumerate(('purple', 'indigo', 'yarnR')):
            sp.box(54 + k * 4, 54, Z0 + 4, 57 + k * 4, 59, Z0 + 11, cc)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('cloth', 8, 3, 'The cloth in the window and on the lines flutters in the breeze.', lambda f: {'glowA': (0, 0, 0), 'cloth': (0, WAVE[f % 8], 0)}, True)
    sp.anim('hearth', 6, 4, 'The windows glow with the fire inside.', lambda f: {'glow' + 'ABACBC'[f % 6]: (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The workshop at work: cloth flutters, the windows flicker, the chimney smokes.', lambda f: dict({'glow' + 'ABACBCAB'[f % 8]: (0, 0, 0)}, cloth=(0, WAVE[f % 8], 0), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'tailor', t, ['The Tailor: a cream workshop with a purple roof, cloth in the window and on the lines, a rack of bolts.',
                                  'The Dye House: a bigger workshop with dye vats and more lines.',
                                  'The Fine Tailor: an upper floor with a dressmaker\'s figure and a cart of bolts.'])


# ------------------------------------------------------------------ the apothecary

def build_apothecary(t):
    sp = Spec('apothecary4x-t%d' % t, 'Apothecary, tier %d' % t, 80)
    grass_ground(sp)
    tufts(sp, lambda x, y: x < 4 or x > 76, 16, 201 + t)
    x1 = 44 if t < 2 else 50
    info = shell(sp, t, 8, x1, 10, 36, 'stone', ('shutter', 'pine', 'green'), door_x=24, glow=True)
    chimney(sp, 12, 12, 5, 26 + (11 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 28 + (11 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # bottles in the window, a gold sign on a bracket
    for k, cc in enumerate(('bottleG', 'bottleB', 'bottleR', 'bottleG', 'bottleB')):
        sp.box(12 + k * 2, 35, Z0 + 5, 13 + k * 2, 36, Z0 + 8 + (k % 2) * 2, cc)
    sp.box(x1 - 6, 36, Z0 + 12, x1 - 4, 38, Z0 + 18, 'wood2')
    sp.box(x1 - 6, 36, Z0 + 17, x1 + 6, 38, Z0 + 18, 'wood2')
    sp.box(x1 - 2, 36, Z0 + 14, x1 - 1, 37, Z0 + 17, 'dark', 'sign')
    sp.box(x1 + 2, 36, Z0 + 14, x1 + 3, 37, Z0 + 17, 'dark', 'sign')
    sp.box(x1 - 4, 36, Z0 + 8, x1 + 6, 38, Z0 + 14, 'gold', 'sign')
    sp.box(x1 - 1, 38, Z0 + 10, x1 + 3, 39, Z0 + 12, 'wood2', 'sign')
    # a walled herb garden: beds of herbs and lavender, herbs hung to dry
    wl = Raster()
    brick_wall(wl, 4, 72, Z0, 76, 76, Z0 + 5, stone=('stone', 'stone2', 'stone3'))
    for z in range(Z0, Z0 + 8):
        for x in range(34, 46):
            for y in range(72, 76):
                wl.erase(x, y, z)
    sp.raster(wl)
    nb = {1: 2, 2: 4, 3: 5}[t]
    beds = [(8, 46), (30, 46), (8, 60), (30, 60), (54, 60)][:nb]
    for (bx, by) in beds:
        R = Raster()
        for y in range(by, by + 10):
            for x in range(bx, bx + 18):
                R.set(x, y, 2, col('soil2'))
                R.set(x, y, 3, col('wood2')) if x in (bx, bx + 17) or y in (by, by + 9) else None
        for y in range(by + 2, by + 8, 2):
            for x in range(bx + 2, bx + 16):
                if hf(x, y, 5) > .25:
                    R.set(x, y, 3, col('herb') if (x // 3) % 2 else col('herb2'))
                    if hf(x, y, 6) > .5:
                        R.set(x, y, 4, col('lavender') if (x // 3) % 3 == 0 else col('herb'))
        sp.raster(R)
    sp.box(54, 44, Z0, 56, 46, Z0 + 14, 'wood2')
    sp.box(70, 44, Z0, 72, 46, Z0 + 14, 'wood2')
    sp.box(54, 44, Z0 + 12, 72, 46, Z0 + 14, 'wood')
    for k in range(6):
        sp.box(57 + k * 2, 44, Z0 + 5, 58 + k * 2, 46, Z0 + 12, 'herb' if k % 2 else 'lavender', 'herbs')
    # the copper pot over a fire by the door: a bubbling pot with steam
    sp.box(36, 40, Z0, 44, 48, Z0 + 3, 'brick')
    sp.box(38, 42, Z0, 42, 46, Z0 + 1, 'glow3')
    sp.ell(40, 44, Z0 + 6, 4.4, 4.4, 3.6, 'copper')
    sp.disc(40, 44, Z0 + 8, 3.4, 3.4, 'wort', 'body', 1)
    for k in range(2):
        B = Raster()
        for (dx, dy) in ((-1, -1), (1, 0), (0, 1)):
            B.set(40 + dx + k * 2 - 1, 44 + dy, Z0 + 9, col('foam'))
        sp.raster(B, 'pb%d' % k)
    sp.mark_state('pb0', 'pb1')
    smoke_states(sp, [(40, 44, Z0 + 10)], ages=6, rise=2.2, drift=(0.6, 0.1), r0=1.6, grow=0.4, prefix='ps', cols=['foam', 'foam', 'smoke', 'smoke', 'smoke2', 'smoke2'])
    if t >= 2:
        for k in range(3):
            sp.box(56 + k * 6, 14, Z0, 60 + k * 6, 20, Z0 + 12, 'wood2')
            for z in range(Z0 + 2, Z0 + 12, 4):
                sp.box(56 + k * 6, 14, z, 60 + k * 6, 20, z + 1, 'wood')
                sp.box(57 + k * 6, 15, z + 1, 59 + k * 6, 17, z + 4, 'bottleG' if k % 2 else 'bottleB')
    if t >= 3:
        G = Raster()
        for z in range(Z0, Z0 + 14):
            for y in range(22, 36):
                for x in range(54, 76):
                    edge = (x in (54, 75)) + (y in (22, 35)) + (z in (Z0, Z0 + 13))
                    if edge >= 2:
                        G.set(x, y, z, col('wood2'))
                    elif (x in (54, 75) or y in (22, 35) or z == Z0 + 13) and (x + y + z) % 2:
                        G.set(x, y, z, col('glass'))
        sp.raster(G)
        for k in range(6):
            sp.box(57 + k * 3, 26, Z0 + 1, 59 + k * 3, 30, Z0 + 4 + (k % 3), 'herb' if k % 2 else 'lavender')
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('sign', 8, 4, 'The gold sign swings on its bracket.', lambda f: {'glowA': (0, 0, 0), 'sign': ([0, 1, 2, 1, 0, -1, -2, -1][f], 0, 0)}, True)
    sp.anim('pot', 6, 3, 'The pot bubbles and sends up steam.', lambda f: dict({'glowA': (0, 0, 0)}, **{'pb%d' % (f % 2): (0, 0, 0)}, **smoke_frame(f, 6, 'ps', 2, 3)), True)
    sp.anim('herbs', 8, 3, 'The drying herbs sway in the breeze.', lambda f: {'glowA': (0, 0, 0), 'herbs': (0, WAVE[f % 8], 0)}, True)
    sp.anim('work', 8, 3, 'The shop at work: the sign swings, the pot bubbles, the herbs sway.',
            lambda f: dict({'glow' + 'ABAC'[f % 4]: (0, 0, 0)}, sign=([0, 1, 2, 1, 0, -1, -2, -1][f % 8], 0, 0), herbs=(0, WAVE[f % 8], 0), **{'pb%d' % (f % 2): (0, 0, 0)}, **smoke_frame(f, 6, 'ps', 2, 3), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'apothecary', t, ['The Apothecary: a stone shop with a green roof, bottles, a gold sign, a herb bed and a bubbling pot.',
                                      'The Herb House: a bigger shop, more beds and a drying rack.',
                                      'The Great Apothecary: an upper floor and a glass greenhouse.'])


# ------------------------------------------------------------------ the sheep (its own rig)

def add_sheep(sp, cx, cy, z0, body='body', head='head', tail='tail', legs=None, seed=0, facing=1):
    """A sheep facing +y: curls of wool, a dark face with ears, thin dark legs, a short tail."""
    f = facing
    lt = legs or (body, body)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 8.5, 4.6), (-2.4, -3, 8.2, 3.4), (2.4, -3, 8.4, 3.4), (0, 3.4, 8.6, 3.6), (0, -5, 8, 3.2), (-2, 2, 11, 2.8), (2, -1, 11.2, 2.8))):
        sp.ell(cx + dx, cy + dy * f, z0 + dz, r, r * 1.1, r * 0.95, 'wool' if (k + seed) % 3 else 'wool2', body)
    for (dx, dy) in ((-2.4, -4.2), (1.4, -4.2), (-2.4, 3.6), (1.4, 3.6)):
        sp.box(int(cx + dx), int(cy + dy * f), z0 + 1, int(cx + dx) + 1, int(cy + dy * f) + 1, z0 + 6, 'sheepF', lt[0 if dx < 0 else 1])
        sp.box(int(cx + dx), int(cy + dy * f), z0, int(cx + dx) + 1, int(cy + dy * f) + 1, z0 + 1, 'dark', lt[0 if dx < 0 else 1])
    hy = cy + 7.6 * f
    sp.ell(cx, hy, z0 + 9, 2.4, 2.8, 2.6, 'sheepF', head)
    sp.ell(cx, hy + 0.2 * f, z0 + 11.2, 2.2, 2.0, 1.5, 'wool', head)
    for ex in (-3, 2):
        sp.box(int(cx + ex), int(hy), z0 + 9, int(cx + ex) + 1, int(hy) + 2, z0 + 11, 'sheepF', head)
    for ex in (-1, 1):
        sp.box(int(cx + ex), int(hy + 2.2 * f), z0 + 9, int(cx + ex) + 1, int(hy + 3.0 * f), z0 + 10, 'pink', head)
    sp.ell(cx, cy - 7.2 * f, z0 + 7.5, 1.8, 1.8, 1.8, 'wool', tail)


def build_sheep():
    sp = Spec('sheep', 'Sheep', 40)
    add_sheep(sp, 20, 18, 0, 'body', 'head', 'tail', ('legA', 'legB'), seed=2)
    walk = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    sp.anim('idle', 2, 2, 'Stands: the tail shakes.', lambda f: {'tail': (f, 0, 0)}, True)
    sp.anim('walk', 4, 4, 'Walks: legs in diagonal pairs, a little bob.', lambda f: {'legA': (0, walk[f][0], 0), 'legB': (0, walk[f][1], 0), 'body': (0, 0, [0, 1, 0, 1][f]), 'head': (0, 0, [0, 1, 0, 1][f])}, True)
    sp.anim('graze', 6, 2, 'Lowers its head to the grass and lifts it.', lambda f: {'head': (0, [0, 2, 3, 3, 2, 0][f], [0, -3, -6, -6, -3, 0][f])}, True)
    sp.anim('bleat', 4, 3, 'Lifts its head and bleats.', lambda f: {'head': (0, [0, 0, 1, 0][f], [0, 2, 2, 0][f])}, True)
    sp.meta = {'description': 'A woolly sheep with a dark face.', 'prompt_original': SHOP_PROMPTS['sheep']['original'], 'prompt': SHOP_PROMPTS['sheep']['expanded'], 'tier': 0, 'adds': []}
    return sp


def build_sheepfold(t):
    sp = Spec('sheepfold4x-t%d' % t, 'Sheepfold, tier %d' % t, 80)
    grass_ground(sp)
    R = Raster()
    for y in range(4, 76):
        for x in range(4, 76):
            r = hf(x, y, 23)
            if r < .14:
                R.set(x, y, 2, col('grass3'))
            if r > .988:
                R.set(x, y, 2, col('flower') if (x + y) % 2 else col('flower2'))
    sp.raster(R)
    if t >= 2:
        wl = Raster()
        brick_wall(wl, 2, 2, Z0, 78, 6, Z0 + 5, stone=('stone', 'stone2', 'stone3'))
        brick_wall(wl, 2, 2, Z0, 6, 78, Z0 + 5, stone=('stone', 'stone2', 'stone3'))
        brick_wall(wl, 74, 2, Z0, 78, 78, Z0 + 5, stone=('stone', 'stone2', 'stone3'))
        brick_wall(wl, 2, 74, Z0, 78, 78, Z0 + 5, stone=('stone', 'stone2', 'stone3'))
        for z in range(Z0, Z0 + 8):
            for x in range(34, 46):
                for y in range(74, 78):
                    wl.erase(x, y, z)
        sp.raster(wl)
    else:
        fence_line(sp, 2, 2, 78, 2, h=6)
        fence_line(sp, 2, 2, 2, 76, h=6)
        fence_line(sp, 76, 2, 76, 76, h=6)
        fence_line(sp, 2, 76, 78, 76, gap=(34, 46), h=6)
    # a shelter at the back and a hay rack
    if t < 3:
        for (px, py) in ((8, 8), (8, 24), (34, 8), (34, 24)):
            sp.box(px, py, Z0, px + 2, py + 2, Z0 + 12 if py < 12 else Z0 + 8, 'wood2')
        for k in range(10):
            sp.box(7, 7 + k * 2, Z0 + 12 - k // 2, 37, 10 + k * 2, Z0 + 13 - k // 2, 'thatch' if k % 2 else 'thatch2')
        sp.box(10, 10, 2, 32, 24, Z0 + 1, 'straw')
    else:
        Wl = Raster()
        board_wall(Wl, 8, 8, Z0, 46, 26, Z0 + 11, boards=('wood', 'wood3', 'wood2'), batten='wood2', fill='wood')
        for z in range(Z0, Z0 + 8):
            for x in range(20, 30):
                Wl.set(x, 25, z, col('dark'))
        sp.raster(Wl)
        Rr = Raster()
        gable_roof(Rr, 8, 8, 46, 26, Z0 + 11, pitch=1.0, overhang=2, cols=('roof2', 'roof', 'roof3'))
        sp.raster(Rr)
    sp.box(54, 34, Z0, 72, 38, Z0 + 5, 'wood2')
    for k in range(6):
        sp.box(55 + k * 3, 34, Z0 + 3, 56 + k * 3, 38, Z0 + 8, 'wood')
    sp.box(55, 35, Z0 + 5, 71, 37, Z0 + 7, 'straw')
    # bales of wool at the gate; a shearing stool (stage 2); a cart of bales (stage 3)
    for k in range(3):
        sp.box(12 + k * 8, 66, Z0, 19 + k * 8, 72, Z0 + 6, 'wool')
        sp.box(12 + k * 8, 66, Z0 + 2, 19 + k * 8, 72, Z0 + 3, 'rope')
    if t >= 2:
        sp.disc(60, 56, Z0, 3.4, 3.4, 'wood3', 'body', 4)
    if t >= 3:
        sp.box(52, 60, Z0 + 3, 68, 69, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 16, 1), (0, 8, 16, 9), (0, 0, 1, 9), (15, 0, 16, 9)):
            sp.box(52 + a, 60 + b, Z0 + 4, 52 + c_, 60 + d, Z0 + 7, 'wood2')
        for wx in (56, 65):
            for wy in (59.0, 70.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
        for k in range(3):
            sp.box(54 + k * 5, 62, Z0 + 4, 58 + k * 5, 67, Z0 + 9, 'wool')
    flock = {1: [(28, 44, 1), (50, 24, -1), (60, 50, 1)], 2: [(26, 42, 1), (46, 28, -1), (62, 50, 1), (36, 58, -1)],
             3: [(24, 42, 1), (44, 30, -1), (60, 52, 1), (34, 58, -1), (70, 40, 1)]}[t]
    for i, (cx, cy, f) in enumerate(flock):
        add_sheep(sp, cx, cy, Z0, 'sh%d' % i, 'sh%dh' % i, 'sh%dt' % i, None, seed=i, facing=f)
    n = len(flock)

    def sheep(f):
        d = {}
        for i in range(n):
            k = (f + i * 3) % 6
            d['sh%dh' % i] = (0, [0, 2, 3, 3, 2, 0][k] * flock[i][2], [0, -3, -6, -6, -3, 0][k])
            d['sh%dt' % i] = ([0, 1, 1, 0, -1, -1][(f + i) % 6], 0, 0)
            d['sh%d' % i] = (0, 0, 0)
        return d
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.anim('sheep', 6, 2, 'The sheep lower their heads to graze and shake their tails, each on its own beat.', sheep, True)
    sp.anim('work', 6, 2, 'The fold at work: the sheep graze.', sheep, True)
    return meta(sp, 'sheepfold', t, ['The Sheepfold: a hurdle fold, a lean-to, three sheep and a hay rack.',
                                     'The Wool Fold: a stone wall round the fold, four sheep and a shearing stool.',
                                     'The Great Fold: a shearing shed, five sheep and a cart of wool bales.'])


# ------------------------------------------------------------------ the cotton weaver

def build_weaver(t):
    sp = Spec('weaver4x-t%d' % t, 'Cotton weaver, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 6, 46, 74, 76, 17)
    tufts(sp, lambda x, y: y < 44 or x < 4 or x > 76, 22, 211 + t)
    x1 = 46 if t < 2 else 52
    zw = Z0 + 12
    info = shell(sp, t, 8, x1, 10, 36, 'plaster', ('indigo', 'indigo2', 'indigo3'), door_x=40, door_w=6, shutters=False, win_xs=[x1 - 8])
    chimney(sp, 12, 12, 5, 28 + (11 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 30 + (11 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the front of the shop is open on a big loom: frame, warp threads, cloth beam and a shuttle
    def loom(lx, tag_s):
        for px in (lx, lx + 16):
            sp.box(px, 33, Z0, px + 2, 36, Z0 + 14, 'wood2')
        sp.box(lx, 33, Z0 + 12, lx + 18, 36, Z0 + 14, 'wood')
        sp.box(lx, 33, Z0 + 3, lx + 18, 36, Z0 + 5, 'wood')
        L = Raster()
        for x in range(lx + 2, lx + 16):
            for z in range(Z0 + 5, Z0 + 12):
                L.set(x, 35, z, col('cream') if x % 2 else col('wool2'))
        for x in range(lx + 2, lx + 16):
            for z in range(Z0 + 5, Z0 + 8):
                L.set(x, 36, z, col(('indigo', 'indigo3', 'cream')[(x // 3 + z) % 3]))
        sp.raster(L)
        sp.box(lx + 1, 36, Z0 + 8, lx + 5, 37, Z0 + 10, 'wood3', tag_s)
        sp.box(lx + 5, 36, Z0 + 9, lx + 6, 37, Z0 + 10, 'yarnR', tag_s)
    loom(12, 'sh1')
    if t >= 2:
        loom(30 if x1 > 46 else 28, 'sh2')
    # a spinning wheel outside, in four poses
    for k in range(4):
        G = Raster()
        gear_pose(G, 18, Z0 + 8, 52, 6.0, 6, k * 15.0, thick=2, body='wood', hub='iron')
        sp.raster(G, 'wh%d' % k)
    sp.mark_state('wh0', 'wh1', 'wh2', 'wh3')
    sp.box(14, 52, Z0, 16, 54, Z0 + 8, 'wood2')
    sp.box(20, 52, Z0, 22, 54, Z0 + 8, 'wood2')
    sp.box(12, 50, Z0, 24, 52, Z0 + 2, 'wood2')
    sp.box(26, 52, Z0, 30, 56, Z0 + 5, 'wool')
    for k in range(3):
        sp.box(36 + k * 7, 52, Z0, 42 + k * 7, 58, Z0 + 6, 'wool')
        sp.box(36 + k * 7, 52, Z0 + 2, 42 + k * 7, 58, Z0 + 3, 'rope')
    if t >= 2:
        sp.box(56, 46, Z0, 58, 48, Z0 + 16, 'wood2')
        sp.box(70, 46, Z0, 72, 48, Z0 + 16, 'wood2')
        sp.box(56, 46, Z0 + 14, 72, 48, Z0 + 16, 'wood')
        for k, cc in enumerate(('yarnR', 'yarnB', 'yarnY', 'yarnG', 'yarnR', 'yarnB')):
            sp.box(58 + k * 2, 46, Z0 + 4, 60 + k * 2, 48, Z0 + 14, cc)
    if t >= 3:
        sp.box(54, 56, Z0 + 3, 68, 65, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 14, 1), (0, 8, 14, 9), (0, 0, 1, 9), (13, 0, 14, 9)):
            sp.box(54 + a, 56 + b, Z0 + 4, 54 + c_, 56 + d, Z0 + 7, 'wood2')
        for wx in (57, 65):
            for wy in (55.0, 66.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
        for k, cc in enumerate(('indigo', 'indigo3', 'cream')):
            sp.box(56 + k * 4, 58, Z0 + 4, 59 + k * 4, 63, Z0 + 11, cc)
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 46, 4, 76, h=7)
    fence_line(sp, 76, 46, 76, 76, h=7)
    run = lambda f: dict({'sh1': (int([0, 3, 6, 9, 12, 9, 6, 3][f % 8]), 0, 0)}, **({'sh2': (int([6, 9, 12, 9, 6, 3, 0, 3][f % 8]), 0, 0)} if t >= 2 else {}))
    wheel = lambda f: {'wh%d' % (f % 4): (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict({'glowA': (0, 0, 0)}, **wheel(0)), True)
    sp.anim('loom', 8, 4, 'The shuttle runs across the loom and back.', lambda f: dict({'glowA': (0, 0, 0)}, **wheel(0), **run(f)), True)
    sp.anim('wheel', 4, 3, 'The spinning wheel turns.', lambda f: dict({'glowA': (0, 0, 0)}, **wheel(f)), True)
    sp.anim('work', 8, 3, 'The weaver at work: the shuttle runs, the wheel turns and the chimney smokes.', lambda f: dict({'glow' + 'ABAC'[f % 4]: (0, 0, 0)}, **wheel(f), **run(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'weaver', t, ['The Weaver: an indigo-roofed workshop open on a loom, a spinning wheel and wool bales.',
                                  'The Dye Loft: a second loom and a rack of dyed yarn.',
                                  'The Loom Hall: an upper floor and a cart of cloth.'])


# ------------------------------------------------------------------ the chicken (its own rig)

def add_hen(sp, cx, cy, z0, body='body', head='head', tail='tail', legs=None, seed=0, facing=1, kind='hen'):
    """A hen (or a rooster) facing +y: a rounded body, a small head with a comb and a beak, tail feathers, wings, thin yellow legs."""
    f = facing
    c1, c2 = (('hen', 'cream') if seed % 2 == 0 else ('hen2', 'hen3')) if kind == 'hen' else ('hen3', 'hen2')
    sp.ell(cx, cy, z0 + 4.6, 2.9, 3.6, 2.8, c1, body)
    sp.ell(cx, cy - 0.4 * f, z0 + 3.2, 2.6, 3.2, 1.8, c2, body)
    for sx in (-3, 2):
        sp.box(int(cx + sx), int(cy - 2 * f), z0 + 3, int(cx + sx) + 1, int(cy + 2 * f), z0 + 6, c2, 'wing%d' % (0 if sx < 0 else 1) if False else body)
    lt = legs or (body, body)
    for sx in (-1, 1):
        sp.box(int(cx + sx), int(cy), z0, int(cx + sx) + 1, int(cy) + 1, z0 + 2, 'beak', lt[0 if sx < 0 else 1])
    hy = cy + 3.8 * f
    sp.ell(cx, hy, z0 + 7.6, 1.5, 1.5, 1.7, c1, head)
    sp.box(int(cx), int(hy + (1.4 if f > 0 else -2.4)), z0 + 7, int(cx) + 1, int(hy + (2.8 if f > 0 else -1.4)), z0 + 8, 'beak', head)
    sp.box(int(cx), int(hy - 1), z0 + 9, int(cx) + 1, int(hy + 1), z0 + 11 if kind != 'hen' else z0 + 10, 'henR', head)
    sp.box(int(cx), int(hy + (0.6 if f > 0 else -1.6)), z0 + 5, int(cx) + 1, int(hy + (1.6 if f > 0 else -0.6)), z0 + 7, 'henR', head)
    sp.box(int(cx - 1), int(hy + (1 if f > 0 else -1)), z0 + 8, int(cx), int(hy + (1.8 if f > 0 else -0.2)), z0 + 9, 'nose', head)
    ty = cy - 3.6 * f
    for k, sx in enumerate((-1, 0, 1)):
        sp.box(int(cx + sx), int(ty - (1 if f > 0 else 0)), z0 + 5, int(cx + sx) + 1, int(ty + (1 if f > 0 else 2)), z0 + 9 + (1 if sx == 0 else 0) + (3 if kind != 'hen' else 0), c2 if k != 1 else c1, tail)


def build_chicken():
    sp = Spec('chicken', 'Chicken', 40)
    add_hen(sp, 20, 18, 0, 'body', 'head', 'tail', ('legA', 'legB'), seed=0)
    sp.anim('idle', 2, 2, 'Stands: the tail feathers twitch.', lambda f: {'tail': (0, 0, f)}, True)
    sp.anim('walk', 4, 5, 'Struts: the legs step, the head bobs.', lambda f: {'legA': (0, [1, 0, -1, 0][f], 0), 'legB': (0, [-1, 0, 1, 0][f], 0), 'head': (0, [0, 1, 0, 1][f], 0)}, True)
    sp.anim('peck', 6, 4, 'Pecks at the ground: the head dips and comes up.', lambda f: {'head': (0, [0, 2, 3, 3, 2, 0][f], [0, -3, -5, -5, -3, 0][f]), 'tail': (0, 0, [0, 1, 1, 1, 1, 0][f])}, True)
    sp.anim('flap', 4, 6, 'Flaps and hops.', lambda f: {'body': (0, 0, [0, 2, 3, 1][f]), 'head': (0, 0, [0, 2, 3, 1][f]), 'tail': (0, 0, [0, 2, 3, 1][f]), 'legA': (0, 0, [0, 2, 3, 1][f]), 'legB': (0, 0, [0, 2, 3, 1][f])}, True)
    sp.meta = {'description': 'A hen with a red comb and a yellow beak.', 'prompt_original': SHOP_PROMPTS['chicken']['original'], 'prompt': SHOP_PROMPTS['chicken']['expanded'], 'tier': 0, 'adds': []}
    return sp


def build_coop(t):
    sp = Spec('coop4x-t%d' % t, 'Chicken coop, tier %d' % t, 80)
    grass_ground(sp)
    # scratched earth in the run
    E = Raster()
    for y in range(28, 76):
        for x in range(6, 74):
            if hf(x // 2, y // 2, 31) > .2:
                E.set(x, y, 2, col('dirt') if hf(x, y, 32) > .35 else col('path2'))
    sp.raster(E)
    tufts(sp, lambda x, y: y < 26 or x < 4 or x > 76, 16, 221 + t)
    # the henhouse on legs with a ramp
    x0, x1, y0, y1 = 10, 40 if t < 2 else 46, 8, 28
    zf = Z0 + 6
    for (px, py) in ((x0 + 1, y0 + 1), (x1 - 3, y0 + 1), (x0 + 1, y1 - 3), (x1 - 3, y1 - 3)):
        sp.box(px, py, Z0, px + 2, py + 2, zf, 'wood2')
    W = Raster()
    board_wall(W, x0, y0, zf, x1, y1, zf + 10, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=1, fill='wood')
    for z in range(zf, zf + 7):
        for x in range(22, 28):
            top = z - zf
            if top < 5 or abs(x + .5 - 25) < 2.5:
                W.set(x, y1 - 1, z, col('dark'))
    sp.raster(W)
    Rr = Raster()
    gable_roof(Rr, x0, y0, x1, y1, zf + 10, pitch=1.0, overhang=2, cols=('roof2', 'darkRoof', 'wood2'), gable_fill='wood2')
    sp.raster(Rr)
    for k in range(7):
        sp.box(23, y1 + k * 2, Z0 + 1 + (6 - k) * 5 // 6 if False else Z0 + (6 - k) * 6 // 7, 27, y1 + 2 + k * 2, Z0 + (6 - k) * 6 // 7 + 1, 'wood3')
    sp.box(x0 + 4, y1, zf + 4, x0 + 12, y1 + 2, zf + 8, 'cream')
    sp.box(x0 + 4, y1, zf + 3, x0 + 12, y1 + 2, zf + 4, 'wood2')
    if t >= 3:
        U = Raster()
        board_wall(U, x0 + 4, y0 + 2, zf + 10, x0 + 24, y1 - 2, zf + 18, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=0, fill='wood')
        sp.raster(U)
        R2 = Raster()
        gable_roof(R2, x0 + 4, y0 + 2, x0 + 24, y1 - 2, zf + 18, pitch=1.0, overhang=2, cols=('roof', 'roof2', 'roof3'))
        sp.raster(R2)
        # a dovecote on a pole
        sp.box(60, 14, Z0, 62, 16, Z0 + 20, 'wood2')
        sp.box(56, 10, Z0 + 20, 66, 20, Z0 + 28, 'cream')
        for k in range(5):
            sp.box(54 + k, 8 + k, Z0 + 28 + k, 68 - k, 22 - k, Z0 + 29 + k, 'roof2' if k % 2 else 'roof')
        for (hx, hz) in ((58, 22), (63, 22), (60, 25)):
            sp.box(hx, 20, Z0 + hz - 2, hx + 2, 21, Z0 + hz, 'dark')
    # the run: a fence (wire is drawn as a lattice), a feeder trough, hay, a basket for the eggs
    fence_line(sp, 4, 30, 76, 30, h=8)
    fence_line(sp, 4, 30, 4, 76, h=8)
    fence_line(sp, 76, 30, 76, 76, h=8)
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=8)
    if t >= 2:
        fence_line(sp, 40, 30, 40, 76, h=8)
        sp.box(56, 10, Z0, 72, 24, Z0 + 10, 'wood2')
        sp.box(54, 8, Z0 + 10, 74, 26, Z0 + 12, 'thatch')
        sp.box(58, 12, Z0, 70, 22, Z0 + 4, 'straw')
    sp.box(44, 40, Z0, 58, 44, Z0 + 3, 'wood2')
    sp.box(45, 41, Z0 + 1, 57, 43, Z0 + 3, 'wheatD')
    sp.box(10, 36, Z0, 20, 42, Z0 + 2, 'straw')
    sp.box(28, 32, Z0, 36, 38, Z0 + 5, 'wood3')
    sp.box(29, 33, Z0 + 3, 35, 37, Z0 + 5, 'straw')
    for k, (ex, ey) in enumerate(((30, 34), (33, 36), (31, 36))):
        sp.ell(ex, ey, Z0 + 5.4, 1.2, 1.5, 1.4, 'egg', 'egg%d' % k)
    sp.mark_state('egg0', 'egg1', 'egg2')
    flock = {1: [(24, 50, 1, 'hen'), (36, 58, -1, 'hen'), (50, 52, 1, 'hen'), (16, 62, -1, 'hen'), (46, 66, 1, 'rooster')],
             2: [(24, 50, 1, 'hen'), (34, 56, -1, 'hen'), (46, 50, 1, 'hen'), (14, 64, -1, 'hen'), (60, 54, 1, 'hen'), (66, 66, -1, 'hen'), (52, 66, 1, 'rooster')],
             3: [(24, 50, 1, 'hen'), (34, 56, -1, 'hen'), (46, 50, 1, 'hen'), (14, 64, -1, 'hen'), (60, 54, 1, 'hen'), (66, 66, -1, 'hen'), (20, 70, 1, 'hen'), (56, 70, -1, 'hen'), (46, 62, 1, 'rooster')]}[t]
    for i, (cx, cy, f, kind) in enumerate(flock):
        add_hen(sp, cx, cy, Z0, 'hn%d' % i, 'hn%dh' % i, 'hn%dt' % i, None, seed=i, facing=f, kind=kind)
    n = len(flock)

    def hens(f):
        d = {}
        for i in range(n):
            k = (f + i * 2) % 6
            d['hn%dh' % i] = (0, [0, 2, 3, 3, 2, 0][k] * flock[i][2], [0, -3, -5, -5, -3, 0][k])
            d['hn%dt' % i] = (0, 0, [0, 1, 1, 1, 1, 0][k])
            d['hn%d' % i] = (0, 0, 1 if (f + i) % 5 == 0 else 0)
        return d
    eggs = lambda f: {'egg%d' % k: (0, 0, 0) for k in range(min(3, 1 + f // 3))}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.anim('hens', 6, 3, 'The hens peck at the ground and hop, each on its own beat.', hens, True)
    sp.anim('eggs', 9, 2, 'An egg appears in the basket, then a second, then a third.', lambda f: eggs(f), True)
    sp.anim('work', 9, 3, 'The coop at work: the hens peck and eggs appear in the basket.', lambda f: dict(hens(f), **eggs(f)), True)
    return meta(sp, 'coop', t, ['The Coop: a raised henhouse with a ramp, a run, four hens and a rooster.',
                                'The Big Coop: a second run, six hens and a hay shed.',
                                'The Poultry Yard: a loft coop with a dovecote, eight hens and a rooster.'])
