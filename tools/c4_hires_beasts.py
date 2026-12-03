"""The dog and the boar, each its own rig (forty voxels to the cell, one cell, facing +y). Viewer only for now: the game does not draw animals yet."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_lib import Spec, PAL, hf  # noqa: E402

PAL.update({'dogT': '#c9954a', 'dogT2': '#a87634', 'dogW': '#f1e8d4', 'boarB': '#4a3a30', 'boarB2': '#2f2622', 'boarB3': '#6b5646'})

BEAST_PROMPTS = {
    'dog': {'original': 'Dogs (no drawing yet).',
            'expanded': 'A dog at forty voxels to the cell: a lean tan body with a pale chest, a long snout, floppy ears, thin legs and a tail that wags. It stands, wags, trots and runs.',
            'moving': ['wags', 'trots', 'runs']},
    'boar': {'original': 'Wild boar (no drawing yet).',
             'expanded': 'A wild boar at forty voxels to the cell: a heavy dark-brown body with a bristled ridge down the back, a wedge head with a flat snout and pale tusks, small ears, short stout legs and a thin tail. It stands, walks, roots in the ground and charges.',
             'moving': ['walks', 'roots', 'charges']}}


def add_dog(sp, cx, cy, z0, body='body', head='head', tail='tail', legs=('legA', 'legB'), seed=0, facing=1):
    f = facing
    sp.ell(cx, cy, z0 + 8.6, 2.8, 6.4, 2.8, 'dogT', body)
    sp.ell(cx, cy + 3.5 * f, z0 + 8, 2.8, 3.2, 3.0, 'dogW', body)
    sp.ell(cx, cy - 1, z0 + 10.4, 2.2, 5.0, 1.4, 'dogT2', body)
    for i, (dx, dy) in enumerate(((-2, -5), (1, -5), (-2, 4), (1, 4))):
        sp.box(int(cx + dx), int(cy + dy * f), z0 + 1, int(cx + dx) + 2, int(cy + dy * f) + 2, z0 + 7, 'dogT', legs[i % 2])
        sp.box(int(cx + dx), int(cy + dy * f), z0, int(cx + dx) + 2, int(cy + dy * f) + 2, z0 + 1, 'dogW', legs[i % 2])
    hy = cy + 8.4 * f
    sp.ell(cx, hy, z0 + 11.4, 2.4, 2.6, 2.4, 'dogT', head)
    sp.box(int(cx - 1), int(hy + (1.8 if f > 0 else -4.6)), z0 + 10, int(cx + 1), int(hy + (4.6 if f > 0 else -1.8)), z0 + 12, 'dogW', head)
    sp.box(int(cx - 1), int(hy + (4.2 if f > 0 else -5)), z0 + 11, int(cx + 1), int(hy + (5 if f > 0 else -4.2)) + 1, z0 + 12, 'nose', head)
    for ex in (-3, 2):
        sp.box(int(cx + ex), int(hy) - 1, z0 + 9, int(cx + ex) + 1, int(hy) + 2, z0 + 13, 'dogT2', head)
    for ex in (-1, 1):
        sp.box(int(cx + ex), int(hy + (1.2 if f > 0 else -2.2)), z0 + 12, int(cx + ex) + 1, int(hy + (2.2 if f > 0 else -1.2)), z0 + 13, 'nose', head)
    ty = cy - 7 * f
    sp.box(int(cx), int(ty - (1 if f > 0 else 0)), z0 + 9, int(cx) + 1, int(ty + (1 if f > 0 else 2)), z0 + 15, 'dogT2', tail)
    sp.box(int(cx), int(ty - (1 if f > 0 else 0)), z0 + 14, int(cx) + 1, int(ty + (1 if f > 0 else 2)), z0 + 15, 'dogW', tail)


def build_dog():
    sp = Spec('dog', 'Dog', 40)
    add_dog(sp, 20, 18, 0)
    walk = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    run = [(4, -4), (0, 0), (-4, 4), (0, 0)]
    sp.anim('idle', 4, 3, 'Stands: the tail wags a little.', lambda f: {'tail': ([0, 1, 0, -1][f], 0, 0)}, True)
    sp.anim('wag', 4, 6, 'Stands and wags the tail hard.', lambda f: {'tail': ([2, 0, -2, 0][f], 0, 0), 'head': (0, 0, [0, 1, 0, 1][f])}, True)
    sp.anim('trot', 4, 5, 'Trots: legs in diagonal pairs, the tail up.', lambda f: {'legA': (0, walk[f][0], 0), 'legB': (0, walk[f][1], 0), 'body': (0, 0, [0, 1, 0, 1][f]), 'head': (0, 0, [0, 1, 0, 1][f]), 'tail': ([0, 1, 0, -1][f], 0, 0)}, True)
    sp.anim('run', 4, 8, 'Runs: long strides, the body low and stretched.', lambda f: {'legA': (0, run[f][0], 0), 'legB': (0, run[f][1], 0), 'body': (0, 0, [0, 2, 0, 2][f]), 'head': (0, 1, [0, 2, 0, 2][f]), 'tail': (0, [0, -1, 0, -1][f], 0)}, True)
    sp.meta = {'description': 'A tan dog with a pale chest, floppy ears and a wagging tail.', 'prompt_original': BEAST_PROMPTS['dog']['original'], 'prompt': BEAST_PROMPTS['dog']['expanded'], 'tier': 0, 'adds': []}
    return sp


def add_boar(sp, cx, cy, z0, body='body', head='head', tail='tail', legs=('legA', 'legB'), seed=0, facing=1):
    f = facing
    sp.ell(cx, cy, z0 + 8.4, 4.6, 7.6, 4.4, 'boarB', body)
    sp.ell(cx, cy + 3 * f, z0 + 9.6, 4.8, 4.6, 4.6, 'boarB3', body)
    for k in range(9):                                       # the bristled ridge down the back
        y = int(cy - 6 + k * 1.6)
        sp.box(int(cx), y, z0 + 12 + (1 if k % 2 else 0), int(cx) + 1, y + 1, z0 + 14 + (k % 3 == 0), 'boarB2', body)
    for i, (dx, dy) in enumerate(((-4, -5), (2, -5), (-4, 4), (2, 4))):
        sp.box(int(cx + dx), int(cy + dy * f), z0 + 1, int(cx + dx) + 2, int(cy + dy * f) + 3, z0 + 5, 'boarB2', legs[i % 2])
        sp.box(int(cx + dx), int(cy + dy * f), z0, int(cx + dx) + 2, int(cy + dy * f) + 3, z0 + 1, 'dark', legs[i % 2])
    hy = cy + 10 * f
    sp.ell(cx, hy, z0 + 9, 3.6, 3.8, 3.4, 'boarB3', head)
    sp.box(int(cx - 2), int(hy + (3 if f > 0 else -6)), z0 + 7, int(cx + 2), int(hy + (6 if f > 0 else -3)), z0 + 10, 'pink', head)       # the flat snout
    sp.box(int(cx - 1), int(hy + (5.4 if f > 0 else -6.2)), z0 + 8, int(cx + 1), int(hy + (6.2 if f > 0 else -5.4)) + 1, z0 + 9, 'nose', head)
    for tx in (-3, 2):                                       # tusks
        sp.box(int(cx + tx), int(hy + (3 if f > 0 else -5)), z0 + 6, int(cx + tx) + 1, int(hy + (5 if f > 0 else -3)), z0 + 8, 'cream', head)
    for ex in (-4, 3):
        sp.box(int(cx + ex), int(hy - 1), z0 + 11, int(cx + ex) + 1, int(hy + 2), z0 + 13, 'boarB2', head)
    for ex in (-2, 1):
        sp.box(int(cx + ex), int(hy + 2 * f), z0 + 11, int(cx + ex) + 1, int(hy + 3 * f), z0 + 12, 'nose', head)
    ty = cy - 8.2 * f
    sp.box(int(cx), int(ty - (1 if f > 0 else 0)), z0 + 7, int(cx) + 1, int(ty + (1 if f > 0 else 2)), z0 + 12, 'boarB2', tail)


def build_boar():
    sp = Spec('boar', 'Wild boar', 40)
    add_boar(sp, 20, 18, 0)
    walk = [(2, -2), (0, 0), (-2, 2), (0, 0)]
    run = [(4, -4), (0, 0), (-4, 4), (0, 0)]
    sp.anim('idle', 4, 2, 'Stands: the tail flicks.', lambda f: {'tail': ([0, 1, 0, -1][f], 0, 0)}, True)
    sp.anim('walk', 4, 4, 'Walks heavily: legs in diagonal pairs, the head low.', lambda f: {'legA': (0, walk[f][0], 0), 'legB': (0, walk[f][1], 0), 'body': (0, 0, [0, 1, 0, 1][f]), 'head': (0, 1, [-1, 0, -1, 0][f])}, True)
    sp.anim('root', 6, 3, 'Roots in the ground: the snout digs down and up.', lambda f: {'head': (0, [0, 2, 3, 3, 2, 0][f], [0, -3, -6, -6, -3, 0][f]), 'tail': ([0, 1, 0, -1, 0, 1][f], 0, 0)}, True)
    sp.anim('charge', 4, 8, 'Charges: head down, long strides.', lambda f: {'legA': (0, run[f][0], 0), 'legB': (0, run[f][1], 0), 'body': (0, 0, [0, 2, 0, 2][f]), 'head': (0, 2, [-3, -2, -3, -2][f]), 'tail': (0, [0, -1, 0, -1][f], 0)}, True)
    sp.meta = {'description': 'A heavy dark-brown boar with a bristled ridge, tusks and a flat snout.', 'prompt_original': BEAST_PROMPTS['boar']['original'], 'prompt': BEAST_PROMPTS['boar']['expanded'], 'tier': 0, 'adds': []}
    return sp
