#!/usr/bin/env python3
"""Replays the Campaign 4 chapter 1 and 2 plans and checks that every run comes out the same.

The plans and the starting layouts are in js/c4-worlds.js (written by tools/c4_optimize.js --write).
The replay itself runs in Node (tools/c4_replay.js) with the same simulation the page uses; this
script runs it twice, compares the two, and prints a table: time to the goals, stars, and the par.

Usage:
  python3 -I tools/c4_replay.py                 replay every level with a plan
  python3 -I tools/c4_replay.py 1-1 1-2         only these levels
  python3 -I tools/c4_replay.py --log 1-2       also print the build log (placements and who works where)

Exit status is 1 if a level does not finish, or if two runs differ.
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPLAY = os.path.join(ROOT, 'tools', 'c4_replay.js')


def run(levels):
    cmd = ['node', REPLAY] + levels
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.stderr.write(out.stderr)
        sys.exit(2)
    return json.loads(out.stdout)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('levels', nargs='*', help='sub-level ids, e.g. 1-2')
    ap.add_argument('--log', action='store_true', help='print the build log of each level')
    args = ap.parse_args()

    first = run(args.levels)
    second = run(args.levels)
    bad = False
    print('%-6s %-28s %8s %6s %6s %8s  %s' % ('level', 'title', 'time', 'par', 'stars', 'people', 'check'))
    for a, b in zip(first, second):
        if 'error' in a:
            print('%-6s %s' % (a['id'], a['error']))
            bad = True
            continue
        same = a == b
        finished = a['done']
        if not same or not finished:
            bad = True
        check = 'same twice' if same else 'RUNS DIFFER'
        if not finished:
            check += '; NOT FINISHED' + (' (%s)' % a['bad'] if a['bad'] else '')
        time_s = ('%.0fs' % a['time']) if a['time'] is not None else '-'
        print('%-6s %-28s %8s %6s %6s %8s  %s' % (a['id'], a['title'], time_s, a['par'], a['stars'], a['people'], check))
        if args.log:
            for t, text in a['log']:
                print('         %7.1fs  %s' % (t, text))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
