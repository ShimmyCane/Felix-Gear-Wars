"""Hi-res drawings, batch 3 of the queue: the smithy, the forge, the charcoal kiln, the garden hall (herbs) and the apiary, three stages each.
Forty voxels to the cell, 80 across, +y lit.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, brick_wall, gable_roof, cone, grass_ground, tufts, smoke_states, smoke_frame, chimney)  # noqa: E402
from c4_hires_chain import board_wall, fence_line, barrel  # noqa: E402
from c4_hires_homes import glow_tags, window, door_cut  # noqa: E402
from c4_hires_works import cobbles  # noqa: E402

Z0 = 3
PAL.update({'slateR': '#4a4e5a', 'slateR2': '#3e424e', 'slateR3': '#585d6a', 'iron2': '#8a8f9a', 'ingot': '#b8bcc6', 'hot': '#ff6a2a', 'hot2': '#ffd27a', 'mound': '#5a4030', 'mound2': '#6b4a30', 'char': '#2a2624', 'skep': '#e0b050', 'skep2': '#c99a3c',
            'honey': '#f0b030', 'bee': '#2a2218', 'bee2': '#f4c542', 'veil': '#f6f1e0', 'herb': '#5fae48', 'herb2': '#8fc46a', 'lavender': '#9a7ac8', 'sage': '#7a9a6a', 'camomile': '#f6f1e0'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

B3_PROMPTS = {
    'smithy': {
        'original': 'A two-by-two smithy: stone walls, a dark roof, a glowing forge at the front, an anvil and a brick chimney, storybook folk style.',
        'expanded': ('A two-by-two smithy at forty voxels to the cell (80 across), three stages. Grey stone walls under a dark slate roof, the front open on a glowing forge hearth, '
                     'a bellows that pumps, an anvil on a stump with a hammer that rises and falls and sparks that fly, a quench barrel, tools hung on the wall and a wagon wheel being fitted. A brick chimney smokes.'),
        'tiers': ['Stage 1, the Smithy: the forge, anvil, bellows, quench barrel.',
                  'Stage 2, the Busy Smithy: a longer shed, a second anvil and a rack of finished tools.',
                  'Stage 3, the Toolworks: a loft with a hoist, a cart of tools and a grindstone.'],
        'moving': ['the hearth glows (glow)', 'the hammer falls and sparks fly (work)', 'the bellows pumps (bellows)']},
    'forge': {
        'original': 'Two ore and a charcoal make one bar of iron. A stone workshop with a brick furnace.',
        'expanded': ('A two-by-two forge at forty voxels to the cell (80 across), three stages. A stone workshop with a tall brick furnace on one side whose mouth glows, a bellows at the door, '
                     'a yard of stacked iron bars and heaps of ore and charcoal, a trough of water and a cart for the bars. A tall chimney smokes.'),
        'tiers': ['Stage 1, the Forge: one furnace, ore and charcoal heaps, a few bars.',
                  'Stage 2, the Great Furnace: a second furnace and a bigger stack of bars.',
                  'Stage 3, the Ironworks: a third furnace chimney, a loft and a cart of bars.'],
        'moving': ['the furnace glows (glow)', 'the bellows pumps (bellows)', 'the chimney smokes (smoke)']},
    'charcoal': {
        'original': 'Four logs slow-burned make one charcoal. A low mound of earth with a smoking stack, logs stacked round the edge.',
        'expanded': ('A two-by-two charcoal kiln at forty voxels to the cell (80 across), three stages. A domed mound of earth and turf on a cleared dark patch, a stack at the top that smokes, '
                     'glowing vents at the foot, logs stacked in neat piles round the edge, a rake and a pile of black charcoal sacks.'),
        'tiers': ['Stage 1, the Kiln: one mound, a few log piles.',
                  'Stage 2, the Twin Kilns: a second smaller mound and more logs.',
                  'Stage 3, the Burners\' Camp: a third mound, a burner\'s hut and a stack of sacks.'],
        'moving': ['the smoke rises (smoke)', 'the vents glow (glow)']},
    'herbs': {
        'original': 'Herbs for the apothecary, in four beds with a low border. The garden hall keeps the herbs dry in the winter.',
        'expanded': ('A two-by-two garden hall at forty voxels to the cell (80 across), three stages. Four beds of herbs and lavender inside a low wooden border, a bench with a basket, '
                     'and a small timber hall with drying racks hung with bundles of herbs. The herbs sway in the breeze.'),
        'tiers': ['Stage 1, the Herb Garden: four beds, a bench, a drying hut.',
                  'Stage 2, the Garden Hall: six beds and a larger hall with racks.',
                  'Stage 3, the Great Garden: eight beds and a bigger hall.'],
        'moving': ['the herbs sway (sway)']},
    'apiary': {
        'original': 'Hives of bees. Honey keeps well and is traded. Four straw skeps on a grass patch behind a low border.',
        'expanded': ('A two-by-two apiary at forty voxels to the cell (80 across), three stages. Straw skeps on wooden stands in a flowery meadow behind a low hurdle, a honey shed with jars, '
                     'and bees that circle the hives and fly between the flowers.'),
        'tiers': ['Stage 1, the Apiary: four skeps and a hurdle.',
                  'Stage 2, the Bee Meadow: six skeps and a honey shed.',
                  'Stage 3, the Great Apiary: eight skeps, a bigger shed with jars and a flower garden.'],
        'moving': ['the bees circle (bees)']},
}
DISPLAY = {'smithy': 'Smithy', 'forge': 'Forge', 'charcoal': 'Charcoal kiln', 'herbs': 'Garden hall', 'apiary': 'Apiary'}
TIER_NAMES = {'smithy': ['The Smithy', 'The Busy Smithy', 'The Toolworks'], 'forge': ['The Forge', 'The Great Furnace', 'The Ironworks'],
              'charcoal': ['The Kiln', 'The Twin Kilns', 'The Burners\' Camp'], 'herbs': ['The Herb Garden', 'The Garden Hall', 'The Great Garden'],
              'apiary': ['The Apiary', 'The Bee Meadow', 'The Great Apiary']}


def meta(sp, key, t, descs):
    P = B3_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][t - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


def cart(sp, x, y, w, d, cargo, seed=0):
    sp.box(x, y, Z0 + 3, x + w, y + d, Z0 + 4, 'planks')
    for (a, b, c_, e) in ((0, 0, w, 1), (0, d - 1, w, d), (0, 0, 1, d), (w - 1, 0, w, d)):
        sp.box(x + a, y + b, Z0 + 4, x + c_, y + e, Z0 + 7, 'wood2')
    for wx in (x + 3, x + w - 4):
        for wy in (y - 1.0, y + d + 0.0):
            sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
    for k, cc in enumerate(cargo):
        sp.box(x + 2 + k * 4, y + 2, Z0 + 4, x + 5 + k * 4, y + d - 2, Z0 + 4 + 5 + (k % 2) * 2, cc)


# ------------------------------------------------------------------ the smithy

def build_smithy(t):
    sp = Spec('smithy4x-t%d' % t, 'Smithy, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 41 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 22, 301 + t)
    x1 = 46 if t < 2 else 54
    zw = Z0 + 14
    W = Raster()
    brick_wall(W, 8, 10, Z0, x1, 34, zw, stone=('stone', 'stone2', 'stone3'))
    # the front is open on the hearth: cut a wide opening on the +y face
    for z in range(Z0 + 1, Z0 + 12):
        for x in range(14, 34):
            for y in range(32, 35):
                W.erase(x, y, z)
    sp.raster(W)
    sp.box(14, 32, Z0 + 11, 34, 34, Z0 + 14, 'beam2')
    sp.box(14, 32, Z0, 16, 34, Z0 + 12, 'beam2')
    sp.box(32, 32, Z0, 34, 34, Z0 + 12, 'beam2')
    top = zw
    if t >= 3:
        U = Raster()
        board_wall(U, 8, 12, zw, x1, 32, zw + 10, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=0, fill='wood')
        sp.raster(U)
        for z in range(zw + 3, zw + 8):
            for x in range(24, 32):
                sp.box(x, 31, z, x + 1, 33, z + 1, 'dark')
        sp.box(26, 33, zw + 8, 28, 40, zw + 9, 'wood2')
        sp.box(27, 38, zw + 2, 28, 40, zw + 8, 'rope')
        sp.box(26, 38, zw - 0, 29, 41, zw + 2, 'iron')
        top = zw + 10
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, top, pitch=1.0, overhang=2, cols=('slateR', 'slateR2', 'slateR3'), gable_fill='stone')
    sp.raster(Rr)
    chimney(sp, 12, 12, 5, 28 + (10 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 30 + (10 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the hearth inside: a brick hearth, coals, three glows
    sp.box(14, 22, Z0, 34, 32, Z0 + 6, 'brick')
    sp.box(16, 24, Z0 + 6, 32, 31, Z0 + 7, 'ember')
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('hot', 'glow3'), 'C': ('glow', 'glow2')}.items():
        for x in range(17, 31):
            for y in range(25, 31):
                sp.box(x, y, Z0 + 7, x + 1, y + 1, Z0 + 8 + ((x + y) % 3 == 0), c1 if (x + y) % 3 else c2, 'glow' + key)
    sp.mark_state('glowA', 'glowB', 'glowC')
    # the bellows on the hearth side: two poses
    for k in range(2):
        sp.box(36, 24, Z0 + 4, 40, 31 - k * 2, Z0 + 4 + 6 - k * 2, 'leather' if 'leather' in PAL else 'belt', 'bel%d' % k)
        sp.box(32, 28, Z0 + 5, 36, 29, Z0 + 6, 'iron', 'bel%d' % k)
    sp.mark_state('bel0', 'bel1')
    # the anvil on a stump in front; hammer up/down and sparks
    sp.disc(26, 44, Z0, 5, 4, 'wood2', 'body', 5)
    sp.box(22, 42, Z0 + 5, 31, 47, Z0 + 7, 'iron')
    sp.box(21, 43, Z0 + 7, 32, 46, Z0 + 9, 'iron2')
    sp.box(31, 44, Z0 + 8, 36, 45, Z0 + 9, 'iron2')
    for k, (dz, hx) in enumerate(((10, 24), (3, 25))):
        sp.box(hx, 43, Z0 + 9 + dz, hx + 5, 46, Z0 + 12 + dz, 'iron', 'ham%d' % k)
        sp.box(hx + 5, 44, Z0 + 10 + dz, hx + 12, 45, Z0 + 11 + dz, 'wood3', 'ham%d' % k)
    sp.mark_state('ham0', 'ham1')
    for k in range(3):
        for j in range(4):
            a = j * 1.6 + k * .9
            sp.box(int(26 + math.cos(a) * (3 + k * 2.2)), int(44 + math.sin(a) * (2 + k * 1.8)), Z0 + 10 + k * 2 + (j % 2), int(26 + math.cos(a) * (3 + k * 2.2)) + 1, int(44 + math.sin(a) * (2 + k * 1.8)) + 1, Z0 + 11 + k * 2 + (j % 2), 'hot2' if j % 2 else 'hot', 'spk%d' % k)
    sp.mark_state('spk0', 'spk1', 'spk2')
    # quench barrel, wall tools, wagon wheel
    barrel(sp, 44, 44, Z0, 6, 9, 'wood2') if False else None
    sp.disc(46, 46, Z0, 4.4, 4.4, 'wood2', 'body', 8)
    sp.disc(46, 46, Z0 + 8, 3.6, 3.6, 'water', 'body', 1)
    for k, h_ in enumerate((6, 8, 5, 7)):
        sp.box(10 + k * 3, 34, Z0 + 4, 11 + k * 3, 35, Z0 + 4 + h_, 'iron2')
        sp.box(10 + k * 3, 34, Z0 + 4 + h_, 12 + k * 3, 35, Z0 + 5 + h_, 'wood3')
    sp.disc(60, 58, Z0, 7, 7, 'wood2', 'body', 1)
    sp.disc(60, 58, Z0 + 1, 5, 5, 'dirt', 'body', 1)
    sp.disc(60, 58, Z0 + 1, 1.6, 1.6, 'iron', 'body', 2)
    for k in range(6):
        a = k * math.pi / 3
        sp.box(int(60 + math.cos(a) * 3), int(58 + math.sin(a) * 3), Z0 + 1, int(60 + math.cos(a) * 3) + 1, int(58 + math.sin(a) * 3) + 1, Z0 + 2, 'wood2')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 44, 4, 76, h=7)
    fence_line(sp, 76, 44, 76, 76, h=7)
    if t >= 2:
        sp.disc(54, 50, Z0, 4, 3.4, 'wood2', 'body', 5)
        sp.box(50, 48, Z0 + 5, 58, 52, Z0 + 7, 'iron')
        sp.box(36, 12, Z0, 52, 14, Z0 + 2, 'wood2')
        for k in range(5):
            sp.box(37 + k * 3, 12, Z0 + 2, 38 + k * 3, 14, Z0 + 8 + (k % 2) * 2, 'iron2')
    if t >= 3:
        cart(sp, 48, 58, 16, 9, ('iron2', 'iron', 'iron2'))
        sp.disc(68, 48, Z0, 5, 5, 'stone', 'body', 6)
        sp.disc(68, 48, Z0 + 6, 5.2, 5.2, 'stone3', 'body', 1)
    work = lambda f: dict({'glow' + 'ABCB'[f % 4]: (0, 0, 0)}, **{'ham%d' % (f % 2): (0, 0, 0), 'bel%d' % (f % 2): (0, 0, 0)}, **({'spk%d' % ((f // 2) % 3): (0, 0, 0)} if f % 2 else {}), **smoke_frame(f, 6, 'sm', 2, 3))
    sp.anim('idle', 1, 1, 'Stands still, the hearth banked.', lambda f: {'glowA': (0, 0, 0), 'bel0': (0, 0, 0), 'ham0': (0, 0, 0)}, True)
    sp.anim('glow', 6, 4, 'The hearth glows and breathes.', lambda f: {'glow' + 'ABCBAC'[f % 6]: (0, 0, 0), 'bel%d' % ((f // 3) % 2): (0, 0, 0), 'ham0': (0, 0, 0)}, True)
    sp.anim('bellows', 4, 3, 'The bellows pumps.', lambda f: {'glow' + 'AB'[f % 2]: (0, 0, 0), 'bel%d' % (f % 2): (0, 0, 0), 'ham0': (0, 0, 0)}, True)
    sp.anim('work', 8, 4, 'The smith at work: the hammer falls, sparks fly, the bellows pumps and the chimney smokes.', work, True)
    return meta(sp, 'smithy', t, ['The Smithy: a stone forge open on a glowing hearth, a bellows, an anvil and a hammer, a quench barrel.',
                                  'The Busy Smithy: a longer shed, a second anvil and a rack of tools.',
                                  'The Toolworks: a loft with a hoist, a cart of tools and a grindstone.'])


# ------------------------------------------------------------------ the forge

def build_forge(t):
    sp = Spec('forge4x-t%d' % t, 'Forge, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 4, 40, 76, 76, 51 + t)
    tufts(sp, lambda x, y: y < 38 or x < 3 or x > 77, 22, 311 + t)
    x1 = 50 if t < 2 else 58
    zw = Z0 + 14
    W = Raster()
    brick_wall(W, 8, 10, Z0, x1, 34, zw, stone=('stone', 'stone2', 'stone3'))
    door_cut(W, 38 if t < 2 else 46, 33, Z0, 8, 11)
    sp.raster(W)
    top = zw
    if t >= 3:
        U = Raster()
        board_wall(U, 8, 12, zw, x1, 32, zw + 9, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=0, fill='wood')
        sp.raster(U)
        top = zw + 9
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 34, top, pitch=1.0, overhang=2, cols=('darkRoof', 'roof2', 'darkRoof'), gable_fill='stone')
    sp.raster(Rr)
    # the furnace: a tall brick stack at the front with a glowing mouth
    def furnace(fx, tag_n):
        sp.box(fx, 34, Z0, fx + 14, 44, Z0 + 18, 'brick')
        for z in range(Z0 + 2, Z0 + 18, 4):
            sp.box(fx - 1, 33, z, fx + 15, 45, z + 1, 'stone3')
        sp.box(fx + 4, 43, Z0 + 4, fx + 10, 44, Z0 + 11, 'dark')
        chimney(sp, fx + 4, 36, 6, 34 + (9 if t >= 3 else 0))
        return (fx + 4, 43, Z0 + 4, fx + 10, 44, Z0 + 11)
    mouths = [furnace(10, 0)]
    if t >= 2:
        mouths.append(furnace(30, 1))
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('hot', 'glow3'), 'C': ('glow', 'glow2')}.items():
        for (x0, y, z0, x1m, y1m, z1m) in mouths:
            for x in range(x0, x1m):
                for z in range(z0, z1m):
                    sp.box(x, y, z, x + 1, y + 1, z + 1, c1 if (x + z) % 3 else c2, 'glow' + key)
    sp.mark_state('glowA', 'glowB', 'glowC')
    smoke_states(sp, [(16 + 0, 42, Z0 + 38 + (9 if t >= 3 else 0))] + ([(36, 42, Z0 + 38 + (9 if t >= 3 else 0))] if t >= 2 else []), ages=6, rise=2.8, drift=(1.0, 0.1), r0=1.6, grow=0.5)
    for k in range(2):
        sp.box(26 - (0 if t < 2 else 0), 46, Z0 + 3, 31, 52 - k * 2, Z0 + 9 - k * 2, 'belt', 'bel%d' % k)
    sp.mark_state('bel0', 'bel1')
    # heaps of ore and charcoal, stacked iron bars, a water trough, a cart
    for k in range(10):
        sp.ell(8 + (k % 5) * 3, 52 + (k // 5) * 3, Z0 + 1.6, 2.8, 2.6, 2.2, 'rock2' if 'rock2' in PAL else 'stone2')
    for k in range(10):
        sp.ell(8 + (k % 5) * 3, 62 + (k // 5) * 3, Z0 + 1.6, 2.8, 2.6, 2.0, 'char')
    nb = {1: 3, 2: 5, 3: 6}[t]
    for k in range(nb):
        for j in range(3 if k < 2 else 2):
            sp.box(34 + (k % 3) * 8, 54 + (k // 3) * 10, Z0 + j * 2, 41 + (k % 3) * 8, 58 + (k // 3) * 10, Z0 + j * 2 + 2, 'ingot' if (j + k) % 2 else 'iron2')
    sp.box(60, 56, Z0, 72, 60, Z0 + 3, 'wood2')
    sp.box(61, 57, Z0 + 1, 71, 59, Z0 + 3, 'water')
    if t >= 3:
        cart(sp, 56, 62, 16, 9, ('ingot', 'iron2', 'ingot'))
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=7)
    fence_line(sp, 4, 46, 4, 76, h=7)
    fence_line(sp, 76, 46, 76, 76, h=7)
    sm = lambda f: smoke_frame(f, 6, 'sm', 2, 3)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'glowA': (0, 0, 0), 'bel0': (0, 0, 0)}, True)
    sp.anim('glow', 6, 4, 'The furnace mouth glows and breathes.', lambda f: {'glow' + 'ABCBAC'[f % 6]: (0, 0, 0), 'bel0': (0, 0, 0)}, True)
    sp.anim('bellows', 4, 3, 'The bellows pumps.', lambda f: {'glowA': (0, 0, 0), 'bel%d' % (f % 2): (0, 0, 0)}, True)
    sp.anim('work', 8, 3, 'The forge at work: the furnace breathes, the bellows pumps and the chimney smokes.',
            lambda f: dict({'glow' + 'ABCBABCB'[f % 8]: (0, 0, 0), 'bel%d' % ((f // 2) % 2): (0, 0, 0)}, **sm(f)), True)
    return meta(sp, 'forge', t, ['The Forge: a stone workshop with a tall brick furnace, ore and charcoal heaps, a few iron bars.',
                                 'The Great Furnace: a second furnace and a bigger stack of bars.',
                                 'The Ironworks: a loft, taller chimneys and a cart of bars.'])


# ------------------------------------------------------------------ the charcoal kiln

def mound(sp, cx, cy, r, h, tag='body'):
    for k in range(int(h)):
        rr = r * math.sqrt(max(0.0, 1 - (k / float(h)) ** 2))
        sp.disc(cx, cy, Z0 + k, rr, rr * .95, 'mound' if (k % 2) else 'mound2', tag, 1)
    # turf stripes
    R = Raster()
    for k in range(1, int(h) - 1):
        rr = r * math.sqrt(max(0.0, 1 - (k / float(h)) ** 2))
        for a in range(0, 360, 14):
            if hf(a, k, 7) > .55:
                R.set(int(cx + math.cos(math.radians(a)) * rr), int(cy + math.sin(math.radians(a)) * rr * .95), Z0 + k, col('char'))
    sp.raster(R, tag)


def build_charcoal(t):
    sp = Spec('charcoal4x-t%d' % t, 'Charcoal kiln, tier %d' % t, 80)
    grass_ground(sp)
    # a dark cleared patch
    D = Raster()
    for y in range(6, 74):
        for x in range(6, 74):
            if math.hypot(x - 34, y - 34) < 30 + hf(x, y, 61) * 4:
                D.set(x, y, 2, col('dirt') if hf(x, y, 62) > .3 else col('mud'))
    sp.raster(D)
    tufts(sp, lambda x, y: math.hypot(x - 40, y - 40) > 38, 22, 321 + t)
    mound(sp, 34, 34, 20, 18)
    sp.box(33, 33, Z0 + 17, 36, 36, Z0 + 24, 'char')
    sp.box(32, 32, Z0 + 23, 37, 37, Z0 + 25, 'stone2')
    smoke_states(sp, [(34, 34, Z0 + 26)], ages=8, rise=2.6, drift=(1.0, 0.2), r0=1.8, grow=0.5, cols=['smoke3', 'smoke3', 'smoke2', 'smoke2', 'smoke', 'smoke', 'smoke', 'smoke'])
    sites = [(34, 34, 20)]
    if t >= 2:
        mound(sp, 62, 56, 12, 11)
        sp.box(61, 55, Z0 + 10, 63, 57, Z0 + 14, 'char')
        smoke_states(sp, [(62, 56, Z0 + 15)], ages=8, rise=2.4, drift=(0.8, 0.2), r0=1.4, grow=0.4, prefix='sn', cols=['smoke3', 'smoke3', 'smoke2', 'smoke2', 'smoke', 'smoke', 'smoke', 'smoke'])
    if t >= 3:
        mound(sp, 14, 60, 10, 9)
        sp.box(13, 59, Z0 + 8, 15, 61, Z0 + 12, 'char')
        # the burner's hut: a low turf-roofed hut
        sp.box(52, 10, Z0, 72, 24, Z0 + 9, 'wood2')
        for k in range(9):
            sp.box(51 + k // 2, 9 + k, Z0 + 9 + (4 - abs(k - 4)) // 1 if False else Z0 + 9, 73 - k // 2, 25 - 0, Z0 + 11 + (4 - abs(k - 4)), 'thatch') if False else None
        Rr = Raster()
        gable_roof(Rr, 52, 10, 72, 24, Z0 + 9, pitch=1.0, overhang=1, cols=('thatch', 'thatch2', 'thatch'), gable_fill='wood2')
        sp.raster(Rr)
        sp.box(60, 24, Z0, 64, 25, Z0 + 7, 'dark')
        for k in range(4):
            sp.box(52 + k * 5, 28, Z0, 56 + k * 5, 34, Z0 + 5, 'char')
            sp.box(52 + k * 5, 28, Z0 + 3, 56 + k * 5, 34, Z0 + 4, 'rope')
    # vents glow at the foot
    for key, (c1, c2) in {'A': ('glow3', 'glow'), 'B': ('hot', 'glow3'), 'C': ('glow', 'glow2')}.items():
        for k in range(6):
            a = k * math.pi / 3 + .3
            x, y = int(34 + math.cos(a) * 19), int(34 + math.sin(a) * 18)
            sp.box(x, y, Z0 + 1, x + 2, y + 2, Z0 + 3, c1 if k % 2 else c2, 'glow' + key)
    sp.mark_state('glowA', 'glowB', 'glowC')
    # logs stacked in piles round the edge, a rake
    def logs(x, y, w, rows, along_x=True):
        for r_ in range(rows):
            for k in range(w - r_):
                if along_x:
                    sp.ell(x + 2 + k * 4 + r_ * 2, y, Z0 + 1.6 + r_ * 3.2, 1.8, 6, 1.8, 'wood' if (k + r_) % 2 else 'wood2')
                else:
                    sp.ell(x, y + 2 + k * 4 + r_ * 2, Z0 + 1.6 + r_ * 3.2, 6, 1.8, 1.8, 'wood' if (k + r_) % 2 else 'wood2')
    logs(6, 66, 4, 3)
    logs(40, 70, 4, 2)
    if t >= 2:
        logs(68, 22, 4, 2, False)
    sp.box(6, 46, Z0, 7, 56, Z0 + 1, 'wood3')
    sp.box(5, 56, Z0, 10, 57, Z0 + 1, 'iron2')
    sp.anim('idle', 1, 1, 'Stands still, a thread of smoke.', lambda f: {'glowA': (0, 0, 0), 'sm0': (0, 0, 0)}, True)
    sp.anim('smoke', 8, 2, 'The smoke rises from the stack.', lambda f: dict({'glow' + 'AB'[f % 2]: (0, 0, 0)}, **smoke_frame(f, 8, 'sm', 3, 3), **(smoke_frame(f + 2, 8, 'sn', 3, 3) if t >= 2 else {})), True)
    sp.anim('work', 8, 2, 'The kiln at work: the vents glow and the smoke rises.', lambda f: dict({'glow' + 'ABCB'[f % 4]: (0, 0, 0)}, **smoke_frame(f, 8, 'sm', 3, 3), **(smoke_frame(f + 2, 8, 'sn', 3, 3) if t >= 2 else {})), True)
    return meta(sp, 'charcoal', t, ['The Kiln: a turf mound with a smoking stack, glowing vents and log piles.',
                                    'The Twin Kilns: a second, smaller mound and more logs.',
                                    'The Burners\' Camp: a third mound, a burner\'s hut and sacks of charcoal.'])


# ------------------------------------------------------------------ the garden hall (herbs)

def build_herbs(t):
    sp = Spec('herbs4x-t%d' % t, 'Garden hall, tier %d' % t, 80)
    grass_ground(sp)
    P = Raster()
    for y in range(6, 74):
        for x in range(6, 74):
            if hf(x // 2, y // 2, 71) > .6:
                P.set(x, y, 2, col('path2'))
    sp.raster(P)
    tufts(sp, lambda x, y: x < 3 or x > 77, 16, 331 + t)
    nbeds = {1: 4, 2: 6, 3: 8}[t]
    spots = [(8, 44), (30, 44), (8, 60), (30, 60), (54, 44), (54, 60), (8, 28), (30, 28)][:nbeds]
    if t == 3:
        spots = [(8, 44), (30, 44), (8, 60), (30, 60), (54, 44), (54, 60), (54, 28), (30, 28)]
    kinds = ['herb', 'lavender', 'sage', 'camomile', 'herb2', 'lavender', 'sage', 'herb']
    for i, (bx, by) in enumerate(spots):
        bw, bd = 19, 11
        sp.box(bx, by, Z0, bx + bw, by + 1, Z0 + 2, 'wood2')
        sp.box(bx, by + bd - 1, Z0, bx + bw, by + bd, Z0 + 2, 'wood2')
        sp.box(bx, by, Z0, bx + 1, by + bd, Z0 + 2, 'wood2')
        sp.box(bx + bw - 1, by, Z0, bx + bw, by + bd, Z0 + 2, 'wood2')
        R = Raster()
        for y in range(by + 1, by + bd - 1):
            for x in range(bx + 1, bx + bw - 1):
                R.set(x, y, 2, col('soil2'))
                R.set(x, y, 3, col('soil2'))
        sp.raster(R)
        k = kinds[i]
        for y in range(by + 2, by + bd - 2, 2):
            for x in range(bx + 2, bx + bw - 2):
                if hf(x, y, 5 + i) > .2:
                    h_ = 3 + int(hf(x, y, 9) * 4)
                    cc = col(k) if hf(x, y, 3) > .3 else col('herb2')
                    sp.box(x, y, Z0 + 2, x + 1, y + 1, Z0 + 2 + h_, k if hf(x, y, 3) > .3 else 'herb2', 'sway')
                    if hf(x, y, 4) > .6:
                        sp.box(x, y, Z0 + 2 + h_, x + 1, y + 1, Z0 + 3 + h_, 'camomile' if k == 'camomile' else ('lavender' if k == 'lavender' else 'petal'), 'sway')
    # the hall: a small timber hall with drying racks
    x1 = 46 if t < 2 else 54
    Wl = Raster()
    board_wall(Wl, 8, 10, Z0, x1, 26, Z0 + 12, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=2, fill='wood')
    door_cut(Wl, 24, 25, Z0, 8, 10)
    sp.raster(Wl)
    for z in range(Z0 + 5, Z0 + 10):
        for x in range(x1 - 14, x1 - 6):
            sp.box(x, 25, z, x + 1, 26, z + 1, 'dark')
    Rr = Raster()
    gable_roof(Rr, 8, 10, x1, 26, Z0 + 12, pitch=1.0, overhang=2, cols=('thatch', 'thatch2', 'thatch'), gable_fill='wood2')
    sp.raster(Rr)
    # drying racks along the front wall under the eave, hung with bundles
    sp.box(10, 28, Z0 + 6, x1 - 2, 29, Z0 + 7, 'wood2')
    for px in (10, x1 - 3):
        sp.box(px, 28, Z0, px + 1, 29, Z0 + 7, 'wood2')
    for k in range((x1 - 14) // 4):
        sp.box(12 + k * 4, 28, Z0 + 1, 14 + k * 4, 29, Z0 + 6, ('lavender', 'herb', 'sage', 'herb2')[k % 4], 'sway')
    # bench and basket
    sp.box(x1 + 4 if t < 3 else 60, 14 if t < 3 else 32, Z0, (x1 + 14) if t < 3 else 70, 18 if t < 3 else 36, Z0 + 4, 'wood3')
    sp.box((x1 + 5) if t < 3 else 61, 15 if t < 3 else 33, Z0 + 4, (x1 + 9) if t < 3 else 65, 18 if t < 3 else 36, Z0 + 7, 'straw')
    if t >= 3:
        # a glasshouse at the back right: a timber frame, glass panes and tubs of herbs inside
        G = Raster()
        for z in range(Z0, Z0 + 14):
            for y in range(6, 26):
                for x in range(58, 76):
                    edge = (x in (58, 75)) + (y in (6, 25)) + (z in (Z0, Z0 + 13))
                    if edge >= 2:
                        G.set(x, y, z, col('wood2'))
                    elif (x in (58, 75) or y in (6, 25) or z == Z0 + 13) and (x + y + z) % 2:
                        G.set(x, y, z, col('glass'))
        sp.raster(G)
        for k in range(5):
            sp.box(61 + k * 3, 12, Z0 + 1, 63 + k * 3, 20, Z0 + 4 + (k % 3), 'herb' if k % 2 else 'lavender', 'sway')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46), h=6)
    fence_line(sp, 4, 30, 4, 76, h=6)
    fence_line(sp, 76, 30, 76, 76, h=6)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.anim('sway', 8, 3, 'The herbs sway in the breeze.', lambda f: {'sway': (WAVE[f % 8], 0, 0)}, True)
    sp.anim('work', 8, 3, 'The garden at work: the herbs sway.', lambda f: {'sway': (WAVE[f % 8], 0, 0)}, True)
    return meta(sp, 'herbs', t, ['The Herb Garden: four beds, a drying hut with bundles, a bench and a basket.',
                                 'The Garden Hall: six beds and a larger hall with racks.',
                                 'The Great Garden: eight beds and a larger hall.'])


# ------------------------------------------------------------------ the apiary

def skep(sp, cx, cy, tag='body'):
    sp.box(cx - 4, cy - 4, Z0, cx + 4, cy + 4, Z0 + 3, 'wood2')
    for k in range(7):
        rr = 4.2 * math.sqrt(max(0.0, 1 - (k / 7.0) ** 2)) + 0.4
        sp.disc(cx, cy, Z0 + 3 + k, rr, rr, 'skep' if k % 2 else 'skep2', tag, 1)
    sp.box(cx - 1, cy + 3, Z0 + 3, cx + 1, cy + 5, Z0 + 5, 'dark', tag)


def build_apiary(t):
    sp = Spec('apiary4x-t%d' % t, 'Apiary, tier %d' % t, 80)
    grass_ground(sp)
    F = Raster()
    for y in range(4, 76):
        for x in range(4, 76):
            r = hf(x, y, 81)
            if r < .12:
                F.set(x, y, 2, col('grass3'))
            if r > .96:
                F.set(x, y, 3, col(('petal', 'petal2', 'lavender', 'camomile')[int(hf(x, y, 82) * 4) % 4]))
    sp.raster(F)
    n = {1: 4, 2: 6, 3: 8}[t]
    spots = [(20, 50), (40, 50), (20, 30), (40, 30), (60, 50), (60, 30), (20, 66), (40, 66)][:n]
    if t == 3:
        spots = [(16, 50), (34, 50), (52, 50), (16, 32), (34, 32), (52, 32), (16, 66), (34, 66)]
    for (hx, hy) in spots:
        skep(sp, hx, hy)
    # a low hurdle along the back and sides
    fence_line(sp, 4, 76, 76, 76, h=6)
    fence_line(sp, 4, 20, 4, 76, h=6)
    fence_line(sp, 76, 20, 76, 76, h=6)
    fence_line(sp, 4, 20, 76, 20, gap=(34, 46), h=6)
    if t >= 2:
        # the honey shed
        x0, x1 = (50, 74) if t == 2 else (46, 74)
        Wl = Raster()
        board_wall(Wl, x0, 6, Z0, x1, 18, Z0 + 10, boards=('wood', 'wood3', 'wood2'), batten='wood2', foot=1, fill='wood')
        door_cut(Wl, (x0 + x1) // 2, 17, Z0, 6, 8)
        sp.raster(Wl)
        Rr = Raster()
        gable_roof(Rr, x0, 6, x1, 18, Z0 + 10, pitch=1.0, overhang=2, cols=('thatch', 'thatch2', 'thatch'), gable_fill='wood2')
        sp.raster(Rr)
        sp.box(x0 + 2, 19, Z0, x1 - 2, 22, Z0 + 3, 'wood3')
        for k in range(3 + (t - 2) * 2):
            sp.box(x0 + 3 + k * 4, 19, Z0 + 3, x0 + 5 + k * 4, 21, Z0 + 6, 'honey')
    # bees: four poses each of a few specks circling each hive
    for k in range(4):
        for i, (hx, hy) in enumerate(spots):
            for j in range(3):
                a = (k * 90 + j * 120 + i * 40) * math.pi / 180
                rr = 7 + j * 2
                bx, by, bz = int(hx + math.cos(a) * rr), int(hy + math.sin(a) * rr), Z0 + 8 + j * 2 + int(2 * math.sin(a * 2))
                sp.box(bx, by, bz, bx + 1, by + 1, bz + 1, 'bee', 'bees%d' % k)
                sp.box(bx, by + 1, bz, bx + 1, by + 2, bz + 1, 'bee2', 'bees%d' % k)
    sp.mark_state('bees0', 'bees1', 'bees2', 'bees3')
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'bees0': (0, 0, 0)}, True)
    sp.anim('bees', 8, 6, 'The bees circle the hives.', lambda f: {'bees%d' % (f % 4): (0, 0, 0)}, True)
    sp.anim('work', 8, 6, 'The apiary at work: the bees circle the hives.', lambda f: {'bees%d' % (f % 4): (0, 0, 0)}, True)
    return meta(sp, 'apiary', t, ['The Apiary: four straw skeps in a flowery meadow behind a low hurdle.',
                                  'The Bee Meadow: six skeps and a honey shed with jars.',
                                  'The Great Apiary: eight skeps and a bigger shed with more jars.'])
