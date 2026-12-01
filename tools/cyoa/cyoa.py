#!/usr/bin/env python3
"""cyoa: one command to plan, map and audit a choose-your-own-adventure book (portable: copy tools/cyoa/ into any repo).

  python3 -I cyoa.py build PLAN.md --config CONFIG.json --out DIR   # book.json, analysis.json, tree.html, report.md in DIR
  python3 -I cyoa.py audit PLAN.md|BOOK.json [--config CONFIG.json]  # print the audit; exit 1 on failures
  python3 -I cyoa.py json  PLAN.md OUT.json [--config CONFIG.json]  # the plan as JSON
  python3 -I cyoa.py md    BOOK.json                                 # a JSON book back as a markdown ```tree block
  python3 -I cyoa.py html  BOOK.json ANALYSIS.json OUT.html          # the map page from the two JSON files
  python3 -I cyoa.py sim   PLAN.md|BOOK.json [--readers N]           # quick: where simulated readers end up (for tuning)
  python3 -I cyoa.py new   OUT.md                                    # a starter plan and config to copy from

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
    if cmd == 'new':
        open(args[0], 'w', encoding='utf-8').write(STARTER)
        cfg = os.path.splitext(args[0])[0] + '_config.json'
        json.dump({k: L.DEFAULT_CONFIG[k] for k in ('title', 'stats', 'skills', 'start', 'cap', 'axes', 'full_endings', 'targets', 'momentum')},
                  open(cfg, 'w', encoding='utf-8'), indent=1)
        print('wrote', args[0], 'and', cfg); return 0
    raise SystemExit('unknown command %r (build, audit, json, md, html, sim, new)' % cmd)


if __name__ == '__main__':
    sys.exit(main() or 0)
