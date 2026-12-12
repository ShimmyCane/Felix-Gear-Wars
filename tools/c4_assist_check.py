#!/usr/bin/env python3
"""Campaign 4 assist check, as a table: runs tools/c4_assist_check.js on each level and prints the results.

Each level runs in its own Node process, several at once (the levels are independent and the sim is
deterministic), so the whole check takes about as long as its slowest level.

Usage:
  python3 -I tools/c4_assist_check.py                      chapters 1 to 3
  python3 -I tools/c4_assist_check.py 2-2 3-2              only these levels
  python3 -I tools/c4_assist_check.py --no-plan            ignore the saved plans (the assist alone)
  python3 -I tools/c4_assist_check.py --save before.json   also save the results (a baseline)
  python3 -I tools/c4_assist_check.py --baseline before.json
                                                           compare with a saved baseline: what got better or worse
  python3 -I tools/c4_assist_check.py --markdown           the table as markdown, for a commit message or PR
  python3 -I tools/c4_assist_check.py --jobs 1             one level at a time
  python3 -I tools/c4_assist_check.py --all --log          every chapter, and write planning/campaign4/gameplay-log.md:
                                                           a row per chapter (sub-level times, chapter total, stalls and issues)
  python3 -I tools/c4_assist_check.py --record "what changed"
                                                           add this run to research/campaign4-assist-scores.json
                                                           (the run history and each level's best time); a full run only

Keep baselines in the scratchpad, not the repo. The usual round:
  git stash; python3 -I tools/c4_assist_check.py --save $SCRATCH/base.json; git stash pop
  python3 -I tools/c4_assist_check.py --baseline $SCRATCH/base.json --markdown

Exit status: 1 if any level stalls, or (with --baseline) if a level that finished in the baseline no longer
does; 2 if the check itself fails. See research/campaign4-assist-brief.md for what to do with a stall.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(ROOT, 'tools', 'c4_assist_check.js')
SCORES = os.path.join(ROOT, 'research', 'campaign4-assist-scores.json')
LOG = os.path.join(ROOT, 'planning', 'campaign4', 'gameplay-log.md')


def log_notes(r, mmss):
    """notes_of in plain words, for the log."""
    notes = []
    if r.get('stalls'):
        notes.append('stalled at %s (no goal done for 5 minutes)' % ', '.join(mmss(x['at']) for x in r['stalls']))
    if r['unmet']:
        notes.append('goals not done: ' + '; '.join(r['unmet']))
    wait = r.get('longestSiteWait') or {}
    if wait.get('type') and wait.get('seconds', 0) >= 60:
        notes.append('%s site waited %s for builders' % (wait['type'], mmss(wait['seconds'])))
    sw = r.get('longestStockWait') or {}
    if sw.get('type') and sw.get('seconds', 0) >= 120:
        notes.append('%s site waited %s for %s' % (sw['type'], mmss(sw['seconds']), ' and '.join(sw.get('items') or []) or 'materials'))
    if r['stuckSites'] and r['done']:
        notes.append('left unbuilt at the end: ' + ', '.join(r['stuckSites']))
    if r.get('violations'):
        notes.append('RULES BROKEN x%d' % r['violations'])
    if r['bad']:
        notes.append('refused: ' + r['bad'])
    return '; '.join(notes)


def write_log(rows, no_plan, path=LOG):
    """The gameplay log: a row per chapter with each sub-level's time, the chapter total and what went wrong."""
    chapters = {}
    for r in rows:
        ch, sub = r['id'].split('-')
        chapters.setdefault(int(ch), {})[int(sub)] = r
    commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    out = ['# Campaign 4 gameplay log', '',
           'The AI assist playing each level alone (%s plans), %s, commit %s. Made by `python3 -I tools/c4_assist_check.py --all --log`.' % (
               'no' if no_plan else 'saved', time.strftime('%Y-%m-%d'), commit),
           'A time is game minutes:seconds; par is in brackets. STALLED means the level did not finish in its time limit (three times par, 15 to 40 minutes).', '',
           '| Chapter | Sub-level 1 | Sub-level 2 | Sub-level 3 | Chapter total | Stalls and issues |',
           '|---|---|---|---|---|---|']

    def mmss(sec):
        sec = int(round(sec))
        return '%d:%02d' % (sec // 60, sec % 60)

    for ch in sorted(chapters):
        subs = chapters[ch]
        cells, notes = [], []
        for i in (1, 2, 3):
            r = subs.get(i)
            if r is None:
                cells.append('-')
                continue
            cells.append(('%s (%s)' % (mmss(r['time']), mmss(r['par']))) if r['done'] else 'STALLED (%s)' % mmss(r['par']))
            n = log_notes(r, mmss)
            if n:
                notes.append('**%s**: %s' % (r['id'], n))
        done = [r for r in subs.values() if r['done']]
        total = mmss(sum(r['time'] for r in done)) if len(done) == len(subs) else ('%s + %d stalled' % (mmss(sum(r['time'] for r in done)), len(subs) - len(done)) if done else 'all stalled')
        out.append('| %d | %s | %s |' % (ch, ' | '.join(cells), total + ' | ' + ('<br>'.join(n.replace('|', '/') for n in notes) or 'none')))
    with open(path, 'w') as f:
        f.write('\n'.join(out) + '\n')
    return path


def record(rows, note, no_plan, path=SCORES):
    """Adds a run to the scores file and works out each level's best (a finish, then the shortest time, then stars)."""
    data = {}
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
    runs = data.setdefault('runs', [])
    commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(['git', 'status', '--porcelain', '--', 'js'], cwd=ROOT, capture_output=True, text=True).stdout.strip())
    runs.append({
        'run': len(runs) + 1, 'date': time.strftime('%Y-%m-%d'), 'commit': commit + ('+edits' if dirty else ''),
        'plans': 'none' if no_plan else 'saved', 'change': note,
        'finished': sum(1 for r in rows if r['done']), 'levels': len(rows),
        'totalSeconds': round(sum(r['time'] for r in rows if r['done'])) if all(r['done'] for r in rows) else None,
        'results': {r['id']: {'time': r['time'], 'stars': r['stars']} for r in rows},
    })
    levels = {}
    for r in rows:
        levels[r['id']] = {'title': r['title'], 'par': r['par']}
    for run in runs:
        if run.get('plans', 'saved') != 'saved':
            continue
        for lid, res in run['results'].items():
            lv = levels.setdefault(lid, {'title': lid, 'par': None})
            lv['latest'] = dict(res, run=run['run'])
            if res['time'] is None:
                continue
            best = lv.get('best')
            # a run entered from a printed table has whole seconds: it must be a second faster to count as better
            slack = 1 if run.get('rounded') or (best or {}).get('rounded') else 0
            if best is None or res['time'] < best['time'] - slack or (abs(res['time'] - best['time']) <= slack and res['stars'] > best['stars']):
                lv['best'] = dict(res, run=run['run'], change=run['change'])
                if run.get('rounded'):
                    lv['best']['rounded'] = True
    for lv in levels.values():
        b = lv.get('best')
        lv['bestVsPar'] = round(b['time'] / lv['par'], 2) if b and lv.get('par') else None
    out = {'about': data.get('about', 'The Campaign 4 AI assist playing each level alone (tools/c4_assist_check.py). '
                                      'A run is added with --record; best is the fastest finish over all runs with the saved plans.'),
           'howToAdd': 'python3 -I tools/c4_assist_check.py --record "what changed"',
           'levels': dict(sorted(levels.items())), 'wentWell': data.get('wentWell', []), 'notYet': data.get('notYet', []),
           'runs': runs}
    # any other notes a person added to the file are kept, before the runs
    extra = {k: v for k, v in data.items() if k not in out}
    out = dict(list(out.items())[:-1] + list(extra.items()) + [('runs', runs)])
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    return path


def default_ids(max_ch=3):
    code = ("const H=require('./tools/c4_harness.js');process.stdout.write(JSON.stringify(H.defaultIds(%d)))" % max_ch)
    out = subprocess.run(['node', '-e', code], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def run_one(level, no_plan):
    cmd = ['node', JS, level] + (['--no-plan'] if no_plan else [])
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if out.returncode != 0:
        raise RuntimeError('%s: %s' % (level, out.stderr.strip().splitlines()[-1] if out.stderr.strip() else 'failed'))
    return json.loads(out.stdout)[0]


def notes_of(r):
    notes = []
    if r.get('stalls'):
        notes.append('stalls at ' + ','.join('%ds' % s['at'] for s in r['stalls']))
    elif r.get('stalledAt') is not None:
        notes.append('stall after %ds' % r['stalledAt'])
    if r['unmet']:
        notes.append('unmet: ' + '; '.join(r['unmet']))
    wait = r.get('longestSiteWait') or {}
    if wait.get('type') and wait.get('seconds', 0) >= 60:
        notes.append('no crew: %s %ds' % (wait['type'], wait['seconds']))
    sw = r.get('longestStockWait') or {}
    if sw.get('type') and sw.get('seconds', 0) >= 120:
        notes.append('no %s: %s %ds' % ('/'.join(sw.get('items') or []) or 'stock', sw['type'], sw['seconds']))
    if r['stuckSites']:
        notes.append('stuck sites: ' + ','.join(r['stuckSites']))
    if r.get('violations'):
        notes.append('RULES BROKEN x%d' % r['violations'])
    if r['bad']:
        notes.append('refused: ' + r['bad'])
    return ' | '.join(notes)


def result_of(r):
    return ('%.0fs' % r['time']) if r['done'] else 'STALLED'


def change_of(r, b):
    """How a level moved against the baseline, in a few words."""
    if b is None:
        return 'new'
    if b['done'] and not r['done']:
        return 'WORSE: no longer finishes'
    if r['done'] and not b['done']:
        return 'better: now finishes'
    if r['done'] and b['done']:
        d = r['time'] - b['time']
        stars = '' if r['stars'] == b['stars'] else ', stars %d→%d' % (b['stars'], r['stars'])
        if abs(d) < 1 and not stars:
            return 'same'
        return '%+.0fs%s' % (d, stars)
    return 'still stalled'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('levels', nargs='*', help='sub-level ids, e.g. 2-2')
    ap.add_argument('--no-plan', action='store_true', help='ignore the saved plans')
    ap.add_argument('--jobs', type=int, default=os.cpu_count() or 2, help='levels run at once (default: one per core)')
    ap.add_argument('--save', metavar='FILE', help='save the results as JSON (a baseline for later)')
    ap.add_argument('--baseline', metavar='FILE', help='compare with results saved by --save')
    ap.add_argument('--markdown', action='store_true', help='print the table as markdown')
    ap.add_argument('--all', action='store_true', help='every campaign chapter, not only 1 to 3')
    ap.add_argument('--log', action='store_true', help='write the chapter table to planning/campaign4/gameplay-log.md')
    ap.add_argument('--record', metavar='NOTE', help='add this run to research/campaign4-assist-scores.json with this note')
    a = ap.parse_args()

    ids = a.levels or default_ids(99 if a.all else 3)
    t0 = time.time()
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as pool:
            rows = list(pool.map(lambda lv: run_one(lv, a.no_plan), ids))
    except (RuntimeError, json.JSONDecodeError, subprocess.CalledProcessError) as e:
        sys.stderr.write('check failed: %s\n' % e)
        sys.exit(2)
    wall = time.time() - t0

    base = {}
    if a.baseline:
        with open(a.baseline) as f:
            base = {r['id']: r for r in json.load(f)['rows']}

    cols = ['level', 'title', 'result', 'par', 'stars', 'plan'] + (['vs baseline'] if a.baseline else []) + ['notes']
    lines = []
    for r in rows:
        cells = [r['id'], r['title'][:28], result_of(r), str(r['par']), str(r['stars']), 'saved' if r['hasPlan'] else 'none']
        if a.baseline:
            cells.append(change_of(r, base.get(r['id'])))
        cells.append(notes_of(r))
        lines.append(cells)

    if a.markdown:
        print('| ' + ' | '.join(cols) + ' |')
        print('|' + '---|' * len(cols))
        for c in lines:
            print('| ' + ' | '.join(x.replace('|', '/') for x in c) + ' |')
    else:
        widths = [5, 28, 9, 5, 5, 6] + ([26] if a.baseline else [])
        fmt = ' '.join('%%-%ds' % w for w in widths) + ' %s'
        print(fmt % tuple(cols))
        for c in lines:
            print(fmt % tuple(c))

    stalled = sum(1 for r in rows if not r['done'])
    worse = [r['id'] for r in rows if base.get(r['id'], {}).get('done') and not r['done']]
    slowest = max(rows, key=lambda r: r.get('ms', 0))
    print('%d of %d levels finish%s (%.0fs, slowest %s %.0fs, %d at once)' % (
        len(rows) - stalled, len(rows), ('; worse than baseline: ' + ', '.join(worse)) if worse else '',
        wall, slowest['id'], slowest.get('ms', 0) / 1000, a.jobs))

    if a.save:
        with open(a.save, 'w') as f:
            json.dump({'saved': time.strftime('%Y-%m-%d %H:%M'), 'noPlan': a.no_plan, 'rows': rows}, f, indent=1)
        print('saved %s' % a.save)
    if a.log:
        print('log written to %s' % os.path.relpath(write_log(rows, a.no_plan), ROOT))
    if a.record:
        if a.levels or a.all:
            print('not recorded: --record needs a plain run of chapters 1 to 3')
        else:
            print('recorded in %s' % os.path.relpath(record(rows, a.record, a.no_plan), ROOT))
    sys.exit(1 if stalled or worse else 0)


if __name__ == '__main__':
    main()
