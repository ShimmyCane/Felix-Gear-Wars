"""The market caravan at 40 voxels to the cell: a covered wagon pulled by an ox, a driver on the seat and a merchant walking beside.
A moving unit (a footprint of two cells long by one), drawn heading +x. It walks in from the road, stops to trade and goes on.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import Raster, Spec, PAL, col, hf  # noqa: E402
import c4_hires_batch5 as b5  # noqa: E402,F401  (adds the canvas colours)

PAL.update({'oxB': '#8a5a3c', 'oxB2': '#6b4a30', 'oxC': '#e8d9b8', 'tunic1': '#c8523a', 'tunic2': '#4f78b8', 'hatS': '#e0c060', 'hatR': '#8a3030'})

CARAVAN_PROMPT = {
    'original': 'The caravan was a camel emoji that crossed the top of the screen when a market sold and bought.',
    'expanded': ('A market caravan at forty voxels to the cell, two cells long by one. A covered wagon with striped canvas and four spoked wheels, pulled by a brown ox with pale horns on a yoke pole, '
                 'a driver in a straw hat sitting on the seat holding the reins, and a merchant in a red tunic walking beside the ox. It walks in along the road, stops in front of the market '
                 'while the wheels stand and the merchant waves, then walks on. Wheels turn, the ox steps, the merchant strides.'),
    'tiers': ['The Caravan: one stage.'],
    'moving': ['walks (work)', 'stands to trade (idle)']}


def spoked_y(R, cx, cz, y, r, rot_deg, spokes=8, thick=2):
    n = int(r * 8)
    for i in range(n * 2):
        a = 2 * math.pi * i / (n * 2)
        for dr in (0, 1):
            x, z = int(round(cx + math.cos(a) * (r - dr))), int(round(cz + math.sin(a) * (r - dr)))
            for dy in range(thick):
                R.set(x, y + dy, z, col('wood2'))
    for s_ in range(spokes):
        a = math.radians(rot_deg + s_ * 360.0 / spokes)
        for k in range(1, int(r)):
            x, z = int(round(cx + math.cos(a) * k)), int(round(cz + math.sin(a) * k))
            for dy in range(thick):
                R.set(x, y + dy, z, col('wood'))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dy in range(thick):
                R.set(int(cx) + dx, y + dy, int(cz) + dz, col('iron'))


def figure(sp, x, y, z, pre, tunic, hat, seated=False, wave=False):
    """A person heading +x: legs (own tags when walking), body, arms, head, hat."""
    if seated:
        sp.box(x, y, z + 4, x + 6, y + 2, z + 6, 'pants')
        sp.box(x, y + 3, z + 4, x + 6, y + 5, z + 6, 'pants')
        sp.box(x + 5, y, z, x + 7, y + 2, z + 5, 'pants')
        sp.box(x + 5, y + 3, z, x + 7, y + 5, z + 5, 'pants')
    else:
        sp.box(x + 1, y, z, x + 3, y + 2, z + 7, 'pants', pre + 'A')
        sp.box(x + 1, y + 3, z, x + 3, y + 5, z + 7, 'pants', pre + 'B')
    zb = z + (6 if seated else 7)
    sp.box(x, y - 1, zb, x + 4, y + 6, zb + 7, tunic, pre + 'body')
    sp.box(x + 1, y - 2, zb + 1, x + 3, y, zb + 6, tunic, pre + 'armA')
    sp.box(x + 1, y + 6, zb + 1, x + 3, y + 8, zb + 6, tunic, pre + ('wave' if wave else 'armB'))
    sp.ell(x + 2, y + 2.5, zb + 9, 2.4, 2.4, 2.6, 'skin', pre + 'body')
    sp.box(x - 1, y - 0, zb + 10, x + 5, y + 5, zb + 11, hat, pre + 'body')
    sp.box(x + 0, y + 1, zb + 11, x + 4, y + 4, zb + 13, hat, pre + 'body')


def build_caravan():
    sp = Spec('caravan4x-t1', 'Caravan', 80)
    # the ox, heading +x on the left of the unit... the unit heads +x so the ox is in front (large x)
    ox0 = 52
    sp.ell(ox0 + 8, 20, 12, 8.5, 5.4, 5.6, 'oxB', 'oxbody')
    sp.ell(ox0 + 14, 20, 15, 4.6, 4.2, 4.4, 'oxB', 'oxbody')
    sp.ell(ox0 + 20, 20, 15, 3.6, 3.2, 3.4, 'oxB', 'oxbody')
    sp.box(ox0 + 22, 18, 13, ox0 + 24, 22, 15, 'oxC', 'oxbody')
    for sy in (16, 23):
        sp.box(ox0 + 17, sy, 19, ox0 + 18, sy + 1, 22, 'oxC', 'oxbody')
        sp.box(ox0 + 16, sy - (1 if sy < 20 else -1), 20, ox0 + 19, sy, 21, 'oxC', 'oxbody') if False else None
    sp.box(ox0 + 4, 18, 15, ox0 + 7, 22, 18, 'oxB2', 'oxbody')     # hump
    sp.box(ox0 - 2, 19, 11, ox0 + 1, 21, 17, 'oxB2', 'oxtail')
    for (lx, ly, tg) in ((ox0 + 3, 15, 'oxlegA'), (ox0 + 3, 23, 'oxlegB'), (ox0 + 12, 15, 'oxlegB'), (ox0 + 12, 23, 'oxlegA')):
        sp.box(lx, ly, 0, lx + 3, ly + 3, 9, 'oxB2', tg)
        sp.box(lx, ly, 0, lx + 3, ly + 3, 1, 'dark', tg)
    # yoke pole to the wagon
    sp.box(40, 19, 8, ox0 + 6, 21, 9, 'wood3')
    sp.box(ox0 + 5, 14, 17, ox0 + 7, 26, 18, 'wood2', 'oxbody')
    # the wagon: bed, side boards, a striped canvas cover over hoops
    sp.box(6, 10, 7, 40, 30, 9, 'planks')
    for (a, b, c_, d) in ((6, 10, 40, 11), (6, 29, 40, 30), (6, 10, 7, 30)):
        sp.box(a, b, 9, c_, d, 13, 'wood2')
    R = Raster()
    for x in range(8, 38):
        for yy in range(10, 31):
            u = (yy - 20) / 10.0
            zc = 13 + math.sqrt(max(0.0, 1 - u * u)) * 13
            for z in range(13, int(zc) + 1):
                if z >= int(zc) - 0 or abs(yy - 20) >= 9:
                    R.set(x, yy, z, col('canvas' if (x // 3) % 2 else 'canvas2'))
    sp.raster(R)
    for x in (8, 18, 28, 37):
        for yy in range(11, 30):
            u = (yy - 20) / 10.0
            zc = 13 + math.sqrt(max(0.0, 1 - u * u)) * 13
            if abs(yy - 20) >= 8:
                sp.box(x, yy, int(zc) + 1, x + 1, yy + 1, int(zc) + 2, 'wood2')
    # sacks and a barrel hung on the side
    sp.disc(14, 8, 8, 2.8, 2.0, 'wood2', 'body', 6)
    sp.ell(28, 8, 11, 2.8, 2.0, 3.0, 'sack' if 'sack' in PAL else 'canvas2')
    # wheels in four poses, left and right, each a state tag
    for k in range(4):
        W = Raster()
        for (cx, y) in ((14, 7), (14, 31), (32, 7), (32, 31)):
            spoked_y(W, cx, 7, y - 0, 7, k * 11.25)
        sp.raster(W, 'wh%d' % k)
    sp.mark_state('wh0', 'wh1', 'wh2', 'wh3')
    # the driver on the seat: seated, reins to the ox
    sp.box(40, 11, 9, 46, 29, 11, 'wood3')
    figure(sp, 40, 14, 11, 'dr', 'tunic2', 'hatS', seated=True)
    sp.box(47, 16, 15, ox0 + 5, 17, 16, 'rope')
    # the merchant walking beside the ox, on the far side, waving when the wagon stands
    figure(sp, 48, 34, 0, 'mr', 'tunic1', 'hatR', seated=False, wave=True)
    sp.box(50, 40 - 1, 7, 54, 40, 11, 'canvas2', 'mrbody') if False else None
    stride = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    bob = [0, 1, 0, 1]
    arm = [(0, 0), (1, 0), (0, 0), (-1, 0)]

    def walk(f):
        o = {'wh%d' % (f % 4): (0, 0, 0)}
        a, b = stride[f % 4]
        o.update({'oxlegA': (a, 0, 0), 'oxlegB': (b, 0, 0), 'oxbody': (0, 0, bob[f % 4]), 'oxtail': (0, 1 if f % 2 else -1, bob[f % 4]),
                  'mrA': (a, 0, 0), 'mrB': (b, 0, 0), 'mrbody': (0, 0, bob[f % 4]), 'mrarmA': (b, 0, 0), 'mrwave': (a, 0, 0), 'drbody': (0, 0, bob[f % 4])})
        return o

    def stand(f):
        return {'wh0': (0, 0, 0), 'mrwave': (0, 0, [0, 4, 6, 4][f % 4]), 'oxtail': (0, 1 if f % 2 else -1, 0)}
    sp.anim('idle', 4, 3, 'The caravan stands to trade: the merchant waves.', stand, True)
    sp.anim('walk', 4, 4, 'The caravan walks: the ox steps, the wheels turn, the merchant strides.', walk, True)
    sp.anim('work', 4, 4, 'The caravan walks.', walk, True)
    sp.meta = {'description': 'A market caravan: a covered wagon with striped canvas pulled by an ox, a driver on the seat and a merchant walking beside.',
               'prompt_original': CARAVAN_PROMPT['original'], 'prompt': CARAVAN_PROMPT['expanded'], 'tier': 1, 'adds': CARAVAN_PROMPT['tiers']}
    return sp
