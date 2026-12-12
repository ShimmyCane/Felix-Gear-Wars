"""Hi-res drawings for the resource huts: the forester hut, the miner hut, the stone mason hut, the hunting lodge and the fishery.
Forty voxels to the cell. Every hut is 1 x 2 cells (40 wide, 80 long) at every tier: most of the work is done outside, so the hut stays small and the
yard grows. Each has three tiers (the hut itself gets a lean-to shed at tier 2 and an upper floor at tier 3, and the yard fills up).
Each hut also has its staff: a villager (the same drawing as the villagers, with the hat, clothes and tool of the trade) who does the trade in the yard.
The staff are state tags so the viewer can show them; in the game the real villagers do the work and the hut is drawn without them.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import (Raster, Spec, PAL, col, hf, lerp, brick_wall, gable_roof, cone, tufts, smoke_states, smoke_frame, chimney)  # noqa: E402
from c4_hires_chain import board_wall, fence_line, timber_floor, barrel  # noqa: E402
from c4_hires_homes import ground, plaster_wall, door_cut, window, glow_tags  # noqa: E402
import c4_hires_creatures as cr  # noqa: E402

Z0 = 3
PAL.update({'water2': '#6fb0d4', 'water3': '#9cc9e0', 'rail': '#5e6168', 'sleeper': '#7a4b2a', 'spark': '#fff3b0', 'spark2': '#ffd27a', 'chip': '#e6ddc8', 'dust': '#d8c394',
            'hide': '#c49a6c', 'hide2': '#a07452', 'game': '#8a5a3c', 'fishc': '#9fb4c4', 'fishb': '#6f8aa0', 'net': '#cdb98a', 'target': '#e4c25a', 'targetR': '#c8323a'})

HUT_PROMPTS = {
    'forester': {
        'original': 'A two-by-two forester hut: a timber hut with a dark roof, a tray of seedlings by the door, storybook folk style.',
        'expanded': ('A forester hut on a one-by-two footprint at forty voxels to the cell (40 wide, 80 long). A timber hut of upright boards under a dark gable roof, '
                     'a plank door and a window that glows. In the yard: a tray of seedlings by the door, a felled stump where a sapling is planted, a chopping block with an axe, '
                     'a pile of logs. The forester is shown at work: swinging the axe, or bending to set a sapling.'),
        'tiers': ['Tier 1, the Forester Hut: the hut, a seedling tray, a stump, a log pile and a chopping block.',
                  'Tier 2, the Tree Nursery: a tool lean-to, two nursery trays and young trees.',
                  'Tier 3, the Woodwarden\'s House: an upper floor, a drying rack, a log cart and a big nursery.'],
        'moving': ['a sapling is set in the stump and grows (sapling)', 'the forester swings the axe (chop)', 'the forester bends to plant (plant)']},
    'mine': {
        'original': 'A two-by-two mine built into a hill: stone face, a dark adit with a timber frame, a heap of spoil beside it, storybook folk style.',
        'expanded': ('A miner hut on a one-by-two footprint at forty voxels to the cell (40 wide, 80 long). A stone hut with a dark slate roof beside a rock outcrop with a timber-framed '
                     'adit, a lamp at its mouth, rails with an ore cart running out of it, a heap of spoil and a boulder with flecks of ore. The miner is shown at work, swinging a pick '
                     'at the boulder so sparks fly.'),
        'tiers': ['Tier 1, the Miner Hut: the hut, the adit with its lamp, a rail with one ore cart, a spoil heap.',
                  'Tier 2, the Deep Adit: a winch frame over the adit, a bigger spoil heap, a lean-to for tools.',
                  'Tier 3, the Ore Works: an upper floor, a headframe with a wheel, two carts, a loading hopper.'],
        'moving': ['the lamp flickers (lamp)', 'the ore cart runs on the rail (cart)', 'the miner swings the pick, sparks fly (mine)']},
    'mason': {
        'original': 'A one-cell stone mason hut: a grey stone hut with a dark roof and a stack of cut blocks by the wall, storybook folk style.',
        'expanded': ('A stone mason hut on a one-by-two footprint at forty voxels to the cell (40 wide, 80 long). A grey stone hut with a dark roof, stacks of cut blocks, a block on a trestle, '
                     'a mallet and chisel, and chips and dust. The mason is shown at work, tapping the chisel so dust puffs.'),
        'tiers': ['Tier 1, the Mason Hut: the hut, stacked blocks and a block on a trestle.',
                  'Tier 2, the Masonry Yard: a crane that lifts a block, a lean-to workshop.',
                  'Tier 3, the Stone Works: an upper floor, a half-built arch, a wheelbarrow, more stacks.'],
        'moving': ['the crane lifts a block (crane)', 'the mason taps the chisel, dust puffs (chisel)']},
    'hunting': {
        'original': 'A two-by-two hunting lodge of dark logs, a brown roof, a dark doorway and a bow hanging on the outside wall, storybook folk style.',
        'expanded': ('A hunting lodge on a one-by-two footprint at forty voxels to the cell (40 wide, 80 long). A lodge of dark logs under a brown roof, antlers over the door, a window '
                     'that glows where a family lives upstairs, a bow on the wall. A drying rack with hides, game hung to cure, a target butt of straw and a dog asleep. '
                     'The hunter is shown at work, drawing the bow and loosing an arrow at the target.'),
        'tiers': ['Tier 1, the Hunting Lodge: the log lodge, a drying rack, game on hooks, a target and a dog.',
                  'Tier 2, the Smokehouse: a smokehouse that smokes, more racks and hides.',
                  'Tier 3, the Great Lodge: an upper floor with a balcony, antlers and a bigger yard.'],
        'moving': ['the game sways on its hooks (game)', 'the hunter draws and looses an arrow (bow)', 'the dog breathes (dog)']},
    'fishery': {
        'original': 'A two-by-two fishery: a wooden drying shed with a dark roof, a blue pond at the front and two wooden net poles with a net, storybook folk style.',
        'expanded': ('A fishery on a one-by-two footprint at forty voxels to the cell (40 wide, 80 long). A drying shed of boards on the bank, a pond in front with ripples, a pier, '
                     'a boat, net poles with a net, racks of fish. The fisher is shown at work, casting the rod from the end of the pier.'),
        'tiers': ['Tier 1, the Fishery: the shed, the pond, a pier, a boat and a net.',
                  'Tier 2, the Smokehouse Pier: a longer pier, a second boat, a smokehouse.',
                  'Tier 3, the Fishing House: an upper floor for the family, crates of fish, a bigger net rack.'],
        'moving': ['ripples spread on the pond (water)', 'the net sways (net)', 'the fisher casts the rod (cast)']},
}
DISPLAY = {'forester': 'Forester hut', 'mine': 'Miner hut', 'mason': 'Mason hut', 'hunting': 'Hunting lodge', 'fishery': 'Fishery'}
TIER_NAMES = {'forester': ['The Forester Hut', 'The Tree Nursery', "The Woodwarden's House"], 'mine': ['The Miner Hut', 'The Deep Adit', 'The Ore Works'],
              'mason': ['The Mason Hut', 'The Masonry Yard', 'The Stone Works'], 'hunting': ['The Hunting Lodge', 'The Smokehouse', 'The Great Lodge'],
              'fishery': ['The Fishery', 'The Smokehouse Pier', 'The Fishing House']}
WAVE = [0, 1, 1, 0, 0, -1, -1, 0]


def meta(sp, key, t, descs):
    P = HUT_PROMPTS[key]
    sp.meta = {'description': descs[t - 1], 'prompt_original': P['original'], 'prompt': P['expanded'] + ' ' + P['tiers'][t - 1], 'tier': t, 'adds': P['tiers'][:t]}
    return sp


# ------------------------------------------------------------------ the staff: a villager put into the yard

def person_spec(role, sex, tool):
    roles = cr.read_roles()
    w = roles.get(role, roles['none'])
    res = {'shirt': w['shirt'], 'hat': w['hat'], 'pants': w['pants'], 'apron': w.get('apron', w['shirt']), 'skirt': cr.mix_hex(w['shirt'], w['pants'], 0.45),
           'hair': '#4a2e1e', 'kidshirt': '#f0b850'}
    return cr.build_person(role, sex, False, resolve=res, tool=tool, star=False)


def embed_person(sp, prefix, role, sex, tool, x, y):
    """Copies a villager into the hut at (x, y) as state tags prefix+tag. Returns the pose helper for it."""
    ps = person_spec(role, sex, tool)
    dx, dy, dz = x - 20, y - 20, Z0
    for p in ps.parts:
        q = list(p['p'])
        if p['s'] == 'box':
            q = [q[0] + dx, q[1] + dy, q[2] + dz, q[3] + dx, q[4] + dy, q[5] + dz]
        else:
            q = [q[0] + dx, q[1] + dy, q[2] + dz, q[3], q[4], q[5]]
        sp.parts.append({'s': p['s'], 'p': q, 'c': p['c'], 't': prefix + p['t']})
    tags = {prefix + t for t in ps.tags()}
    sp.mark_state(*tags)
    style = cr.hat_style(role, sex, False)
    base = [prefix + 'body', prefix + 'head', prefix + 'legA', prefix + 'legB', prefix + 'armL', prefix + 'armR']
    hat = prefix + 'hat_' + style if style else None
    tl = prefix + 'tool_' + tool if tool in cr.TOOLS else None
    apron = prefix + 'apron'

    def pose(arm=(0, 0, 0), lean=(0, 0, 0), armL=(0, 0, 0), tool_off=None):
        d = {prefix + 'body': lean, prefix + 'head': lean, prefix + 'legA': (0, 0, 0), prefix + 'legB': (0, 0, 0), prefix + 'armL': armL, prefix + 'armR': arm, apron: lean}
        if hat:
            d[hat] = lean
        if tl:
            d[tl] = tool_off if tool_off is not None else arm
        return d
    return pose


STRIKE = [(-2, 7), (-3, 9), (-1, 5), (3, 1), (3, 0), (3, 0), (1, 3), (-1, 6)]


def hut_shell(sp, t, wall, roof, x0=6, x1=32, y0=8, y1=30, glow=True, door_x=19, tall=11):
    """The hut: walls, door, window, roof, chimney. Tier 2 adds a lean-to on the left; tier 3 an upper floor. Returns info."""
    zw = Z0 + tall
    W = Raster()
    if wall == 'board':
        board_wall(W, x0, y0, Z0, x1, y1, zw, boards=('wood', 'wood3', 'wood2'), batten='wood2', fill='wood')
    elif wall == 'stone':
        brick_wall(W, x0, y0, Z0, x1, y1, zw, stone=('stone', 'stone2', 'stone3'))
    elif wall == 'grey':
        brick_wall(W, x0, y0, Z0, x1, y1, zw, stone=('rock1', 'rock3', 'rock2'), mortar='rock4')
    elif wall == 'log':
        for z in range(Z0, zw):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if x in (x0, x1 - 1) or y in (y0, y1 - 1):
                        W.set(x, y, z, col('bark2') if (z - Z0) % 3 == 0 else col('trunk') if hf(x // 3, y // 3, z) > .3 else col('bark3'))
                    else:
                        W.set(x, y, z, col('trunk'))
        for z in range(Z0, zw):
            if (z - Z0) % 3 < 2:
                for (cx_, cy_) in ((x0 - 1, y0 - 1), (x1, y0 - 1), (x0 - 1, y1), (x1, y1)):
                    W.set(cx_, cy_, z, col('wood3'))
    else:
        plaster_wall(W, x0, y0, Z0, x1, y1, zw)
    door_cut(W, door_x, y1 - 1, Z0, 6, 9)
    sp.raster(W)
    wins = []
    for wx in (9,):
        wins += [(x, y1 - 1, z) for (x, z) in window(sp, wx, y1 - 1, Z0 + 5, 5, 5)]
    ztop = zw
    if t >= 3:
        U = Raster()
        timber_floor(U, x0, y0, x1, y1, zw, 10, 9)
        sp.raster(U)
        for wx in (9, 25):
            wins += [(x, y1, z) for (x, z) in window(sp, wx, y1, zw + 3, 5, 5)]
        ztop = zw + 10
    if t >= 2:
        # a lean-to shed on the left
        for yy in (y0 + 2, y1 - 6):
            sp.box(1, yy, Z0, 3, yy + 2, Z0 + 10, 'wood2')
        for k in range(7):
            sp.box(0, y0, Z0 + 9 + k // 2, x0 + 1, y1 - 2, Z0 + 10 + k // 2, 'darkRoof' if k % 2 else 'slate')
    Rr = Raster()
    gable_roof(Rr, x0, y0, x1, y1, ztop, pitch=1.0, overhang=2, cols=roof, gable_fill='wood2' if wall == 'board' else 'stone')
    sp.raster(Rr)
    if glow:
        glow_tags(sp, wins)
    return {'ztop': ztop, 'y1': y1, 'wins': wins, 'x0': x0, 'x1': x1}


def calm_hearth(f):
    return {'glow' + 'ABACBC'[f % 6]: (0, 0, 0)}


def staff_hidden(sp):
    """A staff figure is shown only when an animation asks for it."""
    return None


# ------------------------------------------------------------------ the forester hut

def build_forester(t):
    sp = Spec('forester4x-t%d' % t, 'Forester hut, tier %d' % t, 80)
    ground(sp, 40, 80)
    tufts(sp, lambda x, y: x < 38 and (x < 4 or y > 70 or x > 36), 24, 101 + t)
    hut_shell(sp, t, 'board', ('darkRoof', 'slate', 'iron'), glow=True)
    chimney(sp, 26, 10, 4, 18)
    smoke_states(sp, [(28, 12, Z0 + 20)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the yard: a tray of seedlings, a stump for the sapling, a chopping block and a pile of logs
    sp.box(6, 36, Z0, 22, 44, Z0 + 3, 'wood2')
    R = Raster()
    for y in range(37, 43):
        for x in range(7, 21):
            R.set(x, y, Z0 + 2, col('soil2'))
    for x in range(8, 21, 3):
        for y in (38, 41):
            for z in range(Z0 + 3, Z0 + 5):
                R.set(x, y, z, col('green'))
            R.set(x - 1, y, Z0 + 5, col('leaf2'))
            R.set(x + 1, y, Z0 + 5, col('leaf2'))
            R.set(x, y, Z0 + 5, col('sprout'))
    sp.raster(R)
    sp.disc(31, 56, Z0, 4.2, 4.2, 'trunk', 'body', 4)
    sp.disc(31, 56, Z0 + 4, 3.6, 3.6, 'wood3', 'body', 1)
    for k, (h, r) in enumerate(((3, 0), (6, 2.0), (9, 3.2))):
        tag = 'sap%d' % k
        sp.box(31, 56, Z0 + 5, 32, 57, Z0 + 5 + h, 'green', tag)
        if r:
            sp.ell(31.5, 56.5, Z0 + 5 + h, r, r, r * 0.9, 'leaf2', tag)
    sp.mark_state('sap0', 'sap1', 'sap2')
    sp.disc(14, 60, Z0, 3.8, 3.8, 'trunk', 'body', 5)
    sp.disc(14, 60, Z0 + 5, 3.2, 3.2, 'wood3', 'body', 1)
    sp.box(13, 60, Z0 + 5, 15, 61, Z0 + 12, 'handle')
    sp.box(15, 60, Z0 + 9, 19, 61, Z0 + 12, 'steel')
    Lg = Raster()
    for z in range(Z0, Z0 + 8):
        for y in range(34, 50):
            for x in range(31, 38):
                ring = ((y * 3 + z * 5) % 6 < 2)
                Lg.set(x, y, z, col('wood3') if ring and x == 37 else col('bark') if (y + z) % 3 else col('trunk'))
    sp.raster(Lg)
    for k in range(4):
        sp.box(5 + k * 5, 62, Z0, 8 + k * 5, 70, Z0 + 3, 'bark')
    fence_line(sp, 2, 76, 38, 76, gap=(14, 24), h=7)
    if t >= 2:
        sp.box(24, 36, Z0, 30, 44, Z0 + 3, 'wood2')
        for x in range(25, 29, 2):
            sp.box(x, 38, Z0 + 3, x + 1, 39, Z0 + 6, 'green')
            sp.box(x, 41, Z0 + 3, x + 1, 42, Z0 + 6, 'green')
        for (tx, ty) in ((8, 72), (30, 70)):
            sp.box(tx, ty, Z0, tx + 2, ty + 2, Z0 + 8, 'trunk')
            sp.ell(tx + 1, ty + 1, Z0 + 11, 4.2, 4.2, 4.2, 'leaf')
        for k in range(3):
            sp.box(3, 12 + k * 4, Z0 + 1 + k, 4, 14 + k * 4, Z0 + 8 + k, 'handle')
    if t >= 3:
        for px in (4, 20):
            sp.box(px, 66, Z0, px + 2, 68, Z0 + 12, 'wood2')
        sp.box(4, 66, Z0 + 10, 22, 68, Z0 + 12, 'wood')
        for k in range(5):
            sp.box(6 + k * 3, 66, Z0 + 6, 8 + k * 3, 68, Z0 + 10, 'hide' if k % 2 else 'bark')
        cx_, cy_ = 22, 20
        sp.box(26, 62, Z0 + 3, 38, 71, Z0 + 4, 'planks')
        sp.box(26, 62, Z0 + 4, 38, 63, Z0 + 7, 'wood2')
        sp.box(26, 70, Z0 + 4, 38, 71, Z0 + 7, 'wood2')
        for wy in (61.0, 72.0):
            sp.ell(30, wy, Z0 + 4, 3.4, 0.9, 3.4, 'dark')
            sp.ell(35, wy, Z0 + 4, 3.4, 0.9, 3.4, 'dark')
        for k in range(3):
            sp.box(27, 63 + k * 2, Z0 + 4, 37, 65 + k * 2, Z0 + 7, 'trunk')
    # the staff: the forester (a woman in the second tier, to show it) at the block and at the stump
    chop = embed_person(sp, 'fa_', 'forester', 'm' if t != 2 else 'f', 'axe', 15, 52)
    plant = embed_person(sp, 'fb_', 'forester', 'm' if t != 2 else 'f', 'hoe', 28, 50)
    chips = Raster()
    for k in range(5):
        chips.set(12 + k, 63 + k % 2, Z0, col('chip'))
        chips.set(17 - k, 64 - k % 2, Z0 + 1, col('chip'))
    sp.raster(chips, 'chips')
    sp.mark_state('chips')
    bend = [0, -1, -2, -3, -3, -2, -1, 0]

    def sap(f):
        return {'sap0': (0, 0, 0)} if f % 8 in (3, 4) else {'sap1': (0, 0, 0)} if f % 8 in (5, 6) else {'sap2': (0, 0, 0)} if f % 8 in (7, 0, 1, 2) else {}
    sp.anim('idle', 1, 1, 'Stands still: a sapling grows in the stump.', lambda f: dict({'glowA': (0, 0, 0), 'sap2': (0, 0, 0)}), True)
    sp.anim('sapling', 8, 2, 'A sapling is set into the stump and grows, a step at a time.', lambda f: dict({'glowA': (0, 0, 0)}, **sap(f)), True)
    sp.anim('chop', 8, 4, 'The forester swings the axe at the block and chips fly.',
            lambda f: dict({'glowA': (0, 0, 0), 'sap2': (0, 0, 0)}, **chop(arm=(0, STRIKE[f][0], STRIKE[f][1]), lean=(0, [0, 0, 0, 1, 1, 1, 0, 0][f], 0)),
                           **({'chips': (0, 0, 0)} if f in (3, 4, 5) else {})), True)
    sp.anim('plant', 8, 3, 'The forester bends and sets a sapling in the stump.',
            lambda f: dict({'glowA': (0, 0, 0)}, **plant(arm=(0, 2, int(bend[f] * 1.6)), lean=(0, [0, 1, 2, 2, 2, 1, 1, 0][f], bend[f])), **sap(f + 2)), True)
    sp.anim('work', 8, 2, 'The yard at work: the sapling grows and the chimney smokes.', lambda f: dict(calm_hearth(f), **sap(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    sp.anim('staff', 8, 4, 'The forester at work with the axe, in the yard.', lambda f: dict(calm_hearth(f), **{'sap2': (0, 0, 0)}, **chop(arm=(0, STRIKE[f][0], STRIKE[f][1]), lean=(0, [0, 0, 0, 1, 1, 1, 0, 0][f], 0)),
                                                                       **({'chips': (0, 0, 0)} if f in (3, 4, 5) else {}), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'forester', t, ['The Forester Hut: a timber hut, a seedling tray, a stump, a log pile and a chopping block.',
                                    'The Tree Nursery: a tool lean-to, two nursery trays and young trees.',
                                    "The Woodwarden's House: an upper floor, a drying rack, a log cart and a big nursery."])


# ------------------------------------------------------------------ the miner hut

def build_mine(t):
    sp = Spec('mine4x-t%d' % t, 'Miner hut, tier %d' % t, 80)
    ground(sp, 40, 80)
    tufts(sp, lambda x, y: x < 38 and (x < 4 or y > 74), 16, 111 + t)
    hut_shell(sp, t, 'grey' if t >= 2 else 'stone', ('slate', 'iron', 'rock1'), glow=True)
    chimney(sp, 26, 10, 4, 16)
    smoke_states(sp, [(28, 12, Z0 + 18)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the outcrop with its adit, on the right, and the rail running out of it
    O = Raster()
    for z in range(Z0, Z0 + 18):
        r = 11.5 - (z - Z0) * 0.45
        for y in range(34, 60):
            for x in range(22, 40):
                d = math.hypot((x + .5 - 31) / 1.15, (y + .5 - 46) / 1.5)
                if d <= r:
                    k = hf(x // 2, y // 2, z // 2, 3)
                    O.set(x, y, z, col(('rock4', 'rock3', 'rock1', 'rock2')[min(3, int(k * 2 + (z - Z0) / 9.0))]))
    for z in range(Z0, Z0 + 9):
        for x in range(27, 35):
            lim = 4.0 if z - Z0 < 6 else 4.0 - ((z - Z0 - 5) ** 2) * .5
            if abs(x + .5 - 31) < lim:
                for y in range(52, 60):
                    O.erase(x, y, z)
                    O.set(x, y, z, col('dark')) if y < 56 else None
    sp.raster(O)
    for x in (26, 35):
        sp.box(x, 56, Z0, x + 1, 60, Z0 + 10, 'wood2')
    sp.box(26, 56, Z0 + 9, 36, 60, Z0 + 10, 'wood2')
    for y in range(60, 78, 4):
        sp.box(26, y, Z0 - 1 if False else Z0, 37, y + 1, Z0 + 1, 'sleeper')
    sp.box(28, 58, Z0 + 1, 29, 78, Z0 + 2, 'rail')
    sp.box(33, 58, Z0 + 1, 34, 78, Z0 + 2, 'rail')
    levels = {'A': 'lantern', 'B': 'glow2', 'C': 'glow'}
    for k, cc in levels.items():
        sp.box(25, 59, Z0 + 8, 27, 60, Z0 + 10, cc, 'lamp' + k)
    sp.box(25, 59, Z0 + 6, 26, 60, Z0 + 8, 'dark')
    sp.mark_state('lampA', 'lampB', 'lampC')
    # the ore cart: it rolls out along the rail
    sp.box(29, 61, Z0 + 2, 34, 69, Z0 + 3, 'wood2', 'cart')
    sp.box(29, 61, Z0 + 3, 30, 69, Z0 + 7, 'wood', 'cart')
    sp.box(33, 61, Z0 + 3, 34, 69, Z0 + 7, 'wood', 'cart')
    sp.box(29, 61, Z0 + 3, 34, 62, Z0 + 7, 'wood', 'cart')
    sp.box(29, 68, Z0 + 3, 34, 69, Z0 + 7, 'wood', 'cart')
    for (xx, yy) in ((30, 64), (33, 64), (30, 66), (33, 66)):
        sp.box(xx, yy, Z0 + 7, xx + 2, yy + 2, Z0 + 9, 'ore' if (xx + yy) % 2 else 'ore2', 'cart')
        sp.box(xx - 1, yy, Z0 + 7, xx, yy + 2, Z0 + 8, 'rock3', 'cart')
    for wy in (62, 67):
        sp.ell(28, wy, Z0 + 2, 1.0, 1.4, 1.4, 'dark', 'cart')
        sp.ell(35, wy, Z0 + 2, 1.0, 1.4, 1.4, 'dark', 'cart')
    # the spoil heap, a boulder for the miner to break, and the tools
    for (hx, hy, r) in ((10, 64, 6.0), (16, 70, 4.0), (6, 70, 3.5)):
        H = Raster()
        for z in range(Z0, Z0 + int(r) + 1):
            for y in range(int(hy - r) - 1, int(hy + r) + 2):
                for x in range(int(hx - r * 1.2) - 1, int(hx + r * 1.2) + 2):
                    if ((x + .5 - hx) / 1.2) ** 2 + (y + .5 - hy) ** 2 + ((z - Z0 + .5) * 1.4) ** 2 <= r * r:
                        H.set(x, y, z, col(('rock4', 'rock3', 'rock1')[int(hf(x // 2, y // 2, z) * 3)]) if hf(x, y, z, 5) > .1 else col('ore'))
        sp.raster(H)
    B = Raster()
    for z in range(Z0, Z0 + 7):
        for y in range(70, 78):
            for x in range(14, 24):
                if ((x + .5 - 19) / 5.0) ** 2 + ((y + .5 - 74) / 4.0) ** 2 + ((z - Z0 + .5) / 6.5) ** 2 <= 1:
                    B.set(x, y, z, col(('rock3', 'rock1', 'rock2')[int(hf(x // 2, y // 2, z // 2) * 3)]) if hf(x, y, z, 7) > .07 else col('ore'))
    sp.raster(B)
    if t >= 2:
        # a winch frame over the adit
        for xx in (24, 37):
            sp.box(xx, 55, Z0, xx + 2, 57, Z0 + 20, 'wood2')
        sp.box(24, 55, Z0 + 18, 39, 57, Z0 + 20, 'wood')
        sp.ell(31, 56, Z0 + 17, 2.4, 1.0, 2.4, 'iron')
        sp.box(31, 56, Z0 + 5, 32, 57, Z0 + 15, 'rope')
        sp.box(5, 36, Z0, 9, 46, Z0 + 1, 'dirt')
        for k in range(3):
            sp.box(3, 36 + k * 4, Z0 + 1 + k, 4, 38 + k * 4, Z0 + 9, 'handle')
    if t >= 3:
        for yy in (62, 66):
            sp.box(12, yy, Z0, 20, yy + 3, Z0 + 4, 'wood2')
        sp.box(6, 50, Z0, 14, 58, Z0 + 3, 'wood2')
        sp.box(7, 51, Z0 + 3, 13, 57, Z0 + 7, 'ore')
        sp.box(5, 54, Z0 + 6, 15, 55, Z0 + 12, 'wood2')
        sp.box(5, 54, Z0 + 11, 15, 62, Z0 + 12, 'wood')
    miner = embed_person(sp, 'ma_', 'miner', 'm' if t != 3 else 'f', 'pick', 19, 66)
    sparks = Raster()
    for (dx, dy, dz) in ((0, 0, 0), (2, 1, 2), (-2, 1, 3), (1, -1, 4), (-1, 2, 5)):
        sparks.set(19 + dx, 69 + dy, Z0 + 4 + dz, col('spark'))
        sparks.set(19 + dx + 1, 69 + dy, Z0 + 4 + dz, col('spark2'))
    sp.raster(sparks, 'sparks')
    sp.mark_state('sparks')

    def cart(f):
        return {'cart': (0, [0, 2, 4, 6, 8, 6, 4, 2][f % 8], 0)}
    lamp = lambda f: {'lamp' + 'ABACBC'[f % 6]: (0, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still: the lamp burns at the adit.', lambda f: {'glowA': (0, 0, 0), 'lampA': (0, 0, 0)}, True)
    sp.anim('lamp', 6, 4, 'The lamp at the mouth of the adit flickers.', lambda f: dict({'glowA': (0, 0, 0)}, **lamp(f)), True)
    sp.anim('cart', 8, 3, 'The ore cart runs out along the rail and back.', lambda f: dict({'glowA': (0, 0, 0), 'lampA': (0, 0, 0)}, **cart(f)), True)
    sp.anim('mine', 8, 4, 'The miner swings the pick at the boulder and sparks fly.',
            lambda f: dict({'glowA': (0, 0, 0), 'lampA': (0, 0, 0)}, **miner(arm=(0, STRIKE[f][0], STRIKE[f][1]), lean=(0, [0, 0, 0, 1, 1, 1, 0, 0][f], 0)), **({'sparks': (0, 0, 0)} if f in (3, 4) else {})), True)
    sp.anim('work', 8, 3, 'The yard at work: the lamp flickers, the cart runs and the chimney smokes.', lambda f: dict(calm_hearth(f), **lamp(f), **cart(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    sp.anim('staff', 8, 4, 'The miner at work, with the cart and the lamp.',
            lambda f: dict(calm_hearth(f), **lamp(f), **cart(f), **miner(arm=(0, STRIKE[f][0], STRIKE[f][1]), lean=(0, [0, 0, 0, 1, 1, 1, 0, 0][f], 0)), **({'sparks': (0, 0, 0)} if f in (3, 4) else {}), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'mine', t, ['The Miner Hut: a stone hut beside an adit with a lamp, a rail, an ore cart and a spoil heap.',
                                'The Deep Adit: a winch frame over the adit, a bigger spoil heap and a tool lean-to.',
                                'The Ore Works: an upper floor, a loading hopper, a bigger winch.'])


# ------------------------------------------------------------------ the stone mason hut

def build_mason(t):
    sp = Spec('mason4x-t%d' % t, 'Stone mason hut, tier %d' % t, 80)
    ground(sp, 40, 80)
    tufts(sp, lambda x, y: x < 38 and (x < 4 or y > 74), 16, 121 + t)
    hut_shell(sp, t, 'grey', ('slate', 'iron', 'rock1'), glow=True)
    chimney(sp, 26, 10, 4, 15)
    smoke_states(sp, [(28, 12, Z0 + 17)], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # stacks of cut blocks, a block on a trestle, and chips
    def stack(x0, y0, nx, ny, nz, seed):
        R = Raster()
        for k in range(nz):
            for i in range(nx):
                for j in range(ny):
                    cc = col(('stone', 'stone2', 'stone3', 'rock2')[int(hf(i, j, k, seed) * 4)])
                    R.box(x0 + i * 6, y0 + j * 4, Z0 + k * 3, x0 + i * 6 + 5, y0 + j * 4 + 3, Z0 + k * 3 + 3, cc)
        sp.raster(R)
    stack(4, 36, 2, 3, 3, 1)
    stack(26, 36, 1, 3, 2, 2) if t < 3 else stack(24, 36, 2, 3, 3, 2)
    for xx in (22, 34):
        sp.box(xx, 56, Z0, xx + 2, 62, Z0 + 6, 'wood2')
        sp.box(xx, 56, Z0, xx + 2, 58, Z0 + 6, 'wood2')
    sp.box(21, 56, Z0 + 5, 37, 62, Z0 + 6, 'wood')
    sp.box(23, 57, Z0 + 6, 35, 61, Z0 + 11, 'stone', 'blk')
    sp.box(23, 57, Z0 + 10, 35, 61, Z0 + 11, 'stone3', 'blk')
    sp.box(8, 62, Z0, 14, 66, Z0 + 3, 'rock3')
    for k in range(7):
        sp.box(6 + int(hf(k, 1, 4) * 14), 66 + int(hf(k, 2, 4) * 8), Z0, 7 + int(hf(k, 1, 4) * 14), 67 + int(hf(k, 2, 4) * 8), Z0 + 1, 'chip')
    fence_line(sp, 2, 76, 38, 76, gap=(14, 24), h=7)
    if t >= 2:
        # a crane with a jib: a block on a rope goes up and down
        sp.box(5, 56, Z0, 8, 59, Z0 + 28, 'wood2')
        sp.box(5, 56, Z0 + 26, 22, 59, Z0 + 28, 'wood')
        for k in range(5):
            sp.box(7 + k, 56, Z0 + 20 + k, 9 + k, 59, Z0 + 21 + k, 'wood3')
        sp.box(19, 57, Z0 + 7, 20, 58, Z0 + 26, 'rope', 'crope')
        sp.box(16, 54, Z0 + 2, 24, 61, Z0 + 7, 'stone2', 'cblock')
        sp.box(16, 54, Z0 + 6, 24, 61, Z0 + 7, 'stone3', 'cblock')
        for k in range(4):
            sp.box(2 + k, 10 + k * 3, Z0 + 1 + k, 3 + k, 12 + k * 3, Z0 + 9, 'handle')
    if t >= 3:
        # a half-built arch and a wheelbarrow
        R = Raster()
        for z in range(Z0, Z0 + 12):
            for x in range(4, 16):
                d = math.hypot(x + .5 - 10, z - Z0 + .5)
                if 4.0 <= d <= 6.5 and (z - Z0) > 0 and not (x > 10 and z - Z0 > 7):
                    R.set(x, 70, z, col(('stone', 'stone2', 'stone3')[int(hf(x, z, 3) * 3)]))
                    R.set(x, 71, z, col(('stone', 'stone2', 'stone3')[int(hf(x, z, 4) * 3)]))
        sp.raster(R)
        sp.box(28, 68, Z0 + 2, 36, 74, Z0 + 3, 'wood')
        sp.box(28, 68, Z0 + 3, 29, 74, Z0 + 6, 'wood2')
        sp.box(35, 68, Z0 + 3, 36, 74, Z0 + 6, 'wood2')
        sp.box(29, 70, Z0 + 3, 35, 73, Z0 + 5, 'rock2')
        sp.ell(32, 67, Z0 + 2, 2.4, 0.9, 2.4, 'dark')
    mason = embed_person(sp, 'sa_', 'mason', 'f' if t == 1 else 'm', 'hammer', 29, 50)
    dust = Raster()
    for (dx, dy, dz, c_) in ((0, 0, 0, 'dust'), (2, 1, 1, 'dust'), (-2, 0, 2, 'chip'), (1, 2, 3, 'dust'), (-1, 1, 4, 'chip')):
        dust.set(29 + dx, 60 + dy, Z0 + 12 + dz, col(c_))
        dust.set(30 + dx, 60 + dy, Z0 + 12 + dz, col(c_))
    sp.raster(dust, 'dust')
    sp.mark_state('dust')
    TAP = [(0, 2), (1, 4), (1, 1), (0, 2), (1, 4), (1, 1), (0, 2), (0, 3)]

    def crane(f):
        if t < 2:
            return {}
        return {'cblock': (0, 0, [0, 3, 6, 9, 12, 9, 6, 3][f % 8]), 'crope': (0, 0, [0, 0, 0, 0, 0, 0, 0, 0][f % 8])}
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: dict({'glowA': (0, 0, 0)}, **crane(0)), True)
    sp.anim('crane', 8, 3, 'The crane lifts a block on its rope and lowers it again (tiers 2 and 3).', lambda f: dict({'glowA': (0, 0, 0)}, **crane(f)), True)
    sp.anim('chisel', 8, 5, 'The mason taps the chisel on the block and dust puffs.',
            lambda f: dict({'glowA': (0, 0, 0)}, **mason(arm=(0, TAP[f][0], TAP[f][1]), lean=(0, 0, 0)), **({'dust': (0, 0, 0)} if f in (1, 4) else {}), **crane(0)), True)
    sp.anim('work', 8, 3, 'The yard at work: the crane lifts and the chimney smokes.', lambda f: dict(calm_hearth(f), **crane(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    sp.anim('staff', 8, 5, 'The mason at work with the chisel, and the crane.',
            lambda f: dict(calm_hearth(f), **mason(arm=(0, TAP[f][0], TAP[f][1]), lean=(0, 0, 0)), **({'dust': (0, 0, 0)} if f in (1, 4) else {}), **crane(f), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'mason', t, ['The Mason Hut: a grey stone hut, stacked blocks and a block on a trestle.',
                                 'The Masonry Yard: a crane that lifts a block and a tool lean-to.',
                                 'The Stone Works: an upper floor, a half-built arch and a wheelbarrow.'])


# ------------------------------------------------------------------ the hunting lodge

def build_hunting(t):
    sp = Spec('hunting4x-t%d' % t, 'Hunting lodge, tier %d' % t, 80)
    ground(sp, 40, 80)
    tufts(sp, lambda x, y: x < 38 and (x < 4 or y > 70 or x > 36), 24, 131 + t)
    info = hut_shell(sp, t, 'log', ('darkRoof', 'roof2', 'wood2'), glow=True)
    chimney(sp, 26, 10, 4, 16 + (10 if t >= 3 else 0))
    smoke_states(sp, [(28, 12, Z0 + 18 + (10 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # antlers over the door and a bow on the wall
    y1 = info['y1']
    sp.box(17, y1, Z0 + 11, 21, y1 + 1, Z0 + 12, 'deer3')
    for dx, sg in ((15, -1), (21, 1)):
        for k in range(3):
            sp.box(dx + sg * k if sg < 0 else dx + k, y1, Z0 + 12 + k, dx + sg * k + 1 if sg < 0 else dx + k + 1, y1 + 1, Z0 + 14 + k, 'deer3')
    sp.box(11, y1, Z0 + 4, 12, y1 + 1, Z0 + 12, 'wood3', 'bowwall')
    sp.box(12, y1, Z0 + 5, 13, y1 + 1, Z0 + 11, 'wood3', 'bowwall')
    sp.box(11, y1, Z0 + 4, 12, y1 + 1, Z0 + 5, 'rope', 'bowwall')
    # a drying rack with hides, game on hooks, a target butt and a dog
    for px in (4, 22):
        sp.box(px, 38, Z0, px + 2, 40, Z0 + 14, 'wood2')
    sp.box(4, 38, Z0 + 12, 24, 40, Z0 + 14, 'wood')
    for k in range(5):
        sp.box(6 + k * 3, 38, Z0 + 5, 8 + k * 3, 40, Z0 + 12, 'hide' if k % 2 else 'hide2', 'game')
    for px in (28, 36):
        sp.box(px, 40, Z0, px + 1, 41, Z0 + 12, 'wood2')
    sp.box(28, 40, Z0 + 11, 37, 41, Z0 + 12, 'wood')
    for k in range(3):
        sp.box(29 + k * 3, 40, Z0 + 4, 31 + k * 3, 41, Z0 + 11, 'game', 'game')
        sp.box(29 + k * 3, 40, Z0 + 8, 31 + k * 3, 41, Z0 + 9, 'hide', 'game')
    for z in range(Z0, Z0 + 14):
        for x in range(10, 30):
            d = math.hypot(x + .5 - 20, z - Z0 - 7.5)
            if d <= 7:
                sp.box(x, 74, z, x + 1, 77, z + 1, 'straw' if d > 4.6 else 'target' if d > 2.6 else 'targetR' if d > 1.2 else 'gold')
    sp.box(10, 74, Z0, 12, 77, Z0 + 6, 'wood2')
    sp.box(28, 74, Z0, 30, 77, Z0 + 6, 'wood2')
    sp.ell(34, 56, Z0 + 2, 4, 3.4, 2.2, 'dogc', 'dog')
    sp.ell(38, 56.5, Z0 + 2.4, 2.2, 2.0, 2.0, 'dogc2', 'dog')
    sp.box(30, 55, Z0 + 1, 32, 57, Z0 + 4, 'dogc', 'dog')
    if t >= 2:
        sp.box(2, 46, Z0, 12, 56, Z0 + 12, 'wood2')
        sp.box(1, 45, Z0 + 11, 13, 57, Z0 + 13, 'darkRoof')
        smoke_states(sp, [(7, 51, Z0 + 15)], ages=6, rise=2.2, drift=(0.6, 0.1), r0=1.4, grow=0.4, prefix='sk', cols=['smoke2', 'smoke2', 'smoke3', 'smoke3', 'smoke3', 'smoke3'])
        for k in range(3):
            sp.box(2 + k * 4, 38, Z0 + 12, 4 + k * 4, 39, Z0 + 14, 'hide2')
    if t >= 3:
        sp.box(8, y1, Z0 + 11, 30, y1 + 6, Z0 + 12, 'wood2')
        for x in range(8, 30, 3):
            sp.box(x, y1 + 5, Z0 + 12, x + 1, y1 + 6, Z0 + 17, 'wood3')
        sp.box(8, y1 + 5, Z0 + 16, 30, y1 + 6, Z0 + 17, 'wood2')
    hunter = embed_person(sp, 'ha_', 'hunter', 'f' if t == 3 else 'm', 'bow', 20, 52)
    ar = Raster()
    ar.box(19, 56, Z0 + 12, 21, 62, Z0 + 13, 'handle')
    ar.box(18, 62, Z0 + 12, 22, 64, Z0 + 14, 'steel')
    sp.raster(ar, 'arrow')
    sp.mark_state('arrow')
    BOW = [(-3, 3), (-4, 4), (-4, 4), (-4, 4), (2, 3), (2, 3), (0, 0), (0, 0)]

    def draw(f):
        d = hunter(arm=(0, BOW[f][0], BOW[f][1]), armL=(0, 3 if f < 6 else 0, 3 if f < 6 else 0), lean=(0, 0, 0))
        if f < 4:
            d['arrow'] = (0, -4, 0)
        elif f in (4, 5, 6):
            d['arrow'] = (0, [8, 18, 12][f - 4], 0)
        return d
    sway = lambda f: {'game': (WAVE[f % 8] // 1, 0, 0)}
    sp.anim('idle', 1, 1, 'Stands still: a dog sleeps by the gate.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('game', 8, 3, 'The game hangs and sways a little on its hooks.', lambda f: dict({'glowA': (0, 0, 0)}, **sway(f)), True)
    sp.anim('dog', 6, 2, 'The dog breathes in its sleep.', lambda f: {'glowA': (0, 0, 0), 'dog': (0, 0, [0, 0, 1, 1, 1, 0][f])}, True)
    sp.anim('bow', 8, 4, 'The hunter draws the bow and looses an arrow at the target.', lambda f: dict({'glowA': (0, 0, 0)}, **draw(f)), True)
    sp.anim('work', 8, 3, 'The yard at work: the game sways, the dog breathes, the chimney smokes.',
            lambda f: dict(calm_hearth(f), **sway(f), dog=(0, 0, [0, 0, 1, 1, 1, 0, 0, 0][f]), **smoke_frame(f, 6, 'sm', 2, 3), **(smoke_frame(f, 6, 'sk', 2, 3) if t >= 2 else {})), True)
    sp.anim('staff', 8, 4, 'The hunter at work, loosing arrows at the target.',
            lambda f: dict(calm_hearth(f), **sway(f), **draw(f), **smoke_frame(f, 6, 'sm', 2, 3), **(smoke_frame(f, 6, 'sk', 2, 3) if t >= 2 else {})), True)
    return meta(sp, 'hunting', t, ['The Hunting Lodge: a log lodge with antlers, a drying rack, game on hooks, a target and a dog.',
                                   'The Smokehouse: a smokehouse that smokes, more racks and hides.',
                                   'The Great Lodge: an upper floor with a balcony.'])


# ------------------------------------------------------------------ the fishery

def build_fishery(t):
    sp = Spec('fishery4x-t%d' % t, 'Fishery, tier %d' % t, 80)
    ground(sp, 40, 80)
    tufts(sp, lambda x, y: x < 38 and (x < 4 or x > 36) and y < 44, 12, 141 + t)
    hut_shell(sp, t, 'board', ('thatch', 'thatch2', 'wheatD'), glow=True, door_x=19)
    chimney(sp, 26, 10, 4, 14 + (10 if t >= 3 else 0))
    smoke_states(sp, [(28, 12, Z0 + 16 + (10 if t >= 3 else 0))], ages=6, rise=2.6, drift=(1.0, 0.1), r0=1.6, grow=0.45)
    # the pond in front, a muddy bank, ripples
    P = Raster()
    for y in range(44, 80):
        for x in range(0, 40):
            edge = ((x - 20) / 19.5) ** 2 + ((y - 63) / 17.0) ** 2
            if edge <= 1.0:
                for z in (0, 1):
                    P.set(x, y, z, col('water') if hf(x // 2, y // 2, z, 3) > .3 else col('water2'))
                P.set(x, y, 2, col('water2') if hf(x, y, 5) > .55 else col('water'))
            elif edge <= 1.25:
                P.set(x, y, 2, col('mud') if hf(x, y, 6) > .3 else col('mud2'))
    sp.raster(P)
    for k in range(3):
        R = Raster()
        r = 4 + k * 4
        for y in range(40, 80):
            for x in range(0, 40):
                d = math.hypot(x + .5 - 28, (y + .5 - 66) * 1.2)
                if r - 0.9 <= d <= r + 0.2 and ((x - 20) / 19.5) ** 2 + ((y - 63) / 17.0) ** 2 <= 0.92:
                    R.set(x, y, 2, col('water3'))
        sp.raster(R, 'w%d' % k)
    sp.mark_state('w0', 'w1', 'w2')
    # the pier, a boat, net poles and a net, racks of fish
    plen = 66 if t == 1 else 72
    sp.box(17, 44, Z0 - 1, 24, plen, Z0, 'wood')
    for yy in range(46, plen, 6):
        sp.box(17, yy, Z0 - 2, 19, yy + 2, Z0 + 3, 'wood2')
        sp.box(22, yy, Z0 - 2, 24, yy + 2, Z0 + 3, 'wood2')
    for x in range(17, 24):
        for yy in range(44, plen):
            if (yy // 2 + x) % 5 == 0:
                sp.box(x, yy, Z0, x + 1, yy + 1, Z0 + 1, 'wood2')
    Bt = Raster()
    for y in range(52, 68):
        for x in range(28, 37):
            w_ = 4.0 * math.sqrt(max(0, 1 - ((y - 60) / 8.0) ** 2))
            if abs(x + .5 - 32) <= w_:
                for z in (Z0 - 1, Z0):
                    Bt.set(x, y, z, col('wood2') if z == Z0 - 1 else col('wood3'))
                if abs(x + .5 - 32) > w_ - 1.4:
                    for z in (Z0 + 1, Z0 + 2):
                        Bt.set(x, y, z, col('wood') if z == Z0 + 1 else col('wood3'))
    sp.raster(Bt, 'boat')
    sp.box(31, 59, Z0, 33, 61, Z0 + 8, 'wood2', 'boat')
    for px in (4, 12):
        sp.box(px, 46, Z0, px + 1, 47, Z0 + 16, 'wood2')
    sp.box(4, 46, Z0 + 14, 13, 47, Z0 + 16, 'wood')
    for x in range(5, 12):
        for z in range(Z0 + 5, Z0 + 14):
            if (x + z) % 2 == 0:
                sp.box(x, 46, z, x + 1, 47, z + 1, 'net', 'net')
    for px in (28, 36):
        sp.box(px, 36, Z0, px + 1, 37, Z0 + 12, 'wood2')
    sp.box(28, 36, Z0 + 10, 37, 37, Z0 + 12, 'wood')
    for k in range(5):
        sp.box(29 + k * 2, 36, Z0 + 3, 30 + k * 2, 37, Z0 + 10, 'fishc' if k % 2 else 'fishb')
    for k in range(4):
        sp.box(5 + k * 5, 38, Z0, 8 + k * 5, 41, Z0 + 3, 'crate')
    if t >= 2:
        sp.box(2, 52, Z0, 10, 60, Z0 + 10, 'wood2')
        sp.box(1, 51, Z0 + 9, 11, 61, Z0 + 11, 'darkRoof')
        smoke_states(sp, [(6, 56, Z0 + 13)], ages=6, rise=2.2, drift=(0.6, 0.1), r0=1.4, grow=0.4, prefix='sk', cols=['smoke2', 'smoke2', 'smoke3', 'smoke3', 'smoke3', 'smoke3'])
    if t >= 3:
        for k in range(3):
            sp.box(28 + k * 4, 44, Z0, 32 + k * 4, 48, Z0 + 4, 'crate')
            sp.box(29 + k * 4, 45, Z0 + 4, 31 + k * 4, 47, Z0 + 5, 'fishc')
    fisher = embed_person(sp, 'fa_', 'fisher', 'f' if t == 2 else 'm', 'rod', 21, plen - 3)
    line = Raster()
    line.box(24, plen + 2, Z0 + 16, 25, plen + 10, Z0 + 17, 'rope')
    line.box(24, plen + 10, Z0 + 4, 25, plen + 11, Z0 + 17, 'rope')
    sp.raster(line, 'line')
    sp.box(23, plen + 9, Z0 + 1, 27, plen + 12, Z0 + 3, 'fishc', 'fishc')
    sp.mark_state('line', 'fishc')
    CAST = [(-4, 5), (-4, 8), (1, 9), (3, 5), (3, 3), (2, 4), (0, 6), (-1, 7)]
    sp.anim('idle', 1, 1, 'Stands still.', lambda f: {'glowA': (0, 0, 0)}, True)
    sp.anim('water', 6, 2, 'Ripples spread across the pond from the centre outward.', lambda f: dict({'glowA': (0, 0, 0)}, **{'w%d' % (f % 3): (0, 0, 0)}), True)
    sp.anim('net', 8, 3, 'The net on its poles sways in the breeze.', lambda f: {'glowA': (0, 0, 0), 'net': (0, WAVE[f % 8] // 1, 0)}, True)
    sp.anim('cast', 8, 4, 'The fisher casts the rod from the end of the pier, waits, and hauls in a fish.',
            lambda f: dict({'glowA': (0, 0, 0)}, **fisher(arm=(0, CAST[f][0], CAST[f][1]), lean=(0, 0, 0)), **({'line': (0, 0, 0)} if f in (3, 4, 5) else {}), **({'fishc': (0, 0, 0)} if f in (5, 6) else {}),
                           **{'w%d' % (f % 3): (0, 0, 0)}), True)
    sp.anim('work', 8, 3, 'The yard at work: ripples, the net and the chimney.', lambda f: dict(calm_hearth(f), **{'w%d' % (f % 3): (0, 0, 0)}, net=(0, WAVE[f % 8], 0), **smoke_frame(f, 6, 'sm', 2, 3), **(smoke_frame(f, 6, 'sk', 2, 3) if t >= 2 else {})), True)
    sp.anim('staff', 8, 4, 'The fisher at work, casting from the pier.',
            lambda f: dict(calm_hearth(f), **fisher(arm=(0, CAST[f][0], CAST[f][1]), lean=(0, 0, 0)), **({'line': (0, 0, 0)} if f in (3, 4, 5) else {}), **({'fishc': (0, 0, 0)} if f in (5, 6) else {}),
                           **{'w%d' % (f % 3): (0, 0, 0)}, net=(0, WAVE[f % 8], 0), **smoke_frame(f, 6, 'sm', 2, 3)), True)
    return meta(sp, 'fishery', t, ['The Fishery: a drying shed, a pond with a pier and a boat, a net and racks of fish.',
                                   'The Smokehouse Pier: a longer pier, a smokehouse and more crates.',
                                   'The Fishing House: an upper floor for the family and crates of fish.'])
