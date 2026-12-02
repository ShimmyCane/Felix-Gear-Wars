#!/usr/bin/env python3
"""cyoa: one command to plan, map and audit a choose-your-own-adventure book (portable: copy tools/cyoa/ into any repo).

  python3 -I cyoa.py build PLAN.md --config CONFIG.json --out DIR   # book.json, analysis.json, tree.html, report.md in DIR
  python3 -I cyoa.py audit PLAN.md|BOOK.json [--config CONFIG.json]  # print the audit; exit 1 on failures
  python3 -I cyoa.py json  PLAN.md OUT.json [--config CONFIG.json]  # the plan as JSON
  python3 -I cyoa.py md    BOOK.json                                 # a JSON book back as a markdown ```tree block
  python3 -I cyoa.py html  BOOK.json ANALYSIS.json OUT.html          # the map page from the two JSON files
  python3 -I cyoa.py sim   PLAN.md|BOOK.json [--readers N]           # quick: where simulated readers end up (for tuning)
  python3 -I cyoa.py new   OUT.md                                    # a starter plan and config to copy from
  python3 -I cyoa.py v2    PLAN.md --config CONFIG.json [--readers N] [--out F]   # version 2: roads, buckets and alignment, sampled (seconds)
  python3 -I cyoa.py road  PLAN.md|BOOK.json CODE                    # read a road code (A0102B01CD03...) page by page
  python3 -I cyoa.py roads PLAN.md|BOOK.json [--ending N] [--n 5]   # typical road codes, from simulated readers
  python3 -I cyoa.py eras  PLAN.md|BOOK.json                         # which era (letter) every page is in

Editing the tree (each edit rewrites PLAN.md, runs a quick check, and records creative flags in flags.json beside it):
  python3 -I cyoa.py insert PLAN.md --after N --choice "text" --title "Title" [--kind page] [--plot "..."] [--status sketch]
         [--needs "skill 2"] [--effects "skill+1, good+1"] [--choices "M text {fx}; K text"] [--id N]
  python3 -I cyoa.py retarget PLAN.md PAGE CHOICE NEW         # choice number from 1, as in road codes
  python3 -I cyoa.py cull PLAN.md PAGE [--to M]               # remove a page, retire its number, send its roads to M
  python3 -I cyoa.py status PLAN.md PAGE STATUS               # blank, sketch, outline, draft, polished
  python3 -I cyoa.py flags PLAN.md [--all]                    # what needs a writer's attention
  python3 -I cyoa.py done PLAN.md FLAG_NUMBER                 # mark a flag done
Retired page numbers are kept in the config ("retired"); pass --config so they are never reused.

Road codes: each era of the reader's life is a letter (from the config's "periods"), followed by the choices made in it, two digits
each (the choice's place on its page). A bare letter is an era slept through. A0102B01CD03 = era A choices 1, 2; B 1; C slept; D 3.

--block NAME reads a different fenced block (default: tree). See README.md for the formats and LESSONS.md before you start.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cyoa_lib as L  # noqa: E402
import cyoa_html  # noqa: E402

STARTER = '''# My book: the tree

```tree
1 | The Beginning | start | stub | You wake somewhere new. | 2 Open the door {intelligence+1}; 3 Stay by the fire {health+1}
2 | The Corridor | page | stub | A long corridor with two doors. | 4 Take the old door (needs dexterity 1) {dexterity+1}; 5 Run for the light
3 | The Fire | page | stub | Warm, but the fire is dying. | 4 Go looking for wood {strength+1}; 6 Wait for someone to come
4 | The Workshop | knot | stub | Everyone who keeps going ends up here. | 7 Learn the trade {skill+1}; 6 Settle down
5 | Too Bright | end:early | stub | The light was a cliff edge. |
6 | A Quiet Life | end:small | stub | You never leave. |
7 | Master of the Trade | end:life | stub | The workshop is yours. |
```
'''


def opt(args, name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default


def print_audit(a):
    for m in a['info']: print('info', m)
    for m in a['fail']: print('FAIL', m)
    for m in a['warn']: print('warn', m)
    print('audit: %d failed, %d warnings' % (len(a['fail']), len(a['warn'])))


def build(src, config, out, block='tree', readers=20000):
    os.makedirs(out, exist_ok=True)
    book = L.load(src, config, block)
    if not src.endswith('.json'):
        book['flags'] = L.load_flags(src)          # open creative flags go into the map
    a = L.audit(book)
    L.save(book, os.path.join(out, 'book.json'))
    L.save_analysis(book, a, os.path.join(out, 'analysis.json'), readers)
    cyoa_html.write(os.path.join(out, 'book.json'), os.path.join(out, 'analysis.json'), os.path.join(out, 'tree.html'))
    open(os.path.join(out, 'report.md'), 'w', encoding='utf-8').write(L.report_markdown(book, a))
    return book, a


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help', 'help'):
        print(__doc__); return 0
    cmd, args = args[0], args[1:]
    config, block = opt(args, '--config'), opt(args, '--block', 'tree')
    if cmd == 'build':
        out = opt(args, '--out', '.')
        readers = int(opt(args, '--readers', 20000))
        book, a = build(args[0], config, out, block, readers)
        print_audit(a); print('wrote book.json, analysis.json, tree.html, report.md in', out)
        return 1 if a['fail'] else 0
    if cmd == 'audit':
        a = L.audit(L.load(args[0], config, block)); print_audit(a); return 1 if a['fail'] else 0
    if cmd == 'json':
        L.save(L.load(args[0], config, block), args[1]); print('wrote', args[1]); return 0
    if cmd == 'md':
        print(L.to_markdown_block(L.load(args[0]), block)); return 0
    if cmd == 'html':
        cyoa_html.write(args[0], args[1], args[2]); print('wrote', args[2]); return 0
    if cmd == 'sim':
        book = L.load(args[0], config, block)
        n = int(opt(args, '--readers', 20000))
        _, _, ends = L.simulate(book, n)
        for e, v in ends.most_common():
            print('%5.1f%%  %d %s (%s)' % (100 * v / n, e, book['pages'][e]['title'], book['pages'][e]['kind']))
        return 0
    if cmd == 'v2':          # version 2: roads, alignment, ending buckets, by sampling (fast)
        import cyoa_v2
        return cyoa_v2.main(args[0], config, int(opt(args, '--readers', 20000)), opt(args, '--out'), block)
    if cmd == 'road':
        book = L.load(args[0], config, block)
        try:
            road, end = L.decode(book, args[1])
        except ValueError as e:
            print('not a road:', e); return 1
        per, names = L.periods(book), L.period_names(book)
        cur = None
        for n, i in road:
            if per[n] != cur:
                cur = per[n]; print('%s  %s' % (cur, names.get(cur, '')))
            c = book['pages'][n]['choices'][i]
            print('   %3d %-32s %02d -> %s%s' % (n, book['pages'][n]['title'][:32], i + 1, c['text'], '  (needs %s)' % c['needs'] if c['needs'] else ''))
        sheet, bad = L.road_sheet(book, road)
        print('ends at %d %s (%s)' % (end, book['pages'][end]['title'], book['pages'][end]['kind']))
        if bad:
            print('note: a reader could not take choice %02d on page %d (its needs were not met on this road)' % (bad[1] + 1, bad[0]))
        return 0
    if cmd == 'roads':
        book = L.load(args[0], config, block)
        want, k = opt(args, '--ending'), int(opt(args, '--n', 3))
        samples = L.sample_roads(book, int(opt(args, '--readers', 20000)))
        for e, cnt in sorted(samples.items(), key=lambda x: -sum(x[1].values())):
            if want and int(want) != e:
                continue
            print('%d %s (%s): %d readers' % (e, book['pages'][e]['title'], book['pages'][e]['kind'], sum(cnt.values())))
            for code, v in cnt.most_common(k):
                print('    %-60s %d' % (code, v))
        return 0
    if cmd == 'eras':
        book = L.load(args[0], config, block)
        per, names = L.periods(book), L.period_names(book)
        for letter in sorted(set(per.values())):
            ps = sorted(n for n, v in per.items() if v == letter)
            print('%s %s: %d pages: %s' % (letter, names.get(letter, ''), len(ps), ' '.join(map(str, ps))))
        for w in L.check_periods(book): print('warn', w)
        return 0
    if cmd in ('insert', 'retarget', 'cull', 'status'):
        plan = args[0]
        book = L.load(plan, config, block)
        if cmd == 'insert':
            n, fl = L.insert(book, int(opt(args, '--after')), opt(args, '--choice'), opt(args, '--title'), opt(args, '--kind', 'page'),
                             opt(args, '--plot', ''), opt(args, '--status', 'sketch'), opt(args, '--needs', ''),
                             [e.strip() for e in (opt(args, '--effects', '') or '').split(',') if e.strip()],
                             [c for c in (opt(args, '--choices', '') or '').split(';') if c.strip()], int(opt(args, '--id', 0)) or None)
            print('inserted page', n)
        elif cmd == 'retarget':
            fl = L.retarget(book, int(args[1]), int(args[2]) - 1, int(args[3]))
        elif cmd == 'cull':
            to = opt(args, '--to'); fl = L.cull(book, int(args[1]), int(to) if to else None)
            if config:                                   # keep the retired number in the config
                cfgd = json.load(open(config, encoding='utf-8')); cfgd['retired'] = book['config']['retired']
                json.dump(cfgd, open(config, 'w', encoding='utf-8'), indent=1)
        else:
            fl = L.set_status(book, int(args[1]), args[2])
        L.save_markdown(book, plan, block)
        flags = L.save_flags(plan, L.load_flags(plan) + fl)
        for f in fl: print('flag  page %-4s %-7s %s' % (f['page'], f['kind'], f['note']))
        for m in L.quick_check(book): print('check', m)
        print('%d open flags (cyoa.py flags %s); run "build" for the full audit and map' % (sum(not f['done'] for f in flags), plan))
        return 0
    if cmd == 'flags':
        fl = L.load_flags(args[0])
        for i, f in enumerate(fl, 1):
            if f['done'] and '--all' not in args:
                continue
            print('%3d %s page %-4s %-7s %s' % (i, 'done' if f['done'] else 'open', f['page'], f['kind'], f['note']))
        print('%d open, %d done' % (sum(not f['done'] for f in fl), sum(f['done'] for f in fl)))
        return 0
    if cmd == 'done':
        fl = L.load_flags(args[0]); fl[int(args[1]) - 1]['done'] = True; L.save_flags(args[0], fl); print('done:', fl[int(args[1]) - 1]['note']); return 0
    if cmd == 'new':
        open(args[0], 'w', encoding='utf-8').write(STARTER)
        cfg = os.path.splitext(args[0])[0] + '_config.json'
        json.dump({k: L.DEFAULT_CONFIG[k] for k in ('title', 'stats', 'skills', 'start', 'cap', 'axes', 'full_endings', 'targets', 'momentum')},
                  open(cfg, 'w', encoding='utf-8'), indent=1)
        print('wrote', args[0], 'and', cfg); return 0
    raise SystemExit('unknown command %r (build, audit, json, md, html, sim, new, road, roads, eras, insert, retarget, cull, status, flags, done)' % cmd)


if __name__ == '__main__':
    sys.exit(main() or 0)
