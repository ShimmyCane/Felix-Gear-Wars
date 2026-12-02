#!/usr/bin/env python3
"""Campaign 4 hi-res buildings: the farm, the windmill (three tiers) and the bakery (three tiers), at forty voxels per cell.

The first pass drew them at ten voxels per cell (assets/specs/campaign4-buildings.json). This pass reads each building's prompt and
design notes there, expands them (PROMPTS below), and draws the building again at four times the resolution: a two-by-two building is
80 voxels across. They are asset-viewer specs (the same parts and animations the viewer reads).

Writes:
  assets/hires/<id>.json     one spec per asset (farm4x, windmill4x-t1..t3, bakery4x-t1..t3)
  assets/hires/PROMPTS.md    the original prompts next to the expanded ones, and what each tier adds
  assets/viewer/index.html the review page (built on the viewer's own drawing code, see tools/c4_hires_page.html)

Run: python3 tools/make_c4_hires.py
Standard library only.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, lerp, solid_round, masonry_color, brick_wall, gable_roof, cone, sail_pose,  # noqa: E402
                          grass_ground, tufts, smoke_states, smoke_frame, loaf, chimney)
import c4_hires_creatures as cr  # noqa: E402
import c4_hires_chain as ch  # noqa: E402
import c4_hires_homes as hm  # noqa: E402
import c4_hires_huts as hu  # noqa: E402
import c4_hires_works as wk  # noqa: E402
import c4_hires_workshops as ws  # noqa: E402
import c4_hires_batch3 as b3  # noqa: E402
import c4_hires_batch4 as b4  # noqa: E402
import c4_hires_batch5 as b5  # noqa: E402
import c4_hires_batch6 as b6  # noqa: E402
import c4_hires_caravan as cvn  # noqa: E402
import c4_hires_beasts as bs  # noqa: E402
import c4_hires_staffing as stf  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'assets', 'hires')
VIEWER = os.path.join(ROOT, 'assets', 'viewer')
PAL['water'] = '#4f8fb8'
PAL['rope'] = '#cdb98a'
PAL['bunt1'] = '#c8323a'
PAL['bunt2'] = '#f4c542'
PAL['bunt3'] = '#4f78b8'
PAL['petal'] = '#e85d8a'
PAL['petal2'] = '#f4c542'


# ---------------------------------------------------------------- prompts

PROMPTS = {
    'farm': {
        'original': 'A two-by-two farm seen from above: four soil plots in a square, two sown with golden wheat, green grass round them, a small red-roofed shed on the fourth plot, storybook folk style.',
        'expanded': (
            'A two-by-two farm, drawn at forty voxels to the cell (80 across), seen from the game camera. The whole field is plantable: '
            'sixteen square raised beds in a four-by-four grid, each framed in low planks with a post at every corner, each tilled into four '
            'ridges and furrows of rich brown soil. Nothing stands on a bed: the shed is gone. Crops are drawn stalk by stalk, so a bed can be '
            'bare, sprouting, green, ripe or stubble, and the beds sit at different stages so the field looks lived in. A packed-earth path '
            'crosses the field both ways and meets at a scarecrow in a patched blue shirt and a straw hat, with a crow perched on one arm. A fence '
            'runs round the field with an open gate at the front; a hay-cart stands on the path with sheaves in it; a rain barrel, three hay bales '
            'and a red pennant on the corner post sit in the margin. Grass round the edge has tufts and pebbles. Storybook folk style, warm light, '
            'original drawing, no copied art.'),
        'moving': ['wheat sways in the wind (sway)', 'every bed cycles bare, sprout, green, ripe, stubble (grow)',
                   'beds are cut one after another and the cart fills with sheaves (harvest)',
                   'the scarecrow flaps, the crow bobs, the pennant waves, a butterfly drifts over the beds'],
    },
    'windmill': {
        'original': 'A two-by-two stone windmill, round stone tower, red conical cap, wooden sails, a dark door at the base, storybook folk style.',
        'expanded': (
            'A two-by-two stone windmill, drawn at forty voxels to the cell (80 across), that grows in three tiers on the same footprint. '
            'The tower is truly round and built of courses of stone in three warm greys with mortar lines and a darker plinth; it narrows as it rises; '
            'a red shingled cone cap sits on top with a gold finial. A dark arched plank door with a pale stone frame opens on the front, with two small '
            'arched windows above. Four lattice sails of cream cloth on timber beams turn on a gold hub in front of the tower, drawn in six poses so '
            'they really turn. The tower stands on a mound of packed earth in the grass, with a path from the door. Flour puffs out of the door as it works.'),
        'tiers': [
            'Tier 1, the Old Mill: a squat tower with four short sails, a door and two windows, a mound and a path.',
            'Tier 2, the Grinding House: a taller tower with longer sails, a stone grinding house built onto the left side with its own roof and door, '
            'an outside sack hoist (post, jib, rope and a flour sack that rises), and a cart of sacks waiting at the path.',
            'Tier 3, the Great Mill: a tall tower with a wooden gallery and railing round it, the longest sails with a denser lattice, a flag on the cap, '
            'a bigger grinding house on the left, a storehouse of sacks on the right, a tall hoist and a loaded cart.'],
        'moving': ['sails turn (turn, spin)', 'flour puffs from the door (flour)', 'the sack hoist lifts a sack (tiers 2 and 3)',
                   'everything together as the mill works (work)', 'the flag flutters (tier 3)'],
    },
    'bakery': {
        'original': 'A two-by-two stone bakehouse, red roof, a tall chimney with a dark top, a dark door and a window glowing warm from the oven, storybook folk style.',
        'expanded': (
            'A two-by-two stone bakehouse, drawn at forty voxels to the cell (80 across), that grows in three tiers on the same footprint. '
            'The house is courses of cream and grey stone on a darker plinth under a red tiled gable roof with an overhang; a tall stone chimney with a dark '
            'cap rises through the roof and smokes; a dark arched door with a stone step and two windows with timber frames face the front. '
            'A domed brick oven is built onto the right side with an arched mouth that glows; the window beside the door glows with it. '
            'In the yard a flat cobble path leads to the door, and a rack of cooling loaves stands in front. Loaves are drawn bread by bread, golden on top. '
            'Storybook folk style, warm light, original drawing.'),
        'tiers': [
            'Tier 1, the Village Oven: the bakehouse with one chimney, a small oven vault on the right, a door, two windows and one loaf rack.',
            'Tier 2, the Busy Bakehouse: a second chimney, a larger oven, a lean-to woodpile on the left, flower boxes, a hanging bread sign on a post, '
            'a roof dormer, and three loaf racks in the yard.',
            'Tier 3, the Bakery Shop: a second storey in cream plaster and dark timber, two smoking chimneys, a striped awning over a shop counter, '
            'bunting across the front, a hanging sign, a bigger brick oven hall, a flour cart and baskets of bread.'],
        'moving': ['chimney smoke rises and drifts (smoke)', 'the oven glow and the window flicker (oven)',
                   'the oven door lifts, a peel of loaves comes out, loaves appear on the rack (bake)',
                   'the sign swings, the awning and bunting stir (tiers 2 and 3)'],
    },
}


# ---------------------------------------------------------------- helpers shared by the buildings

# ---------------------------------------------------------------- the farm

PLOT = 13
PX = [6, 23, 44, 61]


def farm_stage_parts(sp, n, i, j):
    """The five looks of one bed's crop, each as its own state tag."""
    px, py = PX[i], PX[j]
    along_y = (i + j) % 2 == 0
    Rsp, Rgb, Rgt, Rrb, Rrt, Rst = [Raster() for _ in range(6)]
    z0 = 5
    for r0 in (1, 4, 7, 10):
        for k in range(6):
            u = r0 + (k % 2)
            v = 1 + 2 * k
            x, y = (px + u, py + v) if along_y else (px + v, py + u)
            ax = (0, 1) if along_y else (1, 0)  # direction along the row
            side = (1, 0) if along_y else (0, 1)
            h1 = int(hf(n, r0, k) * 2)
            for dz in range(1 + h1):
                Rsp.set(x, y, z0 + dz, col('sprout'))
            if h1:
                Rsp.set(x + side[0], y + side[1], z0 + 1, col('green2'))
            for dz in range(3):
                Rgb.set(x, y, z0 + dz, col('green'))
            Rgb.set(x + ax[0], y + ax[1], z0 + 2, col('green2'))
            Rgb.set(x - ax[0], y - ax[1], z0 + 1, col('green2'))
            for dz in range(3, 4 + h1):
                Rgt.set(x, y, z0 + dz, col('green2'))
            for dz in range(4):
                Rrb.set(x, y, z0 + dz, col('wheat') if (dz + k) % 3 else col('wheatD'))
            Rrb.set(x + ax[0], y + ax[1], z0 + 2, col('wheatD'))
            for dz in range(4, 6 + h1):
                Rrt.set(x, y, z0 + dz, col('wheatL'))
            Rrt.set(x + side[0], y + side[1], z0 + 5, col('wheat'))
            Rrt.set(x - side[0], y - side[1], z0 + 4, col('wheat'))
            Rst.set(x, y, z0, col('wheatD'))
            if hf(n, r0, k, 9) < 0.5:
                Rst.set(x, y, z0 + 1, col('wheat'))
    names = ['sp', 'gb', 'gt', 'rb', 'rt', 'st']
    for nm, Rr in zip(names, (Rsp, Rgb, Rgt, Rrb, Rrt, Rst)):
        tag = 'p%d%s' % (n, nm)
        sp.raster(Rr, tag)
        sp.mark_state(tag)


def build_farm():
    sp = Spec('farm4x', 'Farm')
    grass_ground(sp)
    # paths: a cross through the middle, flush with the grass
    sp.box(0, 36, 0, 80, 44, 2, 'path')
    sp.box(36, 0, 0, 44, 80, 2, 'path')
    R = Raster()
    for y in range(80):
        for x in range(80):
            if (36 <= y < 44) or (36 <= x < 44):
                r = hf(x, y, 21)
                if r < 0.16:
                    R.set(x, y, 1, col('path2'))
                elif r < 0.22:
                    R.set(x, y, 1, col('pebble'))
    sp.raster(R)
    tufts(sp, lambda x, y: not (30 <= y < 50 or 30 <= x < 50) and not any(PX[a] - 2 <= x < PX[a] + PLOT + 2 and PX[b] - 2 <= y < PX[b] + PLOT + 2 for a in range(4) for b in range(4)), 60, 3)
    # the sixteen beds
    for j in range(4):
        for i in range(4):
            n = j * 4 + i
            px, py = PX[i], PX[j]
            x0, y0, x1, y1 = px - 1, py - 1, px + PLOT + 1, py + PLOT + 1
            sp.box(x0, y0, 2, x1, y1, 5, 'wood')
            Rf = Raster()
            for x in range(x0, x1):
                for z in (3, 4):
                    for y in (y0, y1 - 1):
                        if hf(x // 3, z, y) < 0.35:
                            Rf.set(x, y, z, col('wood2'))
                    if x in (x0, x1 - 1):
                        continue
            for y in range(y0, y1):
                for z in (3, 4):
                    for x in (x0, x1 - 1):
                        if hf(y // 3, z, x) < 0.35:
                            Rf.set(x, y, z, col('wood2'))
            for (cx, cy) in ((x0, y0), (x1 - 1, y0), (x0, y1 - 1), (x1 - 1, y1 - 1)):
                for z in range(2, 6):
                    Rf.set(cx, cy, z, col('wood3'))
            sp.raster(Rf)
            sp.box(px, py, 2, px + PLOT, py + PLOT, 4, 'soil2')
            along_y = (i + j) % 2 == 0
            Rr = Raster()
            for r0 in (1, 4, 7, 10):
                for w in range(2):
                    for v in range(PLOT):
                        x, y = (px + r0 + w, py + v) if along_y else (px + v, py + r0 + w)
                        Rr.set(x, y, 4, col('soil') if (v + w) % 5 else col('soil3'))
            sp.raster(Rr)
            farm_stage_parts(sp, n, i, j)
    # fence round the field, open at the front
    posts = []
    for t in (1, 13, 25, 33, 47, 55, 67, 76):
        posts.append((t, 1))
        posts.append((t, 76))
    for t in (13, 25, 49, 61):
        posts.append((1, t))
        posts.append((76, t))
    for (x, y) in posts:
        if y == 76 and 35 < x < 45:
            continue
        sp.box(x, y, 2, x + 2, y + 2, 9, 'wood2')
        sp.box(x, y, 9, x + 2, y + 2, 10, 'wood3')
    for z in (4, 6):
        sp.box(1, 2, z, 79 - 1, 3, z + 1, 'wood')
        sp.box(2, 1, z, 3, 79 - 1, z + 1, 'wood')
        sp.box(77 - 1, 2, z, 78, 77, z + 1, 'wood')
        sp.box(1, 77, z, 35, 78, z + 1, 'wood')
        sp.box(45, 77, z, 78, 78, z + 1, 'wood')
    # the scarecrow at the crossing
    sp.box(39, 39, 2, 41, 41, 17, 'wood2', 'scpost')
    sp.box(37, 38, 7, 43, 42, 13, 'blue', 'scbody')
    sp.box(38, 38, 8, 40, 42, 10, 'cream', 'scbody')
    sp.box(35, 39, 11, 45, 41, 13, 'blue', 'scarms')
    sp.box(33, 39, 9, 35, 41, 12, 'straw', 'scarms')
    sp.box(45, 39, 9, 47, 41, 12, 'straw', 'scarms')
    sp.box(33, 40, 7, 34, 41, 9, 'straw', 'scarms')
    sp.box(46, 40, 7, 47, 41, 9, 'straw', 'scarms')
    sp.ell(40, 40, 15.5, 2.8, 2.8, 2.8, 'straw', 'schead')
    sp.box(38, 42, 15, 39, 43, 16, 'dark', 'schead')
    sp.box(41, 42, 15, 42, 43, 16, 'dark', 'schead')
    sp.box(39, 42, 13, 42, 43, 14, 'red', 'schead')
    sp.disc(40, 40, 18, 5.0, 5.0, 'wood3', 'schat')
    sp.disc(40, 40, 19, 3.0, 3.0, 'wood', 'schat', 3)
    sp.box(38, 37, 19, 42, 38, 20, 'red', 'schat')
    # the crow on the left arm
    sp.ell(36, 40, 14.4, 2.2, 1.5, 1.5, 'crow', 'crow')
    sp.ell(34, 40, 15.8, 1.2, 1.1, 1.1, 'crow', 'crow')
    sp.box(32, 40, 15, 34, 41, 16, 'beak', 'crow')
    sp.box(38, 40, 14, 40, 41, 15, 'crow', 'crow')
    # a hay cart on the east path
    sp.box(60, 37, 4, 72, 43, 5, 'planks', 'cart')
    sp.box(60, 37, 5, 72, 38, 9, 'wood2', 'cart')
    sp.box(60, 42, 5, 72, 43, 9, 'wood2', 'cart')
    sp.box(60, 38, 5, 61, 42, 9, 'wood', 'cart')
    sp.box(71, 38, 5, 72, 42, 9, 'wood', 'cart')
    for wx in (63, 69):
        sp.ell(wx, 36.5, 5, 3.4, 0.9, 3.4, 'dark', 'cart')
        sp.ell(wx, 43.5, 5, 3.4, 0.9, 3.4, 'dark', 'cart')
        sp.ell(wx, 36.5, 5, 1.2, 1.0, 1.2, 'steel', 'cart')
        sp.ell(wx, 43.5, 5, 1.2, 1.0, 1.2, 'steel', 'cart')
    sp.box(72, 38, 5, 76, 39, 6, 'wood2', 'cart')
    sp.box(72, 41, 5, 76, 42, 6, 'wood2', 'cart')
    for k, (cx, cy, cz) in enumerate(((63, 40, 9), (67, 40, 9), (65, 40, 11.2), (69, 40, 11.4))):
        tag = 'sheaf%d' % (k + 1)
        sp.ell(cx, cy, cz, 3.0, 2.2, 2.0, 'wheat', tag)
        sp.ell(cx, cy, cz + 1.4, 2.2, 1.6, 1.2, 'wheatL', tag)
        sp.box(int(cx) - 1, int(cy) - 3, int(cz) - 1, int(cx), int(cy) + 3, int(cz), 'beam2', tag)
    sp.mark_state('sheaf1', 'sheaf2', 'sheaf3', 'sheaf4')
    # rain barrel at the west end of the path, hay bales at the north end, a pennant on the north corner post
    sp.disc(7, 40, 2, 3.4, 3.4, 'wood2', 'body', 7)
    sp.disc(7, 40, 4, 3.6, 3.6, 'iron', 'body', 1)
    sp.disc(7, 40, 7, 3.6, 3.6, 'iron', 'body', 1)
    sp.disc(7, 40, 9, 2.8, 2.8, 'water', 'body', 1)
    for (bx, by, bz, w) in ((37, 4, 2, 6), (37, 10, 2, 6), (38, 5, 6, 4)):
        sp.box(bx, by, bz, bx + w, by + 5, bz + 4, 'straw')
        sp.box(bx + 1, by, bz, bx + 2, by + 5, bz + 4, 'wheatD')
        sp.box(bx + w - 2, by, bz, bx + w - 1, by + 5, bz + 4, 'wheatD')
    sp.box(1, 1, 10, 3, 3, 30, 'wood2')
    sp.ell(2, 2, 31, 1.6, 1.6, 1.6, 'gold')
    for k in range(5):
        L = 11 - 2 * k
        sp.box(3, 2, 27 - k, 3 + L, 3, 28 - k, 'red', 'flag')
    sp.box(3, 2, 28, 14, 3, 29, 'gold', 'flag')
    # a butterfly
    sp.box(28, 28, 17, 29, 29, 18, 'petal2', 'bfly')
    sp.box(29, 28, 18, 30, 29, 19, 'petal', 'bfly')
    sp.box(27, 28, 18, 28, 29, 19, 'petal', 'bfly')

    stage_cycle = [0, 1, 2, 3, 4]  # bare, sprout, grown, ripe, stubble

    def crops(stage_of, sway=None):
        d = {}
        for j in range(4):
            for i in range(4):
                n = j * 4 + i
                s = stage_of(n, i, j)
                sw = (sway(i, j) if sway else 0, 0, 0)
                if s == 1:
                    d['p%dsp' % n] = (0, 0, 0)
                elif s == 2:
                    d['p%dgb' % n] = (0, 0, 0)
                    d['p%dgt' % n] = sw
                elif s == 3:
                    d['p%drb' % n] = (0, 0, 0)
                    d['p%drt' % n] = sw
                elif s == 4:
                    d['p%dst' % n] = (0, 0, 0)
        return d

    def props(f, n=8, flap=True):
        k = f % n
        d = {}
        d['scarms'] = (0, 0, [0, 1, 1, 0, 0, -1, -1, 0][k % 8] if flap else 0)
        d['crow'] = (0, 0, [0, 0, -1, 0, 0, 0, -1, 0][k % 8])
        d['flag'] = (0, [0, 1, 1, 0, 0, -1, -1, 0][(k + 2) % 8] if flap else 0, [0, 0, 1, 1, 0, 0, 1, 1][k % 8])
        d['bfly'] = (int(round(7 * math.cos(2 * math.pi * k / n))), int(round(7 * math.sin(2 * math.pi * k / n))), int(round(2 * math.sin(4 * math.pi * k / n))))
        return d

    idle_stage = lambda n, i, j: [2, 3, 2, 1][(i + j) % 4] if (i, j) not in ((1, 2), (3, 0), (0, 3)) else 0
    sp.anim('idle', 1, 1, 'Stands still: the beds at different stages, the cart half full, the scarecrow and the crow quiet.',
            lambda f: dict(crops(idle_stage), sheaf1=(0, 0, 0), sheaf2=(0, 0, 0)), True)
    sp.anim('sway', 8, 5, 'The wind moves the field: the tops of the green and ripe wheat lean one way and the other, a little later in each bed. '
            'The scarecrow flaps its arms, the crow bobs, the pennant waves and a butterfly drifts over the beds.',
            lambda f: dict(dict(crops(idle_stage, lambda i, j: [0, 1, 1, 0, 0, -1, -1, 0][(f + i + j) % 8]), sheaf1=(0, 0, 0), sheaf2=(0, 0, 0)), **props(f)))
    sp.anim('grow', 15, 3, 'Every bed goes round its stages: bare soil, sprouts, green wheat, ripe wheat, stubble. Each bed starts at a different stage, so the field is always mixed.',
            lambda f: dict(crops(lambda n, i, j: stage_cycle[((f // 3) + (i + 2 * j)) % 5]), sheaf1=(0, 0, 0)))

    def harvest_stage(f):
        def st(n, i, j):
            cut = int(f * 16 / 12.0 + 0.0001)
            order = (n // 4) * 4 + (n % 4)
            return 4 if order < cut else 3
        return st
    sp.anim('harvest', 12, 3, 'The ripe field is cut bed by bed, and the cart fills with sheaves. A cut bed is left as stubble.',
            lambda f: dict(crops(harvest_stage(f)), **{('sheaf%d' % k): (0, 0, 0) for k in range(1, 1 + min(4, f // 3 + (1 if f > 0 else 0)))}), False)
    sp.meta = {
        'description': 'All sixteen squares are plantable: a four-by-four field of raised beds with paths, a fence, a scarecrow and a hay cart.',
        'prompt_original': PROMPTS['farm']['original'], 'prompt': PROMPTS['farm']['expanded'],
        'tier': 0, 'adds': [],
    }
    return sp


# ---------------------------------------------------------------- the windmill

WM = {
    1: dict(cy=30, r0=15.0, r1=11.5, h=34, cone_r=13.5, cone_h=15, hub_dz=6, L=30, W=7, bar=5, mound=26),
    2: dict(cy=29, r0=17.0, r1=12.5, h=42, cone_r=15.0, cone_h=17, hub_dz=8, L=34, W=8, bar=5, mound=28),
    3: dict(cy=28, r0=19.0, r1=13.5, h=52, cone_r=16.5, cone_h=19, hub_dz=10, L=38, W=9, bar=4, mound=30),
}
POSES = 6


def build_windmill(t):
    P = WM[t]
    sp = Spec('windmill4x-t%d' % t, 'Windmill, tier %d' % t)
    cx, cy = 40, P['cy']
    z0 = 3
    grass_ground(sp)
    # the mound and the path
    R = Raster()
    for y in range(80):
        for x in range(80):
            d = math.hypot(x + 0.5 - cx, (y + 0.5 - cy) * 1.0)
            if d < P['mound'] and d >= 0:
                R.set(x, y, 2, col('dirt') if hf(x, y, 4) > 0.2 else col('soil3'))
    sp.raster(R)
    path = Raster()
    for y in range(cy, 80):
        half = 4 + (y - cy) // 14
        for x in range(cx - half, cx + half):
            for z in (2,):
                path.set(x, y, z, col('path') if hf(x, y, 8) > 0.18 else col('path2'))
    sp.raster(path)
    tufts(sp, lambda x, y: math.hypot(x - cx, y - cy) > P['mound'] + 1 and not (cx - 8 < x < cx + 8 and y > cy), 70, 5 + t)

    # side buildings first (the tower is drawn over their joins)
    if t >= 2:
        left_annex(sp, t, P)
    if t >= 3:
        right_store(sp, P)

    # the tower
    zt = z0 + P['h']
    r_at = lambda z: lerp(P['r0'], P['r1'], (z - z0) / float(P['h']))
    Tw = Raster()

    def feat(x, y, z, on):
        if y <= cy + 2:
            return None
        zz = z - z0
        dxc = x + 0.5 - cx
        # the door
        dw = 5.0
        dh = 14
        arch = zz >= dh - 5
        lim = dw - ((zz - (dh - 5) + 1) ** 2) * 0.22 if arch else dw
        if zz < dh and abs(dxc) < lim:
            if abs(dxc) > lim - 1 or (zz == dh - 1):
                return col('stone3') if on and False else col('beam2')
            if int(dxc + 20) % 3 == 0:
                return col('door')
            if abs(dxc) < 1.2 and zz == 6:
                return col('gold')
            return col('wood2') if int(dxc + 20) % 3 == 1 else col('door')
        # the frame around the door
        if zz < dh + 2 and abs(dxc) < lim + 2 and on:
            return col('stone3')
        # windows
        wz = 24 + (6 if t == 1 else 10 if t == 2 else 14) - 6
        for wx in (-8.5, 8.5):
            if on and wz <= zz < wz + 6 and abs(dxc - wx) < 2.2 and y > cy + 3:
                if zz >= wz + 4 and abs(dxc - wx) > 1.4:
                    continue
                return col('glass') if abs(dxc - wx) < 1.6 and zz < wz + 5 else col('stone3')
        # a band of pale stone
        if on and zz in (P['h'] - 3, P['h'] - 2):
            return col('stone3')
        return None

    def shell(x, y, z, ang, course):
        r = r_at(z)
        return masonry_color(ang, r, z, z0)
    solid_round(Tw, cx, cy, z0, zt, r_at, shell, col('stone'), feat=feat, shell_w=2.0)
    # a darker plinth
    for z in (z0, z0 + 1):
        r = r_at(z)
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                d2 = (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2
                if r * r >= d2 > (r - 2.0) ** 2 and not (y > cy + 2 and abs(x + 0.5 - cx) < 5.5):
                    Tw.set(x, y, z, col('plinth') if hf(x, y, z) > 0.3 else col('slate'))
    sp.raster(Tw)

    # a wooden gallery round the tower (tier 3)
    if t >= 3:
        zg = z0 + 16
        Gr = Raster()
        rg = r_at(zg) + 4.5
        for y in range(int(cy - rg) - 1, int(cy + rg) + 2):
            for x in range(int(cx - rg) - 1, int(cx + rg) + 2):
                d2 = (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2
                if d2 <= rg * rg and d2 > (r_at(zg) - 1) ** 2:
                    Gr.set(x, y, zg, col('wood') if (x + y) % 4 else col('wood2'))
                    if d2 > (rg - 1.5) ** 2:
                        ang = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
                        post = int((ang + 6.2832) * rg / 4.0) % 2 == 0 and int((ang + 6.2832) * rg) % 4 < 2
                        for zz in range(zg + 1, zg + 5):
                            if post or zz == zg + 4:
                                Gr.set(x, y, zz, col('beam2') if zz == zg + 4 else col('wood3'))
        sp.raster(Gr)
    # the cap
    capz = zt
    Cp = Raster()
    cone(Cp, cx, cy, capz, P['cone_r'], P['cone_h'])
    sp.raster(Cp)
    for k in range(2):
        sp.disc(cx, cy, capz - 1 + k, P['cone_r'] + 1.0 - k * 0.3, P['cone_r'] + 1.0 - k * 0.3, 'roof2' if k == 0 else 'roof')
    sp.ell(cx, cy, capz + P['cone_h'] + 0.8, 1.8, 1.8, 1.8, 'gold')
    sp.box(cx, cy, capz + P['cone_h'], cx + 1, cy + 1, capz + P['cone_h'] + 3, 'beam2')
    if t >= 3:
        zf = capz + P['cone_h'] + 3
        sp.box(cx, cy, capz + P['cone_h'] + 1, cx + 1, cy + 1, zf + 7, 'beam2', 'body')
        for k in range(5):
            L = 8 - k * 1.4
            sp.box(cx + 1, cy, zf + 6 - k, cx + 1 + int(L), cy + 1, zf + 7 - k, 'red', 'flag')
    # the shaft and the sails
    hz = capz + P['hub_dz']
    yp = int(cy + P['r0']) + 2
    sp.box(cx - 1, int(cy + P['cone_r'] * 0.5), hz - 1, cx + 1, yp, hz + 1, 'beam2')
    sp.disc(cx, int(cy + r_at(capz) + 2), hz, 2.2, 2.2, 'beam')
    for k in range(POSES):
        Rs = Raster()
        sail_pose(Rs, cx, hz, yp, 20 - 15 * k, P['L'], P['W'], lattice=True)
        for (x, y, z), c in list(Rs.v.items()):
            pass
        tag = 'sail%d' % k
        sp.raster(Rs, tag)
        sp.mark_state(tag)

    # flour puffs from the door
    for a in range(6):
        c = ['flour', 'flour', 'flour2', 'flour2', 'flour2', 'smoke2'][a]
        fx, fy, fz = cx + 1 + a * 0.6, cy + P['r0'] + 3 + a * 1.9, z0 + 3 + a * 0.9
        sp.ell(fx, fy, fz, 2.2 + a * 0.5, 2.2 + a * 0.5, 1.8 + a * 0.4, c, 'fl%d' % a)
    sp.mark_state(*['fl%d' % a for a in range(6)])

    # the sack hoist (beside the tower, behind the sails) and the cart of sacks (in front of them), tiers 2 and 3
    hoist_h = 36 if t == 2 else 40
    if t >= 2:
        hx, hy = (62, 41) if t == 2 else (71, 43)
        rx_ = hx - 9
        sp.box(hx, hy, z0, hx + 2, hy + 2, z0 + hoist_h, 'wood2')
        sp.box(hx - 11, hy, z0 + hoist_h - 2, hx + 2, hy + 2, z0 + hoist_h, 'wood')
        for k in range(6):
            sp.box(hx - 1 - k, hy, z0 + hoist_h - 3 - k, hx - k + 1, hy + 2, z0 + hoist_h - 2 - k, 'wood3')
        sp.ell(rx_, hy + 1, z0 + hoist_h - 3, 1.6, 1.3, 1.6, 'iron')
        sp.box(rx_, hy + 1, z0 + 3, rx_ + 1, hy + 2, z0 + hoist_h - 4, 'rope')
        sp.box(rx_ - 4, hy - 3, z0, rx_ + 5, hy + 5, z0 + 1, 'path2')
        sp.ell(rx_ + 0.5, hy + 1.5, z0 + 5.2, 3.2, 3.0, 3.6, 'flour', 'sack')
        sp.ell(rx_ + 0.5, hy + 1.5, z0 + 7.0, 2.4, 2.2, 1.8, 'flour2', 'sack')
        sp.box(rx_, hy + 1, z0 + 8, rx_ + 1, hy + 2, z0 + 11, 'dark', 'sack')
        sp.state.add('sack')
        # cart
        cxl = 56
        cyl = 62
        sp.box(cxl, cyl, z0 + 3, cxl + 14, cyl + 9, z0 + 4, 'planks')
        sp.box(cxl, cyl, z0 + 4, cxl + 14, cyl + 1, z0 + 8, 'wood2')
        sp.box(cxl, cyl + 8, z0 + 4, cxl + 14, cyl + 9, z0 + 8, 'wood2')
        sp.box(cxl, cyl, z0 + 4, cxl + 1, cyl + 9, z0 + 8, 'wood')
        sp.box(cxl + 13, cyl, z0 + 4, cxl + 14, cyl + 9, z0 + 8, 'wood')
        for wx in (cxl + 3, cxl + 11):
            for wy in (cyl - 1.0, cyl + 10.0):
                sp.ell(wx, wy, z0 + 4, 3.6, 0.9, 3.6, 'dark')
                sp.ell(wx, wy, z0 + 4, 1.3, 1.0, 1.3, 'steel')
        sp.box(cxl - 8, cyl + 1, z0 + 3, cxl, cyl + 2, z0 + 4, 'wood2')
        sp.box(cxl - 8, cyl + 7, z0 + 3, cxl, cyl + 8, z0 + 4, 'wood2')
        for (sx, sy, sz) in ((cxl + 4, cyl + 4.5, z0 + 6.4), (cxl + 9, cyl + 4.5, z0 + 6.4), (cxl + 6.5, cyl + 4.5, z0 + 9.6)):
            sp.ell(sx, sy, sz, 3.2, 3.2, 3.0, 'flour')
            sp.ell(sx, sy, sz + 1.2, 2.2, 2.2, 2.0, 'flour2')
    # the animations
    def sails(f):
        return {'sail%d' % (f % POSES): (0, 0, 0)}

    def flagw(f):
        return {'flag': (0, [0, 1, 1, 0, 0, -1, -1, 0][f % 8], [0, 0, 1, 1, 0, 0, 1, 1][f % 8])} if t >= 3 else {}

    def flour(f, n=6):
        return {'fl%d' % ((f + 3 * i) % 6): (0, 0, 0) for i in range(2)}

    def hoist(f):
        if t < 2:
            return {}
        if f >= 11:
            return {}
        return {'sack': (0, 0, int(round(f * (hoist_h - 8) / 10.0)))}
    sp.anim('idle', 1, 1, 'Stands still: the sails are at rest.', lambda f: dict(sails(0), **({'sack': (0, 0, 0)} if t >= 2 else {})), True)
    sp.anim('turn', POSES, 6, 'The sails turn slowly in a light wind (a quarter turn in one second), six poses round.', lambda f: dict(sails(f), **flagw(f), **({'sack': (0, 0, 0)} if t >= 2 else {})), True)
    sp.anim('spin', POSES, 14, 'The sails spin fast in a strong wind.', lambda f: dict(sails(f), **flagw(f * 2), **({'sack': (0, 0, 0)} if t >= 2 else {})), True)
    sp.anim('flour', 12, 6, 'Flour puffs out of the grinding house door, two puffs at a time, drifting out over the path.', lambda f: dict(sails(0), **flour(f), **({'sack': (0, 0, 0)} if t >= 2 else {})), True)
    sp.anim('work', 12, 6, 'The mill at work: the sails turn, flour puffs from the door'
            + (', and the hoist lifts a sack of grain up to the jib, then a new sack is hooked on.' if t >= 2 else '.'),
            lambda f: dict(sails(f), **flour(f), **flagw(f), **hoist(f)), True)
    descs = {
        1: 'The Old Mill: a squat round stone tower, a red cone cap and four short sails.',
        2: 'The Grinding House: a taller tower, longer sails, a grinding house on the left, a sack hoist and a cart of sacks.',
        3: 'The Great Mill: a tall tower with a wooden gallery, the longest sails, a flag, two side buildings, a tall hoist and a loaded cart.'}
    sp.meta = {'description': descs[t], 'prompt_original': PROMPTS['windmill']['original'],
               'prompt': PROMPTS['windmill']['expanded'] + ' ' + PROMPTS['windmill']['tiers'][t - 1],
               'tier': t, 'adds': PROMPTS['windmill']['tiers'][:t]}
    return sp


def left_annex(sp, t, P):
    """The grinding house built onto the left of the tower."""
    R = Raster()
    x0, x1 = 3, 27
    y0, y1 = P['cy'] - 14, P['cy'] + 12
    h = 14 if t == 2 else 17
    brick_wall(R, x0, y0, 3, x1, y1, 3 + h)
    # door on the +y face
    for z in range(3, 3 + 11):
        for x in range(12, 18):
            if z - 3 < 8 or (z - 3 < 11 and 13 <= x < 17):
                R.set(x, y1 - 1, z, col('door') if x % 2 else col('wood2'))
    for z in range(3, 3 + 9):
        for x in (11, 18):
            R.set(x, y1 - 1, z, col('stone3'))
    # a window
    for z in range(3 + 8, 3 + 12):
        for x in (7, 8, 9):
            R.set(x, y1 - 1, z, col('glass'))
    for x in range(6, 11):
        R.set(x, y1 - 1, 3 + 7, col('wood'))
        R.set(x, y1 - 1, 3 + 12, col('wood'))
    for z in range(3 + 7, 3 + 13):
        R.set(6, y1 - 1, z, col('wood'))
        R.set(10, y1 - 1, z, col('wood'))
    sp.raster(R)
    Rr = Raster()
    gable_roof(Rr, x0, y0, x1, y1, 3 + h, pitch=1.0, overhang=2, gable_fill='stone')
    sp.raster(Rr)
    # a little chimney
    sp.box(20, y0 + 3, 3 + h, 24, y0 + 7, 3 + h + 12, 'stone2')
    sp.box(19, y0 + 2, 3 + h + 12, 25, y0 + 8, 3 + h + 14, 'dark')


def right_store(sp, P):
    """A storehouse of sacks on the right (tier 3)."""
    R = Raster()
    x0, x1 = 56, 77
    y0, y1 = P['cy'] - 12, P['cy'] + 10
    h = 13
    brick_wall(R, x0, y0, 3, x1, y1, 3 + h, stone=('stone2', 'stone', 'stone3'))
    for z in range(3, 3 + 9):
        for x in range(63, 70):
            R.set(x, y1 - 1, z, col('door') if x % 2 else col('wood2'))
    sp.raster(R)
    Rr = Raster()
    gable_roof(Rr, x0, y0, x1, y1, 3 + h, pitch=1.0, overhang=2, cols=('roof2', 'roof', 'roof3'))
    sp.raster(Rr)
    for k, (sx, sy) in enumerate(((60, y1 + 2), (65, y1 + 3), (72, y1 + 2))):
        sp.ell(sx, sy, 5.4, 2.8, 2.8, 2.4, 'flour')
        sp.ell(sx, sy, 7.4, 2.0, 2.0, 1.4, 'flour2')


# ---------------------------------------------------------------- the bakery

def build_bakery(t):
    sp = Spec('bakery4x-t%d' % t, 'Bakery, tier %d' % t)
    z0 = 3
    grass_ground(sp)
    # a cobble yard in front
    R = Raster()
    for y in range(44, 80):
        for x in range(4, 76):
            if 5 <= x < 75 and 47 <= y < 78 and hf(x // 3, y // 3, 2) > 0.1:
                R.set(x, y, 1, col('path') if (x // 3 + y // 3) % 2 else col('path2'))
                R.set(x, y, 0, col('path'))
    for y in range(30, 47):
        for x in range(20, 34):
            R.set(x, y, 1, col('path') if hf(x, y, 1) > 0.2 else col('path2'))
    sp.raster(R)
    tufts(sp, lambda x, y: (y < 44 and not (4 < x < 78 and 10 < y < 50)) or x < 4 or x > 76, 50, 9 + t)

    hx0, hx1 = 6, 46 if t < 3 else 50
    hy0, hy1 = 16, 44
    wall_h = 18 if t < 3 else 30
    # wall
    W = Raster()
    brick_wall(W, hx0, hy0, z0, hx1, hy1, z0 + (18 if t < 3 else 18), stone=('stone', 'stone2', 'stone3'))
    # the door
    dx0 = 24
    for z in range(z0, z0 + 13):
        for x in range(dx0, dx0 + 9):
            top = z - z0
            lim = 4.5 if top < 8 else 4.5 - ((top - 7) ** 2) * 0.28
            if abs(x + 0.5 - (dx0 + 4.5)) < lim:
                W.set(x, hy1 - 1, z, col('door') if (x - dx0) % 3 else col('wood2'))
                if top == 5 and x == dx0 + 6:
                    W.set(x, hy1 - 1, z, col('gold'))
    for z in range(z0, z0 + 15):
        for x in (dx0 - 1, dx0 + 9):
            W.set(x, hy1 - 1, z, col('stone3'))
    for x in range(dx0 - 1, dx0 + 10):
        W.set(x, hy1 - 1, z0 + 13, col('stone3'))
    for z in range(z0, z0 + 1):
        for x in range(dx0 - 3, dx0 + 12):
            for y in range(hy1, hy1 + 3):
                W.set(x, y, z, col('plinth'))
    for z in range(z0 + 1, z0 + 2):
        for x in range(dx0 - 1, dx0 + 10):
            for y in range(hy1, hy1 + 1):
                W.set(x, y, z, col('stone3'))
    # windows on the front: frames and a warm pane (the pane glows in the glow tags)
    win = [(11, 'a'), (37, 'b')]
    for wx, nm in win:
        for z in range(z0 + 8, z0 + 15):
            for x in range(wx - 1, wx + 8):
                edge = x in (wx - 1, wx + 7) or z in (z0 + 8, z0 + 14)
                mid = x == wx + 3 or z == z0 + 11
                W.set(x, hy1 - 1, z, col('wood2') if edge else (col('wood') if mid else col('glass')))
    sp.raster(W)
    # a second storey (tier 3), in plaster and dark timber
    zr = z0 + 18
    if t >= 3:
        U = Raster()
        for z in range(z0 + 18, z0 + 31):
            for y in range(hy0 - 1, hy1 + 1):
                for x in range(hx0 - 1, hx1 + 1):
                    edge = x in (hx0 - 1, hx1) or y in (hy0 - 1, hy1)
                    if not edge:
                        U.set(x, y, z, col('cream'))
                        continue
                    zz = z - (z0 + 18)
                    beam = (x - hx0) % 10 == 0 or zz in (0, 12) or (y - hy0) % 10 == 0 or ((x + y + zz) % 14 == 0 and False)
                    U.set(x, y, z, col('beam2') if beam else col('cream') if hf(x, y, z) > 0.1 else col('stone3'))
        # upper windows
        for wx in (13, 24, 36):
            for z in range(z0 + 22, z0 + 28):
                for x in range(wx, wx + 5):
                    edge = x in (wx, wx + 4) or z in (z0 + 22, z0 + 27)
                    U.set(x, hy1, z, col('wood2') if edge else col('glass'))
        sp.raster(U)
        zr = z0 + 31
    Rr = Raster()
    top = gable_roof(Rr, hx0, hy0, hx1, hy1, zr, pitch=1.0, overhang=2)
    sp.raster(Rr)
    # a dormer window on the roof (tiers 2 and 3)
    if t >= 2:
        dzr = zr + 4
        dr = Raster()
        dx = 27 if t < 3 else 28
        for z in range(dzr, dzr + 8):
            for x in range(dx, dx + 8):
                for y in range(hy1 - 3, hy1 + 1):
                    if z - dzr < 5 or (dx + 1 < x < dx + 6):
                        dr.set(x, y, z, col('cream'))
        for z in range(dzr + 1, dzr + 5):
            for x in range(dx + 2, dx + 6):
                dr.set(x, hy1, z, col('glass'))
        for x in range(dx - 1, dx + 9):
            for k in range(4):
                for y in range(hy1 - 3 - 1, hy1 + 2):
                    if abs(x - (dx + 3.5)) < 5 - k:
                        dr.set(x, y, dzr + 8 + k, col('roof') if (x + k) % 3 else col('roof2'))
        sp.raster(dr)
    # the chimneys
    ch_top = z0 + 32 if t < 3 else z0 + 46
    chimney(sp, 10, 20, 8, ch_top - z0)
    smoke_src = [(14, 24, ch_top + 2)]
    if t >= 2:
        chimney(sp, 38, 22, 7, ch_top - z0 - 4 if t < 3 else ch_top - z0 - 6)
        smoke_src.append((41, 25, (ch_top - 4 if t < 3 else ch_top - 6) + 2))
    # the oven: a brick vault built on the right
    ox0, ox1 = hx1, hx1 + (22 if t == 1 else 26)
    rx = 10 if t == 1 else 12
    ocx = (ox0 + ox1) // 2 + 1
    oy0, oy1 = 22, 46
    Ov = Raster()
    for y in range(oy0, oy1):
        for x in range(ox0, ox1):
            for z in range(z0, z0 + rx + 2):
                dx_, dz_ = x + 0.5 - ocx, z - z0 + 0.5
                d = math.hypot(dx_, dz_ * (1.0 if t == 1 else 1.0))
                if d <= rx and z >= z0:
                    on = d > rx - 2.0 or y >= oy1 - 2 or y < oy0 + 1
                    if not on:
                        Ov.set(x, y, z, col('brick3'))
                        continue
                    course = z - z0
                    ang = math.atan2(dz_, dx_)
                    s = ang * rx + (y // 3 % 2) * 2
                    c = col('soot') if (y % 3 == 0) or (s % 4 < 0.8) else col(['brick', 'brick2', 'brick3'][int(hf(int(s // 4), y // 3, 2) * 3)])
                    Ov.set(x, y, z, c)
    # the mouth, on the +y face
    mw = 5
    for y in range(oy1 - 3, oy1):
        for z in range(z0, z0 + 10):
            for x in range(ocx - mw - 1, ocx + mw + 1):
                dx_ = x + 0.5 - ocx
                lim = mw + 1 if z - z0 < 5 else (mw + 1) - ((z - z0 - 4) ** 2) * 0.28
                if abs(dx_) < lim - 1.2:
                    Ov.set(x, y, z, col('ember') if y < oy1 - 1 else col('soot'))
                elif abs(dx_) < lim and z - z0 < 9:
                    Ov.set(x, y, z, col('stone3'))
    sp.raster(Ov)
    # the oven flue
    sp.box(ocx - 2, 26, z0 + rx - 1, ocx + 2, 30, z0 + rx + 10, 'iron')
    sp.box(ocx - 3, 25, z0 + rx + 10, ocx + 3, 31, z0 + rx + 11, 'dark')
    smoke_src.append((ocx, 28, z0 + rx + 12))
    smoke_states(sp, smoke_src)
    # the glow: the oven mouth and the front windows, three flicker looks
    levels = {'A': ('glow', 'glow2'), 'B': ('glow3', 'glow'), 'C': ('glow2', 'glow')}
    for key, (c1, c2) in levels.items():
        tag = 'glow' + key
        for y in range(oy1 - 2, oy1):
            for z in range(z0 + 1, z0 + 7):
                for x in range(ocx - mw, ocx + mw):
                    if abs(x + 0.5 - ocx) < (mw - 1 if z - z0 > 4 else mw):
                        sp.box(x, y, z, x + 1, y + 1, z + 1, c1 if (x + z) % 3 else c2, tag)
        for wx, nm in win:
            for z in range(z0 + 9, z0 + 14):
                for x in range(wx, wx + 7):
                    if x == wx + 3 or z == z0 + 11:
                        continue
                    sp.box(x, hy1 - 1, z, x + 1, hy1, z + 1, c1 if (x + z + (1 if key == 'B' else 0)) % 3 else c2, tag)
    sp.mark_state('glowA', 'glowB', 'glowC')
    # the oven door and the peel with loaves
    sp.box(ocx - mw, oy1, z0, ocx + mw, oy1 + 1, z0 + 6, 'iron', 'ovenDoor')
    sp.box(ocx - 1, oy1, z0 + 6, ocx + 1, oy1 + 1, z0 + 7, 'gold', 'ovenDoor')
    sp.box(ocx - 1, oy1, z0 + 3, ocx + 1, oy1 + 14, z0 + 4, 'wood3', 'peel')
    sp.box(ocx - 3, oy1 + 8, z0 + 4, ocx + 3, oy1 + 14, z0 + 5, 'wood2', 'peel')
    for k in range(2):
        loaf(sp, ocx - 1.5 + 3 * k, oy1 + 11, z0 + 5, 'peel')
    sp.mark_state('ovenDoor', 'peel')
    # the cooling rack in the yard
    racks = {1: [(34, 58)], 2: [(10, 56), (34, 58), (48, 66)], 3: [(46, 58)]}[t]
    rack_loaves = {}
    for ri, (rx0, ry0) in enumerate(racks):
        for (px_, py_) in ((rx0, ry0), (rx0 + 14, ry0), (rx0, ry0 + 6), (rx0 + 14, ry0 + 6)):
            sp.box(px_, py_, z0, px_ + 1, py_ + 1, z0 + 8, 'wood2')
        sp.box(rx0, ry0, z0 + 8, rx0 + 15, ry0 + 7, z0 + 9, 'wood')
        sp.box(rx0 + 1, ry0 + 1, z0 + 3, rx0 + 14, ry0 + 6, z0 + 4, 'wood2')
        sp.box(rx0 + 1, ry0 + 1, z0 + 9, rx0 + 14, ry0 + 6, z0 + 10, 'cream')
        for tg, yy in (('rk%d_l' % ri, ry0 + 2.3), ('rk%d_u' % ri, ry0 + 4.7)):
            for k in range(4):
                loaf(sp, rx0 + 2.8 + k * 3.3, yy, z0 + 10, tg)
        sp.mark_state('rk%d_l' % ri, 'rk%d_u' % ri)
        rack_loaves[ri] = ('rk%d_l' % ri, 'rk%d_u' % ri)
    # a flour barrel and sacks by the door
    sp.disc(20, 49, z0, 3.4, 3.4, 'wood2', 'body', 8)
    sp.disc(20, 49, z0 + 2, 3.6, 3.6, 'iron', 'body', 1)
    sp.disc(20, 49, z0 + 6, 3.6, 3.6, 'iron', 'body', 1)
    sp.disc(20, 49, z0 + 8, 2.8, 2.8, 'flour', 'body', 1)
    sp.ell(44, 49, z0 + 2, 3.0, 2.8, 2.4, 'flour')
    sp.ell(47, 51, z0 + 2, 3.0, 2.8, 2.4, 'flour')

    # tier 2 and 3 additions: the woodpile, flower boxes, the bread sign
    if t >= 2:
        # a lean-to woodpile on the left side
        sp.box(2, 22, z0, 6, 42, z0 + 1, 'dirt')
        Wp = Raster()
        for z in range(z0, z0 + 8):
            for y in range(23, 41):
                for x in range(2, 6):
                    r = hf(x, y, z)
                    if (x + y // 2 + z) % 3 == 0:
                        Wp.set(x, y, z, col('wood') if r > 0.5 else col('wood3'))
                    else:
                        Wp.set(x, y, z, col('wood2') if r > 0.5 else col('dark'))
        sp.raster(Wp)
        for k in range(6):
            sp.box(1 + k // 3, 22, z0 + 8 + k, 7, 42, z0 + 9 + k, 'roof' if k % 2 else 'roof2')
        for fx in (11, 37):
            sp.box(fx - 1, hy1, z0 + 6, fx + 8, hy1 + 3, z0 + 8, 'wood2')
            for k in range(7):
                if hf(fx, k, 2) > 0.2:
                    sp.box(fx + k, hy1 + 1, z0 + 8, fx + k + 1, hy1 + 2, z0 + 9, 'green')
                sp.box(fx + k, hy1 + 1, z0 + 9, fx + k + 1, hy1 + 2, z0 + 10, 'petal' if k % 2 else 'petal2')
        # the hanging bread sign on a post, front left
        sp.box(4, 70, z0, 6, 72, z0 + 24, 'wood2')
        sp.box(4, 70, z0 + 22, 14, 72, z0 + 24, 'wood2')
        sp.box(10, 70, z0 + 18, 11, 71, z0 + 22, 'dark', 'sign')
        sp.box(13, 70, z0 + 18, 14, 71, z0 + 22, 'dark', 'sign')
        sp.box(8, 70, z0 + 10, 16, 72, z0 + 18, 'wood3', 'sign')
        sp.ell(12, 72, z0 + 14, 3.4, 0.9, 2.2, 'bread', 'sign')
        sp.ell(12, 72.4, z0 + 14.4, 2.6, 0.7, 1.4, 'bread2', 'sign')
    if t >= 3:
        # a shop counter and a striped awning over it, left of the door
        sp.box(8, 50, z0, 22, 54, z0 + 5, 'wood2', 'body')
        sp.box(8, 50, z0 + 5, 22, 54, z0 + 6, 'wood3', 'body')
        for k in range(5):
            loaf(sp, 11 + k * 2.8, 52, z0 + 6)
        aw = Raster()
        for y in range(46, 55):
            zz = z0 + 20 - (y - 46) // 2
            for x in range(6, 25):
                aw.set(x, y, zz, col('red') if (x // 3) % 2 == 0 else col('cream'))
                aw.set(x, y, zz - 1, col('red') if (x // 3) % 2 == 0 else col('cream')) if y > 52 else None
        for x in range(6, 25):
            for y in (54, 55):
                aw.set(x, y, z0 + 16, col('red') if (x // 3) % 2 == 0 else col('cream'))
        sp.raster(aw, 'awning')
        for px_ in (7, 23):
            sp.box(px_, 54, z0, px_ + 1, 55, z0 + 17, 'wood2')
        # bunting across the front
        for k in range(18):
            x = 6 + k * 4
            sag = int(round(2.4 * math.sin(math.pi * k / 17.0)))
            cc = ['bunt1', 'bunt2', 'bunt3'][k % 3]
            sp.box(x, 56, z0 + 22 - sag, x + 2, 57, z0 + 23 - sag, 'rope', 'bunting')
            sp.box(x, 56, z0 + 20 - sag, x + 2, 57, z0 + 22 - sag, cc, 'bunting')
            sp.box(x, 56, z0 + 19 - sag, x + 1, 57, z0 + 20 - sag, cc, 'bunting')
        sp.box(4, 56, z0, 6, 58, z0 + 24, 'wood2')
        sp.box(74, 56, z0, 76, 58, z0 + 24, 'wood2')
        # a flour cart and baskets of bread
        cxl, cyl = 56, 68
        sp.box(cxl, cyl, z0 + 3, cxl + 14, cyl + 9, z0 + 4, 'planks')
        sp.box(cxl, cyl, z0 + 4, cxl + 14, cyl + 1, z0 + 7, 'wood2')
        sp.box(cxl, cyl + 8, z0 + 4, cxl + 14, cyl + 9, z0 + 7, 'wood2')
        sp.box(cxl, cyl, z0 + 4, cxl + 1, cyl + 9, z0 + 7, 'wood')
        sp.box(cxl + 13, cyl, z0 + 4, cxl + 14, cyl + 9, z0 + 7, 'wood')
        for wx in (cxl + 3, cxl + 11):
            for wy in (cyl - 1.0, cyl + 10.0):
                sp.ell(wx, wy, z0 + 4, 3.6, 0.9, 3.6, 'dark')
                sp.ell(wx, wy, z0 + 4, 1.3, 1.0, 1.3, 'steel')
        for (sx, sy, sz) in ((cxl + 4, cyl + 4.5, z0 + 6.2), (cxl + 9, cyl + 4.5, z0 + 6.2), (cxl + 6.5, cyl + 4.5, z0 + 9.2)):
            sp.ell(sx, sy, sz, 3.2, 3.2, 3.0, 'flour')
            sp.ell(sx, sy, sz + 1.2, 2.2, 2.2, 2.0, 'flour2')
        for bx in (30, 40):
            sp.box(bx, 62, z0, bx + 6, 68, z0 + 4, 'crate')
            for k in range(4):
                loaf(sp, bx + 1.5 + (k % 2) * 3, 63.5 + (k // 2) * 3, z0 + 4)
    # animations
    def glow(f, seq):
        return {'glow' + seq[f % len(seq)]: (0, 0, 0)}

    def bunting(f):
        d = {}
        if t >= 3:
            d['bunting'] = (0, 0, [0, 1, 1, 0, 0, -1, -1, 0][f % 8] * 0)
            d['awning'] = (0, [0, 0, 1, 1, 0, 0, 0, 0][f % 8], 0)
        if t >= 2:
            d['sign'] = ([0, 1, 1, 0, -1, -1, 0, 0][f % 8], 0, 0)
        return d

    def racks_all(f=None, full=True):
        d = {}
        for ri, (l, u) in rack_loaves.items():
            if full:
                d[l] = (0, 0, 0)
                d[u] = (0, 0, 0)
        return d
    ndone = 12

    def bake(f):
        d = {}
        # door opens at 2..8, peel out at 3..7, loaves appear on the racks late
        d['glowA' if f % 2 == 0 else 'glowC'] = (0, 0, 0)
        if f in (0, 1, 11):
            d['ovenDoor'] = (0, 0, 0)
        elif f in (2, 3, 9, 10):
            d['ovenDoor'] = (0, 0, 7)
        else:
            d['ovenDoor'] = (0, 0, 9)
        peel = {4: 4, 5: 9, 6: 13, 7: 9, 8: 4}
        if f in peel:
            d['peel'] = (0, peel[f], 0)
        for ri, (l, u) in rack_loaves.items():
            if f >= 6:
                d[l] = (0, 0, 0)
            if f >= 9:
                d[u] = (0, 0, 0)
        d.update(smoke_frame(f))
        d.update(bunting(f))
        return d
    sp.anim('idle', 1, 1, 'Stands still: the oven glows, a loaf rack waits in the yard.', lambda f: dict({'glowA': (0, 0, 0), 'ovenDoor': (0, 0, 9), **racks_all(), 'sm1': (0, 0, 0), 'sm4': (0, 0, 0)}), True)
    sp.anim('smoke', 8, 5, 'Chimney smoke rises in puffs that grow and drift over the yard, from every chimney and the oven flue.', lambda f: dict({'glowA': (0, 0, 0), 'ovenDoor': (0, 0, 9), **racks_all(), **smoke_frame(f)}), True)
    sp.anim('oven', 8, 7, 'The oven mouth and the window flicker between three warm looks.',
            lambda f: dict({'ovenDoor': (0, 0, 9), **racks_all(), **glow(f, 'ABACBCAB'), **smoke_frame(f)}), True)
    sp.anim('bake', 12, 4, 'A bake: the oven door lifts, a peel of loaves slides out of the mouth and back, the door drops, and loaves appear on the racks to cool.',
            bake, True)
    if t >= 2:
        sp.anim('sign', 8, 5, 'The hanging bread sign swings in the breeze' + (', and the awning shifts.' if t >= 3 else '.'),
                lambda f: dict({'glowA': (0, 0, 0), 'ovenDoor': (0, 0, 9), **racks_all(), **bunting(f), **smoke_frame(f)}), True)
    descs = {
        1: 'The Village Oven: a stone bakehouse, one chimney, a small brick oven vault, one loaf rack.',
        2: 'The Busy Bakehouse: two chimneys, a bigger oven, a woodpile lean-to, flower boxes, a dormer, a bread sign and three loaf racks.',
        3: 'The Bakery Shop: a second storey, an awning shop counter, bunting, a flour cart and baskets of bread.'}
    sp.meta = {'description': descs[t], 'prompt_original': PROMPTS['bakery']['original'],
               'prompt': PROMPTS['bakery']['expanded'] + ' ' + PROMPTS['bakery']['tiers'][t - 1],
               'tier': t, 'adds': PROMPTS['bakery']['tiers'][:t]}
    return sp


# ---------------------------------------------------------------- the old pictures (ten voxels to the cell), for comparison

def old_specs():
    src = json.load(open(os.path.join(ROOT, 'assets', 'specs', 'campaign4-buildings.json')))
    pal = src['palette']
    out = {}
    for b in src['buildings']:
        if b['id'] not in REGISTRY:
            continue
        parts = [{'s': 'box', 'p': bx[:6], 'c': '#' + pal[bx[6]], 't': 'body'} for bx in b['boxes']]
        out['old-' + b['id']] = {'id': 'old-' + b['id'], 'name': b['name'] + ' (old, 10 per cell)', 'kind': 'building', 'footprint': 20,
                                 'description': b['description'], 'parts': parts,
                                 'anims': {'idle': {'frames': 1, 'fps': 1, 'loop': True, 'text': 'The first pass.', 'o': {}}}, 'speed': {},
                                 'prompt': b['prompt'], 'design': b.get('design', {}), 'animations_planned': b.get('animations', [])}
    return out


# ---------------------------------------------------------------- write

def write_prompts_md(specs):
    L = ['# Campaign 4 hi-res buildings: prompts', '',
         'Generated by `tools/make_c4_hires.py`. Each building was first drawn at 10 voxels to the cell. This pass is 40 to the cell (4 times as many across,',
         '64 times as many voxels in a volume). The original prompt is kept; the expanded prompt is what the new drawing follows.', '']
    names = {'farm': 'Farm', 'windmill': 'Windmill (the mill)', 'bakery': 'Bakery', 'barn': 'Barn', 'brewery': 'Brewery', 'sty': 'Pig sty', 'bar': 'Tavern', 'house': 'Hut', 'shack': 'Shack', 'cottage': 'Cottage', 'manor': 'Manor', 'forester': 'Forester hut', 'mine': 'Miner hut', 'mason': 'Stone mason hut', 'hunting': 'Hunting lodge', 'fishery': 'Fishery', 'townhall': 'Town hall', 'store': 'Store', 'sawmill': 'Sawmill', 'pasture': 'Pasture', 'cheesemaker': 'Cheese maker', 'tailor': 'Tailor', 'apothecary': 'Apothecary', 'sheepfold': 'Sheepfold', 'weaver': 'Cotton weaver', 'coop': 'Chicken coop', 'smithy': 'Smithy', 'forge': 'Forge', 'charcoal': 'Charcoal kiln', 'herbs': 'Garden hall', 'apiary': 'Apiary', 'butcher': 'Butcher', 'chandlery': 'Chandlery', 'school': 'School', 'counting': 'Counting house', 'bridge': 'Bridge', 'market': 'Market', 'cart': 'Cart house', 'trading': 'Trading post', 'hospital': 'Hospital', 'keep': 'Keep', 'oilpress': 'Oil press', 'brassworks': 'Brass works', 'runetower': 'Rune tower', 'rubble': 'Rubble', 'crate': 'Stockpile crate', 'caravan': 'Market caravan'}
    allp = dict(PROMPTS)
    allp.update(ch.CHAIN_PROMPTS)
    allp.update(hm.HOME_PROMPTS)
    allp.update(hu.HUT_PROMPTS)
    allp.update(wk.WORKS_PROMPTS)
    allp.update(ws.SHOP_PROMPTS)
    allp.update(b3.B3_PROMPTS)
    allp.update(b4.B4_PROMPTS)
    allp.update(b5.B5_PROMPTS)
    allp.update(b6.B6_PROMPTS)
    allp['caravan'] = cvn.CARAVAN_PROMPT
    allp.update(bs.BEAST_PROMPTS)
    for key in ('farm', 'windmill', 'bakery', 'barn', 'brewery', 'sty', 'bar', 'house', 'shack', 'cottage', 'manor', 'forester', 'mine', 'mason', 'hunting', 'fishery', 'townhall', 'store', 'sawmill', 'pasture', 'cheesemaker', 'tailor', 'apothecary', 'sheepfold', 'weaver', 'coop', 'smithy', 'forge', 'charcoal', 'herbs', 'apiary', 'butcher', 'chandlery', 'school', 'counting', 'bridge', 'market', 'cart', 'trading', 'hospital', 'keep', 'oilpress', 'brassworks', 'runetower', 'rubble', 'crate', 'caravan'):
        p = allp[key]
        L += ['## ' + names[key], '', '**Original prompt.** ' + p['original'], '', '**Expanded prompt.** ' + p['expanded'], '']
        if 'tiers' in p:
            L += ['**Tiers** (each tier keeps the footprint and adds to the one before):', '']
            L += ['- ' + x for x in p['tiers']]
            L.append('')
        L += ['**What moves.**', ''] + ['- ' + x for x in p['moving']] + ['']
    L += ['## Assets', '']
    for sid, s in specs.items():
        nv = sum(len(a['o']) for a in s['anims'].values())
        L.append('- `%s`: %s Animations: %s.' % (sid, s['description'], ', '.join('`%s` (%d frames)' % (k, v['frames']) for k, v in s['anims'].items())))
    with open(os.path.join(OUT, 'PROMPTS.md'), 'w') as fh:
        fh.write('\n'.join(L) + '\n')


# ---------------------------------------------------------------- the registry (the skill adds a line here for each new asset)

# game building id -> the viewer assets drawn for it (one per tier, a farm has one). `aliases` are other names people use.
SHOWCASE_ROLES = [('farmer', 'm', False, 'hoe', 0), ('baker', 'm', False, 'peel', 0), ('miller', 'm', False, 'none', 0), ('builder', 'm', False, 'hammer', 0),
                  ('miner', 'm', False, 'pick', 0), ('woodcutter', 'm', False, 'axe', 0),
                  # women work every trade; a mother to be keeps working (belly 1 to 3, how far along)
                  ('farmer', 'f', False, 'sickle', 0), ('baker', 'f', False, 'peel', 0), ('miller', 'f', False, 'none', 0), ('forester', 'f', False, 'axe', 0),
                  ('fisher', 'f', False, 'rod', 0), ('tailor', 'f', False, 'shears', 0), ('apothecary', 'f', False, 'bottle', 0), ('healer', 'f', False, 'none', 0),
                  ('mason', 'f', False, 'hammer', 0), ('farmer', 'f', False, 'hoe', 2), ('baker', 'f', False, 'peel', 3), ('none', 'f', False, 'none', 1),
                  ('none', 'm', True, 'none', 0)]


def showcase_person(role, sex, kid, tool, belly=0):
    roles = cr.read_roles()
    w = roles.get(role, roles['none'])
    res = {'shirt': w['shirt'], 'hat': w['hat'], 'pants': w['pants'], 'apron': w.get('apron', w['shirt']), 'skirt': cr.mix_hex(w['shirt'], w['pants'], 0.45), 'hair': '#4a2e1e', 'kidshirt': '#f0b850'}
    if kid:
        res['hat'] = '#e0583a'
    sp = cr.build_person(None if role == 'none' else role, sex, kid, resolve=res, tool=tool, belly=belly)
    sp.id = 'villager-' + role.replace(' ', '-') + ('-kid' if kid else '-f' if sex == 'f' else '') + ('-pregnant%d' % belly if belly else '')
    return sp


# game building id -> the viewer assets drawn for it (one per tier, a farm has one). `aliases` are other names people use.
# game building id -> the viewer assets drawn for it (one per tier, a farm has one). `aliases` are other names people use.
REGISTRY = {
    'farm': [build_farm],
    'mill': [lambda: build_windmill(1), lambda: build_windmill(2), lambda: build_windmill(3)],
    'bakery': [lambda: build_bakery(1), lambda: build_bakery(2), lambda: build_bakery(3)],
    'tree-round': [lambda: cr.build_tree('round')], 'tree-pine': [lambda: cr.build_tree('pine')],
    'tree-birch': [lambda: cr.build_tree('birch')], 'tree-bush': [lambda: cr.build_tree('bush')],
    'rock': [cr.build_rock],
    'deer': [cr.build_deer], 'rabbit': [cr.build_rabbit],
    'barn': [lambda: ch.build_barn(1), lambda: ch.build_barn(2), lambda: ch.build_barn(3)],
    'brewery': [lambda: ch.build_brewery(1), lambda: ch.build_brewery(2), lambda: ch.build_brewery(3)],
    'sty': [lambda: ch.build_sty(1), lambda: ch.build_sty(2), lambda: ch.build_sty(3)],
    'bar': [lambda: ch.build_tavern(1), lambda: ch.build_tavern(2), lambda: ch.build_tavern(3)],
    'pig': [ch.build_pig],
    'townhall': [wk.build_townhall], 'store': [wk.build_store],
    'sawmill': [lambda: wk.build_sawmill(1), lambda: wk.build_sawmill(2), lambda: wk.build_sawmill(3)],
    'pasture': [lambda: wk.build_pasture(1), lambda: wk.build_pasture(2), lambda: wk.build_pasture(3)],
    'cheesemaker': [lambda: wk.build_cheesemaker(1), lambda: wk.build_cheesemaker(2), lambda: wk.build_cheesemaker(3)],
    'cow': [wk.build_cow],
    'tailor': [lambda: ws.build_tailor(1), lambda: ws.build_tailor(2), lambda: ws.build_tailor(3)], 'apothecary': [lambda: ws.build_apothecary(1), lambda: ws.build_apothecary(2), lambda: ws.build_apothecary(3)], 'sheepfold': [lambda: ws.build_sheepfold(1), lambda: ws.build_sheepfold(2), lambda: ws.build_sheepfold(3)], 'weaver': [lambda: ws.build_weaver(1), lambda: ws.build_weaver(2), lambda: ws.build_weaver(3)], 'coop': [lambda: ws.build_coop(1), lambda: ws.build_coop(2), lambda: ws.build_coop(3)],
    'smithy': [lambda: b3.build_smithy(1), lambda: b3.build_smithy(2), lambda: b3.build_smithy(3)], 'forge': [lambda: b3.build_forge(1), lambda: b3.build_forge(2), lambda: b3.build_forge(3)], 'charcoal': [lambda: b3.build_charcoal(1), lambda: b3.build_charcoal(2), lambda: b3.build_charcoal(3)], 'herbs': [lambda: b3.build_herbs(1), lambda: b3.build_herbs(2), lambda: b3.build_herbs(3)], 'apiary': [lambda: b3.build_apiary(1), lambda: b3.build_apiary(2), lambda: b3.build_apiary(3)],
    'butcher': [lambda: b4.build_butcher(1), lambda: b4.build_butcher(2), lambda: b4.build_butcher(3)], 'chandlery': [lambda: b4.build_chandlery(1), lambda: b4.build_chandlery(2), lambda: b4.build_chandlery(3)], 'counting': [lambda: b4.build_counting(1), lambda: b4.build_counting(2), lambda: b4.build_counting(3)],
    'school': [b4.build_school], 'bridge': [b4.build_bridge],
    'cart': [lambda: b5.build_cart(1), lambda: b5.build_cart(2), lambda: b5.build_cart(3)], 'hospital': [lambda: b5.build_hospital(1), lambda: b5.build_hospital(2), lambda: b5.build_hospital(3)],
    'market': [b5.build_market], 'trading': [b5.build_trading], 'keep': [b5.build_keep],
    'oilpress': [lambda: b6.build_oilpress(1), lambda: b6.build_oilpress(2), lambda: b6.build_oilpress(3)], 'brassworks': [lambda: b6.build_brassworks(1), lambda: b6.build_brassworks(2), lambda: b6.build_brassworks(3)], 'runetower': [lambda: b6.build_runetower(1), lambda: b6.build_runetower(2), lambda: b6.build_runetower(3)],
    'rubble': [b6.build_rubble], 'crate': [b6.build_crate],
    'caravan': [cvn.build_caravan], 'dog': [bs.build_dog], 'boar': [bs.build_boar],
    'sheep': [ws.build_sheep], 'chicken': [ws.build_chicken],
    'forester': [lambda: hu.build_forester(1), lambda: hu.build_forester(2), lambda: hu.build_forester(3)],
    'mine': [lambda: hu.build_mine(1), lambda: hu.build_mine(2), lambda: hu.build_mine(3)],
    'mason': [lambda: hu.build_mason(1), lambda: hu.build_mason(2), lambda: hu.build_mason(3)],
    'hunting': [lambda: hu.build_hunting(1), lambda: hu.build_hunting(2), lambda: hu.build_hunting(3)],
    'fishery': [lambda: hu.build_fishery(1), lambda: hu.build_fishery(2), lambda: hu.build_fishery(3)],
    'house': [hm.build_hut], 'shack': [hm.build_shack],
    'cottage': [lambda: hm.build_cottage(1), lambda: hm.build_cottage(2), lambda: hm.build_cottage(3)],
    'manor': [lambda: hm.build_manor(1), lambda: hm.build_manor(2), lambda: hm.build_manor(3)],
    'villager': [(lambda r=r, sx=sx, k=k, t=t, bl=bl: showcase_person(r, sx, k, t, bl)) for (r, sx, k, t, bl) in SHOWCASE_ROLES],
}
# the staff are added to the drawings as the queue reaches them (tools/c4_hires_staffing.py)
for _bid in stf.STAFF:
    REGISTRY[_bid] = [(lambda f=f, b=_bid, i=i: stf.apply(b, i + 1, f())) for i, f in enumerate(REGISTRY[_bid])]
ALIASES = {'windmill': 'mill', 'wind mill': 'mill', 'bakehouse': 'bakery', 'villagers': 'villager', 'people': 'villager', 'person': 'villager',
           'ore': 'rock', 'ores': 'rock', 'huts': ['forester', 'mine', 'mason', 'hunting', 'fishery'], 'resource huts': ['forester', 'mine', 'mason', 'hunting', 'fishery'], 'miner': 'mine', 'miner hut': 'mine', 'lodge': 'hunting', 'cows': 'cow', 'town hall': 'townhall', 'cheese maker': 'cheesemaker', 'cheese': 'cheesemaker', 'hunting lodge': 'hunting', 'forester hut': 'forester', 'mason hut': 'mason', 'hut': 'house', 'huts': 'house', 'shacks': 'shack', 'cottages': 'cottage', 'manors': 'manor', 'homes': ['house', 'shack', 'cottage', 'manor'], 'home': ['house', 'shack', 'cottage', 'manor'], 'tavern': 'bar', 'pigsty': 'sty', 'pig sty': 'sty', 'pigs': 'pig', 'tavern chain': ['barn', 'brewery', 'sty', 'bar', 'pig'], 'tavern-chain': ['barn', 'brewery', 'sty', 'bar', 'pig'], 'rocks': 'rock', 'animals': ['deer', 'rabbit'], 'trees': ['tree-round', 'tree-pine', 'tree-birch', 'tree-bush'],
           'tree': ['tree-round', 'tree-pine', 'tree-birch', 'tree-bush']}
# how the review page groups them: (tab key, tab name, registry keys)
PAGE_GROUPS = [('farm', 'Farm', ['farm']), ('mill', 'Windmill', ['mill']), ('bakery', 'Bakery', ['bakery']),
               ('trees', 'Trees', ['tree-round', 'tree-pine', 'tree-birch', 'tree-bush']), ('rock', 'Rock and ore', ['rock']),
               ('barn', 'Barn', ['barn']), ('brewery', 'Brewery', ['brewery']), ('sty', 'Pig sty', ['sty']), ('bar', 'Tavern', ['bar']),
               ('townhall', 'Town hall', ['townhall']), ('store', 'Store', ['store']), ('sawmill', 'Sawmill', ['sawmill']), ('pasture', 'Pasture', ['pasture']), ('cheesemaker', 'Cheese maker', ['cheesemaker']),
               ('forester', 'Forester hut', ['forester']), ('mine', 'Miner hut', ['mine']), ('mason', 'Mason hut', ['mason']), ('hunting', 'Hunting lodge', ['hunting']), ('fishery', 'Fishery', ['fishery']), ('house', 'Hut', ['house']), ('shack', 'Shack', ['shack']), ('cottage', 'Cottage', ['cottage']), ('manor', 'Manor', ['manor']),
               ('tailor', 'Tailor', ['tailor']), ('apothecary', 'Apothecary', ['apothecary']), ('sheepfold', 'Sheepfold', ['sheepfold']), ('weaver', 'Cotton weaver', ['weaver']), ('coop', 'Chicken coop', ['coop']),
               ('smithy', 'Smithy', ['smithy']), ('forge', 'Forge', ['forge']), ('charcoal', 'Charcoal kiln', ['charcoal']), ('herbs', 'Garden hall', ['herbs']), ('apiary', 'Apiary', ['apiary']),
               ('butcher', 'Butcher', ['butcher']), ('chandlery', 'Chandlery', ['chandlery']), ('school', 'School', ['school']), ('counting', 'Counting house', ['counting']), ('bridge', 'Bridge', ['bridge']),
               ('market', 'Market', ['market']), ('cart', 'Cart house', ['cart']), ('trading', 'Trading post', ['trading']), ('hospital', 'Hospital', ['hospital']), ('keep', 'Keep', ['keep']),
               ('oilpress', 'Oil press', ['oilpress']), ('brassworks', 'Brass works', ['brassworks']), ('runetower', 'Rune tower', ['runetower']), ('rubble', 'Rubble', ['rubble']), ('crate', 'Stockpile crate', ['crate']), ('caravan', 'Market caravan', ['caravan']),
               ('animals', 'Animals', ['deer', 'rabbit', 'pig', 'cow', 'sheep', 'chicken', 'dog', 'boar']), ('villager', 'Villagers', ['villager'])]
DISPLAY = {'farm': 'Farm', 'mill': 'Windmill', 'bakery': 'Bakery'}
TIER_NAMES = {'mill': ['The Old Mill', 'The Grinding House', 'The Great Mill'], 'bakery': ['The Village Oven', 'The Busy Bakehouse', 'The Bakery Shop']}
TIER_NAMES.update(ch.TIER_NAMES)
DISPLAY.update(ch.DISPLAY)
TIER_NAMES.update(hm.TIER_NAMES)
DISPLAY.update(hm.DISPLAY)
TIER_NAMES.update(hu.TIER_NAMES)
DISPLAY.update(hu.DISPLAY)
TIER_NAMES.update(wk.TIER_NAMES)
DISPLAY.update(wk.DISPLAY)
TIER_NAMES.update(ws.TIER_NAMES)
DISPLAY.update(ws.DISPLAY)
TIER_NAMES.update(b3.TIER_NAMES)
DISPLAY.update(b3.DISPLAY)
TIER_NAMES.update(b4.TIER_NAMES)
DISPLAY.update(b4.DISPLAY)
TIER_NAMES.update(b5.TIER_NAMES)
DISPLAY.update(b5.DISPLAY)
TIER_NAMES.update(b6.TIER_NAMES)
DISPLAY.update(b6.DISPLAY)
# what the game shows, and the animation it plays when idle / at work
GAME_ANIMS = {'farm': {'idle': 'idle'}, 'mill': {'idle': 'idle', 'work': 'work'}, 'bakery': {'idle': 'idle', 'work': 'bake'},
              'tree-round': {'idle': 'idle', 'work': 'shake'}, 'tree-pine': {'idle': 'idle', 'work': 'shake'}, 'tree-birch': {'idle': 'idle', 'work': 'shake'},
              'tree-bush': {'idle': 'idle', 'work': 'shake'}, 'rock': {'idle': 'idle'},
              'barn': {'idle': 'idle', 'work': 'work'}, 'brewery': {'idle': 'idle', 'work': 'work'}, 'sty': {'idle': 'idle', 'work': 'work'}, 'bar': {'idle': 'idle', 'work': 'work', 'smoke': 'smoke'},
              'townhall': {'idle': 'idle', 'work': 'work'}, 'store': {'idle': 'idle', 'work': 'work'}, 'sawmill': {'idle': 'idle', 'work': 'work'}, 'pasture': {'idle': 'idle', 'work': 'work'}, 'cheesemaker': {'idle': 'idle', 'work': 'work'},
              'forester': {'idle': 'idle', 'work': 'work'}, 'mine': {'idle': 'idle', 'work': 'work'}, 'mason': {'idle': 'idle', 'work': 'work'}, 'hunting': {'idle': 'idle', 'work': 'work'}, 'fishery': {'idle': 'idle', 'work': 'work'}, 'oilpress': {'idle': 'idle', 'work': 'work'}, 'brassworks': {'idle': 'idle', 'work': 'work'}, 'runetower': {'idle': 'idle', 'work': 'work'}, 'rubble': {'idle': 'idle', 'work': 'work'}, 'crate': {'idle': 'idle'}, 'caravan': {'idle': 'idle', 'work': 'work'}, 'market': {'idle': 'idle', 'work': 'work'}, 'cart': {'idle': 'idle', 'work': 'work'}, 'trading': {'idle': 'idle', 'work': 'work'}, 'hospital': {'idle': 'idle', 'work': 'work'}, 'keep': {'idle': 'idle', 'work': 'work'}, 'butcher': {'idle': 'idle', 'work': 'work'}, 'chandlery': {'idle': 'idle', 'work': 'work'}, 'school': {'idle': 'idle', 'work': 'work'}, 'counting': {'idle': 'idle', 'work': 'work'}, 'bridge': {'idle': 'idle', 'work': 'work'}, 'smithy': {'idle': 'idle', 'work': 'work'}, 'forge': {'idle': 'idle', 'work': 'work'}, 'charcoal': {'idle': 'idle', 'work': 'work'}, 'herbs': {'idle': 'idle', 'work': 'work'}, 'apiary': {'idle': 'idle', 'work': 'work'}, 'tailor': {'idle': 'idle', 'work': 'work'}, 'apothecary': {'idle': 'idle', 'work': 'work'}, 'sheepfold': {'idle': 'idle', 'work': 'work'}, 'weaver': {'idle': 'idle', 'work': 'work'}, 'coop': {'idle': 'idle', 'work': 'work'}, 'house': {'idle': 'idle', 'work': 'work'}, 'shack': {'idle': 'idle', 'work': 'work'}, 'cottage': {'idle': 'idle', 'work': 'work'}, 'manor': {'idle': 'idle', 'work': 'work'}}
# items drawn into assets/specs/campaign4-items.json rather than the buildings file
ITEM_KEYS = ('deer', 'rabbit')


def resolve(names):
    out = []
    for n in names:
        k = ALIASES.get(n.lower().strip(), n.lower().strip())
        for kk in (k if isinstance(k, list) else [k]):
            if kk not in REGISTRY:
                raise SystemExit('no hi-res design for "%s" yet (known: %s). Add a builder to REGISTRY.' % (n, ', '.join(sorted(REGISTRY))))
            if kk not in out:
                out.append(kk)
    return out


# ---------------------------------------------------------------- the low-resolution version (10 voxels to the cell)

def voxels_of(spec_json, anim='idle', frame=0):
    """The voxels showing in one frame: {(x, y, z): (colour, tag)}. Same rules as the viewer: a voxel per tag, the later part wins."""
    cells = {}
    n = 0
    for p in spec_json['parts']:
        q = p['p']
        c = int(p['c'][1:], 16)
        if p['s'] == 'box':
            for z in range(q[2], q[5]):
                for y in range(q[1], q[4]):
                    for x in range(q[0], q[3]):
                        cells[(x, y, z, p['t'])] = (n, c)
                        n += 1
        else:
            cx, cy, cz, rx, ry, rz = q
            for z in range(max(0, int(math.floor(cz - rz))), int(cz + rz) + 1):
                for y in range(max(0, int(math.floor(cy - ry))), int(cy + ry) + 1):
                    for x in range(max(0, int(math.floor(cx - rx))), int(cx + rx) + 1):
                        if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + ((z + .5 - cz) / rz) ** 2 <= 1:
                            cells[(x, y, z, p['t'])] = (n, c)
                            n += 1
    offs = spec_json['anims'][anim]['o']
    out = {}
    for (x, y, z, t), (order, c) in cells.items():
        o = offs.get(t)
        if o:
            d = o[min(frame, len(o) - 1)]
            x, y, z = x + d[0], y + d[1], z + d[2]
        if x < 0 or y < 0 or z < 0 or x >= 80 or y >= 80:
            continue
        cur = out.get((x, y, z))
        if cur is None or order >= cur[0]:
            out[(x, y, z)] = (order, c, t)
    return {k: (v[1], v[2]) for k, v in out.items()}


def nearest_name(c, names):
    r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
    best, bd = None, 1e9
    for nm, hx in names.items():
        v = int(hx.lstrip('#'), 16)
        d = (r - ((v >> 16) & 255)) ** 2 + (g - ((v >> 8) & 255)) ** 2 + (b - (v & 255)) ** 2
        if d < bd:
            best, bd = nm, d
    return best


LOWRES_ANIM = {'bar': 'smoke'}      # the pose to downsample (a tavern without its guests)


def lowres_from_hires(spec_json, palette, names_only=False, anim='idle'):
    """Four-by-four-by-four blocks of the hi-res voxels become one voxel (80 across becomes 20). A block is filled when enough of it is
    (thin things such as sails and fences count for more), and takes its most common colour, named from the palette.
    Returns (boxes, new palette entries)."""
    vox = voxels_of(spec_json, anim)
    blocks = {}
    for (x, y, z), (c, t) in vox.items():
        w = 1.4 if t in ('flag', 'scarms', 'schead', 'schat', 'scbody', 'scpost') else 1.0
        b = blocks.setdefault((x // 4, y // 4, z // 4), {'w': 0.0, 'c': {}})
        b['w'] += w
        b['c'][c] = b['c'].get(c, 0.0) + w
    names = dict(palette)
    if not names_only:
        for k, v in PAL.items():
            names.setdefault(k, v)
    cells = {}
    for k, b in blocks.items():
        if b['w'] < 12:
            continue
        top = max(b['c'].items(), key=lambda kv: kv[1])[0]
        cells[k] = nearest_name(top, names)
    # greedy boxes: a run along x, grown along y, then stacked along z
    layers = {}
    for (x, y, z), nm in cells.items():
        layers.setdefault(z, {})[(x, y)] = nm
    rects = []
    for z, grid in sorted(layers.items()):
        used = set()
        for (x, y) in sorted(grid, key=lambda k: (k[1], k[0])):
            if (x, y) in used:
                continue
            nm = grid[(x, y)]
            x1 = x
            while grid.get((x1 + 1, y)) == nm and (x1 + 1, y) not in used:
                x1 += 1
            y1 = y
            while all(grid.get((xx, y1 + 1)) == nm and (xx, y1 + 1) not in used for xx in range(x, x1 + 1)):
                y1 += 1
            for yy in range(y, y1 + 1):
                for xx in range(x, x1 + 1):
                    used.add((xx, yy))
            rects.append([x, y, z, x1 + 1, y1 + 1, z + 1, nm])
    merged = []
    byrect = {}
    for r in rects:
        byrect.setdefault((r[0], r[1], r[3], r[4], r[6]), []).append(r)
    for _, lst in byrect.items():
        lst.sort(key=lambda r: r[2])
        cur = None
        for r in lst:
            if cur and r[2] == cur[5]:
                cur[5] = r[5]
            else:
                if cur:
                    merged.append(cur)
                cur = list(r)
        if cur:
            merged.append(cur)
    merged.sort(key=lambda r: (r[2], r[1], r[0]))
    used_names = {r[6] for r in merged}
    add = {k: PAL[k].lstrip('#') for k in used_names if k not in palette and k in PAL}
    return merged, add


def write_lowres(ids, specs):
    """Writes assets/specs/campaign4-lowres.json: the 10-voxel boxes that replace the existing ones (make_building_art.py reads it).
    Animals go into assets/specs/campaign4-items.json. Villagers are not downsampled: at half size they are about five voxels tall, so
    the game keeps their own 10-voxel model and draws it at half scale (js/c4-art.js, CREATURE_SCALE)."""
    path = os.path.join(ROOT, 'assets', 'specs', 'campaign4-lowres.json')
    try:
        data = json.load(open(path))
    except (IOError, ValueError):
        data = {'note': 'Low-resolution (10 voxels to the cell) boxes made from the hi-res drawings by tools/make_c4_hires.py --lowres. '
                        'tools/make_building_art.py uses them in place of its own drawing. Boxes are [x0, y0, z0, x1, y1, z1, colour name].',
                'buildings': {}, 'palette_add': {}}
    base = json.load(open(os.path.join(ROOT, 'assets', 'specs', 'campaign4-buildings.json')))['palette']
    base.update(data.get('palette_add', {}))
    for k in ids:
        if k == 'villager':
            print('low-res villager: kept (drawn at half scale by js/c4-art.js)')
            continue
        first = REGISTRY[k][0]().id
        if k in ITEM_KEYS:
            ipath = os.path.join(ROOT, 'assets', 'specs', 'campaign4-items.json')
            items = json.load(open(ipath))
            for it in items['items']:
                if it['id'] == k:
                    names = {nm: hx for nm, hx in it['colours'].items()}
                    boxes, _ = lowres_from_hires(specs[first], names, names_only=True)
                    if len(boxes) < 6:
                        print('low-res %-8s only %d boxes at half size: the old low-res boxes are kept' % (k, len(boxes)))
                        continue
                    it['boxes'] = boxes
                    print('low-res %-8s from %-16s %3d boxes (items file)' % (k, first, len(boxes)))
            with open(ipath, 'w') as fh:
                json.dump(items, fh, indent=2)
                fh.write('\n')
            continue
        boxes, add = lowres_from_hires(specs[first], base, anim=LOWRES_ANIM.get(k, 'idle'))
        data['buildings'][k] = {'from': first, 'boxes': boxes}
        data['palette_add'].update(add)
        print('low-res %-8s from %-16s %3d boxes' % (k, first, len(boxes)))
    with open(path, 'w') as fh:
        json.dump(data, fh, indent=1)
        fh.write('\n')


# ---------------------------------------------------------------- the game data (lazy-loaded when high-res buildings are on)

def pack_parts(sp, tags, colour):
    ti = {t: i for i, t in enumerate(tags)}
    return [[0 if p['s'] == 'box' else 1] + p['p'] + [colour(p['c']), ti[p['t']]] for p in sp['parts']]


def write_game_data(ids, specs):
    """js/c4-hires-data.js: the parts of each tier, packed small, and the animations the game plays. Loaded only when the setting is on."""
    out = {}
    for k in ids:
        if k == 'villager':
            adult = cr.build_person('farmer', 'm', False).to_json()
            woman = cr.build_person('farmer', 'f', False).to_json()
            kid = cr.build_person('farmer', 'm', True).to_json()
            data = {}
            for nm, sp in (('adult', adult), ('woman', woman), ('kid', kid)):
                tags = sorted({p['t'] for p in sp['parts']})
                data[nm] = {'tags': tags, 'parts': pack_parts(sp, tags, lambda c: c if c.startswith('@') else int(c[1:], 16))}
            data['hats'] = cr.HAT_OF
            out[k] = data
            continue
        if k not in GAME_ANIMS:
            continue
        tiers = []
        for fn in REGISTRY[k]:
            sid = fn().id
            sp = dict(specs[sid])
            gone = lambda t: t.startswith(stf.PREFIXES)      # the viewer's staff are not drawn into the game (the sim's villagers do the work there)
            sp['parts'] = [p for p in sp['parts'] if not gone(p['t'])]
            sp['anims'] = {n: dict(a, o={t: q for t, q in a['o'].items() if not gone(t)}) for n, a in sp['anims'].items()}
            tags = sorted({p['t'] for p in sp['parts']})
            parts = pack_parts(sp, tags, lambda c: int(c[1:], 16))
            keep = set(GAME_ANIMS[k].values())
            state = sorted(t for t in tags if any(t in a['o'] and [0, 0, -999] in a['o'][t] for a in sp['anims'].values()))
            tier = {'id': sid, 'tags': tags, 'state': state, 'parts': parts,
                     'anims': {n: {'frames': a['frames'], 'fps': a['fps'], 'o': a['o']} for n, a in sp['anims'].items() if n in keep}}
            if 'seats' in sp:
                tier['seats'] = sp['seats']
                tier['capacity'] = sp['capacity']
            tiers.append(tier)
        out[k] = {'tiers': tiers, 'anims': GAME_ANIMS[k]}
    path = os.path.join(ROOT, 'js', 'c4-hires-data.js')
    existing = {}
    if os.path.exists(path):
        txt = open(path).read()
        i = txt.find('= ')
        if i > 0:
            try:
                existing = json.loads(txt[i + 2:txt.rindex(';')])
            except ValueError:
                existing = {}
    existing.update(out)
    with open(path, 'w') as fh:
        fh.write('// Generated by tools/make_c4_hires.py --game. Do not edit by hand. Loaded only when High-resolution buildings is on.\n'
                 'window.C4HIRES_DATA = ' + json.dumps(existing, separators=(',', ':')) + ';\n')
    print('wrote js/c4-hires-data.js (%.1f MB) for %s' % (os.path.getsize(path) / 1e6, ', '.join(sorted(existing))))


def main():
    import argparse
    ap = argparse.ArgumentParser(description='Campaign 4 hi-res buildings')
    ap.add_argument('assets', nargs='*', help='game building ids or names (farm, mill or windmill, bakery); default all')
    ap.add_argument('--lowres', action='store_true', help='write the 10-voxel version made from the hi-res drawing (replaces the existing low-res)')
    ap.add_argument('--game', action='store_true', help='write js/c4-hires-data.js for the game')
    ap.add_argument('--bundle', metavar='FILE', help='also write one self-contained review page for the groups named in --groups (the viewer\'s tab keys), for sending on its own')
    ap.add_argument('--groups', default='', help='comma list of viewer tab keys for --bundle, e.g. house,shack,cottage,manor')
    ap.add_argument('--title', default='Asset review', help='title of the bundled page')
    args = ap.parse_args()
    ids = resolve(args.assets) if args.assets else list(REGISTRY)
    os.makedirs(OUT, exist_ok=True)
    specs = {}
    for k in REGISTRY:
        for fn in REGISTRY[k]:
            sp = fn()
            d = sp.to_json()
            specs[sp.id] = d
            if k in ids:
                with open(os.path.join(OUT, sp.id + '.json'), 'w') as fh:
                    json.dump(d, fh, separators=(',', ':'))
                print('%-18s %6d parts  %2d tags  anims: %s' % (sp.id, len(sp.parts), len(sp.tags()), ', '.join(d['anims'])))
    write_prompts_md(specs)
    olds = old_specs()
    with open(os.path.join(OUT, 'old.json'), 'w') as fh:
        json.dump(olds, fh, separators=(',', ':'))
    if args.lowres:
        write_lowres(ids, specs)
    if args.game:
        write_game_data(ids, specs)
    page_path = os.path.join(HERE, 'c4_hires_page.html')
    if os.path.exists(page_path):
        import c4_hires_page
        groups = {}
        for gk, gname, members in PAGE_GROUPS:
            ids = [fn().id for m in members for fn in REGISTRY[m]]
            names = [specs[i]['name'] for i in ids]
            groups[gk] = {'name': gname, 'ids': ids, 'old': ('old-' + gk) if ('old-' + gk) in olds else '', 'tiers': len(ids) > 1,
                          'tierNames': TIER_NAMES.get(gk, names), 'zoom': 7 if gk in ('farm', 'mill', 'bakery') else {'runetower': 9, 'keep': 11, 'crate': 16, 'bridge': 18, 'caravan': 9}.get(gk, 14), 'variants': gk not in TIER_NAMES}
        c4_hires_page.build(specs, olds, VIEWER, groups)
        if args.bundle:
            c4_hires_page.build_bundle(specs, olds, groups, [g for g in args.groups.split(',') if g], args.bundle, args.title,
                                       'These assets are drawn at <b>40 voxels to the cell</b>, four times the first pass, with tiers and animations. Pick one, a tier and an animation; turn it, zoom it, and compare it with its 10-voxel low-res version. Everything is inside this page.')


if __name__ == '__main__':
    main()
