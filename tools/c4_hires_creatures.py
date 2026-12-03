"""Hi-res drawings of the small things in Campaign 4: trees, the rock, animals (deer, rabbit) and villagers.

These are drawn at 40 voxels to the cell on a one-cell footprint (40 across), and at HALF the size the first pass had, because the old
figures were as tall as a cell and crowded the valley. A villager is about 25 voxels tall (hat included), a round tree about 27.
Same viewer spec shape as the buildings (see c4_hires_lib.py). Facing: the +y side, the lit one, is the front.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import Raster, Spec, PAL, col, hf, lerp  # noqa: E402

ROOT = os.path.join(HERE, '..')
FP = 40
PAL.update({'bark2': '#5a3d26', 'bark3': '#7c5535', 'moss': '#6f9a48', 'rock1': '#9c9a94', 'rock2': '#b3b0a8', 'rock3': '#7d7b76', 'rock4': '#6e6c68',
            'ore': '#e0b64a', 'ore2': '#c47a3a', 'deer': '#95613b', 'deer2': '#b98250', 'deer3': '#d8b98b', 'deerD': '#563821', 'nose': '#241c18',
            'rab': '#a07452', 'rab2': '#c49a6c', 'rabW': '#f1e4cc', 'pink': '#e8a0a0', 'skin': '#f0c49a', 'carry': '#9a9a92', 'sackc': '#9c7a46',
            'boot': '#3a2a1c', 'belt': '#5a3a24', 'star': '#f4c542'})


def clamp_set(R, x, y, z, c):
    if 0 <= x < FP and 0 <= y < FP and z >= 0:
        R.v[(x, y, z)] = c


# ------------------------------------------------------------------ trees

def blob(R, cx, cy, cz, rx, ry, rz, tones, seed, top_light=True):
    for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + ((z + .5 - cz) / rz) ** 2
                if d > 1:
                    continue
                k = hf(x // 2, y // 2, z // 2, seed)
                lift = (z - cz) / rz
                t = int(max(0, min(len(tones) - 1, (k * 1.6 + (lift * 0.7 if top_light else 0) + 0.3) * len(tones) / 2.0)))
                clamp_set(R, x, y, z, col(tones[min(t, len(tones) - 1)]))


def trunk(R, cx, cy, z0, z1, w, tones=('trunk', 'bark3', 'bark2'), flare=2, seed=1):
    for z in range(z0, z1):
        ww = w + (flare if z - z0 < 2 else 0)
        for y in range(cy - ww // 2, cy - ww // 2 + ww):
            for x in range(cx - ww // 2, cx - ww // 2 + ww):
                t = tones[int(hf(x, y // 2, z // 2, seed) * len(tones))]
                clamp_set(R, x, y, z, col(t))


def grass_base(R, seed=2, n=26, r=9):
    for i in range(n):
        x = 20 + int((hf(i, seed, 1) - .5) * 2 * r)
        y = 20 + int((hf(i, seed, 2) - .5) * 2 * r)
        clamp_set(R, x, y, 0, col('grass2') if hf(i, seed, 3) > .4 else col('grass3'))
        if hf(i, seed, 4) > .6:
            clamp_set(R, x, y, 1, col('grass3'))


def build_tree(kind):
    names = {'round': 'Round tree', 'pine': 'Pine', 'birch': 'Birch', 'bush': 'Berry bush'}
    sp = Spec('tree-' + kind, names[kind], FP)
    T, C = Raster(), Raster()
    cx = cy = 20
    if kind == 'round':
        trunk(T, cx, cy, 0, 12, 4)
        for (x, y, z) in ((16, 20, 9), (24, 19, 10)):
            clamp_set(T, x, y, z, col('bark3'))
            clamp_set(T, x, y, z + 1, col('bark3'))
        blob(C, 20, 20, 18, 8.5, 8.5, 6.5, ('green', 'leaf', 'leaf2', 'sprout'), 3)
        blob(C, 14, 21, 15, 5.5, 5.5, 4.5, ('green', 'leaf', 'leaf2'), 4)
        blob(C, 26, 19, 16, 5.5, 5.5, 5, ('green', 'leaf', 'leaf2'), 5)
        blob(C, 20, 14, 15, 5, 5, 4.5, ('green', 'leaf', 'leaf2'), 6)
        blob(C, 20, 26, 16, 5, 5, 5, ('green', 'leaf', 'leaf2', 'sprout'), 7)
        blob(C, 20, 20, 23, 5, 5, 4, ('leaf', 'leaf2', 'sprout'), 8)
    elif kind == 'pine':
        trunk(T, cx, cy, 0, 8, 3, ('bark2', 'bark3', 'trunk'), 1)
        tiers = [(5, 13, 9.0, 3.0), (10, 18, 7.5, 2.2), (15, 23, 6.0, 1.6), (20, 28, 4.2, 0.4)]
        for ti, (z0, z1, r0, r1) in enumerate(tiers):
            for z in range(z0, z1):
                r = lerp(r0, r1, (z - z0) / float(z1 - z0))
                for y in range(int(20 - r) - 1, int(20 + r) + 2):
                    for x in range(int(20 - r) - 1, int(20 + r) + 2):
                        d = math.hypot(x + .5 - 20, y + .5 - 20)
                        if d <= r:
                            k = hf(x // 2, y // 2, z // 2, 9 + ti)
                            t = ('pine', 'pine', 'green', 'leaf')[int((k * 2 + (z - z0) / float(z1 - z0) * 1.3) % 4)]
                            clamp_set(C, x, y, z, col(t))
    elif kind == 'birch':
        trunk(T, cx, cy, 0, 17, 3, ('birch', 'birch', 'stone3', 'dark'), 1, 11)
        for z in range(2, 16, 3):
            clamp_set(T, 19, 20 + 1, z, col('dark'))
            clamp_set(T, 21, 19, z + 1, col('dark'))
        blob(C, 20, 20, 21, 7, 7, 5.5, ('leaf2', 'sprout', 'leaf', 'grass3'), 12)
        blob(C, 15, 21, 18, 4.5, 4.5, 4, ('leaf2', 'sprout', 'leaf'), 13)
        blob(C, 25, 19, 19, 4.5, 4.5, 4, ('leaf2', 'sprout', 'leaf'), 14)
        blob(C, 20, 15, 18, 4, 4, 3.5, ('leaf2', 'sprout', 'leaf'), 15)
        blob(C, 20, 25, 19, 4, 4, 4, ('leaf2', 'sprout', 'grass3'), 16)
    else:
        blob(C, 20, 20, 5, 9, 8.5, 5.2, ('green', 'leaf', 'leaf2'), 21)
        blob(C, 15, 22, 4, 5, 5, 4, ('green', 'leaf', 'leaf2'), 22)
        blob(C, 25, 18, 4, 5, 5, 4, ('green', 'leaf', 'leaf2'), 23)
        for i in range(10):
            a = hf(i, 5, 1) * 6.283
            x, y, z = 20 + int(math.cos(a) * 8 * hf(i, 6, 1)), 20 + int(math.sin(a) * 7 * hf(i, 7, 1)), 3 + int(hf(i, 8, 1) * 6)
            clamp_set(C, x, y, z, col('berry'))
            clamp_set(C, x, y, z + 1, col('berry'))
    sp.raster(T, 'trunk')
    sp.raster(C, 'crown')
    sway = [0, 1, 1, 0, -1, -1]
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.anim('sway', 6, 3, 'The crown leans a little one way and the other in the wind.', lambda f: {'crown': (sway[f % 6], 0, 0)}, True)
    sp.anim('shake', 6, 14, 'Shakes when it is chopped: the crown jolts from side to side.', lambda f: {'crown': ([2, -2, 2, -1, 1, 0][f], 0, 0)}, False)
    sp.meta = {'description': names[kind] + ': half the size of the first drawing, so the valley is less crowded.',
               'prompt_original': 'A tree for the wood (first pass: boxes, ten voxels to the cell).',
               'prompt': 'A %s at forty voxels to the cell, about half the old size, drawn in leaf clumps in three or four greens with a lighter top, a bark trunk with a flared foot, a few grass tufts at the base.' % names[kind].lower(),
               'tier': 0, 'adds': []}
    return sp


# ------------------------------------------------------------------ the rock

def build_rock():
    sp = Spec('rock', 'Rock and ore', FP)
    R = Raster()

    def stone(cx, cy, rx, ry, rz, tones, seed):
        for z in range(0, int(rz) + 2):
            for y in range(int(cy - ry) - 2, int(cy + ry) + 3):
                for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
                    bump = 1.0 + (hf(x // 2, y // 2, seed) - .5) * .35
                    d = ((x + .5 - cx) / (rx * bump)) ** 2 + ((y + .5 - cy) / (ry * bump)) ** 2 + ((z + .5) / rz) ** 2
                    if d <= 1:
                        k = hf(x // 2, y // 2, z // 2, seed + 1)
                        up = z / float(rz)
                        t = tones[min(len(tones) - 1, int((k * .7 + up * .8) * len(tones) / 1.4))]
                        clamp_set(R, x, y, z, col(t))
    stone(19, 20, 7.5, 6.5, 8.5, ('rock4', 'rock3', 'rock1', 'rock2'), 31)
    stone(26, 24, 4.5, 4.2, 4.8, ('rock4', 'rock3', 'rock1'), 33)
    stone(13, 25, 3.5, 3.2, 3.6, ('rock3', 'rock1', 'rock2'), 35)
    # moss on the top, a crack, and flecks of ore
    for (x, y, z), c in list(R.v.items()):
        if z >= 6 and hf(x, y, z, 41) < .12 and (x - 19) ** 2 + (y - 20) ** 2 < 36:
            R.v[(x, y, z)] = col('moss')
    for z in range(1, 7):
        clamp_set(R, 19 + (z // 3), 27 - z // 2, z, col('rock4'))
    for i in range(7):
        x, y, z = 14 + int(hf(i, 1, 51) * 11), 22 + int(hf(i, 2, 51) * 5), 2 + int(hf(i, 3, 51) * 5)
        if (x, y, z) in R.v:
            R.v[(x, y, z)] = col('ore') if i % 2 else col('ore2')
    sp.raster(R, 'rock')
    sp.anim('idle', 1, 1, 'Sits still.', lambda f: {}, True)
    sp.meta = {'description': 'A heap of grey stone with moss on top and flecks of ore: about half the old size.',
               'prompt_original': 'A rock to quarry (first pass: two ellipsoids, ten voxels to the cell).',
               'prompt': 'A grey boulder with two smaller stones beside it at forty voxels to the cell, in four tones that lighten toward the top, moss, a crack and a few flecks of gold and copper ore.',
               'tier': 0, 'adds': []}
    return sp


# ------------------------------------------------------------------ animals

def build_deer():
    sp = Spec('deer', 'Deer', FP)
    sp.box(17, 12, 8, 23, 26, 15, 'deer', 'body')
    sp.box(17, 12, 8, 23, 26, 10, 'deer2', 'body')
    sp.box(18, 13, 14, 22, 25, 16, 'deer', 'body')
    sp.box(17, 12, 10, 23, 14, 15, 'deer3', 'body')      # the pale rump
    sp.box(19, 8, 8, 21, 12, 10, 'deer3', 'body')
    sp.box(18, 12, 11, 22, 13, 12, 'rabW', 'tail')
    sp.box(19, 9, 12, 21, 12, 15, 'deer3', 'tail')
    for (x, y, tag) in ((17, 12, 'legA'), (21, 24, 'legA'), (21, 12, 'legB'), (17, 24, 'legB')):
        sp.box(x, y, 1, x + 2, y + 2, 9, 'deer2', tag)
        sp.box(x, y, 0, x + 2, y + 2, 2, 'deerD', tag)
    sp.box(18, 25, 12, 22, 29, 22, 'deer', 'head')       # the neck
    sp.box(18, 26, 18, 22, 28, 22, 'deer2', 'head')
    sp.box(18, 28, 19, 22, 34, 24, 'deer', 'head')       # the head
    sp.box(19, 33, 19, 21, 36, 22, 'deer3', 'head')      # the muzzle
    sp.box(19, 35, 21, 21, 36, 22, 'nose', 'head')
    sp.box(18, 31, 22, 19, 32, 23, 'nose', 'head')
    sp.box(21, 31, 22, 22, 32, 23, 'nose', 'head')
    sp.box(17, 28, 24, 18, 30, 27, 'deer', 'ears')
    sp.box(22, 28, 24, 23, 30, 27, 'deer', 'ears')
    for side in (17, 21):
        sp.box(side, 29, 24, side + 1, 30, 31, 'deer3', 'head')
        sp.box(side - (1 if side == 17 else -1), 29, 28, side, 30, 29, 'deer3', 'head')
        sp.box(side - (2 if side == 17 else -2), 29, 30, side - (1 if side == 17 else -1), 30, 31, 'deer3', 'head')
        sp.box(side + (0 if side == 17 else 0), 29, 31, side + 1, 30, 34, 'deer3', 'head')
    walk = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    sp.anim('idle', 2, 2, 'Stands: the ears twitch and the tail flicks.', lambda f: {'ears': (0, 0, [0, 1][f]), 'tail': (0, 0, [0, 1][f])}, True)
    sp.anim('walk', 4, 5, 'Walks: the legs move in diagonal pairs, the head nods.',
            lambda f: {'legA': (0, walk[f][0], 0), 'legB': (0, walk[f][1], 0), 'head': (0, 0, [0, 1, 0, 1][f]), 'body': (0, 0, [0, 1, 0, 1][f])}, True)
    graze = [0, -4, -8, -8, -8, -4]
    sp.anim('graze', 6, 2, 'Lowers its head to the grass, chews, and lifts it.', lambda f: {'head': (0, [0, 1, 2, 2, 2, 1][f], graze[f])}, True)
    sp.anim('flee', 4, 10, 'Bounds away: long strides and a rising body.',
            lambda f: {'legA': (0, [4, 0, -4, 0][f], [0, 2, 0, 0][f]), 'legB': (0, [-4, 0, 4, 0][f], [0, 0, 0, 2][f]), 'body': (0, 0, [0, 2, 3, 2][f]), 'head': (0, 0, [0, 2, 3, 2][f])}, True)
    sp.meta = {'description': 'A deer with branching antlers, half the old size.', 'prompt_original': 'A gentle forest animal with a brown body, a tan rump and branching antlers.',
               'prompt': 'A stag at forty voxels to the cell: a brown body with a pale rump and belly, slender legs with dark hooves, a long neck, a head with a pale muzzle and dark nose, ears, and branching antlers. It grazes, walks and bounds away.',
               'tier': 0, 'adds': []}
    return sp


def build_rabbit():
    sp = Spec('rabbit', 'Rabbit', FP)
    sp.ell(20, 17, 4.5, 4.2, 5.5, 3.6, 'rab', 'body')
    sp.ell(20, 16, 3, 3.2, 4.2, 2.6, 'rab2', 'body')
    sp.ell(20, 12, 4.6, 2.2, 2.2, 2.2, 'rabW', 'tail')
    sp.ell(20, 24, 6.4, 3, 3, 3, 'rab', 'head')
    sp.ell(20, 27, 5.4, 1.8, 1.8, 1.6, 'rab2', 'head')
    sp.box(20, 28, 5, 21, 29, 6, 'pink', 'head')
    sp.box(19, 26, 7, 20, 27, 8, 'nose', 'head')
    sp.box(21, 26, 7, 22, 27, 8, 'nose', 'head')
    sp.box(18, 22, 9, 19, 24, 17, 'rab', 'ears')
    sp.box(21, 22, 9, 22, 24, 17, 'rab', 'ears')
    sp.box(18, 23, 9, 19, 24, 15, 'pink', 'ears')
    sp.box(21, 23, 9, 22, 24, 15, 'pink', 'ears')
    for (x, y, tag) in ((17, 21, 'legA'), (22, 21, 'legA'), (17, 13, 'legB'), (22, 13, 'legB')):
        sp.box(x, y, 0, x + 2, y + 3, 2, 'rab2', tag)
    hop = [(0, 0), (0, -1), (3, 2), (6, 4), (3, 3), (0, 1)]
    sp.anim('idle', 3, 2, 'Sits still: the ears and nose twitch.', lambda f: {'ears': (0, 0, [0, 1, 0][f]), 'head': (0, 0, [0, 0, 1][f])}, True)
    sp.anim('hop', 6, 8, 'Hops in a little arc: crouches, springs up, lands.',
            lambda f: {k: (0, hop[f][1], hop[f][0]) for k in ('body', 'head', 'ears', 'tail', 'legA', 'legB')}, True)
    sp.anim('nibble', 4, 5, 'Nibbles: the head dips and the nose works.', lambda f: {'head': (0, [0, 1, 0, 1][f], [0, -2, 0, -2][f])}, True)
    sp.anim('flee', 4, 12, 'Hops fast and far.',
            lambda f: {k: (0, [0, 3, 6, 3][f] * 2 // 2, [0, 4, 7, 3][f]) for k in ('body', 'head', 'ears', 'tail', 'legA', 'legB')}, True)
    sp.meta = {'description': 'A small brown rabbit with long ears, half the old size.', 'prompt_original': 'A small rabbit that hops.',
               'prompt': 'A rabbit at forty voxels to the cell: a rounded brown body with a paler belly, a white tail puff, a round head with pink nose and ears lined with pink, big back feet. It hops, nibbles and flees.',
               'tier': 0, 'adds': []}
    return sp


# ------------------------------------------------------------------ villagers

def read_roles():
    """The wardrobe table from js/c4-art.js (the one place it is written): {role: {shirt, hat, pants, apron?, sack?}}."""
    txt = open(os.path.join(ROOT, 'js', 'c4-art.js')).read()
    a = txt.index('const ROLE = {')
    b = txt.index('};', a)
    roles = {}
    for m in re.finditer(r"(?:'([^']+)'|(\w+)):\s*\{([^}]*)\}", txt[a:b]):
        name = m.group(1) or m.group(2)
        body = m.group(3)
        d = {}
        for k in ('shirt', 'hat', 'pants', 'apron'):
            mm = re.search(k + r':\s*0x([0-9a-fA-F]+)', body)
            if mm:
                d[k] = '#' + mm.group(1).rjust(6, '0')
        if 'sack: true' in body:
            d['sack'] = True
        if d:
            roles[name] = d
    return roles


TOOLS = {  # name: (colour of the head, [boxes relative to the top of the shaft: x0, y0, z0, x1, y1, z1], shaft length)
    'hammer': ('steel', [[-2, -1, -2, 3, 2, 1]], 9), 'pick': ('steel', [[-5, -1, -1, 6, 1, 1], [-5, -1, -3, -3, 1, -1], [4, -1, -3, 6, 1, -1]], 10),
    'axe': ('steel', [[0, -1, -3, 4, 1, 0], [0, -1, -1, 1, 1, 1]], 10), 'hoe': ('steel', [[0, -1, -1, 1, 5, 0], [0, 4, -3, 1, 6, 0]], 11),
    'sickle': ('steel', [[0, -1, 0, 1, 4, 1], [0, 3, -2, 1, 5, 0]], 4), 'peel': ('wood3', [[-2, -3, -1, 3, 4, 0]], 11),
    'saw': ('steel', [[-5, 0, -1, 6, 1, 1]], 4), 'rod': ('wood3', [[0, 0, 0, 1, 5, 1], [0, 5, -4, 1, 6, 1]], 11),
    'bow': ('wood3', [[0, -3, -5, 1, -2, 5], [0, -2, -6, 1, -1, -5], [0, -2, 5, 1, -1, 6]], 2),
    'stick': ('wood3', [[0, 0, -4, 1, 1, 2]], 10), 'pail': ('steel', [[-2, -2, -6, 3, 3, -1]], 2),
    'shears': ('steel', [[-1, -1, 0, 0, 4, 1], [1, -1, 0, 2, 4, 1]], 3), 'bottle': ('glass', [[0, 0, 0, 2, 2, 5]], 2)}
SLOTS = ('shirt', 'hat', 'pants', 'apron', 'skirt', 'hair', 'kidshirt')


# The hat of each trade: (man's, woman's). A hat is a state tag (hat_<style>); the hair is always there under it.
HAT_OF = {
    'farmer': ('brim', 'bonnet'), 'baker': ('toque', 'toque'), 'miller': ('cap', 'kerchief'), 'builder': ('helmet', 'helmet'),
    'woodcutter': ('cap', 'kerchief'), 'quarrier': ('helmet', 'kerchief'), 'sawyer': ('cap', 'kerchief'), 'fisher': ('beanie', 'beanie'),
    'hunter': ('feather', 'feather'), 'cowherd': ('brim', 'bonnet'), 'cheesemaker': ('toque', 'kerchief'), 'courier': ('cap', 'kerchief'),
    'mason': ('cap', 'kerchief'), 'wheelwright': ('cap', 'kerchief'), 'trader': ('cap', 'bonnet'), 'tailor': ('cap', 'bonnet'),
    'apothecary': ('hood', 'hood'), 'charcoal burner': ('cap', 'kerchief'), 'miner': ('helmet_lamp', 'helmet_lamp'), 'ironsmith': ('cap', 'kerchief'),
    'pig keeper': ('brim', 'bonnet'), 'herbalist': ('brim', 'bonnet'), 'beekeeper': ('hood', 'hood'), 'teacher': ('cap', 'bonnet'), 'clerk': ('cap', 'kerchief'),
    'brewer': ('cap', 'kerchief'), 'healer': ('cap', 'cap'), 'guard': ('helmet', 'helmet'), 'pressman': ('cap', 'kerchief'), 'brassmaker': ('cap', 'kerchief'),
    'rune scholar': ('hood', 'hood'), 'poultry keeper': ('brim', 'bonnet'), 'forester': ('feather', 'brim'), 'chandler': ('cap', 'kerchief'),
    'shepherd': ('brim', 'bonnet'), 'butcher': ('cap', 'kerchief'), 'weaver': ('cap', 'kerchief'), 'barkeep': ('cap', 'kerchief'), 'sawyer ': ('cap', 'kerchief')}
HAT_STYLES = ('brim', 'cap', 'feather', 'toque', 'helmet', 'helmet_lamp', 'hood', 'kerchief', 'bonnet', 'beanie')


def hat_style(role, sex, kid):
    if kid:
        return 'cap'
    if not role or role == 'none' or role not in HAT_OF:
        return None
    return HAT_OF[role][1 if sex == 'f' else 0]


def mix_hex(a, b, t=0.5):
    """A colour between two '#rrggbb' strings (the dress of a woman comes from her trade's shirt and trousers)."""
    ai, bi = int(a[1:], 16), int(b[1:], 16)
    out = 0
    for sh in (16, 8, 0):
        out |= int(((ai >> sh) & 255) * (1 - t) + ((bi >> sh) & 255) * t) << sh
    return '#%06x' % out


def add_hats(sp, c, cx, zh, H):
    """Every hat shape, each as its own state tag, on a head 6 wide and 5 deep whose top is z = zh + H."""
    top = zh + H
    hat, trim = c('hat'), 'belt'
    t = 'hat_brim'
    sp.disc(cx, 20.5, top - 1, 6.8, 6.4, hat, t)
    sp.box(cx - 3, 18, top, cx + 3, 23, top + 3, hat, t)
    sp.box(cx - 3, 18, top, cx + 3, 23, top + 1, trim, t)
    sp.box(cx - 2, 19, top + 3, cx + 2, 22, top + 4, hat, t)
    t = 'hat_cap'
    sp.box(cx - 4, 17, top - 1, cx + 4, 24, top + 1, hat, t)
    sp.box(cx - 3, 18, top + 1, cx + 3, 23, top + 2, hat, t)
    sp.box(cx - 3, 24, top - 1, cx + 3, 27, top, trim, t)
    t = 'hat_feather'
    sp.box(cx - 4, 17, top - 1, cx + 4, 24, top + 1, hat, t)
    sp.box(cx - 3, 18, top + 1, cx + 3, 23, top + 2, hat, t)
    sp.box(cx - 3, 24, top - 1, cx + 3, 27, top, trim, t)
    sp.box(cx + 4, 19, top, cx + 5, 21, top + 6, 'redC', t)
    sp.box(cx + 4, 19, top + 4, cx + 6, 21, top + 7, 'redC', t)
    t = 'hat_toque'
    sp.box(cx - 3, 18, top - 1, cx + 3, 23, top + 1, hat, t)
    sp.ell(cx, 20.5, top + 3.8, 4.4, 4.0, 3.2, hat, t)
    t = 'hat_helmet'
    sp.ell(cx, 20.5, top + 0.4, 4.5, 4.2, 3.4, hat, t)
    sp.disc(cx, 20.5, top - 1, 5.6, 5.4, hat, t)
    t = 'hat_helmet_lamp'
    sp.ell(cx, 20.5, top + 0.4, 4.5, 4.2, 3.4, hat, t)
    sp.disc(cx, 20.5, top - 1, 5.6, 5.4, hat, t)
    sp.box(cx - 1, 24, top, cx + 2, 26, top + 2, 'gold', t)
    sp.box(cx - 1, 26, top, cx + 2, 27, top + 2, 'lantern', t)
    t = 'hat_hood'
    sp.box(cx - 4, 16, top, cx + 4, 24, top + 2, hat, t)
    sp.box(cx - 4, 16, zh - 2, cx - 3, 23, top, hat, t)
    sp.box(cx + 3, 16, zh - 2, cx + 4, 23, top, hat, t)
    sp.box(cx - 4, 16, zh - 3, cx + 4, 19, top, hat, t)
    t = 'hat_kerchief'
    sp.box(cx - 4, 17, top - 1, cx + 4, 23, top + 1, hat, t)
    sp.box(cx - 3, 22, top - 2, cx + 3, 24, top - 1, hat, t)
    sp.box(cx - 4, 16, zh - 2, cx + 4, 19, top, hat, t)
    sp.box(cx - 2, 14, top - 3, cx + 2, 17, top - 1, hat, t)
    sp.box(cx - 3, 13, top - 5, cx - 1, 15, top - 2, hat, t)
    sp.box(cx + 1, 13, top - 5, cx + 3, 15, top - 2, hat, t)
    t = 'hat_bonnet'
    sp.ell(cx, 20.5, top, 4.6, 4.3, 3.0, hat, t)
    sp.box(cx - 4, 22, top - 2, cx + 4, 27, top, hat, t)
    sp.box(cx - 4, 17, top - 2, cx + 4, 23, top - 1, 'redC', t)
    sp.box(cx - 1, 26, top - 1, cx + 2, 27, top + 1, 'redC', t)
    t = 'hat_beanie'
    sp.ell(cx, 20.5, top + 0.2, 4.0, 3.7, 3.2, hat, t)
    sp.disc(cx, 20.5, top - 1, 4.4, 4.1, trim, t)
    sp.ell(cx, 20.5, top + 3.4, 1.4, 1.4, 1.4, 'redC', t)
    sp.mark_state(*['hat_' + h for h in HAT_STYLES])


def build_person(role, sex='m', kid=False, resolve=None, tool=None, star=True, belly=0):
    """One villager. Colours are slots ('@shirt', '@hat' ...) until `resolve` (a {slot: '#rrggbb'}) fills them in."""
    c = (lambda s: resolve[s]) if resolve else (lambda s: '@' + s)
    sid = 'villager-' + (role or 'plain').replace(' ', '-') + ('-kid' if kid else '-f' if sex == 'f' else '') + ('-pregnant' if belly else '')
    sp = Spec(sid, ('Child' if kid else ('Pregnant woman' if belly else 'Woman') if sex == 'f' else 'Man') + ' (' + (role or 'plain') + ')', FP)
    cx = 20
    if kid:
        L, T, H = 6, 5, 5                                   # leg, torso and head heights
    else:
        L, T, H = 9, 7, 6
    zt = L                                                  # torso base (the waist)
    zh = zt + T                                             # head base
    woman = (not kid) and sex == 'f'
    tc = c('kidshirt') if kid else c('shirt')
    if woman:
        # a dress: boots under a gathered skirt that flares from the waist to a trimmed hem, a bodice with a sash, a collar
        sp.box(cx - 2, 19, 0, cx, 22, 2, 'boot', 'legA')
        sp.box(cx, 19, 0, cx + 2, 22, 2, 'boot', 'legB')
        for z in range(2, zt + 2):
            k = (zt + 1 - z) / float(zt - 1)
            rr = 3.9 + 2.1 * k
            sp.disc(cx, 20.5, z, rr, rr * 0.88, c('apron') if z <= 3 else c('skirt'), 'body', 1)
        sp.box(cx - 3, 18, zt + 1, cx + 3, 23, zh - 1, tc, 'body')
        sp.box(cx - 4, 18, zh - 2, cx + 4, 23, zh, tc, 'body')
        sp.box(cx - 3, 17, zt + 1, cx + 3, 23, zt + 2, 'belt', 'body')
        sp.box(cx - 1, 15, zt + 1, cx + 2, 17, zt + 3, 'belt', 'body')
        sp.box(cx - 2, 22, zh - 1, cx + 2, 23, zh, 'cream', 'body')
        # puffed sleeves
        sp.box(cx - 6, 18, zh - 3, cx - 3, 22, zh, tc, 'body')
        sp.box(cx + 3, 18, zh - 3, cx + 6, 22, zh, tc, 'body')
    else:
        sp.box(cx - 3, 19, 2, cx, 22, zt, c('pants'), 'legA')
        sp.box(cx, 19, 2, cx + 3, 22, zt, c('pants'), 'legB')
        sp.box(cx - 3, 19, 0, cx, 23, 2, 'boot', 'legA')
        sp.box(cx, 19, 0, cx + 3, 23, 2, 'boot', 'legB')
        sp.box(cx - 4, 17, zt, cx + 4, 23, zh, tc, 'body')
        sp.box(cx - 4, 17, zt, cx + 4, 23, zt + 1, 'belt', 'body')
        sp.box(cx - 4, 17, zh - 1, cx + 4, 23, zh, tc, 'body')
        if not kid:
            sp.box(cx - 2, 22, zh - 1, cx + 2, 23, zh, 'cream', 'body')
    if not kid:
        sp.box(cx - 3, 23, zt + (1 if woman else -2), cx + 3, 24, zh - 1, c('apron'), 'apron')
    # a mother to be: a small bump in three sizes under the bodice (state tags; the game shows one by how far along she is)
    if woman:
        for n, p in enumerate((0.8, 1.6, 2.4), 1):
            sp.ell(cx, 23 + p - 2.6, zt + 3.0, 3.3, 2.6, 2.8, tc, 'belly%d' % n)
    # arms: left hangs; right holds the tool
    sp.box(cx - 6, 19, zh - 7 if not kid else zh - 5, cx - 4, 22, zh - 0, tc, 'armL')
    sp.box(cx - 6, 19, zh - 8 if not kid else zh - 6, cx - 4, 22, zh - 7 if not kid else zh - 5, 'skin', 'armL')
    sp.box(cx + 4, 19, zh - 7 if not kid else zh - 5, cx + 6, 22, zh - 0, tc, 'armR')
    sp.box(cx + 4, 19, zh - 8 if not kid else zh - 6, cx + 6, 22, zh - 7 if not kid else zh - 5, 'skin', 'armR')
    # head: face, ears, hair (a hat goes over it)
    sp.box(cx - 3, 18, zh, cx + 3, 23, zh + H, 'skin', 'head')
    sp.box(cx - 4, 20, zh + 2, cx - 3, 22, zh + 4, 'skin', 'head')
    sp.box(cx + 3, 20, zh + 2, cx + 4, 22, zh + 4, 'skin', 'head')
    sp.box(cx - 2, 22, zh + 3, cx - 1, 23, zh + 4, 'nose', 'head')
    sp.box(cx + 1, 22, zh + 3, cx + 2, 23, zh + 4, 'nose', 'head')
    sp.box(cx - 1, 22, zh + 1, cx + 1, 23, zh + 2, 'pink', 'head')
    hair = c('hair')
    sp.box(cx - 3, 17, zh + H - 1, cx + 3, 23, zh + H, hair, 'head')
    sp.box(cx - 3, 17, zh + 1, cx + 3, 19, zh + H, hair, 'head')
    if woman:
        sp.box(cx - 4, 16, zh - 4, cx + 4, 19, zh + H, hair, 'head')
        sp.box(cx - 4, 18, zh + 1, cx - 3, 21, zh + H, hair, 'head')
        sp.box(cx + 3, 18, zh + 1, cx + 4, 21, zh + H, hair, 'head')
    else:
        sp.box(cx - 4, 18, zh + H - 3, cx - 3, 21, zh + H, hair, 'head')
        sp.box(cx + 3, 18, zh + H - 3, cx + 4, 21, zh + H, hair, 'head')
    add_hats(sp, c, cx, zh, H)
    sp.box(cx - 1, 20, zh + H + 5, cx + 1, 22, zh + H + 6, 'star', 'star')
    # packs on the back: a stone, or a sack
    sp.box(cx - 3, 13, zt, cx + 3, 17, zh - 1, 'carry', 'pack')
    sp.box(cx - 3, 13, zt, cx + 3, 17, zh - 1, 'sackc', 'sack')
    # tools in the right hand, one tag each (the pose shows one)
    hx, hy, hz = cx + 5, 20, zh - 8 if not kid else zh - 6
    for name, (tcol, heads, shaft) in TOOLS.items():
        tag = 'tool_' + name
        sp.box(hx, hy, hz, hx + 1, hy + 1, hz + shaft, 'handle', tag)
        for hd in heads:
            sp.box(hx + hd[0], hy + hd[1], hz + shaft + hd[2], hx + hd[3], hy + hd[4], hz + shaft + hd[5], tcol, tag)
    allt = ['tool_' + n for n in TOOLS]
    sp.mark_state('star', 'pack', 'sack', 'apron', *allt, *[t_ for t_ in sp.tags() if t_.startswith('belly')])
    want = ('tool_' + tool) if tool in TOOLS else None
    stride = [3, 0, -3, 0]
    has_apron = bool(resolve and resolve.get('apron') and resolve['apron'] != resolve['shirt']) if resolve else True
    hs = hat_style(role, sex, kid)

    def pose(f, legs=None, up=0, carry=False, breathe=0):
        d = {}
        if legs is not None:
            d['legA'] = (0, legs, 0)
            d['legB'] = (0, -legs, 0)
            d['armL'] = (0, -legs // 2, 0)
        if breathe:
            d['body'] = (0, 0, breathe)
            d['head'] = (0, 0, breathe)
        if hs:
            d['hat_' + hs] = (0, 0, breathe)
        if want:
            d[want] = (0, 0, up)
        d['armR'] = (0, 0, up)
        if carry:
            d['sack' if role in ('courier',) else 'pack'] = (0, 0, 0)
            d['armL'] = (0, 3, 1)
            d['armR'] = (0, 3, 1)
            if want:
                d[want] = (0, 3, 1)
        if belly and woman:
            d['belly%d' % belly] = (0, 0, breathe)
        if star:
            d['star'] = (0, 0, breathe)
        if role and not kid and has_apron:
            d['apron'] = (0, 0, breathe)
        return d
    sp.anim('idle', 2, 2, 'Stands and breathes.', lambda f: pose(f, None, 0, False, [0, 1][f]), True)
    sp.anim('walk', 4, 6, 'Walks: legs and arms swing, the body bobs.', lambda f: pose(f, stride[f], 0, False, [0, 1, 0, 1][f]), True)
    sp.anim('work', 4, 5, 'Works with the tool: the arm lifts it and brings it down.', lambda f: pose(f, None, [0, 6, 6, 0][f], False, 0), True)
    sp.anim('carry', 4, 5, 'Walks with a load on the back and the arms forward.', lambda f: pose(f, stride[f], 0, True, [0, 1, 0, 1][f]), True)
    sp.meta = {'description': 'A villager at half the old size, in the clothes of a %s.' % (role or 'plain villager'),
               'prompt_original': 'A builder or worker made of boxes, eleven voxels tall at ten to the cell (as tall as a cell).',
               'prompt': 'A villager at forty voxels to the cell, about 28 tall with the hat: boots, trousers or a flared dress with a sash and hem trim, a shirt or bodice with sleeves and hands, '
               'an apron where the job has one, a face with ears and eyes, hair, a hat that belongs to the trade (straw brim, flat cap, baker\'s toque, hard hat, hood, kerchief, bonnet, woollen cap) '
               'and the tool of the job in the right hand. A woman to be a mother has a small bump in three sizes. Walks, works, and carries a load on the back.',
               'tier': 0, 'adds': []}
    return sp
