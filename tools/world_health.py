#!/usr/bin/env python3
"""World health check: is the world covered, and does it play out through time?

Reads planning/world/world.json (the living-world bible) and planning/world/world-data.js (the map timeline, read through Node).
Writes planning/world/health-report.md, and with --save a dated snapshot in planning/world/history/ so the next run can show what changed.

    python3 tools/world_health.py            # check and write the report, show changes since the last snapshot
    python3 tools/world_health.py --save     # also save a snapshot (do this when a change is agreed)

Checks are grouped the way a game master would look at a world:
  1. Coverage: every faction, viewpoint, creature and region is present in the story and has a reason to exist.
  2. Plays out: every motivation moves in more than one chapter, and no chapter of the war is empty.
  3. Consequence: events have causes, causes come first, and every faction is touched by something that happens.
  4. Map agreement: the armies and enemies on the animated map are known to the bible.
  5. Changes: what was added, removed or changed since the last snapshot (the story changes a little with each change).
"""
import datetime, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORLD = os.path.join(ROOT, 'planning', 'world')
BIBLE = os.path.join(WORLD, 'world.json')
MAP_DATA = os.path.join(WORLD, 'world-data.js')
REPORT = os.path.join(WORLD, 'health-report.md')
HISTORY = os.path.join(WORLD, 'history')


def map_timeline():
    """World-data.js is browser code, so run it in Node with a fake window and print it as JSON."""
    js = "global.window={};require(%r);process.stdout.write(JSON.stringify(window.FGW_WORLD));" % MAP_DATA
    out = subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


class Report:
    def __init__(self):
        self.sections = []   # (dimension, [(ok, text)])
        self.changes = []

    def add(self, dim, ok, text):
        for d in self.sections:
            if d[0] == dim:
                d[1].append((ok, text)); return
        self.sections.append((dim, [(ok, text)]))


def coverage(w, m, r):
    names = {f['id']: f for f in w['factions']}
    named_on_map = set()
    for ch in m['chapters']:
        for a in ch['armies'] + ch['enemies']:
            named_on_map.add(a['name'].lower())
    touched = {t for e in w['events'] for t in e.get('touches', [])}
    for f in w['factions']:
        r.add('1. Coverage', bool(f.get('motivation')), '%s has a motivation' % f['name'])
        names = [f['name'].split(' (')[0].lower()] + [a.lower() for a in f.get('aliases', [])]
        seen = bool(f.get('viewpoints')) or f['id'] in touched or any(a in n for n in named_on_map for a in names)
        r.add('1. Coverage', seen, '%s is in the story (a viewpoint, or on the map)' % f['name'])
    listed = {v for f in w['factions'] for v in f.get('viewpoints', [])}
    for v in w['viewpoints']:
        r.add('1. Coverage', v['id'] in listed, '%s (viewpoint) belongs to a faction' % v['name'])
    for c in w['creatures']:
        r.add('1. Coverage', bool(c.get('habitat')), '%s has a habitat' % c['name'])
        r.add('1. Coverage', bool(c.get('appears_in')) or c.get('role', '').startswith('proposed'), '%s appears in a chapter (or is marked proposed)' % c['name'])
    region_ids = {g['id'] for g in w['regions']}
    for g in w['regions']:
        present = any(g['id'] in f.get('regions', []) for f in w['factions']) or bool(g.get('creatures')) or bool(g.get('resources'))
        r.add('1. Coverage', present, '%s has a faction, a creature or a resource' % g['name'])
    for c in w['creatures']:
        for h in c.get('habitat', []):
            r.add('1. Coverage', h in region_ids, '%s lives in a known region (%s)' % (c['name'], h))


def plays_out(w, m, r):
    chapters = [ch['n'] for ch in m['chapters']]
    for mot in w['motivations']:
        beats = mot.get('beats', [])
        distinct = sorted({b['chapter'] for b in beats})
        r.add('2. Plays out', len(distinct) >= 2, '%s moves in more than one chapter (%s)' % (mot['text'], ', '.join(map(str, distinct)) or 'none'))
        r.add('2. Plays out', all(b.get('text') for b in beats), '%s: every beat says what happens' % mot['id'])
    for n in chapters:
        active = [mo for mo in w['motivations'] if any(b['chapter'] == n for b in mo.get('beats', []))]
        events = [e for e in w['events'] if e['chapter'] == n]
        r.add('2. Plays out', bool(active) or bool(events), 'chapter %d has something happening in the world' % n)


def consequence(w, r):
    by_id = {e['id']: e for e in w['events']}
    for e in w['events']:
        for c in e.get('causes', []):
            if c not in by_id:
                r.add('3. Consequence', False, '%s: cause %s is not an event' % (e['id'], c))
                continue
            r.add('3. Consequence', by_id[c]['chapter'] <= e['chapter'], '%s comes after its cause %s' % (e['id'], c))
        if e['chapter'] > 1:
            r.add('3. Consequence', bool(e.get('causes')), '%s has a cause (chapter %d)' % (e['id'], e['chapter']))
    touched = {t for e in w['events'] for t in e.get('touches', [])}
    for f in w['factions']:
        r.add('3. Consequence', f['id'] in touched, '%s is touched by an event' % f['name'])
    kinds = {}
    for f in w['factions']:
        kinds[f['kind']] = kinds.get(f['kind'], 0) + 1
    r.add('3. Consequence', kinds.get('crown', 0) >= 1 and kinds.get('horde', 0) >= 3, 'the sides are balanced (%s)' % ', '.join('%s %d' % kv for kv in sorted(kinds.items())))


def map_agreement(w, m, r):
    known = [n.lower() for f in w['factions'] for n in [f['name'].split(' (')[0]] + f.get('aliases', [])]
    for ch in m['chapters']:
        for a in ch['armies'] + ch['enemies']:
            name = a['name'].lower()
            hit = any(k in name or name.split(' (')[0] in k for k in known)
            r.add('4. Map agrees', hit, 'chapter %d map: "%s" is in the bible' % (ch['n'], a['name']))
    for p in m['portals']:
        r.add('4. Map agrees', any(p['id'] in str(ch.get('portals', {})) or p['id'] == 'gate' for ch in m['chapters']), 'portal %s is tracked in the map' % p['name'])


def changes(w, r):
    os.makedirs(HISTORY, exist_ok=True)
    snaps = sorted(glob.glob(os.path.join(HISTORY, 'snapshot-*.json')))
    if not snaps:
        r.changes.append('No earlier snapshot yet. Run with --save to start the history.')
        return
    old = json.load(open(snaps[-1]))
    r.changes.append('Compared with %s.' % os.path.basename(snaps[-1]))
    for key in ('factions', 'viewpoints', 'creatures', 'regions', 'motivations', 'events'):
        a = {x['id']: x for x in old.get(key, [])}
        b = {x['id']: x for x in w.get(key, [])}
        for i in sorted(set(b) - set(a)): r.changes.append('+ %s: %s added' % (key, i))
        for i in sorted(set(a) - set(b)): r.changes.append('- %s: %s removed' % (key, i))
        for i in sorted(set(a) & set(b)):
            if a[i] != b[i]: r.changes.append('~ %s: %s changed' % (key, i))
    if len(r.changes) == 1:
        r.changes.append('Nothing has changed since the last snapshot.')


def write(r, w, m):
    lines = ['# World health report', '', 'Made by `tools/world_health.py` from `world.json` and `world-data.js`. Do not edit by hand.', '',
             'Generated %s. Bible version %s.' % (datetime.date.today().isoformat(), w.get('version', '?')), '']
    total_ok = total = 0
    lines += ['## Scores', '', '| Dimension | Passed | Score |', '|---|---|---|']
    for dim, items in r.sections:
        ok = sum(1 for o, _ in items if o)
        total_ok += ok; total += len(items)
        lines.append('| %s | %d of %d | %d%% |' % (dim, ok, len(items), round(100 * ok / max(1, len(items)))))
    lines += ['| **Overall** | **%d of %d** | **%d%%** |' % (total_ok, total, round(100 * total_ok / max(1, total))), '']
    lines += ['## Gaps to fix (what the world is missing)', '']
    gaps = [(dim, t) for dim, items in r.sections for ok, t in items if not ok]
    lines += ['- [ ] %s: %s' % (d, t) for d, t in gaps] or ['None. The world is covered and plays out.']
    lines += ['', '## Changes since the last snapshot', ''] + ['- ' + c for c in r.changes] + ['']
    lines += ['## Checks passed', '']
    for dim, items in r.sections:
        lines.append('### ' + dim)
        lines += ['- [x] ' + t for ok, t in items if ok] or ['- none']
        lines.append('')
    open(REPORT, 'w', encoding='utf-8').write('\n'.join(lines))
    return total_ok, total, gaps


def main():
    w = json.load(open(BIBLE, encoding='utf-8'))
    m = map_timeline()
    r = Report()
    coverage(w, m, r)
    plays_out(w, m, r)
    consequence(w, r)
    map_agreement(w, m, r)
    changes(w, r)
    ok, total, gaps = write(r, w, m)
    if '--save' in sys.argv:
        path = os.path.join(HISTORY, 'snapshot-%s.json' % datetime.date.today().isoformat())
        json.dump(w, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('saved', os.path.relpath(path, ROOT))
    print('health %d of %d (%d%%), %d gaps; report: %s' % (ok, total, round(100 * ok / max(1, total)), len(gaps), os.path.relpath(REPORT, ROOT)))
    for c in r.changes: print(c)


if __name__ == '__main__':
    main()
