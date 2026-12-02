"""Hi-res drawings, batch 4 of the queue: the butcher, the chandlery, the counting house (three stages each), the school (one stage) and the bridge (one cell, one stage).
Forty voxels to the cell: 80 across for a two-by-two building, 40 for the bridge. +y lit.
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
from c4_hires_batch3 import cart  # noqa: E402

Z0 = 3
PAL.update({'awnR': '#c8323a', 'awnW': '#f6f1e0', 'meat': '#c8523a', 'meat2': '#e8826a', 'fat': '#f1e3c0', 'sausage': '#a8442e', 'candle': '#f6ecc8', 'candle2': '#e8d49a',
            'tallow': '#e8d9a8', 'soapP': '#e8a8c8', 'soapG': '#a8d8a8', 'soapB': '#a8c8e8', 'flame': '#ffb347', 'flame2': '#ffe28a', 'bell': '#e8b838', 'bell2': '#c99a28',
            'board': '#2f3b36', 'chalk': '#f6f1e0', 'paper': '#f1e8cc', 'ink': '#3a2c26', 'coinG': '#f4c542', 'coinG2': '#ffe28a', 'greenR': '#3f7a4a', 'greenR2': '#356a3f', 'greenR3': '#4f8a58',
            'deep': '#3f7fa8', 'ripple': '#8fc3d9', 'slateR': '#4a4e5a', 'slateR2': '#3e424e', 'slateR3': '#585d6a'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

B4_PROMPTS = {
    'butcher': {
        'original': 'A stone butcher shop with a steel block and hooks in the yard, storybook folk style.',
        'expanded': ('A two-by-two butcher at forty voxels to the cell (80 across), three stages. A stone shop with a dark red-brown roof and a striped red-and-cream awning over the counter, '
                     'a chopping block with a cleaver, a hook rack in the yard where a carcass swings, barrels and a chimney that smokes.'),
        'tiers': ['Stage 1, the Butcher: the shop, awning, block and a hook rack.',
                  'Stage 2, the Smokehouse: a smoking shed with hanging sausages.',
                  'Stage 3, the Cold Store: a stone cold room and a cart of meat.'],
        'moving': ['the carcass swings on its hook (hook)', 'the sausages sway (hook)', 'the chimney smokes (work)']},
    'chandlery': {
        'original': 'A plaster chandlery with a vat, a soap tub and a shelf of candles, storybook folk style.',
        'expanded': ('A two-by-two chandlery at forty voxels to the cell (80 across), three stages. A plaster shop with a warm brown roof, candles glowing in the window, '
                     'a copper vat of melted tallow that steams, a rack of hanging candles that sway as they dry, and a soap tub with pink, green and blue bars cooling on a board.'),
        'tiers': ['Stage 1, the Chandlery: the shop, a tallow vat, drying candles, soap.',
                  'Stage 2, the Wax Works: a second vat and a longer drying rack.',
                  'Stage 3, the Candle House: an upper floor with lit windows and a cart of candles.'],
        'moving': ['the candle flames flicker (flame)', 'the vat steams (work)', 'the candles sway (work)']},
    'school': {
        'original': 'A two-by-two schoolhouse: cream walls, a dark roof, a small gold bell in a cupola, two tall windows and a door, storybook folk style.',
        'expanded': ('A two-by-two schoolhouse at forty voxels to the cell (80 across), one stage. A cream plaster hall under a dark slate roof, a cupola with a small gold bell that swings, '
                     'two tall windows and a door, a bench under the windows, a chalkboard on a stand in the yard, a little garden and a low fence round a play yard.'),
        'tiers': ['The School: one stage (a school has no tiers).'],
        'moving': ['the bell swings (bell)', 'the windows glow (hearth)']},
    'counting': {
        'original': 'A two-by-two counting house: stone walls, a green roof, two tall windows and a door, a ledger shelf seen through the window, storybook folk style.',
        'expanded': ('A two-by-two counting house at forty voxels to the cell (80 across), three stages. Grey stone walls under a green tiled roof, tall windows with a ledger and shelves of books seen through them, '
                     'a heavy door, a pair of scales and stacks of planks in the yard waiting to be weighed, and coins that glint.'),
        'tiers': ['Stage 1, the Counting House: the office, scales and a few planks.',
                  'Stage 2, the Exchange: a longer hall, more plank stacks and a coin chest.',
                  'Stage 3, the Treasury: an upper floor with a clock and a cart of planks.'],
        'moving': ['a page turns in the window (ledger)', 'coins glint (coins)']},
    'bridge': {
        'original': 'A one-cell bridge: a plank deck over blue water with two dark rails, storybook folk style.',
        'expanded': ('A one-cell bridge at forty voxels (40 across). A plank deck on stone abutments over a stretch of river, with a rail of posts on each side and a lantern on one post, '
                     'ripples on the water that drift under the deck and planks that give a little.'),
        'tiers': ['The Bridge: one stage.'],
        'moving': ['the water ripples (ripple)', 'the planks give (sway)']},
}
DISPLAY = {'butcher': 'Butcher', 'chandlery': 'Chandlery', 'school': 'School', 'counting': 'Counting house', 'bridge': 'Bridge'}
TIER_NAMES = {'butcher': ['The Butcher', 'The Smokehouse', 'The Cold Store'], 'chandlery': ['The Chandlery', 'The Wax Works', 'The Candle House'],
              'counting': ['The Counting House', 'The Exchange', 'The Treasury']}


def meta(sp, key, t, descs):
    P = B4_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][min(t, len(P['tiers'])) - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


def glow3(sp, boxes, prefix='glow'):
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('glow', 'glow2'), 'C': ('glow2', 'glow')}.items():
        for (x, y, z) in boxes:
            sp.box(x, y, z, x + 1, y + 1, z + 1, c1 if (x + z) % 3 else c2, prefix + key)
    sp.mark_state(prefix + 'A', prefix + 'B', prefix + 'C')


# ------------------------------------------------------------------ the butcher

def build_butcher(t):
    sp = Spec('butcher4x-t%d' % t, 'Butcher, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 61 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 20, 401 + t)
    x1 = 44 if t < 2 else 50
    zw = Z0 + 13
    W = Raster()
    brick_wall(W, 8, 10, Z0, x1, 34, zw, stone=('stone', 'stone2', 'stone3'))
    door_cut(W, x1 - 12, 33, Z0, 8, 11)
    for z in range(Z0 + 4, Z0 + 11):          # a wide serving window with the counter
        for x in range(12, 28):
            W.erase(x, 33, z)
            W.erase(x, 32, z)
    sp.raster(W)
    sp.box(11, 33, Z0 + 3, 29, 36, Z0 + 5, 'wood3')            # the counter
    sp.box(11, 33, Z0, 29, 36, Z0 + 3, 'wood2')
    for k in range(6):                                        # meat and fat on the counter
        sp.box(13 + k * 3, 34, Z0 + 5, 15 + k * 3, 36, Z0 + 7, 'meat' if k % 2 else 'fat')
    for k in range(9):                                        # a striped awning
        cc = 'awnR' if k % 2 else 'awnW'
        sp.box(10 + k * 2, 33, Z0 + 12 - k // 3 * 0, 12 + k * 2, 42, Z0 + 13, cc)
    for px in (10, 28):
        sp.box(px, 41, Z0, px + 1, 42, Z0 + 12, 'wood2')
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, zw, pitch=1.0, overhang=2, cols=('darkRoof', 'roof2', 'darkRoof'), gable_fill='stone')
    sp.raster(Rr)
    chimney(sp, 12, 12, 5, 26)
    smoke_states(sp, [(14, 14, Z0 + 28)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the hook rack in the yard with a swinging carcass; a chopping block with a cleaver
    sp.box(40, 46, Z0, 42, 48, Z0 + 20, 'wood2')
    sp.box(58, 46, Z0, 60, 48, Z0 + 20, 'wood2')
    sp.box(40, 46, Z0 + 18, 60, 48, Z0 + 20, 'wood')
    for k in range(3):
        px = 44 + k * 5
        sp.box(px, 46, Z0 + 14, px + 1, 47, Z0 + 18, 'iron2', 'hook')
        sp.ell(px, 46.5, Z0 + 9, 2.6, 1.8, 5.0, 'meat' if k != 1 else 'meat2', 'hook')
        sp.box(px - 1, 46, Z0 + 6, px + 1, 47, Z0 + 12, 'fat', 'hook')
    sp.disc(26, 52, Z0, 4.6, 4.6, 'wood3', 'body', 6)
    sp.box(24, 51, Z0 + 6, 30, 52, Z0 + 8, 'iron2')
    sp.box(29, 51, Z0 + 7, 33, 52, Z0 + 8, 'wood2')
    sp.box(10, 52, Z0, 18, 60, Z0 + 5, 'wood2')
    sp.disc(14, 56, Z0 + 5, 3.4, 3.4, 'water', 'body', 1)
    sp.box(10, 64, Z0, 20, 72, Z0 + 7, 'wood2')                # barrels
    sp.disc(15, 68, Z0 + 7, 3.8, 3.8, 'wood', 'body', 1)
    if t >= 2:
        # a smoking shed with sausages hanging
        sp.box(52, 8, Z0, 74, 28, Z0 + 11, 'wood2')
        Rs = Raster()
        gable_roof(Rs, 51, 7, 75, 29, Z0 + 11, pitch=1.0, overhang=1, cols=('thatch', 'thatch2', 'thatch'), gable_fill='wood2')
        sp.raster(Rs)
        sp.box(58, 28, Z0, 68, 29, Z0 + 8, 'dark')
        for k in range(4):
            sp.box(56 + k * 4, 29, Z0 + 5, 57 + k * 4, 30, Z0 + 9, 'rope', 'hook')
            sp.box(55 + k * 4, 29, Z0 + 2, 58 + k * 4, 30, Z0 + 5, 'sausage', 'hook')
        smoke_states(sp, [(63, 18, Z0 + 14)], ages=6, rise=2.4, drift=(0.8, 0.1), r0=1.4, grow=0.4, prefix='sk')
    if t >= 3:
        sp.box(54, 42, Z0, 74, 58, Z0 + 12, 'stone')
        Rc = Raster()
        brick_wall(Rc, 54, 42, Z0, 74, 58, Z0 + 12, stone=('stone2', 'stone3', 'stone'))
        sp.raster(Rc)
        sp.box(54, 42, Z0 + 12, 74, 58, Z0 + 14, 'wood')
        sp.box(60, 57, Z0, 68, 58, Z0 + 9, 'dark')
        cart(sp, 52, 62, 16, 9, ('meat', 'fat', 'meat'))
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 44, 4, 76, h=7)
    fence_line(sp, 76, 44, 76, 76, h=7)
    sw = [0, 1, 1, 0, -1, -1]
    smk = lambda f: dict(smoke_frame(f, 6, 'sm', 2, 3), **(smoke_frame(f, 6, 'sk', 2, 2) if t >= 2 else {}))
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.anim('hook', 6, 3, 'The carcasses and sausages swing a little on their hooks.', lambda f: {'hook': (sw[f % 6], 0, 0)}, True)
    sp.anim('work', 6, 3, 'The butcher at work: the carcasses swing, the chimney smokes.', lambda f: dict({'hook': (sw[f % 6], 0, 0)}, **smk(f)), True)
    return meta(sp, 'butcher', t, ['The Butcher: a stone shop with a striped awning, a chopping block and a hook rack.',
                                   'The Smokehouse: a smoking shed with hanging sausages.',
                                   'The Cold Store: a stone cold room and a cart of meat.'])


# ------------------------------------------------------------------ the chandlery

def build_chandlery(t):
    sp = Spec('chandlery4x-t%d' % t, 'Chandlery, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 71 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 20, 411 + t)
    x1 = 44 if t < 2 else 50
    zw = Z0 + 12
    W = Raster()
    plaster_wall(W, 8, 10, Z0, x1, 34, zw)
    door_cut(W, 22, 33, Z0, 8, 11)
    sp.raster(W)
    wins = []
    for wx in (x1 - 18, x1 - 9):
        wins += [(x, 33, z) for (x, z) in window(sp, wx, 33, Z0 + 5, 6, 6, shutters=True)]
    top = zw
    if t >= 3:
        U = Raster()
        timber_floor(U, 8, 10, x1, 34, zw, 11, 10)
        sp.raster(U)
        for wx in (14, 26, x1 - 12):
            wins += [(x, 34, z) for (x, z) in window(sp, wx, 34, zw + 3, 4, 5)]
        top = zw + 11
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, top, pitch=1.0, overhang=2, cols=('roof', 'roof2', 'roof3'), gable_fill='cream')
    sp.raster(Rr)
    glow3(sp, wins)
    chimney(sp, 12, 12, 5, 28 + (11 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 30 + (11 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # candles in the window with flames in two poses
    for k in range(3):
        px = x1 - 17 + k * 3
        sp.box(px, 34, Z0 + 7, px + 1, 35, Z0 + 10, 'candle')
        for j in range(2):
            sp.box(px, 34, Z0 + 10 + j, px + 1, 35, Z0 + 11 + j, 'flame2' if j else 'flame', 'fl%d' % j)
    sp.mark_state('fl0', 'fl1')
    # the tallow vats (copper) with steam
    vats = [(60, 20)] + ([(66, 34)] if t >= 2 else [])
    for (vx, vy) in vats:
        sp.disc(vx, vy, Z0, 5.2, 5.2, 'copper3', 'body', 2)
        sp.ell(vx, vy, Z0 + 6, 6, 6, 5, 'copper')
        sp.disc(vx, vy, Z0 + 8, 4.6, 4.6, 'tallow', 'body', 1)
    smoke_states(sp, [(v[0], v[1], Z0 + 10) for v in vats], ages=6, rise=2.0, drift=(0.5, 0.1), r0=1.4, grow=0.35, prefix='st', cols=['foam', 'foam', 'smoke', 'smoke', 'smoke2', 'smoke2'])
    # a drying rack of hanging candles
    nr = {1: 5, 2: 8, 3: 8}[t]
    sp.box(10, 40, Z0, 12, 42, Z0 + 16, 'wood2')
    sp.box(10 + nr * 5 + 4, 40, Z0, 12 + nr * 5 + 4, 42, Z0 + 16, 'wood2')
    sp.box(10, 40, Z0 + 14, 12 + nr * 5 + 4, 42, Z0 + 16, 'wood')
    for k in range(nr):
        px = 14 + k * 5
        for j in range(2):
            sp.box(px + j * 2, 40, Z0 + 6, px + j * 2 + 1, 41, Z0 + 14, 'candle' if (k + j) % 2 else 'candle2', 'candles')
    # the soap tub and bars cooling on a board
    sp.disc(30, 54, Z0, 5, 5, 'wood2', 'body', 5)
    sp.disc(30, 54, Z0 + 5, 4, 4, 'soapP', 'body', 1)
    sp.box(40, 50, Z0, 62, 56, Z0 + 3, 'wood3')
    for k, cc in enumerate(('soapP', 'soapG', 'soapB', 'soapP', 'soapG')):
        sp.box(42 + k * 4, 51, Z0 + 3, 45 + k * 4, 55, Z0 + 5, cc)
    sp.box(10, 56, Z0, 18, 64, Z0 + 6, 'wood2')
    for k in range(3):
        sp.box(11 + k * 2, 58, Z0 + 6, 12 + k * 2, 60, Z0 + 10, 'candle')
    if t >= 3:
        cart(sp, 50, 62, 16, 9, ('candle', 'candle2', 'candle'))
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 44, 4, 76, h=7)
    fence_line(sp, 76, 44, 76, 76, h=7)
    smk = lambda f: dict(smoke_frame(f, 6, 'sm', 2, 3), **smoke_frame(f, 6, 'st', 2, 2))
    base = {'glowA': (0, 0, 0), 'fl0': (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(base), True)
    sp.anim('flame', 4, 4, 'The candle flames flicker and the windows glow.', lambda f: {'glow' + 'ABCB'[f % 4]: (0, 0, 0), 'fl%d' % (f % 2): (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The chandler at work: the flames flicker, the vats steam and the candles sway.',
            lambda f: dict({'glow' + 'ABCBABCB'[f % 8]: (0, 0, 0), 'fl%d' % (f % 2): (0, 0, 0), 'candles': (WAVE[f % 8], 0, 0)}, **smk(f)), True)
    return meta(sp, 'chandlery', t, ['The Chandlery: a plaster shop with candles in the window, a tallow vat, drying candles and soap.',
                                     'The Wax Works: a second vat and a longer drying rack.',
                                     'The Candle House: an upper floor with lit windows and a cart of candles.'])


# ------------------------------------------------------------------ the school

def build_school():
    sp = Spec('school4x-t1', 'School', 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 81)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 22, 421)
    x1 = 56
    zw = Z0 + 14
    W = Raster()
    plaster_wall(W, 8, 10, Z0, x1, 34, zw)
    door_cut(W, 32, 33, Z0, 8, 12)
    sp.raster(W)
    wins = []
    for wx in (14, 22, 42, 50) if False else (13, 22, 43, 49):
        wins += [(x, 33, z) for (x, z) in window(sp, wx, 33, Z0 + 4, 5, 9, shutters=False)]
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, zw, pitch=1.0, overhang=2, cols=('slateR', 'slateR2', 'slateR3'), gable_fill='cream')
    sp.raster(Rr)
    # the cupola with a gold bell on the ridge
    cx = 32
    sp.box(cx - 5, 18, zw + 8, cx + 5, 26, zw + 10, 'cream')
    sp.box(cx - 5, 18, zw + 8, cx - 3, 20, zw + 18, 'wood2')
    sp.box(cx + 3, 18, zw + 8, cx + 5, 20, zw + 18, 'wood2')
    sp.box(cx - 5, 24, zw + 8, cx - 3, 26, zw + 18, 'wood2')
    sp.box(cx + 3, 24, zw + 8, cx + 5, 26, zw + 18, 'wood2')
    for k in range(6):
        sp.box(cx - 6 + k // 2, 17 + k // 2, zw + 18 + k, cx + 6 - k // 2, 27 - k // 2, zw + 19 + k, 'slateR' if k % 2 else 'slateR2')
    sp.box(cx - 1, 22, zw + 20, cx + 1, 23, zw + 25, 'iron2')
    sp.box(cx - 1, 21, zw + 17, cx + 1, 23, zw + 19, 'dark', 'bell')
    sp.ell(cx, 22, zw + 14, 3.2, 3.2, 3.6, 'bell', 'bell')
    sp.disc(cx, 22, zw + 11, 4.0, 4.0, 'bell2', 'bell', 1)
    sp.box(cx, 22, zw + 10, cx + 1, 23, zw + 11, 'dark', 'bell')
    wins_k = wins
    glow3(sp, wins_k)
    chimney(sp, 48, 12, 5, 24)
    smoke_states(sp, [(50, 14, Z0 + 26)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # a bench under the windows, a chalkboard on a stand, a little garden, a fenced play yard
    sp.box(14, 36, Z0, 30, 39, Z0 + 3, 'wood3')
    sp.box(14, 36, Z0 + 3, 30, 37, Z0 + 7, 'wood2')
    sp.box(12, 36, Z0, 14, 39, Z0 + 6, 'wood2')
    sp.box(30, 36, Z0, 32, 39, Z0 + 6, 'wood2')
    sp.box(50, 44, Z0, 52, 46, Z0 + 16, 'wood2')
    sp.box(62, 44, Z0, 64, 46, Z0 + 16, 'wood2')
    sp.box(49, 44, Z0 + 6, 65, 46, Z0 + 16, 'board')
    sp.box(49, 43, Z0 + 5, 65, 45, Z0 + 6, 'wood2')
    for k in range(5):
        sp.box(52 + k * 2, 43, Z0 + 12 - (k % 3) * 2, 53 + k * 2, 44, Z0 + 13 - (k % 3) * 2, 'chalk')
    G = Raster()
    for y in range(50, 62):
        for x in range(8, 30):
            G.set(x, y, 2, col('soil2'))
    for y in range(52, 60, 2):
        for x in range(10, 28):
            if hf(x, y, 5) > .3:
                G.set(x, y, 3, col('green'))
                if hf(x, y, 6) > .7:
                    G.set(x, y, 4, col('petal'))
    sp.raster(G)
    sp.disc(66, 60, Z0, 5, 5, 'dirt', 'body', 1)
    sp.box(58, 62, Z0, 60, 64, Z0 + 10, 'wood2')
    sp.box(72, 62, Z0, 74, 64, Z0 + 10, 'wood2')
    sp.box(58, 62, Z0 + 9, 74, 64, Z0 + 10, 'wood')
    sp.box(65, 63, Z0 + 3, 67, 64, Z0 + 9, 'rope')
    sp.box(63, 62, Z0 + 3, 69, 65, Z0 + 4, 'wood3')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 44, 4, 76, h=7)
    fence_line(sp, 76, 44, 76, 76, h=7)
    ring = [0, 3, 5, 3, 0, -3, -5, -3]
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('bell', 8, 4, 'The small bell swings in the cupola.', lambda f: {'glowA': (0, 0, 0), 'bell': (ring[f % 8], 0, 0)}, True)
    sp.anim('hearth', 6, 4, 'The windows glow.', lambda f: {'glow' + 'ABACBC'[f % 6]: (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The school at work: the bell swings, the windows glow and the chimney smokes.',
            lambda f: dict({'glow' + 'ABACBCAB'[f % 8]: (0, 0, 0), 'bell': (ring[f % 8], 0, 0)}, **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'school', 1, ['The School: a cream hall with a slate roof, a swinging gold bell in a cupola, a chalkboard, bench and garden.'])


# ------------------------------------------------------------------ the counting house

def build_counting(t):
    sp = Spec('counting4x-t%d' % t, 'Counting house, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 91 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 20, 431 + t)
    x1 = 46 if t < 2 else 54
    zw = Z0 + 14
    W = Raster()
    brick_wall(W, 8, 10, Z0, x1, 34, zw, stone=('stone', 'stone2', 'stone3'))
    door_cut(W, 24, 33, Z0, 8, 12)
    sp.raster(W)
    wins = []
    for wx in (x1 - 20, x1 - 11):
        wins += [(x, 33, z) for (x, z) in window(sp, wx, 33, Z0 + 4, 7, 9)]
    # ledgers on a shelf and an open ledger seen through the window (two page poses)
    sp.box(x1 - 19, 32, Z0 + 4, x1 - 6, 33, Z0 + 5, 'wood2')
    for k in range(7):
        sp.box(x1 - 19 + k * 2, 32, Z0 + 5, x1 - 18 + k * 2, 33, Z0 + 8 + (k % 3), ('redC', 'blueC', 'greenR', 'wood3', 'yellowC')[k % 5] if 'redC' in PAL else 'wood3')
    sp.box(x1 - 16, 33, Z0 + 5, x1 - 10, 34, Z0 + 6, 'paper')
    for k in range(2):
        sp.box(x1 - 16 + k * 3, 33, Z0 + 6, x1 - 13 + k * 3, 34, Z0 + 8, 'paper', 'page%d' % k)
        sp.box(x1 - 15 + k * 3, 33, Z0 + 7, x1 - 14 + k * 3, 34, Z0 + 8, 'ink', 'page%d' % k)
    sp.mark_state('page0', 'page1')
    top = zw
    if t >= 3:
        U = Raster()
        brick_wall(U, 8, 10, zw, x1, 34, zw + 10, stone=('stone2', 'stone3', 'stone'))
        sp.raster(U)
        for wx in (16, 30, x1 - 12):
            wins += [(x, 33, z) for (x, z) in window(sp, wx, 33, zw + 2, 5, 6)]
        sp.disc(24, 34, zw + 6, 4, 1.2, 'cream', 'body', 1)
        sp.box(24, 34, zw + 4, 25, 35, zw + 6, 'dark')
        sp.box(24, 34, zw + 6, 26, 35, zw + 7, 'dark')
        top = zw + 10
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, top, pitch=1.0, overhang=2, cols=('greenR', 'greenR2', 'greenR3'), gable_fill='stone')
    sp.raster(Rr)
    glow3(sp, wins)
    chimney(sp, 12, 12, 5, 28 + (10 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 30 + (10 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # a pair of scales by the door, stacks of planks, coins (glints in two poses)
    sp.box(14, 38, Z0, 16, 40, Z0 + 14, 'iron2')
    sp.box(8, 38, Z0 + 14, 22, 40, Z0 + 15, 'iron2')
    sp.disc(9, 39, Z0 + 11, 3, 3, 'steel' if 'steel' in PAL else 'iron2', 'body', 1)
    sp.disc(21, 39, Z0 + 11, 3, 3, 'steel' if 'steel' in PAL else 'iron2', 'body', 1)
    sp.box(9, 39, Z0 + 12, 10, 40, Z0 + 14, 'rope')
    sp.box(21, 39, Z0 + 12, 22, 40, Z0 + 14, 'rope')
    sp.box(12, 38, Z0, 20, 42, Z0 + 3, 'wood2')
    n = {1: 2, 2: 4, 3: 5}[t]
    for k in range(n):
        px, py = 30 + (k % 3) * 14, 48 + (k // 3) * 12
        for j in range(4):
            sp.box(px, py, Z0 + j * 2, px + 12, py + 8, Z0 + j * 2 + 2, 'planks' if j % 2 else 'wood')
    for k in range(4):
        sp.disc(60 + k // 2 * 4, 44 + k % 2 * 3, Z0, 1.8, 1.8, 'coinG', 'body', 1 + k)
    for k in range(2):
        sp.box(58 + k * 5, 43, Z0 + 5, 59 + k * 5, 44, Z0 + 6, 'coinG2', 'coins%d' % k)
        sp.box(62 - k * 4, 46, Z0 + 4, 63 - k * 4, 47, Z0 + 5, 'coinG2', 'coins%d' % k)
    sp.mark_state('coins0', 'coins1')
    if t >= 2:
        sp.box(10, 54, Z0, 24, 62, Z0 + 8, 'wood2')
        sp.box(10, 54, Z0 + 8, 24, 62, Z0 + 10, 'wood')
        sp.box(12, 62, Z0 + 2, 22, 63, Z0 + 6, 'coinG')
        sp.box(15, 62, Z0 + 4, 19, 63, Z0 + 5, 'dark')
    if t >= 3:
        cart(sp, 54, 62, 16, 9, ('wood', 'planks', 'wood'))
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 44, 4, 76, h=7)
    fence_line(sp, 76, 44, 76, 76, h=7)
    base = {'glowA': (0, 0, 0), 'page0': (0, 0, 0), 'coins0': (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(base), True)
    sp.anim('ledger', 4, 1, 'A page turns in the window.', lambda f: {'glowA': (0, 0, 0), 'page%d' % ((f // 2) % 2): (0, 0, 0), 'coins0': (0, 0, 0)}, True)
    sp.anim('coins', 4, 3, 'The coins glint.', lambda f: {'glowA': (0, 0, 0), 'page0': (0, 0, 0), 'coins%d' % (f % 2): (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The clerks at work: pages turn, the windows glow, coins glint and the chimney smokes.',
            lambda f: dict({'glow' + 'ABAC'[f % 4]: (0, 0, 0), 'page%d' % ((f // 3) % 2): (0, 0, 0), 'coins%d' % (f % 2): (0, 0, 0)}, **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'counting', t, ['The Counting House: a stone office with a green roof, a ledger in the window, scales and planks to weigh.',
                                    'The Exchange: a longer hall, more plank stacks and a coin chest.',
                                    'The Treasury: an upper floor with a clock and a cart of planks.'])


# ------------------------------------------------------------------ the bridge (one cell)

def build_bridge():
    sp = Spec('bridge4x-t1', 'Bridge', 40)
    sp.box(0, 0, 0, 40, 40, 2, 'grass')
    R = Raster()
    for y in range(40):
        for x in range(40):
            r = hf(x, y, 1)
            if r < .12:
                R.set(x, y, 1, col('grass2'))
    for y in range(11, 29):
        for x in range(40):
            R.set(x, y, 0, col('deep'))
            R.set(x, y, 1, col('water'))
    sp.raster(R)
    for y in range(11, 29):
        for x in range(40):
            sp.box(x, y, 1, x + 1, y + 1, 2, 'water') if False else None
    # water at the surface (the grass is cut away in the river)
    W = Raster()
    for y in range(11, 29):
        for x in range(40):
            W.set(x, y, 2, col('water' if (x + y) % 5 else 'deep'))
    sp.raster(W)
    # stone abutments on each bank, a plank deck across the river, rails of posts on both sides, a lantern
    for (y0, y1) in ((7, 12), (28, 33)):
        sp.box(7, y0, 0, 33, y1, 4, 'stone')
        for z in range(0, 4):
            for x in range(7, 33, 3):
                sp.box(x, y0, z, x + 1, y1, z + 1, 'stone3') if (x + z) % 2 else None
    for k in range(10):
        sp.box(8, 4 + k * 3, 4, 32, 7 + k * 3, 6, 'planks' if k % 2 else 'wood', 'sway')
    for y in (4, 37):
        sp.box(8, y, 4, 32, y + 1, 5, 'wood2', 'sway')
    for y in (5, 15, 25, 35):
        for x in (8, 31):
            sp.box(x, y, 6, x + 1, y + 2, 15, 'wood2', 'sway')
    for x in (8, 31):
        sp.box(x, 4, 12, x + 1, 38, 14, 'wood', 'sway')
        sp.box(x, 4, 8, x + 1, 38, 9, 'wood', 'sway')
    sp.box(31, 35, 15, 32, 36, 21, 'iron2', 'sway')
    sp.box(30, 34, 21, 33, 37, 25, 'lantern', 'sway')
    sp.box(29, 33, 25, 34, 38, 26, 'dark', 'sway')
    # ripples drift under the deck in three poses
    for k in range(3):
        Rp = Raster()
        for j in range(5):
            x = (k * 9 + j * 11) % 40
            y = 14 + (j * 5 + k * 2) % 12
            for dx in range(3):
                Rp.set(x + dx, y, 3, col('ripple'))
        sp.raster(Rp, 'rip%d' % k)
    sp.mark_state('rip0', 'rip1', 'rip2')
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'rip0': (0, 0, 0)}, True)
    sp.anim('ripple', 6, 3, 'The water ripples under the deck.', lambda f: {'rip%d' % (f % 3): (0, 0, 0)}, True)
    sp.anim('sway', 6, 3, 'The planks give a little.', lambda f: {'rip0': (0, 0, 0), 'sway': (0, 0, [0, 0, -1, -1, 0, 0][f % 6])}, True)
    sp.anim('work', 6, 3, 'A walker crosses: the planks give and the water ripples.', lambda f: {'rip%d' % (f % 3): (0, 0, 0), 'sway': (0, 0, [0, 0, -1, -1, 0, 0][f % 6])}, True)
    return meta(sp, 'bridge', 1, ['The Bridge: a plank deck on stone abutments over a stretch of river, with rails and a lantern.'])
