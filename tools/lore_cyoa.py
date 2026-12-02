#!/usr/bin/env python3
"""Choose-your-own-adventure books (book 4): one parser for the plan and the pages, and a checker that walks every reader through.

    python3 -I tools/lore_cyoa.py plan             # version 1: check the 50-page plan (the ```pages block of outline D)
    python3 -I tools/lore_cyoa.py v2               # version 2: roads, buckets, alignment by sampling (seconds) -> planning/report-v2.md
    python3 -I tools/lore_cyoa.py pages [--drafts] # the written pages (published, or the draft-3 files) against the tree (version 2)
    python3 -I tools/lore_cyoa.py edit insert --after 51 --choice "text" --title "Title" --plot "..."   # edit the tree, then sync
    python3 -I tools/lore_cyoa.py edit cull 135 --to 38 / edit status 52 draft / edit retarget 5 2 56 / edit flags
    python3 -I tools/lore_cyoa.py sync             # page files follow the tree (text kept, choices from the tree), flags raised
    python3 -I tools/lore_cyoa.py tree             # the whole framework (planning/tree.md) through tools/cyoa: roads, branches, the
                                                   # rubric, predicted shares; writes planning/book.json, analysis.json, tree.html, report.md

A page is a markdown file whose last section is "## Choices", one choice per line:
    - [15] Ride guard on the Heart's wagon down the long road {spear+1, defence+1}
    - [16] Keep the stores with Mara (needs ledger 1 or trade 1) {ledger+1}
An ending page has no choices. The plan line for a page is `page | title | kind | target text (needs ...) {effects}; ...`.

Needs:   `skill N` (at least N), `evil N` / `good N` / `law N` / `chaos N` (that far along the axis), `item:name`; joined with
         `and`, and alternatives with `or` (and binds tighter: "ledger 1 and coins 5 or forge 3").
Effects: `skill+N`, `skill-N`, `good+N`, `evil+N`, `law+N`, `chaos+N`, `item:name`.

The checker explores every reachable state (stats are capped, so it ends) and reports: pages nobody can reach, choices nobody can ever
take, readers who reach a knot with only an early ending open, endings nobody reaches, and pages that do not match the plan.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOOK = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer')
PLAN = os.path.join(BOOK, 'outline-drafts', 'outline-d-one-life-many-trades.md')
TREE = os.path.join(BOOK, 'planning', 'tree.md')
STATS = ['health', 'strength', 'dexterity', 'defence', 'intelligence', 'charisma']
SKILLS = ['spear', 'forge', 'ledger', 'trade', 'runes', 'grave', 'healing', 'stealth', 'speech']
OTHER = ['coins', 'works', 'horde']
START = dict({s: 1 for s in STATS}, **{s: 0 for s in SKILLS}, coins=1, works=0, horde=0, ge=0, lc=0)
CAP = 9
EARLY = {47, 48, 49, 50}          # endings that end a life early (50 A Quiet Life is always open at a knot)


def parse_choice(text):
    """'15 Ride guard ... (needs spear 1) {spear+1}' or '[15] Ride guard ...' -> dict(target, text, needs, effects)."""
    m = re.match(r'^\s*\[?(\d+)\]?\s+(.*)$', text.strip())
    target, rest = int(m.group(1)), m.group(2)
    effects = re.search(r'\{([^}]*)\}\s*$', rest)
    if effects:
        rest = rest[:effects.start()].strip()
    needs = re.search(r'\(needs ([^)]*)\)\s*$', rest)
    if needs:
        rest = rest[:needs.start()].strip()
    return dict(target=target, text=rest.strip().rstrip('.'), needs=needs.group(1).strip() if needs else '',
                effects=[e.strip() for e in effects.group(1).split(',') if e.strip()] if effects else [])


def parse_plan(path=PLAN):
    text = open(path, encoding='utf-8').read()
    block = re.search(r'```pages\n(.*?)```', text, re.S).group(1)
    pages = {}
    for line in block.strip().split('\n'):
        n, title, kind, choices = [s.strip() for s in line.split('|', 3)]
        pages[int(n)] = dict(n=int(n), title=title, kind=kind,
                             choices=[parse_choice(c) for c in choices.split(';') if c.strip()])
    return pages


def parse_page(path):
    """A written page -> dict(n, title, kind, body, choices). The body is everything before '## Choices'."""
    text = open(path, encoding='utf-8').read()
    head = text.split('\n')[0]
    m = re.match(r'#\s*Page (\d+):\s*(.+)$', head)
    body, _, ch = text.partition('\n## Choices')
    choices = [parse_choice(l[2:]) for l in ch.strip().split('\n') if l.startswith('- ')]
    title = m.group(2).strip() if m else head.lstrip('# ')
    kind = 'end' if not choices else ('knot' if title.startswith('Knot') else 'page')
    return dict(n=int(m.group(1)) if m else 0, title=title, kind=kind, body='\n'.join(body.split('\n')[1:]).strip(), choices=choices)


def needs_ok(state, needs):
    if not needs:
        return True
    for alt in re.split(r'\s+or\s+', needs):
        ok = True
        for part in re.split(r'\s+and\s+', alt):
            part = part.strip()
            if part.startswith('item:'):
                ok = ok and part[5:] in state['items']; continue
            name, _, num = part.partition(' ')
            num = int(num or 1)
            if name == 'good': ok = ok and state['ge'] >= num
            elif name == 'evil': ok = ok and state['ge'] <= -num
            elif name == 'law': ok = ok and state['lc'] >= num
            elif name == 'chaos': ok = ok and state['lc'] <= -num
            else: ok = ok and state.get(name, 0) >= num
        if ok:
            return True
    return False


def apply(state, effects):
    s = dict(state, items=set(state['items']))
    for e in effects:
        if e.startswith('item:'):
            s['items'].add(e[5:]); continue
        m = re.match(r'^([a-z]+)([+-])(\d+)$', e)
        if not m:
            continue                  # a tag such as "trap" (a setback that does not end the story) changes nothing
        name, sign, num = m.group(1), m.group(2), int(m.group(3))
        d = num if sign == '+' else -num
        if name == 'good': s['ge'] += d
        elif name == 'evil': s['ge'] -= d
        elif name == 'law': s['lc'] += d
        elif name == 'chaos': s['lc'] -= d
        else: s[name] = s.get(name, 0) + d
    for k in list(s):
        if k != 'items':
            s[k] = max(-CAP, min(CAP, s[k]))
    return s


def key(s):
    return tuple(sorted((k, v) for k, v in s.items() if k != 'items')) + (tuple(sorted(s['items'])),)


def explore(pages):
    """Every (page, state) a reader can reach from page 1. Returns reached pages, taken choices, and stuck knots."""
    start = dict(START, items=set())
    seen, todo = set(), [(1, start)]
    reached, taken, only_early = {}, set(), {}
    while todo:
        n, s = todo.pop()
        k = (n, key(s))
        if k in seen:
            continue
        seen.add(k)
        reached[n] = reached.get(n, 0) + 1
        open_choices = [(i, c) for i, c in enumerate(pages[n]['choices']) if needs_ok(s, c['needs'])]
        if pages[n]['kind'] == 'knot' and open_choices and all(c['target'] in EARLY for _, c in open_choices):
            only_early[n] = only_early.get(n, 0) + 1
        for i, c in open_choices:
            taken.add((n, i))
            if c['target'] in pages:
                todo.append((c['target'], apply(s, c['effects'])))
    return reached, taken, only_early


def check(pages, label):
    fail, warn = [], []
    for n, p in sorted(pages.items()):
        for c in p['choices']:
            if c['target'] not in pages:
                fail.append('page %d: a choice goes to page %d, which does not exist' % (n, c['target']))
        if p['kind'] != 'end' and len(p['choices']) < 2:
            fail.append('page %d: a decision page needs at least two choices' % n)
    if not 25 <= len(pages) <= 50:
        fail.append('%d pages (the book is 25 to 50)' % len(pages))
    reached, taken, only_early = explore(pages)
    for n in sorted(pages):
        if n not in reached:
            fail.append('page %d (%s): no reader can reach it' % (n, pages[n]['title']))
        for i, c in enumerate(pages[n]['choices']):
            if n in reached and (n, i) not in taken:
                fail.append('page %d: no reader can ever take "%s" (needs %s)' % (n, c['text'], c['needs']))
    for n, cnt in sorted(only_early.items()):
        warn.append('page %d (%s): %d reader states arrive with only an early ending open' % (n, pages[n]['title'], cnt))
    endings = [n for n, p in pages.items() if p['kind'] == 'end']
    print('%s: %d pages, %d decision pages, %d endings, %d reader states explored' % (label, len(pages), len(pages) - len(endings), len(endings), sum(reached.values())))
    return fail, warn, reached


def written_pages(drafts=False):
    out = {}
    if drafts:
        d = os.path.join(BOOK, 'drafts')
        files = [os.path.join(d, f) for f in os.listdir(d) if re.match(r'chapter-\d+-draft-3\.md$', f)] if os.path.isdir(d) else []
    else:
        d = os.path.join(BOOK, 'published', 'current')
        files = [os.path.join(d, f) for f in os.listdir(d) if re.match(r'chapter-\d+\.md$', f)] if os.path.isdir(d) else []
    for f in files:
        p = parse_page(f)
        out[p['n']] = p
    return out


def compare(plan, pages):
    """The written pages must have the plan's pages, titles, targets, needs and effects."""
    fail = []
    for n, p in sorted(plan.items()):
        w = pages.get(n)
        if not w:
            fail.append('page %d (%s) is in the plan but not written' % (n, p['title'])); continue
        if w['title'] != p['title']:
            fail.append('page %d: title "%s", the plan says "%s"' % (n, w['title'], p['title']))
        pa = [(c['target'], c['needs'], tuple(c['effects'])) for c in p['choices']]
        wa = [(c['target'], c['needs'], tuple(c['effects'])) for c in w['choices']]
        if pa != wa:
            fail.append('page %d: choices differ from the plan (plan %s; page %s)' % (n, pa, wa))
        if p['kind'] != 'end' and not w['body']:
            fail.append('page %d: no text' % n)
    return fail


# ---- the framework (version 2): planning/tree.md, through the portable tools in tools/cyoa/ -------------------------
CONFIG = os.path.join(BOOK, 'planning', 'cyoa_config.json')
OUTDIR = os.path.join(BOOK, 'planning')


def tree_pages():
    # the pages of planning/tree.md (kind, status, plot, choices), through tools/cyoa
    sys.path.insert(0, os.path.join(HERE, 'cyoa'))
    import cyoa_lib as L
    return L.load(TREE, CONFIG)['pages']


BLANK_TEXT = 'This page is not written yet. The road goes on here, later.'


def page_text(n, p, body):
    lines = ['# Page %d: %s' % (n, p['title']), '', body, '']
    if p['choices']:
        lines += ['## Choices', ''] + ['- [%d] %s%s%s' % (c['target'], c['text'], ' (needs %s)' % c['needs'] if c['needs'] else '',
                                                    ' {%s}' % ', '.join(c['effects']) if c['effects'] else '') for c in p['choices']] + ['']
    return '\n'.join(lines)


def sync():
    """Bring the page files (drafts/chapter-NN-draft-3.md) in line with planning/tree.md: titles and choice lines from the tree,
    text kept; a new page starts from its plot (or the blank text); a page no longer in the tree is removed. Records creative flags
    (planning/flags.json) for pages whose choices changed under written text. Then publish with lore.py publish 4 "note"."""
    sys.path.insert(0, os.path.join(HERE, 'cyoa'))
    import cyoa_lib as L
    tree = L.load(TREE, CONFIG)
    d = os.path.join(BOOK, 'drafts')
    flags, made, changed, removed = [], 0, 0, 0
    for n, p in sorted(tree['pages'].items()):
        path = os.path.join(d, 'chapter-%02d-draft-3.md' % n)
        if os.path.exists(path):
            old = parse_page(path)
            body = old['body'] if p['status'] != 'blank' else BLANK_TEXT
            was = [(c['target'], c['text']) for c in old['choices']]
            now = [(c['target'], c['text']) for c in p['choices']]
            if was != now and L.status_rank(p['status']) >= L.status_rank('outline'):
                flags.append(L.flag(n, 'text', 'choices changed in the tree: check the page leads into them (%s)' % '; '.join(t for _, t in now)))
        else:
            body = BLANK_TEXT if p['status'] == 'blank' else (p['plot'] or BLANK_TEXT)
            made += 1
            if p['status'] != 'blank':
                flags.append(L.flag(n, 'write', 'new page "%s": its text is only the plot so far' % p['title']))
        new = page_text(n, p, body)
        if not os.path.exists(path) or open(path, encoding='utf-8').read() != new:
            open(path, 'w', encoding='utf-8').write(new); changed += 1
    for f in sorted(os.listdir(d)):
        m = re.match(r'chapter-(\d+)-draft-[13]\.md$', f)
        if m and int(m.group(1)) not in tree['pages']:
            os.remove(os.path.join(d, f)); removed += 1
            if f.endswith('draft-3.md'):
                flags.append(L.flag(int(m.group(1)), 'check', 'page removed from the tree; its files are gone (the published archive keeps them)'))
    all_flags = L.save_flags(TREE, L.load_flags(TREE) + flags)
    print('sync: %d pages; %d files written (%d new), %d removed; %d new flags, %d open in all (planning/flags.json)'
          % (len(tree['pages']), changed, made, removed, len(flags), sum(not f['done'] for f in all_flags)))
    return flags


def tree_build():
    """Audit the tree and write planning/book.json, analysis.json, tree.html and report.md (tools/cyoa/cyoa.py build)."""
    sys.path.insert(0, os.path.join(HERE, 'cyoa'))
    import cyoa
    return cyoa.build(TREE, CONFIG, OUTDIR)


def main():
    args = sys.argv[1:] or ['plan']
    if args[0] == 'sync':
        sync(); sys.exit(0)
    if args[0] == 'edit':           # any tools/cyoa edit on book 4's tree, then sync the pages
        sys.path.insert(0, os.path.join(HERE, 'cyoa'))
        import cyoa
        sys.argv = ['cyoa.py', args[1], TREE] + args[2:] + ['--config', CONFIG]
        rc = cyoa.main()
        if rc == 0 and args[1] in ('insert', 'retarget', 'cull', 'status'):
            sync()
        sys.exit(rc or 0)
    if args[0] == 'v2':             # version 2: roads, alignment and ending buckets by sampling readers (seconds): planning/report-v2.md
        sys.path.insert(0, os.path.join(HERE, 'cyoa'))
        import cyoa_v2
        sys.exit(cyoa_v2.main(TREE, CONFIG, 20000, os.path.join(OUTDIR, 'report-v2.md')))
    if args[0] == 'tree':
        sys.path.insert(0, os.path.join(HERE, 'cyoa'))
        import cyoa
        _, a = tree_build()
        cyoa.print_audit(a)
        print('wrote planning/book.json, analysis.json, tree.html, report.md')
        sys.exit(1 if a['fail'] else 0)
    if args[0] == 'pages':          # the written pages (published, or the draft-3 files) against the tree, as readers walk them
        sys.path.insert(0, os.path.join(HERE, 'cyoa'))
        import cyoa_lib as L
        tree = L.load(TREE, CONFIG)
        pages = written_pages('--drafts' in args)
        fail = []
        for n, p in sorted(tree['pages'].items()):
            w = pages.get(n)
            if not w:
                fail.append('page %d (%s) is in the tree but not written' % (n, p['title'])); continue
            if w['title'] != p['title']:
                fail.append('page %d: title "%s", the tree says "%s"' % (n, w['title'], p['title']))
            ta = [(c['target'], c['needs'], tuple(c['effects'])) for c in p['choices']]
            wa = [(c['target'], c['needs'], tuple(c['effects'])) for c in w['choices']]
            if ta != wa:
                fail.append('page %d: choices differ from the tree (tree %s; page %s)' % (n, ta, wa))
            if not w['body']:
                fail.append('page %d: no text' % n)
        for n in sorted(set(pages) - set(tree['pages'])):
            fail.append('page %d is written but not in the tree' % n)
        warn = []
        if not fail:
            book = dict(tree, pages={n: dict(tree['pages'][n], choices=pages[n]['choices']) for n in tree['pages']})
            a = L.audit(book)
            fail += a['fail']; warn += [w for w in a['warn'] if 'knot' in w or 'back in time' in w]
            print('pages: %d pages (%d written in full, %d short drafts of stubs); %s' % (len(pages), sum(p['status'] == 'written' for p in tree['pages'].values()),
                  sum(p['status'] != 'written' for p in tree['pages'].values()), a['info'][3]))
        for m in fail: print('FAIL', m)
        for m in warn: print('warn', m)
        print('cyoa check: %d failed, %d warnings' % (len(fail), len(warn)))
        sys.exit(1 if fail else 0)
    plan = parse_plan()             # version 1: the 50-page plan in outline D (kept for its history)
    fail, warn, _ = check(plan, 'plan')
    for m in fail:
        print('FAIL', m)
    for m in warn:
        print('warn', m)
    print('cyoa check: %d failed, %d warnings' % (len(fail), len(warn)))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
