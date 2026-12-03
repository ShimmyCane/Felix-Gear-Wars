"""cyoa version 2: roads, alignment and ending buckets, checked by sampling readers (seconds, not the full walk).

Version 1 walked every road (exact, but it grows with every new knot and could take many minutes). Version 2 keeps version 1's plan format and
adds, in the config and a small sidecar file (story-meta.json, page id -> road and bucket):

  config "version": 2
  config "roads":   [{"key", "name", "dimension", "alignment"}]      alignment: Good, Neutral, Evil or Dancer
  config "buckets": {"A": {"name", "share"}, ...}                    the author's split of readers over kinds of ending
  config "ending_target": 150                                        endings in all
  config "meta": "story-meta.json"                                   {"pages": {"216": {"road": "warden", "bucket": "D"}, ...}}

What it reports (python3 -I cyoa.py v2 PLAN --config CONFIG [--readers N] [--out report-v2.md]):
  * readers by bucket against the targets (sampled)       * endings by bucket and by road, against the totals
  * endings no reader reaches (not wired yet)             * per road: endings, reader share, bucket mix
  * alignment rules: a Good road's endings must not need evil 2 or more, an Evil road's must not need good 2 or more,
    the Dancer's must need both good and evil
"""
import json, os, re
from collections import Counter, defaultdict

import cyoa_lib as L


def load_meta(config_path, cfg):
    name = cfg.get('meta')
    if not name:
        return {}
    p = os.path.join(os.path.dirname(config_path), name) if config_path else name
    if not os.path.exists(p):
        return {}
    return {int(k): v for k, v in json.load(open(p, encoding='utf-8')).get('pages', {}).items()}


def need_levels(needs):
    """{'good': 3, 'evil': 1, ...}: the highest level each skill or axis is asked for anywhere in a needs string."""
    out = {}
    for k, n in re.findall(r'([a-z]+) (\d+)', needs or ''):
        out[k] = max(out.get(k, 0), int(n))
    return out


def simulate_lengths(book, readers=20000, seed=3):
    """Like cyoa_lib.simulate, but also records how many pages each reader reads (the ending page counts). Returns {ending: [pages read, ...]}."""
    import random
    cfg, pages = book['config'], book['pages']
    rnd = random.Random(seed)
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    lens = defaultdict(list)
    for _ in range(readers):
        n, s, seen = first, L.jittered_start(cfg, rnd), 0
        while pages[n]['choices'] and seen < 500:
            seen += 1
            op = [(i, c) for i, c in enumerate(pages[n]['choices']) if L.needs_ok(s, c['needs'], cfg)]
            if not op:
                break
            i, c = rnd.choices(op, [L.score(book, n, c) for _, c in op])[0]
            s = L.apply(s, c['effects'], cfg); n = c['target']
        lens[n].append(seen + 1)
    return lens


def find_cycle(pages):
    """A choice that leads back to a page the reader is still on the road from (a loop), or None. The full walk cannot run on a big book, so look directly."""
    import sys
    sys.setrecursionlimit(max(10000, 4 * len(pages)))
    color = {}
    start = min(n for n, p in pages.items() if p['kind'] == 'start')

    def dfs(n):
        color[n] = 1
        for c in pages[n]['choices']:
            t = c['target']
            if color.get(t) == 1:
                return (n, t)
            if t not in color:
                r = dfs(t)
                if r: return r
        color[n] = 2
    return dfs(start)


def report(book, meta, readers=20000, seed=3, words=None):
    cfg, pages = book['config'], book['pages']
    roads = {r['key']: r for r in cfg.get('roads', [])}
    buckets = cfg.get('buckets', {})
    _, _, ends = L.simulate(book, readers, seed)
    lens = simulate_lengths(book, readers, seed)
    ends_all = {n for n, p in pages.items() if p['kind'].startswith('end')}
    for n, m in meta.items():
        if m.get('bucket'):
            ends_all.add(n)           # planned endings (in the meta file) count even if no page leads to them yet
    by_bucket, by_road = Counter(), defaultdict(Counter)
    reach_bucket, reach_road = Counter(), Counter()
    unreached, missing = [], []
    for n in sorted(ends_all):
        m = meta.get(n)
        if not m:
            missing.append(n); continue
        by_bucket[m['bucket']] += 1; by_road[m['road']][m['bucket']] += 1
        v = ends.get(n, 0)
        reach_bucket[m['bucket']] += v; reach_road[m['road']] += v
        if not v:
            unreached.append(n)
    warn = []
    cyc = find_cycle(pages)
    if cyc:
        warn.append('LOOP: page %d has a choice back to page %d (a reader can go round for ever)' % cyc)
    tgt = cfg.get('ending_target')
    if tgt and len(ends_all) != tgt:
        warn.append('%d endings, the target is %d' % (len(ends_all), tgt))
    for b, spec in buckets.items():
        got = reach_bucket[b] / float(readers)
        if abs(got - spec['share']) > 0.05:
            warn.append('bucket %s (%s): %.0f%% of readers, target %.0f%%' % (b, spec['name'], 100 * got, 100 * spec['share']))
    if unreached:
        warn.append('%d endings that no sampled reader reaches (not wired, or too rare): %s' % (len(unreached), ', '.join(map(str, unreached[:25])) + (' ...' if len(unreached) > 25 else '')))
    if missing:
        warn.append('endings with no road or bucket in the meta file: %s' % ', '.join(map(str, missing[:20])))
    for n in sorted(ends_all):
        m = meta.get(n)
        if not m or m['road'] not in roads or n not in pages:
            continue
        if m.get('arc') == 'redemption':
            continue                      # a redemption ending on an evil road is meant to need some good
        al = roads[m['road']]['alignment']
        # the needs on the choices that lead here
        asks = [need_levels(c['needs']) for p in pages.values() for c in p['choices'] if c['target'] == n]
        for lv in asks:
            if al == 'Good' and lv.get('evil', 0) >= 2:
                warn.append('ending %d (%s) is on a Good road but a way in needs evil %d' % (n, pages[n]['title'], lv['evil']))
            if al == 'Evil' and lv.get('good', 0) >= 2:
                warn.append('ending %d (%s) is on an Evil road but a way in needs good %d' % (n, pages[n]['title'], lv['good']))
    # arcs: of the readers who end on the roads an arc is about, how many end on an ending tagged with that arc
    arcs = {}
    for key, spec in cfg.get('arcs', {}).items():
        on = sum(v for n, v in ends.items() if meta.get(n, {}).get('road') in spec['roads'])
        hit = sum(v for n, v in ends.items() if meta.get(n, {}).get('road') in spec['roads'] and meta.get(n, {}).get('arc') == key)
        arcs[key] = dict(spec, on=on, hit=hit)
        if on and abs(hit / float(on) - spec['share']) > 0.05:
            warn.append('arc %s: %.0f%% %s, target %.0f%%' % (key, 100.0 * hit / on, spec['label'], 100 * spec['share']))
    # page counter and pages read
    count = dict(total=len(pages), kinds=Counter(p['kind'].split(':')[0] for p in pages.values()), status=Counter(p['status'] for p in pages.values()),
                 roads=Counter(m.get('road', 'shared') for n, m in meta.items() if n in pages and not pages[n]['kind'].startswith('end')),
                 shared=len(pages) - sum(1 for n in pages if meta.get(n, {}).get('road') and not pages[n]['kind'].startswith('end') and n in meta) - sum(1 for p in pages.values() if p['kind'].startswith('end')))
    def stats(ns):
        v = sorted(x for n in ns for x in lens.get(n, []))
        return (sum(v) / float(len(v)), v[len(v) // 2], v[0], v[-1], len(v)) if v else (0, 0, 0, 0, 0)
    allv = sorted(x for v in lens.values() for x in v)
    by_len_bucket = {b: stats([n for n, m in meta.items() if m.get('bucket') == b]) for b in buckets}
    by_len_road = {k: stats([n for n, m in meta.items() if m.get('road') == k and m.get('bucket')]) for k in roads}
    by_len_kind = {k: stats([n for n, p in pages.items() if p['kind'] == k]) for k in sorted({p['kind'] for p in pages.values() if p['kind'].startswith('end')})}
    overall = (sum(allv) / float(len(allv)), allv[len(allv) // 2], allv[0], allv[-1], len(allv))
    count['words'] = sum((words or {}).values()); count['words_n'] = len(words or {})
    return dict(count=count, len_bucket=by_len_bucket, len_road=by_len_road, len_kind=by_len_kind, len_all=overall, arcs=arcs, readers=readers, ending_target=cfg.get('ending_target'), ends=len(ends_all), by_bucket=by_bucket, by_road=by_road, reach_bucket=reach_bucket,
                reach_road=reach_road, warn=warn, roads=roads, buckets=buckets)


def to_markdown(r):
    tgt = r.get('ending_target') or r['ends']
    lines = ['# Version 2 report (sampled: %d readers)' % r['readers'], '',
             '%d endings in all.' % r['ends'], '', '## Readers by bucket', '',
             '| Bucket | Target readers | Readers now | Readers now (count of %d) | Endings now | Endings if the split held (of %d) | Gap in endings | Pages read, average | Median | Shortest to longest |' % (r['readers'], tgt),
             '|---|---|---|---|---|---|---|---|---|---|']
    for b, spec in r['buckets'].items():
        want = int(round(spec['share'] * tgt))
        av, md, lo, hi, _ = r['len_bucket'][b]
        lines.append('| %s. %s | %.0f%% | %.1f%% | %d | %d | %d | %+d | %.1f | %d | %d to %d |' % (b, spec['name'], 100 * spec['share'], 100.0 * r['reach_bucket'][b] / r['readers'],
                                                                      r['reach_bucket'][b], r['by_bucket'][b], want, r['by_bucket'][b] - want, av, md, lo, hi))
    av, md, lo, hi, _ = r['len_all']
    lines.append('| **All** | 100%% | 100%% | %d | %d | %d | %+d | %.1f | %d | %d to %d |' % (sum(r['reach_bucket'].values()), r['ends'], tgt, r['ends'] - tgt, av, md, lo, hi))
    c = r['count']
    wpp = (c['words'] / float(c['words_n'])) if c['words_n'] else 0
    lines += ['', '## Page counter', '', '**%d pages in the book**%s. By kind: %s. By status: %s.' % (c['total'], (', about %d words in all (%d per page), a reader sees about %d words on an average road, roughly %d minutes' % (c['words'], wpp, wpp * r['len_all'][0], round(wpp * r['len_all'][0] / 200.0))) if wpp else '', ', '.join('%s %d' % (k, v) for k, v in sorted(c['kinds'].items())), ', '.join('%s %d' % (k, v) for k, v in sorted(c['status'].items()))), '',
              '| Kind of ending | Pages read, average | Median | Shortest to longest | Readers sampled |', '|---|---|---|---|---|']
    for k, (av, md, lo, hi, nn) in r['len_kind'].items():
        lines.append('| %s | %.1f | %d | %d to %d | %d |' % (k, av, md, lo, hi, nn))
    lines += ['', '## By road', '', '| Road | Dimension | Alignment | A | B | C | D | Endings | Readers | Pages read, average |', '|---|---|---|---|---|---|---|---|---|---|']
    for k, road in r['roads'].items():
        c = r['by_road'].get(k, Counter())
        lines.append('| %s | %s | %s | %d | %d | %d | %d | %d | %.1f%% | %.1f |' % (road['name'], road['dimension'], road['alignment'], c['A'], c['B'], c['C'], c['D'],
                                                                       sum(c.values()), 100.0 * r['reach_road'][k] / r['readers'], r['len_road'][k][0]))
    lines += ['', '## Arcs', '', '| Arc | Target | Readers on those roads | Readers who reach the arc | Share |', '|---|---|---|---|---|']
    for key, a in r.get('arcs', {}).items():
        lines.append('| %s | %.0f%% %s | %d | %d | %.0f%% |' % (a['name'], 100 * a['share'], a['label'], a['on'], a['hit'], 100.0 * a['hit'] / a['on'] if a['on'] else 0))
    lines += ['', '## Warnings', ''] + (['- ' + w for w in r['warn']] or ['none'])
    return '\n'.join(lines) + '\n'


def main(plan, config_path, readers=20000, out=None, block='tree'):
    book = L.load(plan, config_path, block)
    meta = load_meta(config_path, book['config'])
    words = {}
    pub = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(config_path))), 'published', 'current') if config_path else ''
    if pub and os.path.isdir(pub):
        for f in os.listdir(pub):
            m = re.match(r'chapter-(\d+)\.md$', f)
            if m: words[int(m.group(1))] = len(open(os.path.join(pub, f), encoding='utf-8').read().split('\n## Choices')[0].split())
    r = report(book, meta, readers, words=words)
    md = to_markdown(r)
    print(md)
    if out:
        open(out, 'w', encoding='utf-8').write(md); print('wrote', out)
    return 0
