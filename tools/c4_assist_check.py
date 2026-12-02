#!/usr/bin/env python3
"""Campaign 4 assist check, as a table: runs tools/c4_assist_check.js and prints each level's result.

Usage:
  python3 -I tools/c4_assist_check.py            chapters 1 to 3
  python3 -I tools/c4_assist_check.py 2-2 3-2    only these levels

Exit status is 1 if any level stalls. See research/campaign4-assist-brief.md for what to do with a stall.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    out = subprocess.run(['node', os.path.join(ROOT, 'tools', 'c4_assist_check.js')] + sys.argv[1:],
                         cwd=ROOT, capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.stderr.write(out.stderr)
        sys.exit(2)
    rows = json.loads(out.stdout)
    stalled = 0
    print('%-5s %-28s %-9s %5s %4s %-8s %s' % ('level', 'title', 'result', 'par', 'stars', 'plan', 'notes'))
    for r in rows:
        if not r['done']:
            stalled += 1
        result = ('%.0fs' % r['time']) if r['done'] else 'STALLED'
        notes = []
        if r['stalledAt'] is not None:
            notes.append('stall after %ds' % r['stalledAt'])
        if r['unmet']:
            notes.append('unmet: ' + '; '.join(r['unmet']))
        if r['stuckSites']:
            notes.append('stuck sites: ' + ','.join(r['stuckSites']))
        if r['bad']:
            notes.append('refused: ' + r['bad'])
        print('%-5s %-28s %-9s %5s %4s %-8s %s' % (r['id'], r['title'][:28], result, r['par'], r['stars'],
                                              'saved' if r['hasPlan'] else 'none', ' | '.join(notes)))
    print('%d of %d levels finish' % (len(rows) - stalled, len(rows)))
    sys.exit(1 if stalled else 0)


if __name__ == '__main__':
    main()
