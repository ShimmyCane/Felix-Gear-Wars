"""Hi-res drawings, batch 1 of the queue (research/reimagine-queue.md): the town hall and the store (one stage each), the sawmill, the pasture and the
cheese maker (three stages each), and the cow (its own rig, used in the pasture). Forty voxels to the cell, 80 across, the +y face lit.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, lerp, solid_round, brick_wall, gable_roof, cone, grass_ground, tufts, smoke_states, smoke_frame,  # noqa: E402
                          chimney, gear_pose, wheel_pose)
from c4_hires_chain import board_wall, fence_line, timber_floor, barrel  # noqa: E402
from c4_hires_homes import plaster_wall, door_cut, window, glow_tags  # noqa: E402

Z0 = 3
PAL.update({'milkw': '#fbf7ec', 'cheeseG': '#e5c75a', 'cheeseD': '#c9a63e', 'cowP': '#8a5a3c', 'cowK': '#2c2a33', 'flower': '#f4c542', 'flower2': '#e85d8a',
            'steelD': '#8e939b', 'awning': '#c8323a', 'tally': '#efe6d0'})
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

WORKS_PROMPTS = {
    'townhall': {
        'original': 'A two-by-two town hall: stone walls, a flat dark roof with no tower, a large steel gear set in the front wall with a gold hub, a dark door below it, storybook folk style.',
        'expanded': ('A two-by-two town hall at forty voxels to the cell (80 across), one stage. Courses of grey stone on a plinth, a flat dark roof with a stone parapet and no tower. '
                     'The Great Heart gear, steel with spokes, teeth and a gold hub, is set in the front wall above a pair of tall doors with stone steps; two lamps and two windows that light at dusk. '
                     'In front, a cobbled square with a low wall, a bench and a notice board.'),
        'moving': ['the Great Heart gear turns one tooth at a time (gear)', 'the lamps and windows light at dusk (windows)']},
    'store': {
        'original': 'A two-by-two stockpile yard: stacked wooden crates on a plank floor, no roof, warm storybook folk style.',
        'expanded': ('A two-by-two store at forty voxels to the cell (80 across), one stage. A plank-floored yard inside a fence with a gate, stacks of crates, sacks and barrels under '
                     'a sloping awning of red cloth, a tally board by the gate and a hand cart. A crate is lowered onto a stack as the carriers work.'),
        'moving': ['a crate is lowered onto the stack (stack)', 'the cart backs in (cart)']},
    'sawmill': {
        'original': 'A two-by-two open sawmill shed on wooden posts, a steel saw frame with a small gear, a stack of logs on one side and fresh planks on the other, storybook folk style.',
        'expanded': ('A two-by-two sawmill at forty voxels to the cell (80 across), three stages. An open shed on stout posts under a dark roof, a steel saw blade in a timber frame over a '
                     'rail carriage that feeds a log, a small steel gear on the frame, driven by a water wheel at the side fed from a flume. Logs piled on one side, planks stacked to dry on the other.'),
        'tiers': ['Stage 1, the Saw Shed: the shed, one saw, a small gear, a water wheel, logs and planks.',
                  'Stage 2, the Twin Saw: a second saw bay, a log crane and a bigger wheel.',
                  'Stage 3, the Timber Works: a drying shed, a store room with a chimney, a big wheel.'],
        'moving': ['the blade rises and falls and the log is fed (blade)', 'the gear turns (gear)', 'the water wheel turns (wheel)', 'all together (work)']},
    'pasture': {
        'original': 'A two-by-two pasture: green grass inside a wooden fence, a steel water trough, two white cows grazing, storybook folk style.',
        'expanded': ('A two-by-two pasture at forty voxels to the cell (80 across), three stages. Green grass with flowers inside a post-and-rail fence with a gate, a wooden water trough, '
                     'a shelter for the cows, a pail by the gate, and white cows with brown patches, horns and pink udders that graze, chew and swish their tails.'),
        'tiers': ['Stage 1, the Pasture: a fenced field, a trough, a lean-to shelter and two cows.',
                  'Stage 2, the Dairy Field: a walled shelter, three cows and a hay rack.',
                  'Stage 3, the Great Pasture: a milking shed with a chimney, four cows, milk churns and a second trough.'],
        'moving': ['the cows graze and swish their tails (cows)', 'the water in the trough ripples (water)']},
    'cheesemaker': {
        'original': 'A two-by-two cheese maker: cream plaster walls, a red roof, a steel vat at the side and round golden cheese wheels on a shelf, storybook folk style.',
        'expanded': ('A two-by-two cheese maker at forty voxels to the cell (80 across), three stages. A cream plaster dairy under a red roof with a brick chimney, a steel vat at the side whose '
                     'lid lifts and steams, an open lean-to with racks of golden cheese wheels that are turned, milk pails by the door and a cold cellar hatch.'),
        'tiers': ['Stage 1, the Dairy: the dairy, a vat, a rack of cheeses, pails and a cellar hatch.',
                  'Stage 2, the Cheese House: a second vat, more racks and a bigger dairy.',
                  'Stage 3, the Great Dairy: an upper floor, a cart of milk churns and a stacked cellar.'],
        'moving': ['the vat lid rises and steam shows (vat)', 'the cheeses are turned on the racks (turn)']},
    'cow': {
        'original': 'Two white cows grazing in the pasture (first pass: two white blocks).',
        'expanded': 'A cow at forty voxels to the cell: a white body with brown patches, four legs with dark hooves, horns, floppy ears, a pink muzzle and udder, a tail with a tuft. It stands, walks, grazes and chews.',
        'moving': ['grazes', 'chews', 'swishes its tail']},
}
DISPLAY = {'townhall': 'Town hall', 'store': 'Store', 'sawmill': 'Sawmill', 'pasture': 'Pasture', 'cheesemaker': 'Cheese maker'}
TIER_NAMES = {'sawmill': ['The Saw Shed', 'The Twin Saw', 'The Timber Works'], 'pasture': ['The Pasture', 'The Dairy Field', 'The Great Pasture'],
              'cheesemaker': ['The Dairy', 'The Cheese House', 'The Great Dairy']}


def meta(sp, key, t, descs):
    P = WORKS_PROMPTS[key]
    if 'tiers' in P:
        sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][t - 1], 'tier': t, 'adds': P['tiers'][:t]}
    else:
        sp.meta = {'description': descs[0], 'prompt_original': P['original'], 'prompt': P['expanded'], 'tier': 0, 'adds': []}
    return sp


def cobbles(sp, x0, y0, x1, y1, seed=3):
    R = Raster()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if hf(x // 3, y // 3, seed) > .08:
                R.set(x, y, 1, col('path') if (x // 3 + y // 3) % 2 else col('path2'))
                R.set(x, y, 0, col('path'))
    sp.raster(R)


# ------------------------------------------------------------------ the town hall

def build_townhall():
    sp = Spec('townhall4x', 'Town hall', 80)
    grass_ground(sp)
    cobbles(sp, 6, 46, 74, 78, 5)
    tufts(sp, lambda x, y: y < 44 or x < 4 or x > 76, 30, 151)
    x0, x1, y0, y1 = 8, 62, 8, 40
    zw = Z0 + 22
    W = Raster()
    brick_wall(W, x0, y0, Z0, x1, y1, zw, stone=('stone', 'stone2', 'stone3'))
    # tall double doors under the gear, steps
    dx = 35
    for z in range(Z0, Z0 + 13):
        for x in range(dx - 6, dx + 6):
            top = z - Z0
            lim = 6.0 if top < 8 else 6.0 - ((top - 7) ** 2) * .3
            if abs(x + .5 - dx) < lim:
                W.set(x, y1 - 1, z, col('door') if (x - dx) % 3 else col('wood2'))
                if x == dx - 1 or x == dx:
                    W.set(x, y1 - 1, z, col('dark'))
    for z in range(Z0, Z0 + 15):
        for x in (dx - 7, dx + 6):
            W.set(x, y1 - 1, z, col('stone3'))
    for x in range(dx - 7, dx + 7):
        W.set(x, y1 - 1, Z0 + 14, col('stone3'))
    for k in range(3):
        for x in range(dx - 9 + k, dx + 9 - k):
            for y in range(y1, y1 + 3 - k):
                W.set(x, y, Z0 + k, col('plinth') if (x + y) % 3 else col('stone3'))
    sp.raster(W)
    # windows and lamps; a flat roof with a parapet
    wins = []
    for wx in (14, 24, 43, 53):
        wins += [(x, y1 - 1, z) for (x, z) in window(sp, wx, y1 - 1, Z0 + 6, 5, 8)]
    R = Raster()
    for y in range(y0 - 2, y1 + 2):
        for x in range(x0 - 2, x1 + 2):
            R.set(x, y, zw, col('darkRoof') if hf(x // 2, y // 2, 4) > .2 else col('slate'))
            R.set(x, y, zw + 1, col('darkRoof'))
    for y in range(y0 - 2, y1 + 2):
        for x in range(x0 - 2, x1 + 2):
            if x in (x0 - 2, x1 + 1) or y in (y0 - 2, y1 + 1):
                for z in (zw + 2, zw + 3):
                    R.set(x, y, z, col('stone') if (x + y + z) % 5 else col('stone2'))
    sp.raster(R)
    # the Great Heart gear, in four poses
    for k in range(4):
        G = Raster()
        gear_pose(G, 35, Z0 + 31 - 0, y1, 9.0, 12, k * (360.0 / 12 / 4), thick=2)
        sp.raster(G, 'gear%d' % k)
    sp.mark_state('gear0', 'gear1', 'gear2', 'gear3')
    sp.box(23, y1, Z0 + 21, 47, y1 + 1, Z0 + 22, 'stone3')
    # lamps at the door, lit and unlit
    for lx in (dx - 9, dx + 8):
        sp.box(lx, y1 + 1, Z0 + 8, lx + 1, y1 + 2, Z0 + 14, 'wood2')
        sp.box(lx - 1, y1 + 1, Z0 + 14, lx + 2, y1 + 2, Z0 + 17, 'dark')
    lit = [(lx - 0, y1 + 1, Z0 + 15) for lx in (dx - 9, dx + 8)]
    glow_tags(sp, wins + lit)
    # the square: a low wall, a bench, a notice board
    wl = Raster()
    brick_wall(wl, 6, 74, Z0, 74, 77, Z0 + 4, stone=('stone', 'stone2', 'stone3'))
    for z in range(Z0, Z0 + 6):
        for x in range(33, 47):
            for y in range(74, 77):
                wl.erase(x, y, z)
    sp.raster(wl)
    for bx in (12, 56):
        sp.box(bx, 56, Z0, bx + 12, 59, Z0 + 3, 'wood3')
        sp.box(bx, 59, Z0 + 3, bx + 12, 60, Z0 + 7, 'wood2')
        for px in (bx, bx + 11):
            sp.box(px, 56, Z0, px + 1, 59, Z0 + 3, 'wood2')
    sp.box(62, 46, Z0, 64, 48, Z0 + 14, 'wood2')
    sp.box(66, 46, Z0, 68, 48, Z0 + 14, 'wood2')
    sp.box(61, 46, Z0 + 8, 69, 47, Z0 + 14, 'wood3')
    for k in range(3):
        sp.box(62 + k * 2, 45, Z0 + 9 + (k % 2), 64 + k * 2, 46, Z0 + 12, 'tally')
    sp.box(33, 62, Z0, 47, 63, Z0 + 1, 'stone3')
    sp.anim('idle', 1, 1, 'Stands still: the gear at rest.', lambda f: {'gear0': (0, 0, 0)}, True)
    sp.anim('gear', 4, 2, 'The Great Heart gear turns one tooth at a time, the hub staying still.', lambda f: {'gear%d' % f: (0, 0, 0)}, True)
    sp.anim('windows', 5, 1, 'At dusk the lamps and windows come on: the windows light first, then the lamps.', lambda f: dict({'gear0': (0, 0, 0)}, **({'glowA': (0, 0, 0)} if f >= 2 else {}), **({'glowC': (0, 0, 0)} if f == 4 else {})), True)
    sp.anim('work', 8, 2, 'The hall at dusk: the gear turns and the windows flicker.', lambda f: {'gear%d' % (f % 4): (0, 0, 0), 'glow' + 'ABAC'[f % 4]: (0, 0, 0)}, True)
    return meta(sp, 'townhall', 0, ['The Town hall: a stone hall with a flat roof, the Great Heart gear above the doors, and a cobbled square.'])


# ------------------------------------------------------------------ the store

def crate_stack(sp, x0, y0, nx, ny, nz, seed, tag='body'):
    R = Raster()
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if k > 0 and hf(i, j, k, seed) < .3:
                    continue
                cx, cy, cz = x0 + i * 7, y0 + j * 7, Z0 + 1 + k * 6
                for z in range(cz, cz + 6):
                    for y in range(cy, cy + 6):
                        for x in range(cx, cx + 6):
                            edge = (x in (cx, cx + 5)) + (y in (cy, cy + 5)) + (z in (cz, cz + 5))
                            R.set(x, y, z, col('wood2') if edge >= 2 else col('crate') if (x + y + z) % 7 else col('planks'))
    sp.raster(R, tag)


def build_store():
    sp = Spec('store4x', 'Store', 80)
    grass_ground(sp)
    P = Raster()
    for y in range(8, 72):
        for x in range(6, 74):
            P.set(x, y, 2, col('planks') if (x // 4 + y) % 5 else col('wood3'))
            P.set(x, y, 1, col('wood2'))
    sp.raster(P)
    tufts(sp, lambda x, y: x < 5 or x > 75 or y < 6 or y > 73, 14, 161)
    fence_line(sp, 4, 6, 76, 6)
    fence_line(sp, 4, 6, 4, 74)
    fence_line(sp, 76, 6, 76, 74)
    fence_line(sp, 4, 74, 76, 74, gap=(34, 46))
    # an awning on posts over the back: sloping red cloth
    for px in (10, 34, 58):
        sp.box(px, 10, Z0 + 1, px + 2, 12, Z0 + 18, 'wood2')
        sp.box(px, 30, Z0 + 1, px + 2, 32, Z0 + 12, 'wood2')
    aw = Raster()
    for k in range(22):
        y = 9 + k
        z = Z0 + 18 - int(k * 6 / 21)
        for x in range(8, 70):
            c = col('awning') if (x // 5) % 2 == 0 else col('cream')
            aw.set(x, y, z, c)
            aw.set(x, y, z - 1, c)
    sp.raster(aw)
    crate_stack(sp, 10, 14, 4, 2, 2, 1)
    crate_stack(sp, 40, 14, 3, 2, 3, 2)
    crate_stack(sp, 12, 44, 2, 2, 2, 3)
    for (bx, by) in ((56, 40), (62, 44), (58, 50)):
        barrel(sp, bx, by, Z0 + 1, 'body', 3.6, 8)
    for (sx, sy) in ((18, 62), (24, 64), (30, 60)):
        sp.ell(sx, sy, Z0 + 3, 3.6, 3.2, 3.0, 'cream')
        sp.ell(sx, sy, Z0 + 5, 2.6, 2.2, 1.6, 'sail')
    # the tally board by the gate, a hand cart that backs in
    sp.box(48, 66, Z0 + 1, 50, 68, Z0 + 14, 'wood2')
    sp.box(62, 66, Z0 + 1, 64, 68, Z0 + 14, 'wood2')
    sp.box(47, 66, Z0 + 7, 65, 67, Z0 + 14, 'wood3')
    for k in range(5):
        sp.box(49 + k * 3, 65, Z0 + 9, 51 + k * 3, 66, Z0 + 12, 'tally')
    sp.box(30, 56, Z0 + 3, 44, 66, Z0 + 4, 'planks', 'cart')
    for (a, b, c_, d) in ((0, 0, 14, 1), (0, 9, 14, 10), (0, 0, 1, 10), (13, 0, 14, 10)):
        sp.box(30 + a, 56 + b, Z0 + 4, 30 + c_, 56 + d, Z0 + 8, 'wood2', 'cart')
    for wx in (33, 41):
        for wy in (55.0, 67.0):
            sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark', 'cart')
    sp.box(44, 60, Z0 + 3, 54, 61, Z0 + 4, 'wood2', 'cart')
    sp.box(44, 63, Z0 + 3, 54, 64, Z0 + 4, 'wood2', 'cart')
    sp.box(31, 57, Z0 + 4, 43, 65, Z0 + 7, 'crate', 'cart')
    # one crate that is lowered onto the stack
    sp.box(44, 30, Z0 + 18, 50, 36, Z0 + 24, 'crate', 'crate')
    sp.box(44, 30, Z0 + 18, 50, 31, Z0 + 24, 'wood2', 'crate')
    sp.box(46, 32, Z0 + 24, 48, 34, Z0 + 32, 'rope', 'crate')
    sp.state.add('crate')
    cart = lambda f: {'cart': (0, [0, -1, -2, -3, -4, -3, -2, -1][f % 8], 0)}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {}, True)
    sp.anim('stack', 8, 2, 'A carrier lowers a crate onto the stack, a step at a time.', lambda f: dict({'crate': (0, 0, -[0, 2, 4, 6, 8, 10, 12, 12][f])}), True)
    sp.anim('cart', 8, 2, 'The hand cart backs up to the stack and pulls out again.', lambda f: dict(cart(f)), True)
    sp.anim('work', 8, 2, 'The yard at work: a crate is lowered and the cart moves.', lambda f: dict({'crate': (0, 0, -[0, 2, 4, 6, 8, 10, 12, 12][f])}, **cart(f)), True)
    return meta(sp, 'store', 0, ['The Store: a plank yard of crates, sacks and barrels under a red awning, with a tally board and a hand cart.'])


# ------------------------------------------------------------------ the sawmill

def build_sawmill(t):
    sp = Spec('sawmill4x-t%d' % t, 'Sawmill, tier %d' % t, 80)
    grass_ground(sp)
    # sawdust and trampled earth round the shed
    Y = Raster()
    for y in range(6, 76):
        for x in range(4, 76):
            if hf(x // 3, y // 3, 11) > .25 and (y > 40 or x < 50):
                Y.set(x, y, 1, col('path2') if hf(x, y, 12) > .4 else col('dirt'))
    sp.raster(Y)
    tufts(sp, lambda x, y: y > 60 or x < 4 or x > 74, 24, 171 + t)
    sx1 = 52 if t < 2 else 54
    # the floor and posts of the open shed
    sp.box(6, 12, 2, sx1, 38, Z0, 'planks')
    for (px, py) in ((6, 12), (6, 36), (sx1 - 2, 12), (sx1 - 2, 36), (28, 36), (28, 12)):
        sp.box(px, py, Z0, px + 3, py + 3, Z0 + 20, 'wood2')
    sp.box(6, 12, Z0 + 19, sx1, 15, Z0 + 21, 'wood')
    sp.box(6, 36, Z0 + 19, sx1, 39, Z0 + 21, 'wood')
    W = Raster()
    board_wall(W, 6, 10, Z0, sx1, 12, Z0 + 19, boards=('wood', 'wood3', 'wood2'), batten='wood2', fill='wood')
    sp.raster(W)
    Rr = Raster()
    gable_roof(Rr, 6, 10, sx1, 40, Z0 + 21, pitch=0.8, overhang=2, cols=('darkRoof', 'roof2', 'wood2'), gable_fill='wood2')
    sp.raster(Rr)
    # the saw frame: two uprights, a top beam, a blade that rises and falls, rails and a carriage with a log
    def saw_frame(cx, tag_blade, tag_car):
        sp.box(cx - 8, 22, Z0, cx - 6, 24, Z0 + 18, 'wood2')
        sp.box(cx + 6, 22, Z0, cx + 8, 24, Z0 + 18, 'wood2')
        sp.box(cx - 8, 22, Z0 + 16, cx + 8, 24, Z0 + 18, 'wood')
        sp.box(cx - 8, 22, Z0 + 3, cx + 8, 24, Z0 + 5, 'wood')
        B = Raster()
        for z in range(Z0 + 5, Z0 + 16):
            for x in range(cx - 4, cx + 4):
                B.set(x, 22, z, col('steel') if (z + x) % 4 else col('steelD'))
        for z in range(Z0 + 5, Z0 + 16, 2):
            B.set(cx + 4, 22, z, col('steelD'))
            B.set(cx - 5, 22, z, col('steelD'))
        sp.raster(B, tag_blade)
        sp.box(cx - 5, 12, Z0 + 1, cx - 3, 38, Z0 + 3, 'wood2')
        sp.box(cx + 3, 12, Z0 + 1, cx + 5, 38, Z0 + 3, 'wood2')
        sp.box(cx - 6, 14, Z0 + 3, cx + 6, 28, Z0 + 5, 'wood', tag_car)
        sp.box(cx - 5, 14, Z0 + 5, cx + 5, 30, Z0 + 10, 'trunk', tag_car)
        sp.box(cx - 4, 30, Z0 + 6, cx + 4, 31, Z0 + 9, 'wood3', tag_car)
    saw_frame(18 if t >= 2 else 24, 'blade', 'carriage')
    if t >= 2:
        saw_frame(38, 'blade2', 'carriage2')
    # the small gear on the frame, in four poses (it faces +y)
    gcx = 24 if t < 2 else 18
    for k in range(4):
        G = Raster()
        gear_pose(G, gcx + 8, Z0 + 17, 25, 4.0, 8, k * 11.25, thick=2, body='iron')
        sp.raster(G, 'gear%d' % k)
    sp.mark_state('gear0', 'gear1', 'gear2', 'gear3')
    # the water wheel on the right, a flume feeding it, a stream below
    r = {1: 9, 2: 10, 3: 12}[t]
    wcz = Z0 + r + 1
    for k in range(6):
        Wr = Raster()
        wheel_pose(Wr, sx1 + 2, 26, wcz, r, k * 7.5)
        sp.raster(Wr, 'wheel%d' % k)
    sp.mark_state(*['wheel%d' % k for k in range(6)])
    sp.box(sx1 + 1, 10, Z0 + 2 * r + 2, sx1 + 10, 36, Z0 + 2 * r + 4, 'wood2')
    sp.box(sx1 + 2, 12, Z0 + 2 * r + 4, sx1 + 9, 34, Z0 + 2 * r + 5, 'water')
    for yy in (12, 24, 34):
        sp.box(sx1 + 2, yy, Z0 + 3, sx1 + 4, yy + 2, Z0 + 2 * r + 2, 'wood2')
    S_ = Raster()
    for y in range(14, 40):
        for x in range(sx1 - 2, 78):
            S_.set(x, y, 2, col('water') if hf(x // 2, y // 2, 3) > .25 else col('water2'))
            S_.set(x, y, 1, col('water'))
    sp.raster(S_)
    # logs on the left, planks stacked to dry on the right
    lg = Raster()
    for k in range(3):
        for j in range(5 - k):
            ly, lz = 44 + j * 5 + k * 2, Z0 + k * 4
            for yy in range(ly, ly + 4):
                for xx in range(6, 26):
                    for zz in range(lz, lz + 4):
                        if (yy - ly - 1.5) ** 2 + (zz - lz - 1.5) ** 2 <= 4:
                            lg.set(xx, yy, zz, col('trunk') if xx < 25 else col('wood3'))
    sp.raster(lg)
    pl = Raster()
    for k in range(7):
        for j in range(2):
            for x in range(38, 60):
                for y in range(48 + j * 12, 58 + j * 12):
                    pl.set(x, y, Z0 + k * 2, col('planks') if (x + y) % 4 else col('wood3'))
                    pl.set(x, y, Z0 + k * 2 + 1, col('planks'))
            for x in (40, 56):
                for y in range(48 + j * 12, 58 + j * 12):
                    pl.set(x, y, Z0 + k * 2 + 1, col('wood2'))
    sp.raster(pl)
    if t >= 2:
        # a log crane: a jib that lifts a log
        sp.box(8, 62, Z0, 11, 65, Z0 + 26, 'wood2')
        sp.box(8, 62, Z0 + 24, 28, 65, Z0 + 26, 'wood')
        sp.box(26, 63, Z0 + 12, 27, 64, Z0 + 24, 'rope', 'crane')
        sp.box(22, 61, Z0 + 8, 32, 66, Z0 + 12, 'trunk', 'crane')
        for k in range(5):
            sp.box(10 + k, 62, Z0 + 18 + k, 12 + k, 65, Z0 + 19 + k, 'wood3')
    if t >= 3:
        # a drying shed and a store room with a chimney
        for (px, py) in ((60, 46), (74, 46), (60, 72), (74, 72)):
            sp.box(px, py, Z0, px + 2, py + 2, Z0 + 14, 'wood2')
        for k in range(6):
            sp.box(59, 45 + k * 2, Z0 + 13 + k // 2, 77, 74, Z0 + 14 + k // 2, 'roof2' if k % 2 else 'darkRoof')
        Wl = Raster()
        plaster_wall(Wl, 58, 3, Z0, 78, 10, Z0 + 12)
        sp.raster(Wl)
        Rl = Raster()
        gable_roof(Rl, 58, 3, 78, 10, Z0 + 12, pitch=0.9, overhang=2)
        sp.raster(Rl)
        chimney(sp, 62, 4, 4, 20)
        smoke_states(sp, [(64, 6, Z0 + 22)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # sawdust chips fly from the blade
    ch = Raster()
    for k in range(6):
        ch.set(22 + k * 2, 26 + (k % 2), Z0 + 5 + (k % 3), col('chip'))
    sp.raster(ch, 'chips')
    sp.mark_state('chips')
    hasb2 = t >= 2

    def saw(f):
        d = {'blade': (0, 0, [0, 3, 6, 3][f % 4]), 'carriage': (0, [0, 1, 2, 3][f % 4], 0)}
        if hasb2:
            d['blade2'] = (0, 0, [3, 6, 3, 0][f % 4])
            d['carriage2'] = (0, [1, 2, 3, 0][f % 4], 0)
        return d
    wheel = lambda f: {'wheel%d' % (f % 6): (0, 0, 0)}
    gear = lambda f: {'gear%d' % (f % 4): (0, 0, 0)}
    crane = lambda f: {'crane': (0, 0, [0, 2, 4, 6, 8, 6, 4, 2][f % 8])} if t >= 2 else {}
    sm = (lambda f: smoke_frame(f, 6, 'sm', 2, 3)) if t >= 3 else (lambda f: {})
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict(wheel(0), **gear(0)), True)
    sp.anim('blade', 4, 4, 'The blade goes up and down in four steps; the log is fed along the carriage.', lambda f: dict(wheel(0), **gear(0), **saw(f), **({'chips': (0, 0, 0)} if f % 4 in (1, 2) else {})), True)
    sp.anim('gear', 4, 2, 'The small gear on the frame turns one tooth at a time.', lambda f: dict(wheel(0), **gear(f)), True)
    sp.anim('wheel', 6, 3, 'The water wheel turns in the stream.', lambda f: dict(wheel(f), **gear(f)), True)
    sp.anim('work', 12, 4, 'The sawmill at work: the wheel turns, the gear turns, the blade saws and chips fly.', lambda f: dict(wheel(f), **gear(f), **saw(f), **crane(f), **sm(f), **({'chips': (0, 0, 0)} if f % 4 in (1, 2) else {})), True)
    return meta(sp, 'sawmill', t, ['The Saw Shed: an open shed with a saw, a gear and a water wheel, logs and planks.',
                                   'The Twin Saw: a second saw bay, a log crane and a bigger wheel.',
                                   'The Timber Works: a drying shed, a store room with a chimney and a big wheel.'])


# ------------------------------------------------------------------ the cow (its own rig)

def add_cow(sp, cx, cy, z0, body='body', head='head', tail='tail', legs=None, seed=0, facing=1):
    """A cow facing +y: white with brown patches, horns, ears, a pink muzzle and udder. Parts are tagged body, head and tail."""
    f = facing
    lt = legs or (body, body)
    sp.ell(cx, cy, z0 + 11, 4.6, 8.6, 4.4, 'milkw', body)
    sp.ell(cx, cy - 1, z0 + 9, 4.2, 7.4, 3.2, 'cream', body)
    for k in range(5):
        px, py, pz = cx + (hf(seed, k, 1) - .5) * 7, cy + (hf(seed, k, 2) - .5) * 12, z0 + 12 + hf(seed, k, 3) * 2.5
        sp.ell(px, py, pz, 2.4 + hf(seed, k, 4) * 1.6, 2.6 + hf(seed, k, 5) * 1.8, 1.6, 'cowP' if k % 3 else 'cowK', body)
    for i, (dx, dy) in enumerate(((-3, -6.5), (2, -6.5), (-3, 5.5), (2, 5.5))):
        sp.box(int(cx + dx), int(cy + dy * f), z0 + 1, int(cx + dx) + 2, int(cy + dy * f) + 2, z0 + 8, 'milkw', lt[i % 2])
        sp.box(int(cx + dx), int(cy + dy * f), z0, int(cx + dx) + 2, int(cy + dy * f) + 2, z0 + 2, 'dark', lt[i % 2])
    sp.box(int(cx - 2), int(cy - 6), z0 + 5, int(cx + 2), int(cy - 2), z0 + 8, 'pink', body)      # the udder
    hy = cy + 10.5 * f
    sp.ell(cx, hy, z0 + 12, 3.2, 3.4, 3.0, 'milkw', head)
    sp.box(int(cx - 2), int(hy + (2.4 if f > 0 else -4.4)), z0 + 10, int(cx + 2), int(hy + (4.6 if f > 0 else -2.4)), z0 + 13, 'pink', head)
    sp.box(int(cx - 1), int(hy + (4 if f > 0 else -4.6)), z0 + 11, int(cx), int(hy + (4.6 if f > 0 else -4)) + 1, z0 + 12, 'nose', head)
    sp.box(int(cx + 1), int(hy + (4 if f > 0 else -4.6)), z0 + 11, int(cx + 2), int(hy + (4.6 if f > 0 else -4)) + 1, z0 + 12, 'nose', head)
    for ex in (-4, 3):
        sp.box(int(cx + ex), int(hy), z0 + 13, int(cx + ex) + 1, int(hy) + 2, z0 + 15, 'cowP', head)
    for hx_ in (-3, 2):
        sp.box(int(cx + hx_), int(hy) - 1, z0 + 14, int(cx + hx_) + 1, int(hy) + 1, z0 + 17, 'cream', head)
    for ex in (-2, 1):
        sp.box(int(cx + ex), int(hy + 2.4 * f), z0 + 13, int(cx + ex) + 1, int(hy + 3.4 * f), z0 + 14, 'nose', head)
    ty = cy - 9.2 * f
    sp.box(int(cx), int(ty - (1 if f > 0 else 0)), z0 + 5, int(cx) + 1, int(ty + (1 if f > 0 else 2)), z0 + 14, 'cowK', tail)
    sp.box(int(cx) - 1, int(ty - 1), z0 + 3, int(cx) + 2, int(ty + 1), z0 + 6, 'cowP', tail)


def build_cow():
    sp = Spec('cow', 'Cow', 40)
    add_cow(sp, 20, 18, 0, 'body', 'head', 'tail', ('legA', 'legB'), seed=3)
    walk = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    sp.anim('idle', 2, 2, 'Stands: the tail swishes.', lambda f: {'tail': (f, 0, 0)}, True)
    sp.anim('walk', 4, 4, 'Walks: legs in diagonal pairs, the head nods.', lambda f: {'legA': (0, walk[f][0], 0), 'legB': (0, walk[f][1], 0), 'head': (0, 0, [0, 1, 0, 1][f]), 'body': (0, 0, [0, 1, 0, 1][f])}, True)
    sp.anim('graze', 6, 2, 'Lowers its head to the grass, tears a mouthful and lifts it.', lambda f: {'head': (0, [0, 2, 3, 3, 2, 0][f], [0, -4, -8, -8, -4, 0][f])}, True)
    sp.anim('chew', 4, 3, 'Stands and chews: the head moves a little side to side.', lambda f: {'head': ([0, 1, 0, -1][f], 0, 0), 'tail': (0, 0, 0)}, True)
    sp.meta = {'description': 'A white cow with brown patches, horns and a pink udder.', 'prompt_original': WORKS_PROMPTS['cow']['original'], 'prompt': WORKS_PROMPTS['cow']['expanded'], 'tier': 0, 'adds': []}
    return sp


# ------------------------------------------------------------------ the pasture

def build_pasture(t):
    sp = Spec('pasture4x-t%d' % t, 'Pasture, tier %d' % t, 80)
    grass_ground(sp)
    # lush grass and flowers
    R = Raster()
    for y in range(4, 76):
        for x in range(4, 76):
            r = hf(x, y, 21)
            if r < .16:
                R.set(x, y, 2, col('grass3'))
            if r > .985:
                R.set(x, y, 2, col('flower') if (x + y) % 2 else col('flower2'))
    sp.raster(R)
    fence_line(sp, 2, 2, 78, 2)
    fence_line(sp, 2, 2, 2, 76)
    fence_line(sp, 76, 2, 76, 76)
    fence_line(sp, 2, 76, 78, 76, gap=(34, 46))
    # the water trough
    sp.box(54, 52, Z0, 72, 58, Z0 + 4, 'wood2')
    sp.box(55, 53, Z0 + 2, 71, 57, Z0 + 4, 'water')
    for k in range(2):
        W2 = Raster()
        for x in range(57 + k * 4, 69, 6):
            W2.set(x, 54 + k, Z0 + 3, col('water3'))
            W2.set(x + 1, 55 + k, Z0 + 3, col('water3'))
        sp.raster(W2, 'wr%d' % k)
    sp.mark_state('wr0', 'wr1')
    # the shelter at the back
    if t == 1:
        for (px, py) in ((6, 6), (6, 22), (36, 6), (36, 22)):
            sp.box(px, py, Z0, px + 2, py + 2, Z0 + 12 if py < 10 else Z0 + 8, 'wood2')
        for k in range(10):
            sp.box(5, 5 + k * 2, Z0 + 12 - k * 0 - k // 2, 39, 8 + k * 2, Z0 + 13 - k // 2, 'thatch' if k % 2 else 'thatch2')
        sp.box(8, 8, 2, 34, 22, Z0 + 1, 'straw')
    else:
        Wl = Raster()
        board_wall(Wl, 6, 6, Z0, 42 if t == 2 else 48, 24, Z0 + 11, boards=('wood', 'wood3', 'wood2'), batten='wood2', fill='wood') if t == 2 else brick_wall(Wl, 6, 6, Z0, 48, 24, Z0 + 11, stone=('stone', 'stone2', 'stone3'))
        for z in range(Z0, Z0 + 9):
            for x in range(18, 26):
                Wl.set(x, 23, z, col('dark'))
        sp.raster(Wl)
        Rr = Raster()
        gable_roof(Rr, 6, 6, 42 if t == 2 else 48, 24, Z0 + 11, pitch=1.0, overhang=2, cols=('thatch', 'thatch2', 'wheatD') if t == 2 else ('roof', 'roof2', 'roof3'))
        sp.raster(Rr)
        if t >= 3:
            chimney(sp, 40, 8, 4, 16)
            smoke_states(sp, [(42, 10, Z0 + 18)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    if t >= 2:
        sp.box(56, 34, Z0, 70, 37, Z0 + 6, 'wood2')
        for k in range(5):
            sp.box(57 + k * 3, 34, Z0 + 3, 58 + k * 3, 37, Z0 + 8, 'wood')
        sp.box(57, 35, Z0 + 5, 69, 36, Z0 + 7, 'straw')
    if t >= 3:
        for k in range(3):
            sp.box(8 + k * 6, 66, Z0, 12 + k * 6, 70, Z0 + 9, 'steel')
            sp.box(8 + k * 6, 66, Z0 + 9, 12 + k * 6, 70, Z0 + 11, 'steelD')
            sp.box(9 + k * 6, 67, Z0 + 11, 11 + k * 6, 69, Z0 + 12, 'milkw')
        sp.box(54, 62, Z0, 70, 66, Z0 + 4, 'wood2')
        sp.box(55, 63, Z0 + 2, 69, 65, Z0 + 4, 'water')
    # a pail and a stool by the gate
    sp.box(26, 68, Z0, 30, 72, Z0 + 5, 'steel')
    sp.box(27, 69, Z0 + 5, 29, 71, Z0 + 6, 'milkw')
    sp.disc(22, 70, Z0, 2.6, 2.6, 'wood3', 'body', 3)
    # the cows: each has a body, a head and a tail tag
    cows = {1: [(30, 44, 1), (54, 28, -1)], 2: [(28, 42, 1), (52, 24, -1), (64, 46, 1)], 3: [(26, 42, 1), (50, 24, -1), (62, 44, 1), (40, 60, -1)]}[t]
    for i, (cx, cy, f) in enumerate(cows):
        add_cow(sp, cx, cy, Z0, 'cw%d' % i, 'cw%dh' % i, 'cw%dt' % i, None, seed=i + 3, facing=f)
    n = len(cows)

    def graze(f, moving=True):
        d = {}
        for i in range(n):
            k = (f + i * 2) % 6
            d['cw%dh' % i] = (0, [0, 2, 3, 3, 2, 0][k] * cows[i][2], [0, -4, -8, -8, -4, 0][k])
            d['cw%dt' % i] = ([0, 1, 1, 0, -1, -1][(f + i) % 6], 0, 0)
            d['cw%d' % i] = (0, 0, 0)
        return d
    sp.anim('idle', 1, 1, 'Stands still: the cows stand in the grass.', lambda f: {}, True)
    sp.anim('cows', 6, 2, 'The cows lower their heads to graze and swish their tails, each on its own beat.', graze, True)
    sp.anim('water', 4, 2, 'The water in the trough ripples.', lambda f: {'wr%d' % (f % 2): (0, 0, 0)}, True)
    sp.anim('work', 6, 2, 'The pasture at work: the cows graze, the water ripples.', lambda f: dict(graze(f), **{'wr%d' % (f % 2): (0, 0, 0)}, **(smoke_frame(f, 6, 'sm', 2, 3) if t >= 3 else {})), True)
    return meta(sp, 'pasture', t, ['The Pasture: a fenced field, a trough, a lean-to shelter and two cows.',
                                   'The Dairy Field: a walled shelter, three cows and a hay rack.',
                                   'The Great Pasture: a milking shed, four cows, milk churns and a second trough.'])


# ------------------------------------------------------------------ the cheese maker

def cheese_wheel(R, cx, cy, z, r=3.6, h=3, mark=False):
    for zz in range(z, z + h):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                d = math.hypot(x + .5 - cx, y + .5 - cy)
                if d <= r:
                    R.set(x, y, zz, col('cheeseD') if d > r - 1.0 else col('cheeseG'))
    if mark:
        R.set(int(cx), int(cy), z + h - 1, col('cowP'))
        R.set(int(cx) + 1, int(cy), z + h - 1, col('cowP'))


def build_cheesemaker(t):
    sp = Spec('cheesemaker4x-t%d' % t, 'Cheese maker, tier %d' % t, 80)
    grass_ground(sp)
    cobbles(sp, 6, 44, 74, 76, 9)
    tufts(sp, lambda x, y: y < 42 or x < 4 or x > 76, 24, 181 + t)
    x0, x1, y0, y1 = 8, 42 if t < 2 else 46, 10, 38
    zw = Z0 + 12
    W = Raster()
    plaster_wall(W, x0, y0, Z0, x1, y1, zw)
    door_cut(W, 20, y1 - 1, Z0, 8, 11)
    sp.raster(W)
    wins = []
    for wx in (11, 30):
        wins += [(x, y1 - 1, z) for (x, z) in window(sp, wx, y1 - 1, Z0 + 5, 6, 6, shutters=True)]
    ztop = zw
    if t >= 3:
        U = Raster()
        timber_floor(U, x0, y0, x1, y1, zw, 11, 10)
        sp.raster(U)
        for wx in (12, 20, 32):
            wins += [(x, y1, z) for (x, z) in window(sp, wx, y1, zw + 3, 4, 5)]
        ztop = zw + 11
    Rr = Raster()
    gable_roof(Rr, x0, y0, x1, y1, ztop, pitch=1.0, overhang=2, gable_fill='cream')
    sp.raster(Rr)
    glow_tags(sp, wins)
    chimney(sp, 12, 12, 5, 28 + (11 if t >= 3 else 0))
    smoke_states(sp, [(14, 14, Z0 + 30 + (11 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the rack lean-to on the right: three shelves of cheese wheels
    rx0, rx1 = x1 + 2, 74
    for (px, py) in ((rx0, 14), (rx0, 36), (rx1 - 2, 14), (rx1 - 2, 36)):
        sp.box(px, py, Z0, px + 2, py + 2, Z0 + 14 if py < 20 else Z0 + 10, 'wood2')
    for k in range(7):
        sp.box(rx0 - 1, 13 + k * 3, Z0 + 14 - k * 0 - k // 2, rx1 + 1, 16 + k * 3, Z0 + 15 - k // 2, 'roof2' if k % 2 else 'roof')
    A = Raster()
    B = Raster()
    for lv in range(3):
        sp.box(rx0 + 1, 16, Z0 + 2 + lv * 4, rx1 - 1, 36, Z0 + 3 + lv * 4, 'wood')
        for k in range(((rx1 - rx0 - 4) // 8)):
            for j in range(2):
                cheese_wheel(A, rx0 + 5 + k * 8, 21 + j * 9, Z0 + 3 + lv * 4, 3.4, 3, False)
    sp.raster(A)
    # marks that move when the wheels are turned: two looks
    for look in range(2):
        M = Raster()
        for lv in range(3):
            for k in range(((rx1 - rx0 - 4) // 8)):
                for j in range(2):
                    M.set(rx0 + 5 + k * 8 + (2 if look else -2), 21 + j * 9, Z0 + 5 + lv * 4, col('cowP'))
                    M.set(rx0 + 5 + k * 8 + (2 if look else -2), 22 + j * 9, Z0 + 5 + lv * 4, col('cowP'))
        sp.raster(M, 'mk%d' % look)
    sp.mark_state('mk0', 'mk1')
    # the steel vat: a drum with a lid that lifts, and steam
    def vat(cx, cy, tag_lid, steam_prefix=None):
        V = Raster()
        solid_round(V, cx, cy, Z0, Z0 + 9, lambda z: 6.2, lambda x, y, z, ang, c: col('steel') if c % 4 else col('steelD'), col('steel'))
        sp.raster(V)
        sp.disc(cx, cy, Z0 + 9, 6.8, 6.8, 'steelD', tag_lid, 1)
        sp.disc(cx, cy, Z0 + 10, 5.6, 5.6, 'steel', tag_lid, 1)
        sp.box(int(cx) - 1, int(cy) - 1, Z0 + 11, int(cx) + 1, int(cy) + 1, Z0 + 13, 'dark', tag_lid)
        sp.box(int(cx) + 6, int(cy), Z0 + 2, int(cx) + 10, int(cy) + 2, Z0 + 4, 'copper')
    vat(24, 56, 'lid')
    smoke_states(sp, [(24, 56, Z0 + 12)], ages=6, rise=2.2, drift=(0.6, 0.1), r0=1.8, grow=0.4, prefix='sv', cols=['foam', 'foam', 'smoke', 'smoke', 'smoke2', 'smoke2'])
    if t >= 2:
        vat(44, 60, 'lid2')
    # pails by the door, a cold cellar hatch
    for k, (px, py) in enumerate(((10, 46), (14, 49), (30, 46))):
        sp.box(px, py, Z0, px + 4, py + 4, Z0 + 5, 'steel')
        sp.box(px + 1, py + 1, Z0 + 5, px + 3, py + 3, Z0 + 6, 'milkw')
    H = Raster()
    for z in range(Z0, Z0 + 7):
        for y in range(62, 74):
            for x in range(6, 22):
                if ((x + .5 - 14) / 8.0) ** 2 + ((y + .5 - 68) / 6.0) ** 2 + ((z - Z0 + .5) / 6.8) ** 2 <= 1:
                    H.set(x, y, z, col('grass2') if z > Z0 + 3 else col('stone2'))
    sp.raster(H)
    for z in range(Z0, Z0 + 4):
        for x in range(11, 18):
            sp.box(x, 73, z, x + 1, 74, z + 1, 'door' if (x + z) % 2 else 'wood2')
    if t >= 3:
        sp.box(52, 50, Z0 + 3, 66, 59, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 14, 1), (0, 8, 14, 9), (0, 0, 1, 9), (13, 0, 14, 9)):
            sp.box(52 + a, 50 + b, Z0 + 4, 52 + c_, 50 + d, Z0 + 7, 'wood2')
        for wx in (55, 63):
            for wy in (49.0, 60.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
        for k in range(3):
            sp.box(54 + k * 4, 52, Z0 + 4, 57 + k * 4, 56, Z0 + 11, 'steel')
            sp.box(54 + k * 4, 52, Z0 + 11, 57 + k * 4, 56, Z0 + 12, 'milkw')
    hasv2 = t >= 2
    lid = lambda f: dict({'lid': (0, 0, [0, 2, 4, 2][f % 4])}, **({'lid2': (0, 0, [2, 4, 2, 0][f % 4])} if hasv2 else {}))
    turn = lambda f: {'mk%d' % (f % 2): (0, 0, 0)}
    steam = lambda f: smoke_frame(f, 6, 'sv', 2, 3)
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict({'glowA': (0, 0, 0)}, **turn(0)), True)
    sp.anim('vat', 8, 3, 'The vat lid rises and falls and steam shows under it.', lambda f: dict({'glowA': (0, 0, 0)}, **turn(0), **lid(f), **steam(f)), True)
    sp.anim('turn', 4, 1, 'The cheeses are turned on the racks.', lambda f: dict({'glowA': (0, 0, 0)}, **turn(f)), True)
    sp.anim('work', 8, 2, 'The dairy at work: the vat steams, the cheeses are turned and the chimney smokes.', lambda f: dict({'glow' + 'ABAC'[f % 4]: (0, 0, 0)}, **turn(f // 2), **lid(f), **steam(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'cheesemaker', t, ['The Dairy: a cream dairy, a steel vat, a rack of cheeses, pails and a cellar hatch.',
                                       'The Cheese House: a second vat, a bigger dairy and more racks.',
                                       'The Great Dairy: an upper floor, a cart of milk churns.'])
