#!/usr/bin/env python3
"""Randomises the Campaign 4 valleys: the woods, rocks, ponds and ground decoration.

It writes js/c4-worlds.js, a data file the game reads (no rules in it):
  - level 1-1: one fixed valley, the same every time (its seed is 11 unless you change it);
  - free play: a set of random valleys; the game picks one at random each time free play starts fresh.

Usage:
  python3 -I tools/c4_world.py                 # rewrite js/c4-worlds.js (1-1 fixed, six free-play valleys)
  python3 -I tools/c4_world.py --free 8        # eight free-play valleys
  python3 -I tools/c4_world.py --seed 2026     # a new set of free-play valleys
  python3 -I tools/c4_world.py --print         # print the file instead of writing it

Grid sizes match js/c4-sim.js: level 1-1 is 16 cells square; free play is 92 cells square.
The stockpile and the Town hall sit in the middle, so nothing is put in the middle few cells.
"""
import argparse
import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'js', 'c4-worlds.js')
VARIANTS = ['round', 'pine', 'birch', 'bush']
GROVE_STYLES = [['pine', 'pine', 'round'], ['birch', 'birch', 'bush'], ['round', 'bush', 'round'], ['pine', 'round', 'birch']]


def world(rng, n, groves, outcrops, ponds, reach, seed):
    """One valley: an n by n grid. reach is how far from the middle the features may go."""
    mid = n // 2
    taken = set()
    trees, rocks, pond_list = [], [], []

    def near_mid(x, y, r):
        return abs(x - mid) <= r and abs(y - mid) <= r

    def free(x, y):
        return 0 <= x < n and 0 <= y < n and (x, y) not in taken and not near_mid(x, y, 3)

    def pick_centre():
        for _ in range(200):
            x = rng.randint(1, n - 2)
            y = rng.randint(1, n - 2)
            if max(abs(x - mid), abs(y - mid)) <= reach and not near_mid(x, y, 4):
                return x, y
        return None

    # groves: a blob of three to six trees, most with one style and a few stray trees beside it
    for g in range(groves):
        c = pick_centre()
        if not c:
            break
        style = rng.choice(GROVE_STYLES)
        size = rng.randint(3, 6)
        cells = [c]
        tries = 0
        while len(cells) < size and tries < 60:
            tries += 1
            bx, by = rng.choice(cells)
            dx, dy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            q = (bx + dx, by + dy)
            if free(*q) and q not in cells:
                cells.append(q)
        for i, q in enumerate(cells):
            taken.add(q)
            v = style[i % len(style)] if rng.random() < 0.8 else rng.choice(VARIANTS)
            trees.append([q[0], q[1], v, g])
    # a few single trees here and there
    for _ in range(max(2, groves // 2)):
        c = pick_centre()
        if c and free(*c):
            taken.add(c)
            trees.append([c[0], c[1], rng.choice(VARIANTS), -1])
    # outcrops: one to three rocks together
    for _ in range(outcrops):
        c = pick_centre()
        if not c:
            break
        cells = [c]
        for _ in range(rng.randint(0, 2)):
            bx, by = rng.choice(cells)
            dx, dy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            q = (bx + dx, by + dy)
            if free(*q) and q not in cells:
                cells.append(q)
        for q in cells:
            if free(*q):
                taken.add(q)
                rocks.append([q[0], q[1]])
    # ponds: two by two, away from the middle
    for _ in range(ponds):
        for _ in range(300):
            c = pick_centre()
            if not c:
                break
            x, y = c
            cells = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
            if all(free(*q) and abs(q[0] - mid) + abs(q[1] - mid) >= 6 for q in cells):
                for q in cells:
                    taken.add(q)
                pond_list.append([x, y])
                break
    return {
        'n': n,
        'seed': seed,
        'trees': trees,
        'rocks': rocks,
        'ponds': pond_list,
        # ground decoration is drawn from this seed (tufts, flowers, pebbles); it is never a rule
        'decor': {'seed': seed, 'tufts': round(rng.uniform(0.10, 0.18), 3), 'flowers': round(rng.uniform(0.04, 0.09), 3),
                  'pebbles': round(rng.uniform(0.01, 0.03), 3), 'palette': rng.choice([
                      ['#e8553b', '#f4d03f', '#ffffff', '#c39bd3'], ['#f7dc6f', '#ffffff', '#f1948a'],
                      ['#5dade2', '#f4d03f', '#ffffff'], ['#f39c12', '#e74c3c', '#fdfefe', '#af7ac5']])},
    }


def render(worlds):
    body = json.dumps(worlds, indent=1)
    return ('// Campaign 4: the valleys to start from (the woods, rocks, ponds and ground decoration).\n'
            '// Written by tools/c4_world.py: run it again to randomise the free-play valleys. Data only (no rules).\n'
            '(function (root) {\n  root.C4WORLDS = ' + body.replace('\n', '\n  ') + ';\n'
            '})(typeof globalThis !== \'undefined\' ? globalThis : this);\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--free', type=int, default=6, help='how many free-play valleys to make (default 6)')
    ap.add_argument('--seed', type=int, default=None, help='seed for the free-play valleys (default: a new one each run)')
    ap.add_argument('--print', action='store_true', help='print the file instead of writing it')
    a = ap.parse_args()
    seed = a.seed if a.seed is not None else random.SystemRandom().randrange(1, 10 ** 9)
    fixed = world(random.Random(11), 16, groves=3, outcrops=3, ponds=1, reach=6, seed=11)
    free = [world(random.Random(seed * 1000 + i), 92, groves=26, outcrops=14, ponds=4, reach=28, seed=seed * 1000 + i)
            for i in range(a.free)]
    text = render({'1-1': fixed, 'free': free})
    if a.print:
        print(text)
        return
    with open(OUT, 'w') as f:
        f.write(text)
    print('wrote %s: 1-1 fixed (%d trees, %d rocks, %d ponds) and %d free-play valleys (seed %d)' % (
        os.path.relpath(OUT, ROOT), len(fixed['trees']), len(fixed['rocks']), len(fixed['ponds']), len(free), seed))


if __name__ == '__main__':
    main()
