"""Hi-res drawings for the chain to the tavern (level 2-3): the barn (grain to feed), the pig sty (feed to meat), the brewery (grain to beer),
the tavern (sausage and beer), and the pig. Same shape as the farm, windmill and bakery in make_c4_hires.py: forty voxels to the cell, 80
across, three tiers on one footprint, the +y face lit, state tags for anything that appears and goes.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, lerp, solid_round, masonry_color, brick_wall, gable_roof, cone,  # noqa: E402
                          grass_ground, tufts, smoke_states, smoke_frame, loaf, chimney)

Z0 = 3
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]

CHAIN_PROMPTS = {
    'barn': {
        'original': 'A two-by-two timber barn, orange-brown boards, a dark red roof, a wide dark door and a stack of golden hay beside it, storybook folk style.',
        'expanded': ('A two-by-two timber barn at forty voxels to the cell (80 across) that grows in three tiers. Orange-brown boards run upright with darker '
                     'battens on a stone footing, under a dark red gable roof. Wide double doors on the front have crossed braces and open on a dark threshing '
                     'floor; a loft hatch in the end wall has a hay hoist. A round golden haystack stands beside it and a low fence closes the hay yard.'),
        'tiers': ['Tier 1, the Hay Barn: the barn, a haystack, a feed trough and a fence.',
                  'Tier 2, the Threshing Barn: a lean-to with a hay cart, a weathervane, hay pitched up to the loft, more yard.',
                  'Tier 3, the Great Barn: a taller barn with a cupola and weathervane, a round grain silo, a bigger yard with troughs.'],
        'moving': ['the doors slide open (doors)', 'dust puffs from the door (dust)', 'hay is pitched up to the loft (pitch)', 'all together (work)']},
    'brewery': {
        'original': 'A two-by-two brewery: stone walls, a red roof, two oak barrels by the door and a brick chimney, storybook folk style.',
        'expanded': ('A two-by-two brewery at forty voxels to the cell (80 across) that grows in three tiers. Stone brewhouse walls under a red roof, an arched '
                     'plank door, a tall brick chimney, a copper kettle on a brick stove in the yard that bubbles and steams, oak barrels with iron hoops, '
                     'and poles hung with green hop vines.'),
        'tiers': ['Tier 1, the Brewhouse: the stone house, one copper kettle, a stack of barrels, hop poles.',
                  'Tier 2, the Malt Kiln: two kettles, a round brick malt kiln with a white cowl, a cart of barrels.',
                  'Tier 3, the Great Brewery: a two-storey brewhouse, two chimneys, a cooperage shed of barrels, a loaded cart.'],
        'moving': ['the kettle bubbles (bubbles)', 'steam and chimney smoke rise (steam)', 'a barrel rolls across the yard (roll)', 'all together (work)']},
    'sty': {
        'original': 'A two-by-two pig sty: a wooden fence round a pen, two fat pigs and straw in the corner, storybook folk style.',
        'expanded': ('A two-by-two pig sty at forty voxels to the cell (80 across) that grows in three tiers. A plank-fenced pen of trampled mud with a '
                     'wallow, a thatched shelter with straw, a feed trough, and fat pink pigs with floppy ears, snouts and curly tails.'),
        'tiers': ['Tier 1, the Pig Pen: a fenced pen, a straw shelter, a trough and two pigs.',
                  'Tier 2, the Sty House: a timber sty house, a divided pen, three pigs and a piglet, a feed barrel.',
                  'Tier 3, the Great Sty: a stone sty house with a hay loft, two pens, four pigs and two piglets, a water trough.'],
        'moving': ['the pigs root and shuffle (pigs)', 'feed is poured and the pigs crowd the trough (feed)', 'all together (work)']},
    'bar': {
        'original': 'A two-storey timber tavern on a yard with a door on the street and a tankard sign, storybook folk style.',
        'expanded': ('A two-storey tavern at forty voxels to the cell (80 across) that grows in three tiers. A stone ground floor under a cream plaster and dark '
                     'timber upper floor, a shingled gable roof with a smoking chimney, a plank door with a lantern, windows that glow warm, a tankard sign '
                     'swinging on a bracket, and tables with benches and tankards in the yard.'),
        'tiers': ['Tier 1, the Roadside Inn: the house, a lantern door, a sign, two tables.',
                  'Tier 2, the Busy Tavern: a side wing with its own chimney, a beer garden with string lights, three tables.',
                  'Tier 3, the Grand Inn: an attic with dormers, a balcony with hanging lanterns, a beer cart.'],
        'moving': ['the sign swings (sign)', 'the windows and lanterns flicker (glow)', 'the door opens, smoke rises (busy)', 'all together (work)']},
}

DISPLAY = {'barn': 'Barn', 'brewery': 'Brewery', 'sty': 'Pig sty', 'bar': 'Tavern'}
TIER_NAMES = {'barn': ['The Hay Barn', 'The Threshing Barn', 'The Great Barn'], 'brewery': ['The Brewhouse', 'The Malt Kiln', 'The Great Brewery'],
              'sty': ['The Pig Pen', 'The Sty House', 'The Great Sty'], 'bar': ['The Roadside Inn', 'The Busy Tavern', 'The Grand Inn']}


def finish(sp, key, t, descs):
    P = CHAIN_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][t - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


def board_wall(R, x0, y0, z0, x1, y1, z1, boards=('barnWood', 'wood3', 'wood'), batten='wood2', foot=3, fill='barnWood'):
    for z in range(z0, z1):
        for y in range(y0, y1):
            for x in range(x0, x1):
                on_x, on_y = x in (x0, x1 - 1), y in (y0, y1 - 1)
                if not (on_x or on_y):
                    R.set(x, y, z, col(fill))
                    continue
                u = (y if on_x else x) - (y0 if on_x else x0)
                if z - z0 < foot:
                    c = col('plinth') if hf(x, y, z) > .3 else col('stone2')
                elif u % 7 == 0:
                    c = col(batten)
                else:
                    c = col(boards[int(hf(u // 2, z // 5, 3) * len(boards))])
                R.set(x, y, z, c)


def timber_floor(R, x0, y0, x1, y1, z0, h, step=10, plaster='cream', beam='beam2'):
    """An upper floor of plaster and dark timber on a box: posts every `step` voxels on each face, a beam at the top and bottom."""
    for z in range(z0, z0 + h):
        for y in range(y0 - 1, y1 + 1):
            for x in range(x0 - 1, x1 + 1):
                on_x, on_y = x in (x0 - 1, x1), y in (y0 - 1, y1)
                if not (on_x or on_y):
                    R.set(x, y, z, col(plaster))
                    continue
                zz = z - z0
                post = ((y - y0) % step == 0) if on_x else ((x - x0) % step == 0)
                if post or zz in (0, h - 1) or ((on_x and y in (y0 - 1, y1 - 1)) or (on_y and x in (x0 - 1, x1 - 1))):
                    R.set(x, y, z, col(beam))
                else:
                    R.set(x, y, z, col(plaster) if hf(x, y, z) > .1 else col('stone3'))


def fence_line(sp, x0, y0, x1, y1, gap=None, z=Z0, h=8, tag='body'):
    """A plank fence along a straight line (x or y). gap = (a, b) leaves an opening."""
    horiz = abs(x1 - x0) >= abs(y1 - y0)
    n = max(abs(x1 - x0), abs(y1 - y0))
    for p in range(0, n + 1, 10):
        pos = (min(x0, x1) + p, y0) if horiz else (x0, min(y0, y1) + p)
        c = pos[0] if horiz else pos[1]
        if gap and gap[0] <= c <= gap[1]:
            continue
        sp.box(pos[0], pos[1], z, pos[0] + 2, pos[1] + 2, z + h, 'wood2', tag)
    for zz in (z + 2, z + 5):
        if horiz:
            segs = [(min(x0, x1), max(x0, x1))] if not gap else [(min(x0, x1), gap[0]), (gap[1], max(x0, x1))]
            for a, b in segs:
                if b > a:
                    sp.box(a, y0, zz, b + 2, y0 + 1, zz + 1, 'wood', tag)
        else:
            segs = [(min(y0, y1), max(y0, y1))] if not gap else [(min(y0, y1), gap[0]), (gap[1], max(y0, y1))]
            for a, b in segs:
                if b > a:
                    sp.box(x0, a, zz, x0 + 1, b + 2, zz + 1, 'wood', tag)


def round_cyl(sp, cx, cy, z0, z1, r, shell, fill, tag='body', feat=None):
    R = Raster()
    solid_round(R, cx, cy, z0, z1, lambda z: r, shell, fill, feat=feat)
    sp.raster(R, tag)


# ------------------------------------------------------------------ the pig (used in the sty too)

def add_pig(sp, cx, cy, z0, s=1.0, body_tag='body', head_tag='head', legs=None, facing=1):
    """A pig facing +y (facing 1) or -y. s scales it; a piglet is 0.55."""
    f = facing
    sp.ell(cx, cy, z0 + 5 * s, 4.2 * s, 7 * s, 3.6 * s, 'pig', body_tag)
    sp.ell(cx, cy - 0.6 * s * f, z0 + 3.4 * s, 3.4 * s, 6 * s, 2.4 * s, 'pig2', body_tag)
    lt = legs or (body_tag, body_tag)
    for i, (dx, dy) in enumerate(((-2.4, -4.4), (1.6, -4.4), (-2.4, 4), (1.6, 4))):
        sp.box(int(cx + dx * s), int(cy + dy * s), z0, int(cx + dx * s) + max(1, int(2 * s)), int(cy + dy * s) + max(1, int(2 * s)), z0 + max(2, int(3.4 * s)), 'pigD', lt[i % 2])
    hy = cy + 7.6 * s * f
    sp.ell(cx, hy, z0 + 5.2 * s, 3.2 * s, 3 * s, 3 * s, 'pig', head_tag)
    sp.box(int(cx - 1.6 * s), int(hy + (2.4 * s if f > 0 else -4.4 * s)), int(z0 + 3.8 * s), int(cx + 1.6 * s) + 1, int(hy + (4.4 * s if f > 0 else -2.4 * s)), int(z0 + 6 * s), 'pig2', head_tag)
    sp.box(int(cx - 1.2 * s), int(hy + (4 * s if f > 0 else -4.4 * s)), int(z0 + 4.4 * s), int(cx + 1.2 * s) + 1, int(hy + (4.4 * s if f > 0 else -4 * s)) + 1, int(z0 + 5.2 * s) + 1, 'nose', head_tag)
    sp.box(int(cx - 3.4 * s), int(hy - 0.5 * s), int(z0 + 6.6 * s), int(cx - 1.8 * s), int(hy + 1.6 * s), int(z0 + 8.2 * s), 'pigD', head_tag)
    sp.box(int(cx + 1.8 * s), int(hy - 0.5 * s), int(z0 + 6.6 * s), int(cx + 3.4 * s), int(hy + 1.6 * s), int(z0 + 8.2 * s), 'pigD', head_tag)
    sp.box(int(cx - 1.8 * s), int(hy + 1.2 * s * f), int(z0 + 6 * s), int(cx - 0.8 * s), int(hy + 2.4 * s * f), int(z0 + 6.8 * s), 'nose', head_tag)
    sp.box(int(cx + 0.8 * s), int(hy + 1.2 * s * f), int(z0 + 6 * s), int(cx + 1.8 * s), int(hy + 2.4 * s * f), int(z0 + 6.8 * s), 'nose', head_tag)
    ty = cy - 7.4 * s * f
    sp.box(int(cx), int(ty), int(z0 + 5.4 * s), int(cx) + 1, int(ty) + 2, int(z0 + 6.4 * s), 'pigD', body_tag)
    sp.box(int(cx), int(ty - 1 * f), int(z0 + 6.4 * s), int(cx) + 1, int(ty + 1), int(z0 + 7.4 * s), 'pigD', body_tag)


def build_pig():
    sp = Spec('pig', 'Pig', 40)
    add_pig(sp, 20, 18, 0, 1.0, 'body', 'head', ('legA', 'legB'))
    walk = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    sp.anim('idle', 2, 2, 'Stands: the tail twitches and the body breathes.', lambda f: {'body': (0, 0, [0, 1][f])}, True)
    sp.anim('walk', 4, 5, 'Trots: the legs move in diagonal pairs.', lambda f: {'legA': (0, walk[f][0], 0), 'legB': (0, walk[f][1], 0), 'body': (0, 0, [0, 1, 0, 1][f])}, True)
    sp.anim('root', 6, 4, 'Roots in the ground: the head dips and the snout works.', lambda f: {'head': (0, [0, 1, 2, 2, 1, 0][f], [0, -2, -3, -3, -2, 0][f])}, True)
    sp.anim('charge', 4, 10, 'Charges: low head, quick legs.', lambda f: {'legA': (0, [3, 0, -3, 0][f], 0), 'legB': (0, [-3, 0, 3, 0][f], 0), 'head': (0, 1, -2)}, True)
    sp.meta = {'description': 'A fat pink pig with floppy ears, a snout and a curly tail (the sty keeps a few; a boar is a different rig).',
               'prompt_original': 'Two fat pigs in the sty (first pass: two brick-red blocks).',
               'prompt': 'A pig at forty voxels to the cell: a round pink body with a paler belly, short dark-pink legs, a head with a flat snout and nostrils, floppy ears, a curly tail. It stands, trots, roots and charges.',
               'tier': 0, 'adds': []}
    return sp


# ------------------------------------------------------------------ the barn

def build_barn(t):
    sp = Spec('barn4x-t%d' % t, 'Barn, tier %d' % t)
    grass_ground(sp)
    # a trampled yard in front and a path to the door
    Y = Raster()
    for y in range(44, 78):
        for x in range(8, 74):
            if hf(x // 3, y // 3, 5) > .12:
                Y.set(x, y, 1, col('path') if hf(x, y, 6) > .2 else col('path2'))
    sp.raster(Y)
    tufts(sp, lambda x, y: y < 42 or x < 6 or x > 74, 40, 20 + t)
    bx0, bx1 = 14, 58
    by0, by1 = (16, 50) if t < 3 else (14, 52)
    wall_h = 19 if t < 3 else 24
    W = Raster()
    board_wall(W, bx0, by0, Z0, bx1, by1, Z0 + wall_h)
    dx0, dx1 = 26, 40
    for z in range(Z0, Z0 + 16):
        for x in range(dx0, dx1):
            W.set(x, by1 - 1, z, col('dark'))
    for z in range(Z0, Z0 + 17):
        for x in (dx0 - 1, dx1):
            W.set(x, by1 - 1, z, col('wood2'))
    for x in range(dx0 - 1, dx1 + 1):
        W.set(x, by1 - 1, Z0 + 16, col('wood2'))
    # hay seen inside the open door, and a loft hatch in the end wall (+x)
    for z in range(Z0, Z0 + 9):
        for x in range(dx0 + 1, dx1 - 1):
            if hf(x, z, 8) > .2:
                W.set(x, by1 - 2, z, col('straw') if hf(x, z, 9) > .5 else col('wheatD'))
    hy0, hy1 = (30, 38) if t < 3 else (30, 38)
    for z in range(Z0 + 11, Z0 + wall_h - 1):
        for y in range(hy0, hy1):
            W.set(bx1 - 1, y, z, col('dark'))
    for z in range(Z0 + 10, Z0 + wall_h):
        for y in (hy0 - 1, hy1):
            W.set(bx1 - 1, y, z, col('wood2'))
    for y in range(hy0 - 1, hy1 + 1):
        W.set(bx1 - 1, y, Z0 + 10, col('wood2'))
    for z in range(Z0 + 11, Z0 + 15):
        for y in range(hy0 + 1, hy1 - 1):
            if hf(y, z, 4) > .3:
                W.set(bx1 - 1, y, z, col('straw'))
    sp.raster(W)
    # the doors: two leaves with crossed braces
    for tag, xa, xb in (('doorL', dx0, (dx0 + dx1) // 2), ('doorR', (dx0 + dx1) // 2, dx1)):
        Dr = Raster()
        for z in range(Z0, Z0 + 16):
            for x in range(xa, xb):
                c = col('barnWood') if (x - xa) % 3 else col('wood2')
                Dr.set(x, by1, z, c)
        for k in range(14):
            xx = xa + int(k * (xb - xa - 1) / 13.0) if tag == 'doorL' else xb - 1 - int(k * (xb - xa - 1) / 13.0)
            zz = Z0 + 1 + k
            for q in (0, 1):
                Dr.set(xx, by1 + 1, zz + q, col('dark'))
            xx2 = xb - 1 - int(k * (xb - xa - 1) / 13.0) if tag == 'doorL' else xa + int(k * (xb - xa - 1) / 13.0)
            Dr.set(xx2, by1 + 1, zz, col('dark'))
        sp.raster(Dr, tag)
    Rr = Raster()
    top = gable_roof(Rr, bx0, by0, bx1, by1, Z0 + wall_h, pitch=1.0, cols=('roof2', 'roof', 'darkRoof'), overhang=2, gable_fill='barnWood')
    sp.raster(Rr)
    # the loft hoist: a beam out of the end wall with a rope and a bale
    sp.box(bx1, 33, Z0 + wall_h + 1, bx1 + 8, 35, Z0 + wall_h + 3, 'wood2')
    sp.box(bx1 + 7, 33, Z0 + wall_h - 5, bx1 + 8, 34, Z0 + wall_h + 1, 'rope')
    sp.ell(bx1 + 7.5, 33.5, Z0 + wall_h - 6, 1.6, 1.6, 1.6, 'iron')
    # the haystack (round, with straw texture) and a fence round the yard
    hx, hy = (68, 42) if t < 3 else (66, 62)
    Hs = Raster()
    solid_round(Hs, hx, hy, Z0, Z0 + 17, lambda z: 8.5 * math.sqrt(max(0.0, 1 - ((z - Z0) / 17.0) ** 2.2)) + 1.5 if z < Z0 + 16 else 0,
                lambda x, y, z, ang, c: col(('straw', 'wheatD', 'wheat', 'straw')[int(hf(x // 2, y // 2, z // 2, 4) * 4)]), col('straw'))
    sp.raster(Hs)
    sp.box(hx, hy, Z0 + 16, hx + 1, hy + 1, Z0 + 21, 'wood2')
    fence_line(sp, 4, 74, 76, 74, gap=(30, 46))
    fence_line(sp, 4, 56, 4, 74)
    fence_line(sp, 76, 56, 76, 74)
    # a feed trough
    sp.box(10, 60, Z0, 26, 66, Z0 + 4, 'wood2')
    sp.box(11, 61, Z0 + 2, 25, 65, Z0 + 5, 'straw')
    if t >= 2:
        # a lean-to with a hay cart
        sp.box(2, 22, Z0, 14, 46, Z0 + 1, 'dirt')
        for yy in (23, 45):
            sp.box(2, yy, Z0, 4, yy + 2, Z0 + 14, 'wood2')
        for k in range(8):
            sp.box(2, 22, Z0 + 12 + k // 2, 14, 48, Z0 + 13 + k // 2, 'roof2' if k % 2 else 'roof')
        sp.box(5, 28, Z0 + 3, 13, 38, Z0 + 4, 'planks')
        sp.box(5, 28, Z0 + 4, 13, 29, Z0 + 8, 'wood2')
        sp.box(5, 37, Z0 + 4, 13, 38, Z0 + 8, 'wood2')
        for wy in (27, 39):
            sp.ell(8, wy, Z0 + 3.5, 3.2, 0.9, 3.2, 'dark')
        sp.ell(9, 33, Z0 + 7, 3.6, 3.6, 2.6, 'straw')
        # the weathervane
        vx = (bx0 + bx1) // 2 + 6
        sp.box(vx, 32, Z0 + wall_h + 10, vx + 1, 33, Z0 + wall_h + 20, 'iron', 'vane')
        sp.box(vx - 5, 32, Z0 + wall_h + 19, vx + 6, 33, Z0 + wall_h + 20, 'iron', 'vane')
        sp.ell(vx + 0.5, 32.5, Z0 + wall_h + 23, 3.2, 0.9, 3.0, 'red', 'vane')
        sp.box(vx - 1, 32, Z0 + wall_h + 25, vx + 2, 33, Z0 + wall_h + 27, 'gold', 'vane')
    if t >= 3:
        # a cupola on the ridge
        cx_ = (bx0 + bx1) // 2 - 6
        sp.box(cx_, 28, Z0 + wall_h + 15, cx_ + 10, 38, Z0 + wall_h + 24, 'barnWood')
        for k in range(3):
            sp.box(cx_ + 2, 38, Z0 + wall_h + 17 + k * 2, cx_ + 8, 39, Z0 + wall_h + 18 + k * 2, 'dark')
        Rc = Raster()
        cone(Rc, cx_ + 5, 33, Z0 + wall_h + 24, 8.5, 8, cols=('roof2', 'roof', 'darkRoof'))
        sp.raster(Rc)
        # the silo
        R2 = Raster()
        solid_round(R2, 68, 24, Z0, Z0 + 38, lambda z: 8.0, lambda x, y, z, ang, c: col('iron') if c % 9 == 0 else col(('wood3', 'barnWood', 'wood')[int(hf(int(ang * 4), c // 3, 6) * 3)]), col('barnWood'))
        sp.raster(R2)
        Rd = Raster()
        cone(Rd, 68, 24, Z0 + 38, 9, 6, cols=('slate', 'iron', 'rock1'))
        sp.raster(Rd)
        sp.box(66, 33, Z0, 71, 34, Z0 + 5, 'dark')
        # more troughs
        sp.box(44, 60, Z0, 62, 66, Z0 + 4, 'wood2')
        sp.box(45, 61, Z0 + 2, 61, 65, Z0 + 5, 'straw')
    # dust from the door and flying hay
    smoke_states(sp, [(33, by1 + 2, Z0 + 1)], ages=6, rise=0.6, drift=(0.0, 2.6), r0=2.2, grow=0.7, prefix='ds', cols=['path', 'path', 'path2', 'path2', 'pebble', 'pebble'])
    hay_pts = [(bx1 - 4 + 20 - 20 * k / 5.0, 56 - 22 * k / 5.0, 6 + 5 * k) for k in range(6)]
    for k, (x, y, z) in enumerate(hay_pts):
        sp.ell(x + 8 * (5 - k) / 5.0 + 4, 42 - 8 * k / 5.0, Z0 + 4 + k * 3.2 + (2 if k in (2, 3) else 0), 2.6, 2.2, 1.8, 'straw', 'hp%d' % k)
        sp.ell(x + 8 * (5 - k) / 5.0 + 4, 42 - 8 * k / 5.0, Z0 + 5 + k * 3.2 + (2 if k in (2, 3) else 0), 1.6, 1.4, 1.0, 'wheatL', 'hp%d' % k)
    sp.mark_state(*['hp%d' % k for k in range(6)])
    sp.box(bx1 + 6, 32, Z0 + wall_h - 9, bx1 + 9, 35, Z0 + wall_h - 6, 'straw', 'bale')
    sp.state.add('bale')

    def doors(open_):
        return {'doorL': (-6 if open_ else 0, 0, 0), 'doorR': (6 if open_ else 0, 0, 0)}

    def vane(f):
        return {'vane': (WAVE[f % 8] * 0 + [0, 1, 1, 0, -1, -1, 0, 0][f % 8], 0, 0)} if t >= 2 else {}
    sp.anim('idle', 1, 1, 'Stands still: the doors shut.', lambda f: dict(doors(False), **vane(0)), True)
    sp.anim('doors', 6, 3, 'The big doors slide open, stay open and close again.', lambda f: dict(doors(f in (2, 3, 4)) if f not in (1, 5) else {'doorL': (-3, 0, 0), 'doorR': (3, 0, 0)}, **vane(f)), True)
    sp.anim('dust', 6, 4, 'Dust puffs out of the open door while the threshing goes on.', lambda f: dict(doors(True), **smoke_frame(f, 6, 'ds', 2, 3), **vane(f)), True)
    sp.anim('pitch', 6, 4, 'Hay is pitched from the yard up to the loft: clumps fly in an arc, a bale rides the hoist.',
            lambda f: dict(doors(False), **{'hp%d' % k: (0, 0, 0) for k in (f % 6, (f + 3) % 6)}, bale=(0, 0, [0, 2, 4, 6, 8, 10][f]), **vane(f)), True)
    sp.anim('work', 12, 5, 'The barn at work: the doors open, dust drifts out and hay is pitched to the loft.',
            lambda f: dict(doors(True), **smoke_frame(f, 6, 'ds', 2, 3), **{'hp%d' % k: (0, 0, 0) for k in (f % 6, (f + 3) % 6)}, bale=(0, 0, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10][f]), **vane(f)), True)
    return finish(sp, 'barn', t, ['The Hay Barn: a timber barn with a haystack, a trough and a fence.',
                                  'The Threshing Barn: a lean-to with a cart, a weathervane and hay pitched to the loft.',
                                  'The Great Barn: a taller barn with a cupola and a round silo.'])


# ------------------------------------------------------------------ the brewery

def kettle(sp, cx, cy, z0, s=1.0, tag='body', bub='b'):
    """A copper kettle on a brick stove; four bubble looks as state tags."""
    st = Raster()
    brick_wall(st, int(cx - 9 * s), int(cy - 9 * s), z0, int(cx + 9 * s), int(cy + 9 * s), z0 + 6, stone=('brick', 'brick2', 'brick3'), mortar='soot', course_h=3, block=4, plinth=0)
    sp.raster(st)
    sp.box(int(cx - 3), int(cy + 9 * s) - 1, z0 + 1, int(cx + 3), int(cy + 9 * s), z0 + 5, 'soot')       # the firebox mouth
    sp.box(int(cx - 2), int(cy + 9 * s) - 1, z0 + 1, int(cx + 2), int(cy + 9 * s), z0 + 3, 'glow3')
    Kt = Raster()
    kh = int(12 * s)
    for z in range(z0 + 6, z0 + 6 + kh):
        k = (z - z0 - 6) / float(kh)
        r = 7.0 * s * (0.74 + 0.26 * math.sin(math.pi * min(1.0, k * 1.1 + 0.05))) + 0.8
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                d = math.hypot(x + .5 - cx, y + .5 - cy)
                if d > r:
                    continue
                if z >= z0 + 6 + kh - 3 and d < r - 1.6:
                    Kt.set(x, y, z, col('wort') if z < z0 + 6 + kh - 1 else col('copper3'))
                else:
                    band = (z - z0) % 6 == 0
                    Kt.set(x, y, z, col('copper3') if band else col(('copper', 'copper2', 'copper')[int(hf(x // 2, y // 2, z // 2, 3) * 3)]))
    # the rim
    for y in range(int(cy - 9 * s), int(cy + 9 * s) + 1):
        for x in range(int(cx - 9 * s), int(cx + 9 * s) + 1):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if 6.6 * s < d < 7.8 * s:
                Kt.set(x, y, z0 + 6 + kh - 1, col('copper2'))
    sp.raster(Kt, tag)
    ztop = z0 + 6 + int(12 * s)
    # the open top: dark wort
    sp.disc(cx, cy, ztop - 2, 5.2 * s, 5.2 * s, 'beer', tag, 2)
    for k in range(4):
        for j in range(4):
            a = hf(k, j, 71) * 6.28
            r = 4.0 * s * hf(k, j, 72)
            sp.ell(cx + math.cos(a) * r, cy + math.sin(a) * r, ztop - 0.6, 1.5, 1.5, 1.2, 'foam' if j % 2 else 'beer2', '%s%d' % (bub, k))
    sp.mark_state(*['%s%d' % (bub, k) for k in range(4)])
    sp.box(int(cx + 6 * s), int(cy) - 1, z0 + 12, int(cx + 6 * s) + 5, int(cy) + 1, z0 + 14, 'copper', tag)       # a spout pipe
    return ztop


def barrel(sp, cx, cy, z0, tag='body', r=3.6, h=8):
    for k in range(h):
        rr = r + (0.5 if 2 <= k <= h - 3 else 0)
        sp.disc(cx, cy, z0 + k, rr, rr, 'wood2' if k % 3 else 'wood', tag, 1)
    for k in (1, h - 2):
        sp.disc(cx, cy, z0 + k, r + 0.4, r + 0.4, 'iron', tag, 1)
    sp.disc(cx, cy, z0 + h, r - 0.4, r - 0.4, 'wood3', tag, 1)


def build_brewery(t):
    sp = Spec('brewery4x-t%d' % t, 'Brewery, tier %d' % t)
    grass_ground(sp)
    Y = Raster()
    for y in range(46, 78):
        for x in range(6, 74):
            if hf(x // 3, y // 3, 7) > .12:
                Y.set(x, y, 1, col('path2') if (x // 3 + y // 3) % 2 else col('path'))
    sp.raster(Y)
    tufts(sp, lambda x, y: y < 44 or x < 5 or x > 75, 40, 30 + t)
    hx0, hx1, hy0, hy1 = 6, 46, 14, 44
    zh = 18 if t < 3 else 18
    W = Raster()
    brick_wall(W, hx0, hy0, Z0, hx1, hy1, Z0 + zh)
    dx0 = 20
    for z in range(Z0, Z0 + 13):
        for x in range(dx0, dx0 + 9):
            top = z - Z0
            lim = 4.5 if top < 8 else 4.5 - ((top - 7) ** 2) * .3
            if abs(x + .5 - (dx0 + 4.5)) < lim:
                W.set(x, hy1 - 1, z, col('door') if (x - dx0) % 3 else col('wood2'))
    for z in range(Z0, Z0 + 15):
        for x in (dx0 - 1, dx0 + 9):
            W.set(x, hy1 - 1, z, col('stone3'))
    for wx in (9, 33):
        for z in range(Z0 + 8, Z0 + 14):
            for x in range(wx, wx + 6):
                edge = x in (wx, wx + 5) or z in (Z0 + 8, Z0 + 13)
                W.set(x, hy1 - 1, z, col('wood2') if edge else col('glow2') if hf(x, z, 5) > .3 else col('glow'))
    if t >= 3:
        timber_floor(W, hx0, hy0, hx1, hy1, Z0 + zh, 12, 11)
        for wx in (11, 22, 33):
            for z in range(Z0 + zh + 4, Z0 + zh + 9):
                for x in range(wx, wx + 5):
                    W.set(x, hy1, z, col('wood2') if x in (wx, wx + 4) or z in (Z0 + zh + 4, Z0 + zh + 8) else col('glow2'))
    sp.raster(W)
    zr = Z0 + zh + (12 if t >= 3 else 0)
    Rr = Raster()
    gable_roof(Rr, hx0, hy0, hx1, hy1, zr, pitch=1.0)
    sp.raster(Rr)
    ch_h = 32 if t < 3 else 44
    chimney(sp, 36, 18, 8, ch_h)
    srcs = [(40, 22, Z0 + ch_h + 2)]
    if t >= 3:
        chimney(sp, 10, 18, 7, ch_h - 8)
        srcs.append((13, 21, Z0 + ch_h - 6))
    # the kettles
    kz = []
    kz.append(kettle(sp, 62, 44, Z0, 1.0, 'body', 'b'))
    srcs.append((62, 44, kz[0] + 2))
    if t >= 2:
        # the second kettle and the malt kiln
        kettle(sp, 62, 62, Z0, 0.8 if t < 3 else 1.0, 'body', 'c')
        Kn = Raster()
        solid_round(Kn, 20, 62, Z0, Z0 + 24, lambda z: 9.0 - (1.5 if z > Z0 + 20 else 0), lambda x, y, z, ang, c: masonry_color(ang, 9, z, Z0, ('brick', 'brick2', 'brick3'), 3, 4.0, 'soot'), col('brick'))
        sp.raster(Kn)
        Kc = Raster()
        cone(Kc, 20, 62, Z0 + 24, 10.5, 12, cols=('roof2', 'roof', 'darkRoof'))
        sp.raster(Kc)
        sp.box(18, 60, Z0 + 36, 23, 65, Z0 + 40, 'foam')
        sp.box(17, 59, Z0 + 40, 24, 66, Z0 + 41, 'foam')
        sp.box(17, 70, Z0, 24, 71, Z0 + 7, 'dark')
    if t >= 3:
        # a cooperage shed of barns' barrels
        sp.box(2, 50, Z0 + 12, 22, 52, Z0 + 14, 'wood2')
        for px_ in (2, 20):
            sp.box(px_, 50, Z0, px_ + 2, 52, Z0 + 14, 'wood2')
        for bx_ in (5, 11, 17):
            barrel(sp, bx_, 47 + 3, Z0, 'body', 3.4, 8)
        for k in range(5):
            sp.box(1, 49, Z0 + 14 + k // 2, 24, 62, Z0 + 15 + k // 2, 'roof2' if k % 2 else 'roof')
    # barrels in the yard and the rolling one
    if t == 1:
        for (bx_, by_) in ((12, 52), (20, 52), (16, 52)):
            barrel(sp, bx_, by_, Z0, 'body', 3.6, 8)
        barrel(sp, 16, 52, Z0 + 8, 'body', 3.4, 7)
    else:
        for (bx_, by_) in ((10, 74), (18, 74)):
            barrel(sp, bx_, by_, Z0, 'body', 3.6, 8)
    # a cart of barrels (tiers 2 and 3)
    if t >= 2:
        cxl, cyl = (34, 56) if t == 2 else (40, 58)
        sp.box(cxl, cyl, Z0 + 3, cxl + 14, cyl + 9, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 14, 1), (0, 8, 14, 9), (0, 0, 1, 9), (13, 0, 14, 9)):
            sp.box(cxl + a, cyl + b, Z0 + 4, cxl + c_, cyl + d, Z0 + 7, 'wood2')
        for wx in (cxl + 3, cxl + 11):
            for wy in (cyl - 1.0, cyl + 10.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
                sp.ell(wx, wy, Z0 + 4, 1.3, 1.0, 1.3, 'steel')
        for bx_ in (cxl + 4, cxl + 10):
            barrel(sp, bx_, cyl + 4, Z0 + 4, 'body', 3.2, 7)
    # hop poles with vines
    R = Raster()
    for px_ in (50, 56, 62, 68, 74):
        for z in range(Z0, Z0 + 22):
            R.set(px_, 12, z, col('wood2'))
            for dy in (-1, 0, 1):
                if hf(px_, z, dy + 5) > .35 and z > Z0 + 3:
                    R.set(px_ + (1 if dy > 0 else 0), 12 + dy, z, col('hop') if hf(px_, z, 3) > .4 else col('green'))
    sp.raster(R)
    # the rolling barrel: base position at the left of the yard
    barrel(sp, 10, 66, Z0, 'roll', 3.6, 8)
    smoke_states(sp, srcs)
    # steam over the kettle (white, fast)
    smoke_states(sp, [(62, 44, kz[0] + 2)], ages=6, rise=3.0, drift=(0.5, 0.2), r0=2.2, grow=0.5, prefix='st', cols=['foam', 'foam', 'smoke', 'smoke', 'smoke2', 'smoke2'])

    def bub(f, p='b'):
        d = {'%s%d' % (p, f % 4): (0, 0, 0), '%s%d' % (p, (f + 2) % 4): (0, 0, 0)}
        return d

    def allb(f):
        d = bub(f, 'b')
        if t >= 2:
            d.update(bub(f + 1, 'c'))
        return d
    sp.anim('idle', 1, 1, 'Stands still: the kettle simmers.', lambda f: dict(bub(0), **({'c0': (0, 0, 0)} if t >= 2 else {})), True)
    sp.anim('bubbles', 4, 4, 'The kettles bubble: foam and bubbles come and go on the wort.', allb, True)
    sp.anim('steam', 8, 5, 'Steam lifts off the kettle and chimney smoke rises.', lambda f: dict(allb(f), **smoke_frame(f, 8, 'sm', 3, 3), **smoke_frame(f, 6, 'st', 2, 3)), True)
    sp.anim('roll', 8, 6, 'A barrel rolls across the yard, then a new one is set at the start.', lambda f: dict(allb(0), **{'roll': (f * 6, 0, 0)}), True)
    sp.anim('work', 8, 5, 'The brewery at work: the kettles bubble, steam and smoke rise and a barrel is rolled across the yard.',
            lambda f: dict(allb(f), **smoke_frame(f, 8, 'sm', 3, 3), **smoke_frame(f, 6, 'st', 2, 3), **{'roll': (f * 6, 0, 0)}), True)
    return finish(sp, 'brewery', t, ['The Brewhouse: a stone brewhouse with a copper kettle, barrels and hop poles.',
                                     'The Malt Kiln: two kettles, a round malt kiln and a cart of barrels.',
                                     'The Great Brewery: a two-storey brewhouse, two chimneys and a cooperage shed.'])


# ------------------------------------------------------------------ the pig sty

def build_sty(t):
    sp = Spec('sty4x-t%d' % t, 'Pig sty, tier %d' % t)
    grass_ground(sp)
    M = Raster()
    for y in range(8, 72):
        for x in range(6, 74):
            M.set(x, y, 2, col('mud') if hf(x // 2, y // 2, 3) > .22 else col('mud2'))
            M.set(x, y, 1, col('mud2'))
    for (cx, cy) in ((50, 48), (36, 56)):
        for y in range(cy - 7, cy + 7):
            for x in range(cx - 9, cx + 9):
                if ((x - cx) / 9.0) ** 2 + ((y - cy) / 7.0) ** 2 <= 1:
                    M.set(x, y, 2, col('mud2') if hf(x, y, 5) > .3 else col('water'))
    sp.raster(M)
    for i in range(30):
        x, y = 8 + int(hf(i, 1, 9) * 62), 10 + int(hf(i, 2, 9) * 58)
        sp.box(x, y, 3, x + 2, y + 1, 4, 'straw')
    tufts(sp, lambda x, y: y > 76 or x < 4 or x > 76 or y < 6, 30, 40 + t)
    # fences: the outer pen with a gate at the front, and inner rails in the bigger tiers
    fence_line(sp, 4, 6, 76, 6)
    fence_line(sp, 4, 6, 4, 74)
    fence_line(sp, 76, 6, 76, 74)
    fence_line(sp, 4, 74, 76, 74, gap=(34, 46))
    if t >= 2:
        fence_line(sp, 40, 34, 40, 74, z=Z0)
    # the shelter or sty house at the back
    if t == 1:
        sp.box(8, 10, Z0, 32, 12, Z0 + 11, 'wood2')
        for k in range(10):
            sp.box(8, 10 + k * 2, Z0 + 11 - k, 32, 14 + k * 2, Z0 + 12 - k, 'thatch' if k % 2 else 'thatch2')
        for px_ in (8, 30):
            sp.box(px_, 28, Z0, px_ + 2, 30, Z0 + 4, 'wood2')
        sp.box(10, 14, Z0, 30, 28, Z0 + 1, 'straw')
    else:
        W = Raster()
        if t == 2:
            board_wall(W, 8, 8, Z0, 44, 30, Z0 + 12, boards=('wood', 'wood3', 'wood2'), batten='wood2', fill='wood')
        else:
            brick_wall(W, 8, 8, Z0, 44, 30, Z0 + 14)
        for z in range(Z0, Z0 + 9):
            for x in range(20, 30):
                W.set(x, 29, z, col('dark'))
        for z in range(Z0 + 14 if t >= 3 else Z0 + 9, Z0 + 20 if t >= 3 else Z0 + 11):
            if t >= 3:
                for x in range(30, 36):
                    W.set(x, 29, z, col('dark'))
        sp.raster(W)
        Rr = Raster()
        gable_roof(Rr, 8, 8, 44, 30, Z0 + (14 if t >= 3 else 12), pitch=1.0, cols=('thatch', 'thatch2', 'wheatD') if t == 2 else ('roof', 'roof2', 'roof3'), overhang=2)
        sp.raster(Rr)
        if t >= 3:
            sp.box(46, 8, Z0, 74, 10, Z0 + 10, 'wood2')
            for k in range(8):
                sp.box(46, 8 + k * 2, Z0 + 10 - k, 74, 12 + k * 2, Z0 + 11 - k, 'thatch' if k % 2 else 'thatch2')
    # the trough and a feed barrel
    sp.box(46, 62, Z0, 72, 68, Z0 + 4, 'wood2')
    sp.box(47, 63, Z0 + 2, 71, 67, Z0 + 5, 'mud2')
    sp.box(47, 63, Z0 + 3, 71, 67, Z0 + 6, 'wheatD', 'feed')
    sp.state.add('feed')
    if t >= 2:
        barrel(sp, 8, 62, Z0, 'body', 3.4, 7)
    if t >= 3:
        sp.box(10, 58, Z0, 28, 64, Z0 + 4, 'wood2')
        sp.box(11, 59, Z0 + 2, 27, 63, Z0 + 5, 'water')
    # the pigs: each has a body tag and a head tag
    pigs = {1: [(24, 46, 1.0, 1), (54, 38, 1.0, -1)],
            2: [(22, 48, 1.0, 1), (54, 40, 1.0, -1), (60, 52, 1.0, 1), (30, 54, 0.55, 1)],
            3: [(22, 48, 1.0, 1), (54, 40, 1.0, -1), (60, 54, 1.0, 1), (30, 56, 0.55, 1), (28, 40, 1.0, -1), (66, 28, 0.55, -1)]}[t]
    for i, (px_, py_, s, f) in enumerate(pigs):
        add_pig(sp, px_, py_, Z0, s, 'pig%d' % i, 'pig%dh' % i, None, f)
    n = len(pigs)

    def pigpose(f, root=False, crowd=False):
        d = {}
        for i in range(n):
            k = (f + i * 2) % 6
            d['pig%d' % i] = ([0, 1, 1, 0, -1, -1][k] if not crowd else 0, [0, 0, 1, 1, 0, 0][k] if not crowd else 0, 0)
            d['pig%dh' % i] = (d['pig%d' % i][0], d['pig%d' % i][1] + (1 if crowd else 0), [0, -2, -3, -3, -2, 0][k] if root or crowd else 0)
        return d
    sp.anim('idle', 1, 1, 'Stands: the pigs doze in the mud.', lambda f: pigpose(0), True)
    sp.anim('pigs', 6, 3, 'The pigs root and shuffle: heads dip to the ground and bodies sway.', lambda f: pigpose(f, root=True), True)
    sp.anim('feed', 6, 3, 'Feed is poured into the trough and the pigs crowd in, heads down.', lambda f: dict(pigpose(f, crowd=True), **({'feed': (0, 0, 0)} if f >= 1 else {})), True)
    sp.anim('work', 6, 3, 'The sty at work: the pigs root and feed.', lambda f: dict(pigpose(f, root=True, crowd=False), feed=(0, 0, 0)), True)
    return finish(sp, 'sty', t, ['The Pig Pen: a fenced mud pen with a thatched shelter, a trough and two pigs.',
                                 'The Sty House: a timber sty house, a divided pen, three pigs and a piglet.',
                                 'The Great Sty: a stone sty house, a second shelter, four pigs, two piglets and a water trough.'])


# ------------------------------------------------------------------ the tavern

SHIRTS = ['#c8323a', '#4f78b8', '#6d9a3a', '#d9a03a', '#8a5a9a', '#e0e0d0', '#3f7a5a', '#b0503a']
HAIRS = ['#2a1a10', '#a8462a', '#e8c878', '#5a3d26', '#2a1a10', '#8a8a8a']


def seat_list(tabs):
    """The seats at the tables: two benches a table, two seats a bench, so four seats a table. Back-bench patrons face +y, front-bench -y."""
    seats = []
    for (tx, ty) in tabs:
        for sx in (tx + 3, tx + 10):
            seats.append({'x': sx, 'y': ty - 2, 'face': 1})
        for sx in (tx + 3, tx + 10):
            seats.append({'x': sx, 'y': ty + 10, 'face': -1})
    for i, st in enumerate(seats):
        st['n'] = i
    return seats


def seated_patron(sp, n, st):
    """One patron on a bench, as three state tags: q<n> (body and head), q<n>l (left arm) and q<n>r (right arm and the tankard)."""
    sx, sy, f = st['x'], st['y'], st['face']
    shirt, hair = SHIRTS[n % len(SHIRTS)], HAIRS[(n * 5 + 1) % len(HAIRS)]
    b, l, r = 'q%d' % n, 'q%dl' % n, 'q%dr' % n

    def yy(a, c):
        return (min(a, c), max(a, c))
    y0, y1 = yy(sy - 1, sy + f * 4)
    sp.box(sx - 2, y0, Z0 + 4, sx + 3, y1, Z0 + 6, 'pants', b)
    y0, y1 = yy(sy + f * 3, sy + f * 5)
    sp.box(sx - 2, y0, Z0, sx + 3, y1, Z0 + 4, 'pants', b)
    sp.box(sx - 2, y0, Z0, sx + 3, y1, Z0 + 2, 'boot', b)
    sp.box(sx - 3, sy - 2, Z0 + 6, sx + 4, sy + 3, Z0 + 13, shirt, b)
    sp.box(sx - 3, sy - 2, Z0 + 12, sx + 4, sy + 3, Z0 + 13, shirt, b)
    sp.box(sx - 2, sy - 2, Z0 + 13, sx + 3, sy + 3, Z0 + 18, 'skin', b)
    sp.box(sx - 3, sy - 2, Z0 + 17, sx + 4, sy + 3, Z0 + 19, hair, b)
    fy = sy + (2 if f > 0 else -2)
    for ex in (sx - 1, sx + 1):
        sp.box(ex, fy if f > 0 else fy - 0, Z0 + 15, ex + 1, fy + 1, Z0 + 16, 'nose', b)
    # arms reach forward to the table; the right hand holds a tankard
    for tag, ax in ((l, sx - 5), (r, sx + 4)):
        y0, y1 = yy(sy - 1, sy + f * 4)
        sp.box(ax, y0, Z0 + 8, ax + 2, y1, Z0 + 10, shirt, tag)
        y0, y1 = yy(sy + f * 4, sy + f * 6)
        sp.box(ax, y0, Z0 + 8, ax + 2, y1, Z0 + 10, 'skin', tag)
    ty_ = sy + f * 6
    y0, y1 = yy(ty_, ty_ + f * 3)
    sp.box(sx + 3, y0, Z0 + 7, sx + 7, y1, Z0 + 11, 'beer', r)
    sp.box(sx + 3, y0, Z0 + 11, sx + 7, y1, Z0 + 12, 'foam', r)
    sp.box(sx + 7, y0 + (1 if f > 0 else 0), Z0 + 8, sx + 8, y0 + (1 if f > 0 else 0) + 2, Z0 + 10, 'steel', r)
    sp.mark_state(b, l, r)


def walker(sp, tag, cx, cy, shirt):
    """A patron on foot (about 20 tall), a state tag that is moved along a path."""
    sp.box(cx - 2, cy - 1, Z0, cx + 3, cy + 2, Z0 + 3, 'boot', tag)
    sp.box(cx - 2, cy - 1, Z0 + 3, cx, cy + 2, Z0 + 8, 'pants', tag)
    sp.box(cx + 1, cy - 1, Z0 + 3, cx + 3, cy + 2, Z0 + 8, 'pants', tag)
    sp.box(cx - 3, cy - 2, Z0 + 8, cx + 4, cy + 3, Z0 + 15, shirt, tag)
    sp.box(cx - 5, cy - 1, Z0 + 9, cx - 3, cy + 2, Z0 + 14, shirt, tag)
    sp.box(cx + 4, cy - 1, Z0 + 9, cx + 6, cy + 2, Z0 + 14, shirt, tag)
    sp.box(cx - 2, cy - 2, Z0 + 15, cx + 3, cy + 3, Z0 + 20, 'skin', tag)
    sp.box(cx - 3, cy - 2, Z0 + 19, cx + 4, cy + 3, Z0 + 21, '#2a1a10', tag)
    sp.box(cx - 1, cy + 2, Z0 + 17, cx, cy + 3, Z0 + 18, 'nose', tag)
    sp.box(cx + 1, cy + 2, Z0 + 17, cx + 2, cy + 3, Z0 + 18, 'nose', tag)
    sp.mark_state(tag)


def path_point(pts, u):
    """The point a fraction u (0 to 1) of the way along a polyline."""
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(segs) or 1.0
    d = u * total
    for i, L in enumerate(segs):
        if d <= L or i == len(segs) - 1:
            q = 0 if L == 0 else min(1.0, d / L)
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * q, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q)
        d -= L
    return pts[-1]


def route(seat, door, tabs):
    """From the door to a seat: down the yard, round the end of the table for a front-bench seat."""
    dx, dy = door
    sx, sy, f = seat['x'], seat['y'], seat['face']
    if f > 0:
        return [(dx, dy + 3), (dx, sy - 4), (sx, sy - 4), (sx, sy)]
    tx = min(t[0] for t in tabs if t[0] <= sx <= t[0] + 14)
    return [(dx, dy + 3), (dx, 48), (tx - 4, 48), (tx - 4, sy), (sx, sy)]


def patrons(sp, tabs, door_x, door_y):
    """The seats, the seated patrons, two walkers and the door. Returns the seat list (also kept in the spec's meta)."""
    seats = seat_list(tabs)
    for st in seats:
        seated_patron(sp, st['n'], st)
    walker(sp, 'wA', door_x, door_y + 3, '#4f78b8')
    walker(sp, 'wB', door_x, door_y + 3, '#c8323a')
    # the door: a leaf that slides aside, and the warm room behind it
    Lf, Gl = Raster(), Raster()
    for z in range(Z0, Z0 + 12):
        for x in range(door_x - 4, door_x + 4):
            top = z - Z0
            lim = 4 if top < 8 else 4 - ((top - 7) ** 2) * .3
            if abs(x + .5 - door_x) < lim:
                Lf.set(x, door_y - 1, z, col('door') if (x - door_x) % 3 else col('wood2'))
                Gl.set(x, door_y - 1, z, col('glow2') if hf(x, z, 3) > .4 else col('glow'))
    sp.raster(Gl, 'doorGlow')
    sp.raster(Lf, 'door')
    sp.mark_state('doorGlow')
    sp.meta_seats = seats
    return seats

def build_tavern(t):
    sp = Spec('bar4x-t%d' % t, 'Tavern, tier %d' % t)
    grass_ground(sp)
    Y = Raster()
    for y in range(46, 78):
        for x in range(4, 76):
            if hf(x // 3, y // 3, 8) > .1:
                Y.set(x, y, 1, col('planks') if (x // 3 + y // 3) % 2 else col('wood3'))
    sp.raster(Y)
    tufts(sp, lambda x, y: y < 44 or x < 3 or x > 77, 40, 50 + t)
    hx0, hx1, hy0, hy1 = 8, 52 if t < 3 else 56, 12, 44
    W = Raster()
    brick_wall(W, hx0, hy0, Z0, hx1, hy1, Z0 + 12, stone=('stone', 'stone2', 'stone3'))
    dx0 = 26
    for z in range(Z0, Z0 + 12):
        for x in range(dx0, dx0 + 8):
            top = z - Z0
            lim = 4 if top < 8 else 4 - ((top - 7) ** 2) * .3
            if abs(x + .5 - (dx0 + 4)) < lim:
                W.set(x, hy1 - 1, z, col('soot'))
    for z in range(Z0, Z0 + 13):
        for x in (dx0 - 1, dx0 + 8):
            W.set(x, hy1 - 1, z, col('wood2'))
    for x in range(dx0 - 1, dx0 + 9):
        W.set(x, hy1 - 1, Z0 + 12, col('wood2'))
    sp.raster(W)
    # the upper floor: cream plaster and dark timber, overhanging a voxel
    zu = Z0 + 12
    U = Raster()
    timber_floor(U, hx0, hy0, hx1, hy1, zu, 12, 11)
    sp.raster(U)
    win_pos = [(12, 'g'), (36, 'g')] + ([(44, 'g')] if t >= 3 else [])
    # glow windows: base panes, then the glow looks as state tags
    for wx, _ in win_pos + [(12, 'u'), (24, 'u'), (36, 'u')]:
        pass
    low = [12, 38 if t < 3 else 40]
    up = [14, 26, 38] + ([48] if t >= 3 else [])
    for wx in low:
        for z in range(Z0 + 5, Z0 + 10):
            for x in range(wx, wx + 6):
                sp.box(x, hy1 - 1, z, x + 1, hy1, z + 1, 'wood2' if x in (wx, wx + 5) or z in (Z0 + 5, Z0 + 9) else 'glass')
    for wx in up:
        for z in range(zu + 3, zu + 9):
            for x in range(wx, wx + 5):
                sp.box(x, hy1, z, x + 1, hy1 + 1, z + 1, 'wood2' if x in (wx, wx + 4) or z in (zu + 3, zu + 8) else 'glass')
    levels = {'A': ('glow', 'glow2'), 'B': ('glow3', 'glow'), 'C': ('glow2', 'glow')}
    for key, (c1, c2) in levels.items():
        tag = 'glow' + key
        for wx in low:
            for z in range(Z0 + 6, Z0 + 9):
                for x in range(wx + 1, wx + 5):
                    sp.box(x, hy1 - 1, z, x + 1, hy1, z + 1, c1 if (x + z) % 3 else c2, tag)
        for wx in up:
            for z in range(zu + 4, zu + 8):
                for x in range(wx + 1, wx + 4):
                    sp.box(x, hy1, z, x + 1, hy1 + 1, z + 1, c1 if (x + z) % 3 else c2, tag)
        sp.box(dx0 + 3, hy1, Z0 + 10, dx0 + 5, hy1 + 1, Z0 + 11, c1, tag)
        sp.box(dx0 - 3, hy1 + 1, Z0 + 8, dx0 - 1, hy1 + 2, Z0 + 10, 'lantern' if key != 'B' else 'glow3', tag)
    sp.mark_state('glowA', 'glowB', 'glowC')
    zr = zu + 12
    top_extra = 0
    if t >= 3:
        # an attic with two dormers
        top_extra = 0
    Rr = Raster()
    top = gable_roof(Rr, hx0, hy0, hx1, hy1, zr, pitch=1.0 if t < 3 else 1.2, cols=('slate', 'iron', 'rock1') if t == 1 else ('roof', 'roof2', 'roof3'), overhang=2, gable_fill='cream')
    sp.raster(Rr)
    if t >= 3:
        for dx in (18, 40):
            dr = Raster()
            for z in range(zr + 2, zr + 9):
                for x in range(dx, dx + 8):
                    for y in range(hy1 - 4, hy1 + 1):
                        if z - zr < 6 or 1 < x - dx < 6:
                            dr.set(x, y, z, col('cream'))
            for z in range(zr + 3, zr + 7):
                for x in range(dx + 2, dx + 6):
                    dr.set(x, hy1, z, col('glass'))
            for x in range(dx - 1, dx + 9):
                for k in range(4):
                    for y in range(hy1 - 5, hy1 + 2):
                        if abs(x - (dx + 3.5)) < 5 - k:
                            dr.set(x, y, zr + 9 + k, col('roof') if (x + k) % 3 else col('roof2'))
            sp.raster(dr)
        # a balcony with a railing and hanging lanterns
        sp.box(hx0 + 8, hy1, zu - 1, hx1 - 8, hy1 + 5, zu, 'wood2')
        for x in range(hx0 + 8, hx1 - 8, 4):
            sp.box(x, hy1 + 4, zu, x + 1, hy1 + 5, zu + 5, 'wood3')
        sp.box(hx0 + 8, hy1 + 4, zu + 4, hx1 - 8, hy1 + 5, zu + 5, 'wood2')
        for x in (hx0 + 12, hx1 - 14):
            sp.box(x, hy1 + 3, zu - 6, x + 1, hy1 + 4, zu - 1, 'dark', 'lamps')
            sp.box(x - 1, hy1 + 3, zu - 10, x + 2, hy1 + 4, zu - 6, 'lantern', 'lamps')
    ch = 26 if t < 3 else 34
    chimney(sp, 40 if t < 3 else 44, 18, 7, ch + (0 if t < 3 else 6))
    srcs = [((43 if t < 3 else 47), 21, Z0 + ch + (0 if t < 3 else 6) + 2)]
    if t >= 2:
        # a side wing
        wx0, wx1 = hx1, hx1 + 18
        Wg = Raster()
        brick_wall(Wg, wx0, 22, Z0, wx1, 46, Z0 + 12, stone=('stone2', 'stone', 'stone3'))
        for z in range(Z0, Z0 + 8):
            for x in range(wx0 + 6, wx0 + 12):
                Wg.set(x, 45, z, col('door'))
        sp.raster(Wg)
        Rw = Raster()
        gable_roof(Rw, wx0, 22, wx1, 46, Z0 + 12, pitch=1.0, cols=('roof2', 'roof', 'roof3'), overhang=2)
        sp.raster(Rw)
        chimney(sp, wx0 + 10, 26, 6, 24)
        srcs.append((wx0 + 13, 29, Z0 + 26))
    smoke_states(sp, srcs)
    # the hanging sign on a bracket at the left of the front wall
    sp.box(hx0 - 2, hy1 + 1, zu + 1, hx0 + 2, hy1 + 2, zu + 12, 'wood2')
    sp.box(hx0 - 2, hy1 + 1, zu + 11, hx0 + 14, hy1 + 2, zu + 12, 'wood2')
    sp.box(hx0 + 8, hy1 + 1, zu + 7, hx0 + 9, hy1 + 2, zu + 11, 'dark', 'sign')
    sp.box(hx0 + 12, hy1 + 1, zu + 7, hx0 + 13, hy1 + 2, zu + 11, 'dark', 'sign')
    sp.box(hx0 + 6, hy1 + 1, zu - 1, hx0 + 16, hy1 + 3, zu + 7, 'wood3', 'sign')
    sp.box(hx0 + 8, hy1 + 3, zu + 0, hx0 + 13, hy1 + 4, zu + 5, 'beer', 'sign')
    sp.box(hx0 + 8, hy1 + 3, zu + 5, hx0 + 13, hy1 + 4, zu + 6, 'foam', 'sign')
    sp.box(hx0 + 13, hy1 + 3, zu + 1, hx0 + 15, hy1 + 4, zu + 4, 'beer2', 'sign')
    # the door lantern, and a door leaf that opens
    # tables and benches in the yard
    tabs = {1: [(12, 56), (36, 60)], 2: [(10, 54), (32, 58), (54, 56)], 3: [(8, 52), (28, 54), (48, 52), (30, 66)]}[t]
    for (tx, ty) in tabs:
        for (a, b) in ((tx + 1, ty + 1), (tx + 12, ty + 1), (tx + 1, ty + 5), (tx + 12, ty + 5)):
            sp.box(a, b, Z0, a + 1, b + 1, Z0 + 6, 'wood2')
        sp.box(tx, ty, Z0 + 6, tx + 14, ty + 7, Z0 + 7, 'wood')
        for bx_ in (ty - 3, ty + 8):
            sp.box(tx + 1, bx_, Z0, tx + 2, bx_ + 3, Z0 + 3, 'wood2')
            sp.box(tx + 12, bx_, Z0, tx + 13, bx_ + 3, Z0 + 3, 'wood2')
            sp.box(tx, bx_, Z0 + 3, tx + 14, bx_ + 3, Z0 + 4, 'wood3')
        for k in range(3):
            sp.box(tx + 3 + k * 4, ty + 2, Z0 + 7, tx + 5 + k * 4, ty + 4, Z0 + 10, 'beer')
            sp.box(tx + 3 + k * 4, ty + 2, Z0 + 10, tx + 5 + k * 4, ty + 4, Z0 + 11, 'foam')
    barrel(sp, 70 if t < 2 else 6, 66, Z0, 'body', 3.6, 8)
    if t >= 2:
        # string lights over the beer garden
        for k in range(16):
            x = 6 + k * 4
            sag = int(round(2.6 * math.sin(math.pi * k / 15.0)))
            sp.box(x, 52, Z0 + 20 - sag, x + 3, 53, Z0 + 21 - sag, 'rope', 'lights')
            sp.box(x + 1, 52, Z0 + 18 - sag, x + 2, 53, Z0 + 20 - sag, 'lantern' if k % 2 else 'glow', 'lights')
        for px_ in (4, 74):
            sp.box(px_, 52, Z0, px_ + 2, 54, Z0 + 22, 'wood2')
    if t >= 3:
        cxl, cyl = 60, 66
        sp.box(cxl, cyl, Z0 + 3, cxl + 14, cyl + 9, Z0 + 4, 'planks')
        for (a, b, c_, d) in ((0, 0, 14, 1), (0, 8, 14, 9), (0, 0, 1, 9), (13, 0, 14, 9)):
            sp.box(cxl + a, cyl + b, Z0 + 4, cxl + c_, cyl + d, Z0 + 7, 'wood2')
        for wx in (cxl + 3, cxl + 11):
            for wy in (cyl - 1.0, cyl + 10.0):
                sp.ell(wx, wy, Z0 + 4, 3.6, 0.9, 3.6, 'dark')
                sp.ell(wx, wy, Z0 + 4, 1.3, 1.0, 1.3, 'steel')
        for bx_ in (cxl + 4, cxl + 10):
            barrel(sp, bx_, cyl + 4, Z0 + 4, 'body', 3.2, 7)

    sp_door_x, sp_door_y = [dx0 + 4], [hy1]
    seats = patrons(sp, tabs, dx0 + 4, hy1)

    def glow(f, seq):
        return {'glow' + seq[f % len(seq)]: (0, 0, 0)}

    def lamps(f):
        return {'lamps': (0, 0, [0, 1, 0, 1, 0, 0][f % 6])} if t >= 3 else {}
    swing = [0, 1, 2, 1, 0, -1, -2, -1]
    K = len(seats)

    def seat_pose(n, state, k):
        f_ = seats[n]['face']
        d = {'q%d' % n: (0, 0, 0), 'q%dl' % n: (0, 0, 0), 'q%dr' % n: (0, 0, 0)}
        if state == 'eat':
            d['q%dl' % n] = (0, -f_, [0, 3, 0, 3][k % 4])
        elif state == 'drink':
            d['q%dr' % n] = (0, -f_ * [0, 2, 3, 3, 2, 0][k % 6], [0, 3, 6, 6, 3, 0][k % 6])
        elif state == 'cheer':
            d['q%dl' % n] = (0, 0, [6, 8, 6, 8][k % 4])
            d['q%dr' % n] = (0, 0, [8, 6, 8, 6][k % 4])
            d['q%d' % n] = (0, 0, [0, 1, 0, 1][k % 4])
        elif state == 'laugh':
            d['q%d' % n] = (0, 0, [0, 1, 0, 1][k % 4])
        return d

    def quiet_state(n, f):
        return ('eat', 'drink', 'sit', 'drink', 'eat', 'sit')[(f + n * 2) % 6]

    def occupied_quiet(n):
        return n % 3 != 2

    def seated(f):
        d = {}
        for n in range(K):
            if occupied_quiet(n):
                d.update(seat_pose(n, quiet_state(n, f), f))
        return d

    def merry(f):
        d = {}
        for n in range(K):
            d.update(seat_pose(n, 'cheer' if (f + n) % 2 == 0 else 'drink', f + n))
        return d

    # the comings and goings: seats fill and empty one at a time, a walker crosses the yard for each, and the door opens for them
    OCC = {0: [(0, 4), (24, 32)], 1: [(0, 32)], 2: [(8, 20)], 3: [(0, 32)], 4: [(0, 12)], 5: [(0, 32)], 6: [(16, 27)], 7: []}
    ARR = [(2, 8, 2), (10, 16, 6), (18, 24, 0), (26, 32, 4)]     # (from, to, seat)
    DEP = [(4, 10, 0), (12, 18, 4), (20, 26, 2), (27, 32, 6)]
    door = (seats and (sp_door_x[0], sp_door_y[0]))

    def occupied_at(n, f):
        if n < 8:
            return any(a <= f < b for a, b in OCC[n])
        return n % 2 == 0

    def service(f, with_walkers=True):
        d = {}
        for n in range(K):
            if occupied_at(n, f):
                d.update(seat_pose(n, quiet_state(n, f), f))
        moving = False
        for tag, evs, rev in (('wA', ARR, False), ('wB', DEP, True)):
            for (a, b, n) in evs:
                if n >= K:
                    continue
                if a <= f < b:
                    u = (f - a + 0.5) / float(b - a)
                    pts = route(seats[n], door, tabs)
                    if rev:
                        pts = pts[::-1]
                    px, py = path_point(pts, u)
                    d[tag] = (int(round(px - door[0])), int(round(py - (door[1] + 3))), [0, 1, 0, 1][f % 4])
                    moving = True
        if moving or any(a - 1 <= f < a + 1 or b - 1 <= f < b for (a, b, _) in ARR + DEP):
            d['door'] = (-6, 0, 0)
            d['doorGlow'] = (0, 0, 0)
        return d
    sp.anim('idle', 1, 1, 'Stands still: the windows glow and a couple of patrons sit over their beer.', lambda f: dict({'glowA': (0, 0, 0)}, **{k: v for n in range(K) if n in (1, 4, 6) and n < K for k, v in seat_pose(n, 'sit', 0).items()}), True)
    sp.anim('seated', 6, 3, 'A quiet evening: patrons sit at the tables, eating and drinking (each seat on its own beat).', lambda f: dict({'glowA': (0, 0, 0)}, **seated(f)), True)
    sp.anim('merry', 6, 5, 'A full house: every seat taken, tankards up, everyone cheering and laughing together.', lambda f: dict(glow(f, 'ABAC'), **merry(f), **smoke_frame(f)), True)
    sp.anim('service', 32, 4, 'Comings and goings: patrons walk in through the door one at a time and sit, and others stand and leave, each on their own path.',
            lambda f: dict({'glowA': (0, 0, 0)}, **service(f)), True)
    sp.anim('sign', 8, 6, 'The tankard sign swings on its bracket.', lambda f: {'glowA': (0, 0, 0), 'sign': (swing[f], 0, 0)}, True)
    sp.anim('glow', 8, 6, 'The windows and lanterns flicker between three warm looks.', lambda f: dict(glow(f, 'ABACBCAB'), sign=(0, 0, 0)), True)
    sp.anim('smoke', 8, 5, 'Chimney smoke rises in puffs and drifts over the yard.', lambda f: dict({'glowA': (0, 0, 0)}, **smoke_frame(f)), True)
    sp.anim('work', 32, 5, 'The tavern in the evening: patrons come and go, eat and drink, the sign swings, the windows flicker and the chimneys smoke.',
            lambda f: dict(glow(f, 'ABACBCAB'), sign=(swing[f % 8], 0, 0), **service(f), **smoke_frame(f), **lamps(f)), True)
    out = finish(sp, 'bar', t, ['The Roadside Inn: a two-storey timber tavern with a lantern door, a sign and two tables.',
                                 'The Busy Tavern: a side wing, a beer garden with string lights and three tables.',
                                 'The Grand Inn: an attic with dormers, a balcony with hanging lanterns and a beer cart.'])
    out.meta['capacity'] = len(seats)
    out.meta['seats'] = [{k: v for k, v in st.items()} for st in seats]
    out.meta['door'] = {'x': dx0 + 4, 'y': hy1}
    return out
