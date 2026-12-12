"""Hi-res drawings for the homes: the hut (1 x 1 cells, one tier), the shack (1 x 2 cells, one tier), the cottage and the manor (2 x 2 cells,
three tiers each: the same footprint, and each tier adds rooms so the house holds more people).
Forty voxels to the cell. The +y face is the lit one. A hut is 40 across; the shack is 40 wide and 80 long (x narrow, y long).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, lerp, solid_round, brick_wall, gable_roof, cone,  # noqa: E402
                          tufts, smoke_states, smoke_frame, chimney)
from c4_hires_chain import board_wall, fence_line, timber_floor, barrel  # noqa: E402

Z0 = 3
PAL.update({'greywood': '#8a7a68', 'greywood2': '#756656', 'greywood3': '#9a8a76', 'veg': '#5fae48', 'cabbage': '#9acb6a', 'hedge': '#3f7a3a', 'hedge2': '#4f8f45',
            'lamp': '#ffd27a', 'lampB': '#ffb347', 'dogc': '#a07452', 'dogc2': '#c49a6c', 'hen': '#f1e4cc', 'henR': '#c8323a', 'pot': '#b9643a',
            'blueC': '#4f78b8', 'redC': '#c8323a', 'yellowC': '#f4c542', 'shutter': '#3f7a5a'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

HOME_PROMPTS = {
    'house': {
        'original': 'A small storybook hut, one room, cream plaster walls, a steep red tile roof, a dark wooden door and one round glass window, warm afternoon light, hand-painted folk style, seen from a three-quarter view.',
        'expanded': ('A hut on one cell at forty voxels to the cell (40 across), one tier. Cream plaster walls on a stone footing, a steep red tiled gable roof with an '
                     'overhang, a small stone chimney, an arched plank door with a stone step and a round glass window that glows when the hearth is lit. '
                     'A yard with a low post-and-rail fence and gate, two rows of vegetables, a water butt by the door, a washing line with blue, red and '
                     'yellow cloth, and a hen pecking at the fence.'),
        'moving': ['the hearth glows in the window (hearth)', 'chimney smoke (smoke)', 'the washing sways (wash)', 'the hen pecks (hen)']},
    'shack': {
        'original': 'A weathered wooden shack, one room, grey-brown planks, a dark sloping roof, a dark doorway and a stove pipe, folk storybook style.',
        'expanded': ('A shack on a one-by-two footprint at forty voxels to the cell (40 wide, 80 long), one tier. Weathered grey-brown upright planks on a stone footing, '
                     'a dark lean-to roof sloping to the front, a dark doorway with a plank door, a window with a shutter, a stove pipe that smokes. Firewood is '
                     'stacked against the side wall, a chopping block with an axe stands in the yard, a dog sleeps by the step, and a few posts and rails make the yard.'),
        'moving': ['the stove pipe smokes (smoke)', 'the window glows (hearth)', 'the dog breathes in its sleep (dog)']},
    'cottage': {
        'original': 'A two-by-two cottage with cream walls, a deep red roof, a brick chimney, a central dark door and glass windows, folk storybook style.',
        'expanded': ('A two-by-two cottage at forty voxels to the cell (80 across), three tiers. Cream plaster on a stone footing under a deep red gable roof, a brick '
                     'chimney, a central arched door and glass windows with shutters and window boxes, bread cooling on a sill. A second room is built on, '
                     'a garden with vegetable rows and a washing line fills the yard in front, a fence with a gate closes it, and a woodshed with a log pile stands at the back.'),
        'tiers': ['Tier 1, the Two-Room Cottage: two rooms round a small yard, a garden, a fence and gate, a woodshed.',
                  'Tier 2, the Loft Cottage: a loft under the roof with two dormers, a third room at the left with its own chimney, more garden and washing.',
                  'Tier 3, the Family House: a full timber-framed upper floor, a porch with a bench, a second chimney, a beehive and an apple tree.'],
        'moving': ['smoke from the chimneys (smoke)', 'the washing sways (wash)', 'the gate swings (gate)', 'the windows glow (hearth)', 'all together (work)']},
    'manor': {
        'original': 'A two-by-two manor, stone ground floor, cream upper storey with tall glass windows, a red roof and a small corner tower, storybook folk style.',
        'expanded': ('A two-by-two manor at forty voxels to the cell (80 across), three tiers. A stone ground floor with an arched door, a cream upper storey with tall '
                     'glass windows and dark timber, a red tiled roof, chimneys, and a corner tower with a pyramid roof and a flag. A walled courtyard in front with a '
                     'gate, clipped hedges and flower beds. At dusk the windows light up one by one.'),
        'tiers': ['Tier 1, the Small Manor: the main house, a corner tower, a walled courtyard with a gate and hedges.',
                  'Tier 2, the Manor House: a wing on the right round the courtyard, a second chimney, a fountain in the courtyard.',
                  'Tier 3, the Great Manor: a third floor on the middle, a second tower, a balcony, formal hedges, a loaded cart at the gate.'],
        'moving': ['the windows light at dusk (windows)', 'the flag flutters (flag)', 'the gate opens (gate)', 'the fountain plays (fountain)', 'all together (work)']},
}
DISPLAY = {'house': 'Hut', 'shack': 'Shack', 'cottage': 'Cottage', 'manor': 'Manor'}
TIER_NAMES = {'cottage': ['The Two-Room Cottage', 'The Loft Cottage', 'The Family House'], 'manor': ['The Small Manor', 'The Manor House', 'The Great Manor']}


def meta(sp, key, tier, descs, adds=None):
    P = HOME_PROMPTS[key]
    if 'tiers' in P:
        sp.meta = {'description': descs[tier - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][tier - 1], 'tier': tier, 'adds': P['tiers'][:tier]}
    else:
        sp.meta = {'description': descs[0], 'prompt_original': P['original'], 'prompt': P['expanded'], 'tier': 0, 'adds': []}
    return sp


def ground(sp, w, h):
    sp.box(0, 0, 0, w, h, 2, 'grass')
    R = Raster()
    for y in range(h):
        for x in range(w):
            r = hf(x, y, 1)
            if r < .10:
                R.set(x, y, 1, col('grass2'))
            elif r < .17:
                R.set(x, y, 1, col('grass3'))
    sp.raster(R)


def plaster_wall(R, x0, y0, z0, x1, y1, z1, plaster='cream', foot=3, posts=True):
    """Plaster on a stone footing, with a post at each corner."""
    for z in range(z0, z1):
        for y in range(y0, y1):
            for x in range(x0, x1):
                on_x, on_y = x in (x0, x1 - 1), y in (y0, y1 - 1)
                if not (on_x or on_y):
                    R.set(x, y, z, col(plaster))
                    continue
                corner = on_x and on_y
                if z - z0 < foot:
                    c = col('stone2') if hf(x // 3, y // 3, z) > .4 else col('plinth')
                elif corner and posts:
                    c = col('beam2')
                else:
                    c = col(plaster) if hf(x, y, z) > .08 else col('stone3')
                R.set(x, y, z, c)


def door_cut(R, cx, y, z0, w, h, plank=('door', 'wood2')):
    """An arched plank door on a +y face at x = cx (centre), w wide, h tall, with a stone step."""
    for z in range(z0, z0 + h):
        for x in range(cx - w // 2, cx + w // 2):
            top = z - z0
            lim = w / 2.0 if top < h - 4 else w / 2.0 - ((top - (h - 5)) ** 2) * .3
            if abs(x + .5 - cx) < lim:
                R.set(x, y, z, col(plank[0]) if (x - cx) % 3 else col(plank[1]))
    for z in range(z0, z0 + h + 1):
        for x in (cx - w // 2 - 1, cx + w // 2):
            R.set(x, y, z, col('stone3'))
    for x in range(cx - w // 2 - 1, cx + w // 2 + 1):
        R.set(x, y, z0 + h, col('stone3'))
        R.set(x, y + 1, z0, col('plinth'))
        R.set(x, y + 1, z0 + 1, col('stone3')) if abs(x - cx) < w // 2 else None


def window(sp, x, y, z, w, h, tags=None, shutters=False, glass='glass'):
    """A framed window on a +y face. Returns the pane voxel list so a glow can be drawn over it."""
    panes = []
    for zz in range(z, z + h):
        for xx in range(x, x + w):
            edge = xx in (x, x + w - 1) or zz in (z, z + h - 1)
            mid = (w >= 5 and xx == x + w // 2) or (h >= 6 and zz == z + h // 2)
            if edge or mid:
                sp.box(xx, y, zz, xx + 1, y + 1, zz + 1, 'wood2')
            else:
                sp.box(xx, y, zz, xx + 1, y + 1, zz + 1, glass)
                panes.append((xx, zz))
    if shutters:
        for zz in range(z, z + h):
            sp.box(x - 2, y, zz, x, y + 1, zz + 1, 'shutter')
            sp.box(x + w, y, zz, x + w + 2, y + 1, zz + 1, 'shutter')
    return panes


def glow_tags(sp, windows, prefix='glow'):
    """Three warm looks as state tags for a list of window panes [(x, y, z)]."""
    levels = {'A': ('glow', 'glow2'), 'B': ('glow3', 'glow'), 'C': ('glow2', 'glow')}
    for key, (c1, c2) in levels.items():
        for (x, y, z) in windows:
            sp.box(x, y, z, x + 1, y + 1, z + 1, c1 if (x + z) % 3 else c2, prefix + key)
    sp.mark_state(prefix + 'A', prefix + 'B', prefix + 'C')


def washing_line(sp, x0, x1, y, z=Z0, tag='wash'):
    for px in (x0, x1):
        sp.box(px, y, z, px + 1, y + 1, z + 14, 'wood2')
    sp.box(x0, y, z + 12, x1 + 1, y + 1, z + 13, 'rope')
    cols = ['blueC', 'redC', 'yellowC', 'cream', 'blueC']
    n = max(1, (x1 - x0) // 6)
    for k in range(n):
        xa = x0 + 3 + k * ((x1 - x0 - 4) // n)
        sp.box(xa, y, z + 6, xa + 4, y + 1, z + 12, cols[k % 5], tag)


def veg_rows(sp, x0, y0, x1, y1, seed=1):
    R = Raster()
    for y in range(y0, y1):
        for x in range(x0, x1):
            R.set(x, y, 2, col('soil2'))
    for y in range(y0 + 1, y1 - 1, 3):
        for x in range(x0 + 1, x1 - 1):
            R.set(x, y, 2, col('soil3'))
            if hf(x, y, seed) > .25:
                R.set(x, y, 3, col('veg') if (x // 2) % 2 else col('cabbage'))
                if hf(x, y, seed + 1) > .6:
                    R.set(x, y, 4, col('veg'))
    sp.raster(R)


def hen(sp, x, y, tag='hen'):
    sp.ell(x, y, Z0 + 2.4, 2.2, 3.0, 2.0, 'hen', tag)
    sp.ell(x, y + 3, Z0 + 4.4, 1.4, 1.4, 1.6, 'hen', tag)
    sp.box(int(x), int(y + 4), Z0 + 4, int(x) + 1, int(y + 5), Z0 + 5, 'beak', tag)
    sp.box(int(x), int(y + 2), Z0 + 5, int(x) + 1, int(y + 4), Z0 + 6, 'henR', tag)
    sp.box(int(x), int(y - 3), Z0 + 3, int(x) + 1, int(y - 1), Z0 + 6, 'hen', tag)


def hip_tower_roof(sp, x0, y0, x1, y1, z0, cols=('roof', 'roof2', 'roof3')):
    """A pyramid roof on a square tower."""
    R = Raster()
    k = 0
    while x0 + k < x1 - k and y0 + k < y1 - k:
        for y in range(y0 + k, y1 - k):
            for x in range(x0 + k, x1 - k):
                R.set(x, y, z0 + k, col(cols[int(hf(x // 3, y // 3, k) * 3) % 3]) if (x in (x0 + k, x1 - k - 1) or y in (y0 + k, y1 - k - 1)) else col('darkRoof'))
        k += 1
    sp.raster(R)
    return z0 + k


# ------------------------------------------------------------------ the hut

def build_hut():
    sp = Spec('house4x', 'Hut', 40)
    ground(sp, 40, 40)
    tufts(sp, lambda x, y: x < 38 and y < 38 and (x < 6 or x > 34 or y < 4 or y > 36), 20, 61)
    hx0, hx1, hy0, hy1 = 8, 30, 6, 26
    zw = Z0 + 11
    W = Raster()
    plaster_wall(W, hx0, hy0, Z0, hx1, hy1, zw)
    door_cut(W, 22, hy1 - 1, Z0, 6, 9)
    sp.raster(W)
    # the round window and its glow
    cx_, cz_ = 13, Z0 + 6
    panes = []
    for z in range(cz_ - 3, cz_ + 4):
        for x in range(cx_ - 3, cx_ + 4):
            d = math.hypot(x + .5 - cx_, z + .5 - cz_)
            if d <= 3.4:
                if d > 2.3:
                    sp.box(x, hy1 - 1, z, x + 1, hy1, z + 1, 'wood2')
                else:
                    sp.box(x, hy1 - 1, z, x + 1, hy1, z + 1, 'glass')
                    panes.append((x, hy1 - 1, z))
    glow_tags(sp, panes)
    Rr = Raster()
    gable_roof(Rr, hx0, hy0, hx1, hy1, zw, pitch=1.2, overhang=2, gable_fill='cream')
    sp.raster(Rr)
    chimney(sp, 24, 8, 4, 18)
    smoke_states(sp, [(26, 10, Z0 + 20)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the yard
    fence_line(sp, 2, 36, 38, 36, gap=(16, 26), h=7)
    fence_line(sp, 2, 24, 2, 36, h=7)
    fence_line(sp, 36, 24, 36, 36, h=7)
    veg_rows(sp, 4, 27, 14, 34, 3)
    barrel(sp, 31, 22, Z0, 'body', 2.8, 7)
    sp.box(17, hy1, Z0, 27, hy1 + 1, Z0 + 1, 'plinth')
    for px in (33, 33):
        pass
    sp.box(33, 8, Z0, 34, 9, Z0 + 14, 'wood2')
    sp.box(33, 24, Z0, 34, 25, Z0 + 14, 'wood2')
    sp.box(33, 8, Z0 + 12, 34, 25, Z0 + 13, 'rope')
    for k, cc in enumerate(('blueC', 'redC', 'yellowC')):
        sp.box(33, 10 + k * 5, Z0 + 6, 34, 14 + k * 5, Z0 + 12, cc, 'wash')
    hen(sp, 22, 31)
    sp.anim('idle', 1, 1, 'Stands still: the hearth glows a little.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('hearth', 6, 4, 'The round window flickers as if a fire is lit inside, three warm looks.', lambda f: {'glow' + 'ABACBC'[f % 6]: (0, 0, 0)}, True)
    sp.anim('smoke', 8, 5, 'Smoke rises from the chimney in small puffs.', lambda f: dict({'glowA': (0, 0, 0)}, **smoke_frame(f, 6, 'sm', 2, 3)), True)
    sp.anim('wash', 8, 5, 'The washing sways on the line and the hen pecks.', lambda f: {'glowA': (0, 0, 0), 'wash': (0, WAVE[f % 8], 0), 'hen': (0, 0, [0, -1, 0, -1, 0, 0, -1, 0][f % 8])}, True)
    sp.anim('work', 8, 5, 'A home in the evening: the hearth flickers, the chimney smokes, the washing sways.',
            lambda f: dict({'glow' + 'ABACBCAB'[f % 8]: (0, 0, 0)}, wash=(0, WAVE[f % 8], 0), hen=(0, 0, [0, -1, 0, -1, 0, 0, -1, 0][f % 8]), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'house', 0, ['The hut: one room, cream plaster, a steep red roof, a yard with a garden, a washing line and a hen.'])


# ------------------------------------------------------------------ the shack (40 wide, 80 long)

def build_shack():
    sp = Spec('shack4x', 'Shack', 80)
    ground(sp, 40, 80)
    tufts(sp, lambda x, y: x < 38 and (x < 4 or y > 60 or x > 36), 24, 71)
    x0, x1, y0, y1 = 6, 30, 8, 46
    zw = Z0 + 11
    W = Raster()
    board_wall(W, x0, y0, Z0, x1, y1, zw, boards=('greywood', 'greywood2', 'greywood3'), batten='greywood2', fill='greywood')
    door_cut(W, 14, y1 - 1, Z0, 7, 9, plank=('wood2', 'dark'))
    sp.raster(W)
    # the lean-to roof: high at the back (x0), low at the front (x1)
    Rr = Raster()
    for k in range(9):
        xe = x1 + 3 - int(round(k * 2.2))
        if xe <= x0 - 1:
            break
        for y in range(y0 - 2, y1 + 2):
            for x in range(x0 - 1, xe):
                edge = x >= xe - 3
                Rr.set(x, y, zw + k, col(('darkRoof', 'slate', 'iron')[int(hf(y // 3, k, 2) * 3)]) if edge else col('darkRoof'))
    sp.raster(Rr)
    # the shuttered window on the long side, and a glowing pane
    panes = []
    wy = 22
    for z in range(Z0 + 5, Z0 + 10):
        for y in range(wy, wy + 7):
            edge = y in (wy, wy + 6) or z in (Z0 + 5, Z0 + 9)
            if edge:
                sp.box(x1 - 1, y, z, x1, y + 1, z + 1, 'wood2')
            else:
                sp.box(x1 - 1, y, z, x1, y + 1, z + 1, 'glass')
                panes.append((x1 - 1, y, z))
    for z in range(Z0 + 5, Z0 + 10):
        sp.box(x1 - 1, wy - 2, z, x1, wy, z + 1, 'greywood2')
    glow_tags(sp, panes)
    # the stove pipe
    sp.box(10, 14, Z0 + 12, 12, 16, Z0 + 26, 'iron')
    sp.box(9, 13, Z0 + 26, 13, 17, Z0 + 27, 'dark')
    smoke_states(sp, [(11, 15, Z0 + 28)], ages=6, rise=2.8, drift=(1.0, 0.3), r0=1.8, grow=0.5)
    # firewood stacked against the side wall: log ends on the +x face
    Lw = Raster()
    for z in range(Z0, Z0 + 8):
        for y in range(28, 44):
            for x in range(x1, x1 + 5):
                ring = ((y * 3 + z * 5) % 6 < 2)
                Lw.set(x, y, z, col('wood3') if ring and x == x1 + 4 else col('bark') if (y + z) % 3 else col('trunk'))
    sp.raster(Lw)
    # a chopping block with an axe, a fence, the step and a dog asleep
    sp.disc(20, 56, Z0, 4.2, 4.2, 'trunk', 'body', 5)
    sp.disc(20, 56, Z0 + 5, 3.6, 3.6, 'wood3', 'body', 1)
    sp.box(19, 56, Z0 + 5, 21, 57, Z0 + 12, 'handle')
    sp.box(21, 56, Z0 + 9, 25, 57, Z0 + 12, 'steel')
    sp.box(10, y1, Z0, 20, y1 + 3, Z0 + 1, 'plinth')
    sp.box(10, y1, Z0 + 1, 20, y1 + 1, Z0 + 2, 'stone3')
    sp.ell(10, 58, Z0 + 2, 5, 3.4, 2.4, 'dogc', 'dog')
    sp.ell(6, 58.5, Z0 + 2.4, 2.4, 2.2, 2.2, 'dogc2', 'dog')
    sp.box(4, 56, Z0 + 3, 6, 58, Z0 + 5, 'dogc', 'dog')
    sp.box(14, 57, Z0, 17, 59, Z0 + 2, 'dogc', 'dog')
    fence_line(sp, 2, 76, 38, 76, gap=(14, 24), h=7)
    fence_line(sp, 2, 60, 2, 76, h=7)
    fence_line(sp, 36, 60, 36, 76, h=7)
    sp.anim('idle', 1, 1, 'Stands still: the stove is lit.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('hearth', 6, 4, 'The window flickers with the stove fire.', lambda f: {'glow' + 'ABACBC'[f % 6]: (0, 0, 0)}, True)
    sp.anim('smoke', 8, 5, 'Smoke rises from the stove pipe.', lambda f: dict({'glowA': (0, 0, 0)}, **smoke_frame(f, 6, 'sm', 2, 3)), True)
    sp.anim('dog', 6, 2, 'The dog breathes in its sleep.', lambda f: {'glowA': (0, 0, 0), 'dog': (0, 0, [0, 0, 1, 1, 1, 0][f])}, True)
    sp.anim('work', 8, 5, 'A home in the evening: the stove glows, smoke rises, the dog breathes.',
            lambda f: dict({'glow' + 'ABACBCAB'[f % 8]: (0, 0, 0)}, dog=(0, 0, [0, 0, 1, 1, 1, 0, 0, 0][f % 8]), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'shack', 0, ['The shack: weathered planks, a lean-to roof, a stove pipe, firewood, a chopping block and a sleeping dog.'])


# ------------------------------------------------------------------ the cottage

def build_cottage(t):
    sp = Spec('cottage4x-t%d' % t, 'Cottage, tier %d' % t)
    ground(sp, 80, 80)
    tufts(sp, lambda x, y: y > 60 or x < 4 or x > 76, 40, 80 + t)
    mx0, mx1, my0, my1 = 8, 50, 10, 38
    zw = Z0 + 12
    W = Raster()
    plaster_wall(W, mx0, my0, Z0, mx1, my1, zw)
    door_cut(W, 29, my1 - 1, Z0, 8, 11)
    sp.raster(W)
    wins = []
    for wx in (12, 40):
        wins += [(x, my1 - 1, z) for (x, z) in window(sp, wx, my1 - 1, Z0 + 5, 6, 6, shutters=True)]
    sp.box(11, my1, Z0 + 4, 20, my1 + 2, Z0 + 5, 'wood2')
    for k in range(4):
        sp.ell(13 + k * 2.2, my1 + 0.8, Z0 + 5.6, 1.4, 1.2, 1.0, 'bread')
    z_roof = zw
    if t >= 3:
        U = Raster()
        timber_floor(U, mx0, my0, mx1, my1, zw, 11, 10)
        sp.raster(U)
        for wx in (13, 29, 41):
            wins += [(x, my1, z) for (x, z) in window(sp, wx, my1, zw + 3, 5, 6, shutters=True)]
        z_roof = zw + 11
    # the second room: a wing on the right, a little lower
    wx0, wx1, wy0, wy1 = 50, 68, 14, 42
    Wg = Raster()
    plaster_wall(Wg, wx0, wy0, Z0, wx1, wy1, Z0 + 10)
    door_cut(Wg, 60, wy1 - 1, Z0, 6, 8, plank=('wood2', 'door'))
    sp.raster(Wg)
    wins += [(x, wy1 - 1, z) for (x, z) in window(sp, 53, wy1 - 1, Z0 + 4, 4, 5)]
    Rw = Raster()
    gable_roof(Rw, wx0, wy0, wx1, wy1, Z0 + 10, pitch=0.9, overhang=2, cols=('roof2', 'roof', 'roof3'), gable_fill='cream')
    sp.raster(Rw)
    Rr = Raster()
    gable_roof(Rr, mx0, my0, mx1, my1, z_roof, pitch=1.0, overhang=2, gable_fill='cream')
    sp.raster(Rr)
    chimney(sp, 14, 12, 6, 28 + (11 if t >= 3 else 0))
    srcs = [(17, 15, Z0 + 30 + (11 if t >= 3 else 0))]
    if t >= 2:
        # a loft with two dormers
        for dx in (14, 36):
            dr = Raster()
            dz = z_roof + 3
            for z in range(dz, dz + 7):
                for x in range(dx, dx + 8):
                    for y in range(my1 - 3, my1 + 1):
                        if z - dz < 5 or 1 < x - dx < 6:
                            dr.set(x, y, z, col('cream'))
            for z in range(dz + 1, dz + 5):
                for x in range(dx + 2, dx + 6):
                    dr.set(x, my1, z, col('glass'))
                    wins.append((x, my1, z))
            for x in range(dx - 1, dx + 9):
                for k in range(4):
                    for y in range(my1 - 4, my1 + 2):
                        if abs(x - (dx + 3.5)) < 5 - k:
                            dr.set(x, y, dz + 7 + k, col('roof') if (x + k) % 3 else col('roof2'))
            sp.raster(dr)
        # a third room on the left
        lx0, lx1, ly0, ly1 = 0, 8, 16, 36
        Wl = Raster()
        plaster_wall(Wl, lx0, ly0, Z0, lx1 + 2, ly1, Z0 + 9)
        sp.raster(Wl)
        for k in range(6):
            sp.box(lx0 - 1, ly0 - 1, Z0 + 9 + k, lx1 + 3, ly1 + 1, Z0 + 10 + k, 'roof2' if k % 2 else 'roof')
        chimney(sp, 2, 20, 5, 20)
        srcs.append((4, 22, Z0 + 22))
    if t >= 3:
        # a porch with a bench, a second chimney, a beehive and an apple tree
        sp.box(24, my1, Z0 + 12, 34, my1 + 7, Z0 + 13, 'wood2')
        for px in (24, 33):
            sp.box(px, my1 + 6, Z0, px + 1, my1 + 7, Z0 + 12, 'wood2')
        sp.box(26, my1 + 5, Z0, 33, my1 + 7, Z0 + 3, 'wood3')
        sp.box(26, my1 + 6, Z0 + 3, 33, my1 + 7, Z0 + 7, 'wood2')
        chimney(sp, 40, 12, 5, 33)
        srcs.append((42, 14, Z0 + 35))
        sp.disc(70, 58, Z0, 4, 4, 'wood3', 'body', 4)
        sp.disc(70, 58, Z0 + 4, 3.4, 3.4, 'straw', 'body', 3)
        sp.disc(70, 58, Z0 + 7, 2, 2, 'straw', 'body', 1)
        sp.box(69, 58, Z0 + 2, 71, 59, Z0 + 4, 'dark')
        sp.box(10, 56, Z0, 12, 58, Z0 + 12, 'trunk')
        for (bx, by, bz, r) in ((11, 57, Z0 + 16, 7), (6, 55, Z0 + 14, 4.5), (16, 59, Z0 + 14, 4.5)):
            R2 = Raster()
            for z in range(int(bz - r), int(bz + r) + 1):
                for y in range(int(by - r) - 1, int(by + r) + 2):
                    for x in range(int(bx - r) - 1, int(bx + r) + 2):
                        if ((x + .5 - bx) ** 2 + (y + .5 - by) ** 2 + (z + .5 - bz) ** 2) <= r * r:
                            R2.set(x, y, z, col(('leaf', 'leaf2', 'green')[int(hf(x // 2, y // 2, z // 2, 5) * 3)]) if hf(x, y, z, 6) > .06 else col('berry'))
            sp.raster(R2)
    # a woodshed at the back, the yard, the garden, the washing line, the fence and gate
    ws = Raster()
    for z in range(Z0, Z0 + 8):
        for y in range(2, 8):
            for x in range(58, 76):
                ws.set(x, y, z, col('bark') if (x + z) % 3 else col('trunk'))
    sp.raster(ws)
    for k in range(6):
        sp.box(56, 1, Z0 + 8 + k // 2, 78, 10, Z0 + 9 + k // 2, 'roof2' if k % 2 else 'roof')
    veg_rows(sp, 8, 46, 28, 62, 5)
    veg_rows(sp, 34, 46, 46, 58, 7)
    if t >= 2:
        veg_rows(sp, 8, 64, 28, 72, 9)
    pos = (56, 66) if t == 1 else (54, 66)
    washing_line(sp, pos[0], pos[0] + 16, pos[1], Z0, 'wash')
    fence_line(sp, 4, 76, 76, 76, gap=(34, 46))
    fence_line(sp, 4, 44, 4, 76)
    fence_line(sp, 76, 44, 76, 76)
    # the gate: two leaves that slide aside
    for tag, xa, xb in (('gateL', 34, 40), ('gateR', 40, 46)):
        sp.box(xa, 76, Z0 + 1, xb, 77, Z0 + 2, 'wood', tag)
        sp.box(xa, 76, Z0 + 4, xb, 77, Z0 + 5, 'wood', tag)
        sp.box(xa, 76, Z0 + 1, xa + 1, 77, Z0 + 6, 'wood2', tag)
        sp.box(xb - 1, 76, Z0 + 1, xb, 77, Z0 + 6, 'wood2', tag)
    glow_tags(sp, wins)
    smoke_states(sp, srcs, ages=6, rise=3.0, drift=(1.2, 0.2), r0=1.9, grow=0.5)

    def gate(open_):
        return {'gateL': (-5 if open_ else 0, 0, 0), 'gateR': (5 if open_ else 0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict({'glowA': (0, 0, 0)}, **gate(False)), True)
    sp.anim('hearth', 6, 4, 'The windows glow with the hearth fires.', lambda f: dict({'glow' + 'ABACBC'[f % 6]: (0, 0, 0)}, **gate(False)), True)
    sp.anim('smoke', 8, 5, 'Smoke rises from the chimneys.', lambda f: dict({'glowA': (0, 0, 0)}, **gate(False), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    sp.anim('wash', 8, 5, 'The washing sways on the line.', lambda f: dict({'glowA': (0, 0, 0)}, **gate(False), wash=(0, WAVE[f % 8], 0)), True)
    sp.anim('gate', 8, 3, 'The garden gate swings open, stays open and closes.', lambda f: dict({'glowA': (0, 0, 0)}, **gate(f in (2, 3, 4, 5))), True)
    sp.anim('work', 8, 5, 'A home in the evening: the hearths flicker, the chimneys smoke, the washing sways, the gate opens.',
            lambda f: dict({'glow' + 'ABACBCAB'[f % 8]: (0, 0, 0)}, **gate(f in (3, 4, 5)), wash=(0, WAVE[f % 8], 0), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'cottage', t, ['The Two-Room Cottage: two rooms round a small yard with a garden, a fence and gate, a woodshed.',
                                   'The Loft Cottage: a loft with two dormers and a third room with its own chimney.',
                                   'The Family House: a timber-framed upper floor, a porch, a second chimney, a beehive and an apple tree.'])


# ------------------------------------------------------------------ the manor

def build_manor(t):
    sp = Spec('manor4x-t%d' % t, 'Manor, tier %d' % t)
    ground(sp, 80, 80)
    # a cobbled courtyard
    Y = Raster()
    for y in range(46, 74):
        for x in range(8, 72):
            if hf(x // 3, y // 3, 8) > .08:
                Y.set(x, y, 1, col('path') if (x // 3 + y // 3) % 2 else col('path2'))
                Y.set(x, y, 0, col('path'))
    sp.raster(Y)
    tufts(sp, lambda x, y: y > 76 or y < 8 or x < 4 or x > 76, 30, 90 + t)
    mx0, mx1, my0, my1 = 10, 58 if t < 2 else 54, 10, 40
    zg = Z0 + 14
    W = Raster()
    brick_wall(W, mx0, my0, Z0, mx1, my1, zg, stone=('stone', 'stone2', 'stone3'))
    door_cut(W, (mx0 + mx1) // 2, my1 - 1, Z0, 9, 12, plank=('door', 'wood2'))
    sp.raster(W)
    wins = []
    xs = [14, 22, 38, 46] if t < 2 else [14, 22, 30, 42]
    for wx in xs:
        wins += [(x, my1 - 1, z) for (x, z) in window(sp, wx, my1 - 1, Z0 + 5, 5, 6)]
    zu = zg
    U = Raster()
    timber_floor(U, mx0, my0, mx1, my1, zu, 13, 12)
    sp.raster(U)
    for wx in xs:
        wins += [(x, my1, z) for (x, z) in window(sp, wx, my1, zu + 3, 5, 8)]
    z_top = zu + 13
    if t >= 3:
        # a third floor on the middle, with a balcony under it
        mid0, mid1 = 26, 42
        Tm = Raster()
        timber_floor(Tm, mid0, my0, mid1, my1, z_top, 11, 8)
        sp.raster(Tm)
        for wx in (29, 35):
            wins += [(x, my1, z) for (x, z) in window(sp, wx, my1, z_top + 3, 4, 6)]
        sp.box(mid0 - 2, my1, zu - 1, mid1 + 2, my1 + 5, zu, 'wood2')
        for x in range(mid0 - 2, mid1 + 2, 3):
            sp.box(x, my1 + 4, zu, x + 1, my1 + 5, zu + 4, 'wood3')
        sp.box(mid0 - 2, my1 + 4, zu + 3, mid1 + 2, my1 + 5, zu + 4, 'wood2')
        Rt = Raster()
        gable_roof(Rt, mid0, my0, mid1, my1, z_top + 11, pitch=1.0, overhang=2, gable_fill='cream')
        sp.raster(Rt)
    Rr = Raster()
    gable_roof(Rr, mx0, my0, mx1, my1, z_top, pitch=0.85, overhang=2, gable_fill='cream')
    sp.raster(Rr)
    # the corner tower, with a pyramid roof and a flag
    tx0, ty0, tx1, ty1 = 4, 30, 18, 44
    Tw = Raster()
    brick_wall(Tw, tx0, ty0, Z0, tx1, ty1, Z0 + 34, stone=('stone', 'stone2', 'stone3'))
    sp.raster(Tw)
    wins += [(x, ty1 - 1, z) for (x, z) in window(sp, 9, ty1 - 1, Z0 + 20, 4, 7)]
    ztr = hip_tower_roof(sp, tx0 - 1, ty0 - 1, tx1 + 1, ty1 + 1, Z0 + 34)
    sp.box(11, 37, ztr, 12, 38, ztr + 14, 'iron')
    for k in range(5):
        L = 10 - 2 * k
        sp.box(12, 37, ztr + 12 - k, 12 + L, 38, ztr + 13 - k, 'red', 'flag')
    sp.ell(11.5, 37.5, ztr + 15, 1.4, 1.4, 1.4, 'gold')
    chim = [(46, 12, 6, 14)]
    for (cx_, cy_, w_, h_) in chim:
        chimney(sp, cx_, cy_, w_, zg + 13 + 10 - Z0 - 4)
    srcs = [(49, 15, zg + 13 + 10 + 4)]
    if t >= 2:
        # a wing on the right, round the courtyard
        wx0, wx1, wy0, wy1 = 54, 76, 10, 50
        Wg = Raster()
        brick_wall(Wg, wx0, wy0, Z0, wx1, wy1, zg - 2, stone=('stone2', 'stone', 'stone3'))
        sp.raster(Wg)
        Uw = Raster()
        timber_floor(Uw, wx0, wy0, wx1, wy1, zg - 2, 11, 11)
        sp.raster(Uw)
        for wy in (18, 30, 42):
            for z in range(zg + 1, zg + 7):
                for y in range(wy, wy + 4):
                    edge = y in (wy, wy + 3) or z in (zg + 1, zg + 6)
                    sp.box(wx1 - 1, y, z, wx1, y + 1, z + 1, 'wood2' if edge else 'glass')
                    if not edge:
                        wins.append((wx1 - 1, y, z))
        Rw = Raster()
        for k in range(14):
            xi = wx0 - 1 + int(round(k * 1.0))
            xe = wx1 + 1 - int(round(k * 1.0))
            if xe - xi <= 0:
                break
            for y in range(wy0 - 2, wy1 + 2):
                for x in range(xi, xe):
                    edge = x < xi + 3 or x >= xe - 3
                    Rw.set(x, y, zg - 2 + 11 + k, col(('roof', 'roof2', 'roof3')[int(hf(y // 3, k, 4) * 3)]) if edge else col('darkRoof'))
        sp.raster(Rw)
        chimney(sp, 64, 14, 6, 34)
        srcs.append((67, 17, Z0 + 38 + 2))
        # a fountain in the courtyard
        sp.disc(34, 58, Z0, 8, 8, 'stone', 'body', 3)
        sp.disc(34, 58, Z0 + 3, 6.4, 6.4, 'water', 'body', 1)
        sp.box(33, 57, Z0 + 3, 36, 60, Z0 + 11, 'stone3')
        sp.disc(34, 58, Z0 + 8, 3.4, 3.4, 'stone', 'body', 2)
        for k in range(4):
            a = k * 1.57
            sp.ell(34 + math.cos(a) * 1.6, 58 + math.sin(a) * 1.6, Z0 + 13 + k % 2, 1.1, 1.1, 2.4, 'foam', 'fs%d' % k)
        sp.mark_state(*['fs%d' % k for k in range(4)])
    # the courtyard wall with a gate, and hedges
    wall = Raster()
    brick_wall(wall, 4, 72, Z0, 76, 76, Z0 + 8, stone=('stone', 'stone2', 'stone3'))
    for z in range(Z0, Z0 + 12):
        for x in range(34, 46):
            for y in range(72, 76):
                wall.erase(x, y, z)
    for z in range(Z0, Z0 + 14):
        for x in (33, 46):
            for y in range(72, 76):
                wall.set(x, y, z, col('stone3'))
    for x in range(33, 47):
        for y in range(72, 76):
            wall.set(x, y, Z0 + 13, col('stone3'))
    sp.raster(wall)
    for tag, xa, xb in (('gateL', 34, 40), ('gateR', 40, 46)):
        for z in range(Z0, Z0 + 11):
            for x in range(xa, xb):
                sp.box(x, 74, z, x + 1, 75, z + 1, 'iron' if (x - xa) % 2 == 0 else 'dark', tag)
    hed = Raster()
    for (hx0, hx1, hy0, hy1) in ((10, 28, 58, 62), (40, 68, 52, 56), (12, 22, 46, 50)) if t < 3 else ((10, 28, 58, 62), (40, 68, 52, 56), (12, 22, 46, 50), (44, 66, 62, 66), (12, 30, 66, 70)):
        for z in range(Z0, Z0 + 6):
            for y in range(hy0, hy1):
                for x in range(hx0, hx1):
                    hed.set(x, y, z, col('hedge') if hf(x // 2, y // 2, z) > .35 else col('hedge2'))
        for x in range(hx0 + 1, hx1 - 1, 4):
            hed.set(x, hy1 - 1, Z0 + 6, col('petal') if (x // 4) % 2 else col('petal2'))
    sp.raster(hed)
    if t >= 3:
        cxl, cyl = 52, 64
        sp.box(cxl, cyl, Z0 + 3, cxl + 14, cyl + 9, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 14, 1), (0, 8, 14, 9), (0, 0, 1, 9), (13, 0, 14, 9)):
            sp.box(cxl + a, cyl + b, Z0 + 4, cxl + c_, cyl + d, Z0 + 7, 'wood2')
        for wx in (cxl + 3, cxl + 11):
            for wy in (cyl - 1.0, cyl + 10.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
                sp.ell(wx, wy, Z0 + 4, 1.3, 1.0, 1.3, 'steel')
        for bx_ in (cxl + 4, cxl + 10):
            barrel(sp, bx_, cyl + 4, Z0 + 4, 'body', 3.2, 7)
        # a second tower on the right front
        Tw2 = Raster()
        brick_wall(Tw2, 62, 56, Z0, 74, 68, Z0 + 28, stone=('stone', 'stone2', 'stone3'))
        sp.raster(Tw2)
        hip_tower_roof(sp, 61, 55, 75, 69, Z0 + 28)
    # windows at dusk: four groups light one after another, as state tags
    groups = 4
    for gi in range(groups):
        for k, (x, y, z) in enumerate(wins):
            if (k % groups) == gi:
                sp.box(x, y, z, x + 1, y + 1, z + 1, 'lamp' if (x + z) % 3 else 'lampB', 'lit%d' % gi)
    sp.mark_state(*['lit%d' % gi for gi in range(groups)])
    smoke_states(sp, srcs, ages=6, rise=3.0, drift=(1.2, 0.2), r0=1.9, grow=0.5)

    def lit(n):
        return {'lit%d' % gi: (0, 0, 0) for gi in range(min(n, groups))}

    def gate(open_):
        return {'gateL': (-6 if open_ else 0, 0, 0), 'gateR': (6 if open_ else 0, 0, 0)}

    def fountain(f):
        return {'fs%d' % ((f + k) % 4): (0, 0, [0, 1, 2, 1][(f + k) % 4]) for k in range(2)} if t >= 2 else {}
    flag = lambda f: {'flag': (0, WAVE[f % 8], [0, 0, 1, 1, 0, 0, 1, 1][f % 8])}
    sp.anim('idle', 1, 1, 'Stands still: the flag hangs, the windows are dark.', lambda f: dict(gate(False)), True)
    sp.anim('windows', 5, 1, 'At dusk the windows light up group by group, until the whole house glows.', lambda f: dict(lit(f), **gate(False), **flag(f)), True)
    sp.anim('flag', 8, 6, 'The flag on the tower flutters.', lambda f: dict(gate(False), **flag(f)), True)
    sp.anim('gate', 8, 3, 'The courtyard gate opens, stays open and closes.', lambda f: dict(gate(f in (2, 3, 4, 5)), **flag(f)), True)
    sp.anim('fountain', 8, 6, 'The fountain plays (tiers 2 and 3).', lambda f: dict(gate(False), **fountain(f), **flag(f)), True)
    sp.anim('work', 8, 5, 'A manor at dusk: the windows are lit, the flag flutters, the chimneys smoke, the fountain plays and the gate opens.',
            lambda f: dict(lit(4), **gate(f in (3, 4, 5)), **flag(f), **fountain(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'manor', t, ['The Small Manor: a stone ground floor, a cream upper storey, a corner tower and a walled courtyard.',
                                 'The Manor House: a wing round the courtyard, a second chimney and a fountain.',
                                 'The Great Manor: a third floor, a second tower, a balcony, formal hedges and a loaded cart.'])
