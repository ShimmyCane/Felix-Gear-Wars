#!/usr/bin/env python3
"""Free play race report: groups a sweep's runs by setting (the name before ' | ') and shows, across the valleys it was played on,
how often it reached 100 people, the mean and worst time to 100 (a run that did not get there counts as the sweep's time limit),
the mean time until five minutes of balance, and the mean balance score.

Usage: python3 -I tools/c4_pop_report.py <tag> [--markdown]     (tags are in research/campaign4-pop-runs.json)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def mmss(s):
    return '-' if s is None else '%d:%02d' % (int(s) // 60, int(s) % 60)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    data = json.load(open(os.path.join(ROOT, 'research', 'campaign4-pop-runs.json')))
    sweep = next((s for s in data['sweeps'] if s['tag'] == args[0]), None)
    if not sweep:
        sys.exit('no sweep %s; have: %s' % (args[0], ', '.join(s['tag'] for s in data['sweeps'])))
    limit = sweep['maxSeconds']
    groups = {}
    for r in sweep['rows']:
        # a game that errored (or was stopped) has no times: read as not reached, and counted in the setting's name
        for k in ('t100', 'balancedAt', 'avgScore', 'scoreAfter100', 'people'):
            r.setdefault(k, None)
        groups.setdefault(r['name'].split(' | ')[0], []).append(r)
    out = []
    for name, rows in groups.items():
        n = len(rows)
        t100 = [r['t100'] if r['t100'] is not None else limit for r in rows]
        bal = [r['balancedAt'] if r['balancedAt'] is not None else limit for r in rows]
        sc = [r['avgScore'] for r in rows if r['avgScore'] is not None]
        out.append((sum(t100) / n, name, n, sum(1 for r in rows if r['t100'] is not None), max(t100), sum(bal) / n, sum(1 for r in rows if r['balancedAt'] is not None), sum(sc) / max(1, len(sc))))
    out.sort()
    md = '--markdown' in sys.argv
    head = ['setting', 'valleys', 'reached 100', 'mean to 100', 'worst to 100', 'mean to balanced', 'balanced', 'mean score']
    rows = [[nm, str(n), '%d/%d' % (ok, n), mmss(m), mmss(w), mmss(b), '%d/%d' % (bo, n), '%.0f' % s] for m, nm, n, ok, w, b, bo, s in out]
    if md:
        print('| ' + ' | '.join(head) + ' |')
        print('|' + '---|' * len(head))
        for r in rows:
            print('| ' + ' | '.join(r) + ' |')
    else:
        w = [max(len(x[i]) for x in [head] + rows) for i in range(len(head))]
        for r in [head] + rows:
            print('  '.join(c.ljust(w[i]) for i, c in enumerate(r)))


if __name__ == '__main__':
    main()
