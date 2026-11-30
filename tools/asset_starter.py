#!/usr/bin/env python3
"""Writes the starter asset specs to assets/specs/*.json.

Each asset is a small voxel model on a 10 x 10 footprint (one cell), built from parts, plus
animations that move the parts by whole voxels. Parts carry a tag ("body", "armR", "tool" ...),
and an animation gives each tag a [dx, dy, dz] offset for every frame. See assets/schematic.md.

Run:  python3 tools/asset_starter.py
Then: python3 tools/make_inspector.py   (writes assets/inspector.html and assets/ASSETS.md)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'specs')

FOOTPRINT = 10


# ---- Part helpers -------------------------------------------------------------------------

def box(p, c, t='body'):
    """A solid box: p = [x0, y0, z0, x1, y1, z1], the far corner not included."""
    return {'s': 'box', 'p': p, 'c': c, 't': t}


def ell(p, c, t='body'):
    """An ellipsoid: p = [cx, cy, cz, rx, ry, rz], in voxels."""
    return {'s': 'ell', 'p': p, 'c': c, 't': t}


def anim(frames, fps, loop, text, o):
    return {'frames': frames, 'fps': fps, 'loop': loop, 'text': text, 'o': o}


def same(n, v):
    return [list(v) for _ in range(n)]


def seq(*vals):
    return [list(v) for v in vals]


# ---- Colours ------------------------------------------------------------------------------

SKIN = '#f0c49a'
SKIN_DARK = '#c98f63'
HAIR_GREY = '#c8c4bd'
HAIR_BROWN = '#6b4423'
BLACK = '#2c2a2a'
STEEL = '#b8bcc2'
WOOD = '#8a5a2e'
WOOD_LIGHT = '#c08a4c'
PLANKS = '#dcae72'
STONE = '#d6c9ad'
ROOF = '#b9472f'
DARK_WOOD = '#4a2e1e'
LEAF = '#4f9a4a'
LEAF2 = '#7cb34b'
TRUNK = '#7a4b2a'
BROWN = '#8c5a34'
BROWN_DARK = '#5e3b22'
IVORY = '#f4ecd6'
WHITE = '#f6f3ee'
PINK = '#f2a7b5'
GREY_ROCK = '#9c9a94'
CRATE = '#c08a4c'
CLOTH_RED = '#b6453a'
CLOTH_BLUE = '#3d6fb0'
CLOTH_GREEN = '#4f7d3a'
CLOTH_YELLOW = '#d9b24c'
PANTS = '#35405a'
PANTS_BROWN = '#6b4f2e'
QUIVER = '#7a5230'
SHIELD = '#8c8f96'
HELMET = '#9ea3ab'


# ---- The human rig ------------------------------------------------------------------------
# Shared by every person. Tags: legL, legR, body, head, armL, armR, tool, pack, bow, shield.
# Offsets are [dx, dy, dz] per frame. tool follows armR; bow and shield follow armL.

RIG = {
    'idle': anim(2, 2, True, 'Stands still and breathes: the body rises a little.', {
        'body': seq([0, 0, 0], [0, 0, 1]), 'head': seq([0, 0, 0], [0, 0, 1]),
    }),
    'walk': anim(4, 6, True, 'Walks: the legs swing forward and back, the arms swing the other way, the body bobs.', {
        'legL': seq([0, 1, 0], [0, 0, 0], [0, -1, 0], [0, 0, 0]),
        'legR': seq([0, -1, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
        'armL': seq([0, -1, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
        'armR': seq([0, 1, 0], [0, 0, 0], [0, -1, 0], [0, 0, 0]),
        'body': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'head': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'pack': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'tool': seq([0, 1, 0], [0, 0, 0], [0, -1, 0], [0, 0, 0]),
    }),
    'run': anim(4, 10, True, 'Runs: longer strides, the arms pump, the body rises and falls.', {
        'legL': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
        'legR': seq([0, -2, 0], [0, 0, 0], [0, 2, 0], [0, 0, 0]),
        'armL': seq([0, -2, 0], [0, 0, 0], [0, 2, 0], [0, 0, 0]),
        'armR': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
        'body': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'head': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'pack': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'tool': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
    }),
    'carry': anim(4, 5, True, 'Walks with a load: the arms stay forward holding it, the legs still swing.', {
        'legL': seq([0, 1, 0], [0, 0, 0], [0, -1, 0], [0, 0, 0]),
        'legR': seq([0, -1, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
        'armL': same(4, [0, 1, 0]), 'armR': same(4, [0, 1, 0]),
        'body': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'head': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'pack': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'tool': same(4, [0, 1, 0]),
    }),
    'inspect': anim(4, 2, True, 'Stands and looks at the tool: lifts it slowly, turns it, and lowers it.', {
        'armR': seq([0, 0, 0], [0, 0, 1], [0, 0, 2], [0, 0, 1]),
        'tool': seq([0, 0, 0], [0, 0, 1], [0, 0, 2], [0, 0, 1]),
        'head': seq([0, 0, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
    }),
    'chop': anim(4, 6, True, 'Chops: the axe goes up over the head, swings down into the target, then comes back.', {
        'armR': seq([0, 0, 3], [0, 0, 3], [0, 2, 0], [0, 1, 1]),
        'tool': seq([0, 0, 3], [0, 0, 3], [0, 2, 0], [0, 1, 1]),
        'body': seq([0, 0, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
    }),
    'hammer': anim(2, 5, True, 'Hammers: the arm taps down twice, a little forward each time.', {
        'armR': seq([0, 0, 2], [0, 1, 0]),
        'tool': seq([0, 0, 2], [0, 1, 0]),
    }),
    'mine': anim(2, 3, True, 'Mines: the pick swings up and down into the rock.', {
        'armR': seq([0, 0, 2], [0, 1, 0]),
        'tool': seq([0, 0, 2], [0, 1, 0]),
    }),
    'stock': anim(3, 3, False, 'Bends to pick up a load or set one down (arms reach down and out, then back).', {
        'armL': seq([0, 1, 0], [0, 2, -1], [0, 2, -1]),
        'armR': seq([0, 1, 0], [0, 2, -1], [0, 2, -1]),
        'body': seq([0, 0, 0], [0, 1, -1], [0, 1, -1]),
    }),
    'draw': anim(4, 3, False, 'Draws the bow: the bow arm reaches forward, the string arm pulls back to the chin.', {
        'armR': seq([0, 0, 0], [0, -1, 0], [0, -2, 0], [0, -2, 0]),
        'armL': seq([0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 2, 0]),
        'bow': seq([0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 2, 0]),
    }),
    'shoot': anim(3, 8, False, 'Lets go: the string arm snaps forward; an arrow leaves in the direction the archer faces.', {
        'armR': seq([0, -2, 0], [0, -1, 0], [0, 0, 0]),
        'armL': seq([0, 2, 0], [0, 1, 0], [0, 0, 0]),
        'bow': seq([0, 2, 0], [0, 1, 0], [0, 0, 0]),
    }),
    'hit': anim(3, 10, False, 'Gets hit: staggers back a step and flashes white.', {
        'body': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]),
        'head': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]),
        'armL': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]),
        'armR': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]),
        'tool': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]),
    }),
    'attack': anim(4, 8, False, 'Attacks: the sword arm winds up, then strikes forward, then recovers.', {
        'armR': seq([0, 0, 3], [0, 1, 2], [0, 2, 0], [0, 0, 0]),
        'tool': seq([0, 0, 3], [0, 1, 2], [0, 2, 0], [0, 0, 0]),
        'body': seq([0, 0, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
        'shield': seq([0, 0, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
    }),
    'die': anim(4, 4, False, 'Falls over: the body sinks and the limbs go limp, then it stays down.', {
        'body': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -3]),
        'head': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -3]),
        'armL': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -2]),
        'armR': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -2]),
        'tool': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -2]),
        'pack': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -3]),
    }),
    'flee': anim(4, 10, True, 'Runs away fast, looking back over the shoulder (same stride as run).', {
        'legL': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
        'legR': seq([0, -2, 0], [0, 0, 0], [0, 2, 0], [0, 0, 0]),
        'armL': seq([0, -2, 0], [0, 0, 0], [0, 2, 0], [0, 0, 0]),
        'armR': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
        'body': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
        'head': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1]),
    }),
}

HUMAN_ANIMS = ['idle', 'walk', 'run', 'carry', 'inspect', 'chop', 'hammer', 'mine', 'stock',
               'draw', 'shoot', 'hit', 'attack', 'die', 'flee']


def human(sid, name, desc, kind, shirt, pants, hat_c, skin=SKIN, scale='adult',
          extra=None, anims=None, pack_c=None, hair=None, speed=(1.8, 3.0)):
    if scale == 'adult':
        L, B, HD = 4, 4, 2
    else:
        L, B, HD = 3, 3, 2
    parts = [
        box([3, 4, 0, 5, 6, L], pants, 'legL'),
        box([5, 4, 0, 7, 6, L], pants, 'legR'),
        box([3, 4, L, 7, 6, L + B], shirt, 'body'),
        box([2, 4, L + 1, 3, 6, L + B - 1], shirt, 'armL'),
        box([7, 4, L + 1, 8, 6, L + B - 1], shirt, 'armR'),
        box([3, 4, L + B, 7, 6, L + B + HD], skin, 'head'),
        box([3, 4, L + B + HD, 7, 6, L + B + HD + 1], hat_c, 'head'),
    ]
    if hair:
        parts.append(box([3, 4, L + B + HD - 1, 7, 5, L + B + HD], hair, 'head'))
    if pack_c:
        parts.append(box([3, 2, L + 1, 7, 4, L + B - 1], pack_c, 'pack'))
    if extra:
        parts.extend(extra)
    names = anims or HUMAN_ANIMS
    return {
        'id': sid, 'name': name, 'kind': kind, 'description': desc, 'footprint': FOOTPRINT,
        'parts': parts, 'anims': {k: RIG[k] for k in names}, 'speed': {'walk': speed[0], 'run': speed[1]},
    }


def axe():
    return [box([8, 5, 5, 9, 6, 9], WOOD, 'tool'), box([8, 3, 8, 9, 5, 10], STEEL, 'tool')]


def pick():
    return [box([8, 5, 5, 9, 6, 9], WOOD, 'tool'), box([7, 3, 8, 10, 6, 9], STEEL, 'tool')]


def sword():
    return [box([8, 5, 4, 9, 6, 9], STEEL, 'tool'), box([8, 5, 3, 9, 6, 4], WOOD, 'tool')]


def bow_part():
    return [box([6, 3, 4, 7, 4, 8], WOOD, 'bow'), box([6, 6, 4, 7, 7, 8], WOOD, 'bow'),
            box([5, 4, 5, 6, 6, 7], '#e9e1cc', 'bow')]


def shield_part():
    return [box([1, 3, 4, 3, 7, 8], SHIELD, 'shield')]


# ---- Asset definitions ----------------------------------------------------------------------

def lumberjack():
    return human('lumberjack', 'Lumberjack',
                 'A woodcutter in a red checked shirt with an axe. Chops trees, carries logs.',
                 'worker', CLOTH_RED, PANTS_BROWN, '#3c2a1e', hair=HAIR_BROWN,
                 extra=axe(), pack_c=QUIVER, anims=HUMAN_ANIMS)


def villager_man():
    return human('man', 'Man (villager)',
                 'A grown man in a green shirt with a straw hat. Works, carries, stores things.',
                 'worker', CLOTH_GREEN, PANTS, '#d9b24c', hair=HAIR_BROWN,
                 extra=[box([8, 5, 5, 9, 6, 7], WOOD_LIGHT, 'tool')], pack_c=WOOD_LIGHT)


def villager_woman():
    return human('woman', 'Woman (villager)',
                 'A grown woman in a blue dress and a yellow headscarf. Carries baskets, weaves.',
                 'worker', CLOTH_BLUE, CLOTH_BLUE, CLOTH_YELLOW, hair=HAIR_BROWN,
                 extra=[box([8, 5, 5, 9, 6, 7], WOOD_LIGHT, 'tool')], pack_c=None)


def elder():
    return human('elder', 'Older adult',
                 'An older person with grey hair and a walking stick. Walks slowly, rests.',
                 'villager', CLOTH_YELLOW, PANTS_BROWN, '#7a5230', hair=HAIR_GREY,
                 extra=[box([8, 5, 0, 9, 6, 6], WOOD, 'tool')], speed=(1.1, 1.8))


def child():
    return human('child', 'Child',
                 'A small child in a red jumper. Runs, plays, carries small things.',
                 'villager', CLOTH_RED, PANTS, '#4f7d3a', scale='child', hair=HAIR_BROWN,
                 speed=(1.6, 2.8))


def archer():
    return human('archer', 'Archer',
                 'A bowman in green with a quiver on the back. Draws the bow and shoots arrows.',
                 'archer', CLOTH_GREEN, PANTS_BROWN, '#4f7d3a', hair=HAIR_BROWN,
                 extra=bow_part(), pack_c=QUIVER,
                 anims=HUMAN_ANIMS)


def soldier():
    return human('soldier', 'Soldier',
                 'A guard in a helmet with a sword and a shield. Attacks, takes hits.',
                 'soldier', SHIELD, PANTS, HELMET, hair=None,
                 extra=sword() + shield_part(), anims=HUMAN_ANIMS)


def boar():
    parts = [
        box([1, 2, 2, 9, 8, 6], BROWN, 'body'),
        box([0, 3, 2, 2, 7, 5], BROWN_DARK, 'head'),
        box([0, 2, 3, 1, 3, 4], IVORY, 'head'),
        box([0, 6, 3, 1, 7, 4], IVORY, 'head'),
        box([8, 4, 4, 9, 5, 5], BROWN_DARK, 'body'),
        box([1, 2, 0, 2, 3, 2], BROWN_DARK, 'legA'),
        box([7, 6, 0, 8, 7, 2], BROWN_DARK, 'legA'),
        box([1, 6, 0, 2, 7, 2], BROWN_DARK, 'legB'),
        box([7, 2, 0, 8, 3, 2], BROWN_DARK, 'legB'),
    ]
    anims = {
        'idle': anim(2, 2, True, 'Stands, sniffs: the head dips.', {
            'head': seq([0, 0, 0], [0, 0, -1]), 'body': seq([0, 0, 0], [0, 0, 0])}),
        'walk': anim(4, 5, True, 'Trots: the legs move in two pairs, one pair forward while the other goes back.', {
            'legA': seq([0, 1, 0], [0, 0, 0], [0, -1, 0], [0, 0, 0]),
            'legB': seq([0, -1, 0], [0, 0, 0], [0, 1, 0], [0, 0, 0]),
            'body': seq([0, 0, 0], [0, 0, 1], [0, 0, 0], [0, 0, 1])}),
        'run': anim(4, 9, True, 'Runs: longer strides and a low body.', {
            'legA': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
            'legB': seq([0, -2, 0], [0, 0, 0], [0, 2, 0], [0, 0, 0]),
            'body': seq([0, 0, 0], [0, 0, -1], [0, 0, 0], [0, 0, -1])}),
        'flee': anim(4, 10, True, 'Runs away from danger, head up.', {
            'legA': seq([0, 2, 0], [0, 0, 0], [0, -2, 0], [0, 0, 0]),
            'legB': seq([0, -2, 0], [0, 0, 0], [0, 2, 0], [0, 0, 0]),
            'body': seq([0, 0, 0], [0, 0, -1], [0, 0, 0], [0, 0, -1]),
            'head': seq([0, 0, 1], [0, 0, 1], [0, 0, 1], [0, 0, 1])}),
        'attack': anim(4, 6, False, 'Charges: lowers the head and drives forward with the tusks.', {
            'body': seq([0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 1, 0]),
            'head': seq([0, 0, 0], [0, 1, -1], [0, 2, -1], [0, 1, 0])}),
        'hit': anim(3, 10, False, 'Gets hit: jolts sideways and squeals.', {
            'body': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]), 'head': seq([0, -1, 0], [0, -1, 0], [0, 0, 0])}),
        'die': anim(4, 4, False, 'Falls over onto its side and stays down.', {
            'body': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -3]),
            'head': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -3])}),
    }
    return {'id': 'boar', 'name': 'Wild boar', 'kind': 'animal', 'footprint': FOOTPRINT,
            'description': 'A wild boar with tusks. Wanders, charges when it is angry, runs when scared.',
            'parts': parts, 'anims': anims, 'speed': {'walk': 1.3, 'run': 2.6}}


def bunny():
    parts = [
        ell([4, 5, 2.5, 2.6, 2.2, 2.2], WHITE, 'body'),
        ell([3, 3, 4.5, 1.6, 1.6, 1.6], WHITE, 'head'),
        box([3, 3, 6, 4, 4, 9], WHITE, 'ears'),
        box([5, 3, 6, 6, 4, 9], WHITE, 'ears'),
        box([3, 3, 7, 4, 4, 8], PINK, 'ears'),
        box([5, 3, 7, 6, 4, 8], PINK, 'ears'),
        box([3, 6, 0, 4, 7, 1], WHITE, 'legA'),
        box([6, 3, 0, 7, 4, 1], WHITE, 'legA'),
        box([3, 3, 0, 4, 4, 1], WHITE, 'legB'),
        box([6, 6, 0, 7, 7, 1], WHITE, 'legB'),
        ell([7.5, 7.5, 2.5, 0.8, 0.8, 0.8], PINK, 'tail'),
    ]
    hop = [0, 2, 3, 1, 0]
    dz = lambda vals: [[0, 0, v] for v in vals]
    anims = {
        'idle': anim(3, 2, True, 'Sits and twitches: the ears move a little.', {
            'ears': seq([0, 0, 0], [0, 0, 1], [0, 0, 0])}),
        'hop': anim(5, 6, True, 'Hops in a little arc: crouches, springs up, lands.', {
            'body': dz(hop), 'head': dz(hop), 'ears': dz(hop), 'legA': dz(hop), 'legB': dz(hop), 'tail': dz(hop)}),
        'flee': anim(5, 12, True, 'Hops fast and far, with long springs.', {
            'body': dz([0, 3, 4, 1, 0]), 'head': dz([0, 3, 4, 1, 0]), 'ears': dz([0, 3, 4, 1, 0]),
            'legA': dz([0, 3, 4, 1, 0]), 'legB': dz([0, 3, 4, 1, 0]), 'tail': dz([0, 3, 4, 1, 0])}),
        'hit': anim(3, 10, False, 'Gets hit: jumps back and the ears flatten.', {
            'body': seq([0, -1, 0], [0, -1, 0], [0, 0, 0]), 'ears': seq([0, -1, -1], [0, -1, -1], [0, 0, 0])}),
        'die': anim(4, 4, False, 'Rolls over onto its back and stays still.', {
            'body': seq([0, 0, 0], [0, 0, -1], [0, 0, -2], [0, 0, -2])}),
    }
    return {'id': 'bunny', 'name': 'Bunny', 'kind': 'animal', 'footprint': FOOTPRINT,
            'description': 'A small white bunny with long ears and a pink nose and tail. Hops, flees, sits still.',
            'parts': parts, 'anims': anims, 'speed': {'walk': 1.0, 'run': 2.2}}


def tree():
    parts = [box([4, 4, 0, 6, 6, 5], TRUNK, 'trunk'), ell([5, 5, 8, 3.5, 3.5, 3], LEAF, 'crown')]
    anims = {
        'idle': anim(4, 2, True, 'Stands; the crown sways gently in the wind.', {
            'crown': seq([0, 0, 0], [1, 0, 0], [0, 0, 0], [-1, 0, 0])}),
        'shake': anim(5, 12, False, 'Shakes when it is chopped: the crown jolts from side to side.', {
            'crown': seq([1, 0, 0], [-1, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 0])}),
    }
    return {'id': 'tree', 'name': 'Tree', 'kind': 'plant', 'footprint': FOOTPRINT,
            'description': 'A leafy tree with a brown trunk. Shakes when chopped. Gives logs when it falls.',
            'parts': parts, 'anims': anims, 'speed': {}}


def mill():
    parts = [
        box([1, 1, 0, 9, 9, 5], STONE, 'body'),
        box([3, 3, 5, 7, 7, 8], STONE, 'body'),
        box([3, 3, 8, 7, 7, 9], ROOF, 'body'),
        box([4, 4, 9, 6, 6, 10], ROOF, 'body'),
        box([4, 8, 0, 6, 9, 3], DARK_WOOD, 'body'),
        box([9, 4, 3, 10, 6, 9], WOOD, 'sails'),
        box([9, 1, 5, 10, 9, 7], WOOD, 'sails'),
    ]
    anims = {
        'idle': anim(1, 1, True, 'Stands still. Sails are still.', {}),
        'work': anim(4, 3, True, 'Grinds grain into flour: the sails sway forward and back (a simple stand-in for turning).', {
            'sails': seq([0, 0, 0], [0, 1, 0], [0, 0, 0], [0, -1, 0])}),
    }
    return {'id': 'mill', 'name': 'Mill', 'kind': 'building', 'footprint': FOOTPRINT,
            'description': 'A stone mill with sails. Takes logs in and makes planks (lumber) out.',
            'parts': parts, 'anims': anims, 'speed': {}}


def storage():
    parts = [
        box([1, 1, 0, 5, 5, 3], CRATE, 'body'),
        box([5, 1, 0, 9, 5, 3], CRATE, 'body'),
        box([1, 5, 0, 5, 9, 3], CRATE, 'body'),
        box([5, 5, 0, 9, 9, 3], CRATE, 'body'),
        box([1, 1, 3, 9, 9, 4], PLANKS, 'body'),
    ]
    return {'id': 'storage', 'name': 'Storage pile', 'kind': 'building', 'footprint': FOOTPRINT,
            'description': 'A pile of crates and planks where goods are kept.',
            'parts': parts, 'anims': {'idle': anim(1, 1, True, 'Stands still.', {})}, 'speed': {}}


def log():
    return {'id': 'log', 'name': 'Log', 'kind': 'item', 'footprint': FOOTPRINT,
            'description': 'A cut log. Carried in a stack, or put in the mill.',
            'parts': [box([1, 4, 0, 9, 6, 3], WOOD, 'body'), box([8, 4, 0, 9, 6, 3], TRUNK, 'body')],
            'anims': {'idle': anim(1, 1, True, 'Lies still.', {})}, 'speed': {}}


def plank():
    return {'id': 'plank', 'name': 'Plank (lumber)', 'kind': 'item', 'footprint': FOOTPRINT,
            'description': 'A square-cut plank. Made by the mill; stored in the storage pile.',
            'parts': [box([2, 3, 0, 8, 7, 1], PLANKS, 'body')],
            'anims': {'idle': anim(1, 1, True, 'Lies still.', {})}, 'speed': {}}


def arrow():
    return {'id': 'arrow', 'name': 'Arrow', 'kind': 'projectile', 'footprint': FOOTPRINT,
            'description': 'A flying arrow. Made when an archer lets go.',
            'parts': [box([3, 4, 4, 7, 6, 5], STEEL, 'body'), box([1, 4, 4, 3, 6, 5], '#e9e1cc', 'body')],
            'anims': {'idle': anim(1, 1, True, 'Flies straight.', {})}, 'speed': {}}


ASSETS = [lumberjack, villager_man, villager_woman, elder, child, archer, soldier, boar, bunny,
          tree, mill, storage, log, plank, arrow]


def check(spec):
    tags = {p['t'] for p in spec['parts']}
    for name, a in spec['anims'].items():
        for t, offs in a['o'].items():
            assert len(offs) == a['frames'], (spec['id'], name, t, 'frame count')
            for o in offs:
                assert len(o) == 3, (spec['id'], name, t)
            # A tag that no part uses simply does not move (e.g. a pack on a character with none).
            _ = t in tags
    for p in spec['parts']:
        x0, y0, z0, x1, y1, z1 = p['p'] if p['s'] == 'box' else (None,) * 6
        if p['s'] == 'box':
            assert 0 <= x0 < x1 <= FOOTPRINT and 0 <= y0 < y1 <= FOOTPRINT, (spec['id'], p)


def main():
    import sys
    sys.path.insert(0, HERE)
    from version_assets import stamp
    os.makedirs(OUT, exist_ok=True)
    for make in ASSETS:
        spec = make()
        check(spec)
        path = os.path.join(OUT, spec['id'] + '.json')
        previous = None
        if os.path.exists(path):
            with open(path) as fh:
                previous = json.load(fh)
        stamp(spec, previous)
        with open(path, 'w') as fh:
            json.dump(spec, fh, indent=1)
            fh.write('\n')
        print('wrote', spec['id'])


if __name__ == '__main__':
    main()
