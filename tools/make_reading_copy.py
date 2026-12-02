#!/usr/bin/env python3
"""A reading copy of Book 4: every published page in one HTML file, with the choices as links, so the book can be read without clicking through the Lore page.

    python3 -I tools/make_reading_copy.py        # writes lore/books/book-4-the-newcomer/reading-copy/book-4-reading-copy.html

Pages are read from published/current (what the Lore page shows); needs, roads, endings and arcs come from planning/tree.md and story-meta.json.
Contents by road, then the pages in number order. Works from file:// and prints well.
"""
import json, os, re, sys
from collections import defaultdict
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'cyoa'))
import cyoa_lib as L

ROOT = os.path.dirname(HERE)
B4 = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer')
PLAN = os.path.join(B4, 'planning')
ROADS = [('warden', 'The Warden', 'Attacker, good'), ('voice', 'The Voice', 'Charisma, good'), ('sage', 'The Sage-Healer', 'Wisdom, good'),
         ('counting', 'The Counting House', 'Financier, neutral'), ('maker', 'The Master Maker', 'Craftsman, neutral'),
         ('rune', 'The Rune-Reader', 'Spellcaster, neutral'), ('broker', 'The Shadow Broker', 'Financier, evil'),
         ('grave', 'The Grave Lord', 'Spellcaster, evil'), ('captain', 'The Iron Captain', 'Attacker, evil'),
         ('goBetween', 'The Go-Between', 'Charisma, the dancer')]
BNAME = {'A': 'a happy ending', 'B': 'a somewhat happy ending', 'C': 'a serious ending', 'D': 'a special ending'}


def inline(t):
    t = escape(t)
    return re.sub(r'\*([^*\n]+)\*', r'<em>\1</em>', t)


def read_page(n):
    p = os.path.join(B4, 'published', 'current', 'chapter-%02d.md' % n)
    text = open(p, encoding='utf-8').read().split('\n## Choices')[0].split('\n')[1:]
    paras = [b.strip() for b in re.split(r'\n\s*\n', '\n'.join(text)) if b.strip()]
    return paras


def main():
    book = L.load(os.path.join(PLAN, 'tree.md'), os.path.join(PLAN, 'cyoa_config.json')); P = book['pages']
    M = json.load(open(os.path.join(PLAN, 'story-meta.json'), encoding='utf-8'))['pages']
    frm = defaultdict(list)
    for n, p in P.items():
        for c in p['choices']:
            frm[c['target']].append(n)
    roads = defaultdict(list)
    for n in sorted(P):
        r = M.get(str(n), {}).get('road')
        roads[r or 'shared'].append(n)
    h = ['<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>Book 4: The Newcomer, reading copy</title><style>',
         'body{font:17px/1.55 Georgia,serif;background:#f6ecd0;color:#2b1a12;margin:0}main{max-width:760px;margin:0 auto;padding:18px 18px 80px}',
         'h1{font-size:30px}h2{font-size:22px;margin:0 0 4px}.page{background:#fbf5e1;border:2px solid #2b1a12;border-radius:14px;padding:14px 18px;margin:22px 0}',
         '.meta{font-size:13px;opacity:.75;margin:0 0 10px}.stub{display:inline-block;background:#f0d488;border-radius:8px;padding:0 8px;font-size:12px;margin-left:6px}',
         '.choices{margin:12px 0 0;padding:0;list-style:none}.choices li{margin:6px 0}.choices a{color:#8a2a14;font-weight:700;text-decoration:none}.needs{font-size:13px;opacity:.7}',
         '.end{font-weight:700;margin-top:10px}.toc li{margin:2px 0}.toc{columns:2}nav{background:#fff7e0;border:2px solid #2b1a12;border-radius:12px;padding:10px 16px;margin:14px 0}',
         '.from{font-size:13px;opacity:.7;margin-top:8px}@media print{.page{break-inside:avoid}}@media(max-width:600px){.toc{columns:1}}',
         '</style></head><body><main>',
         '<h1>Book 4: The Newcomer</h1><p>A choose-your-own-adventure in the world of the Heart. This is a reading copy: every page in number order, with the choices as links. Start at <a href="#p1">page 1</a>. In the game, a choice that needs something you have not got is hidden; here it is shown with what it needs.</p>',
         '<p><em>%d pages. Pages marked "stub" are short sketches.</em></p>' % len(P)]
    h.append('<nav><b>Contents by road</b><ul class="toc">')
    for key, name, dim in ROADS:
        ns = roads.get(key, [])
        if ns:
            h.append('<li><b>%s</b> (%s): %s</li>' % (escape(name), escape(dim), ', '.join('<a href="#p%d">%d</a>' % (n, n) for n in ns[:40]) + (' …' if len(ns) > 40 else '')))
    sh = roads.get('shared', [])
    h.append('<li><b>Shared pages</b> (the start, knots and small knots): %s</li></ul></nav>' % ', '.join('<a href="#p%d">%d</a>' % (n, n) for n in sh[:30]))
    for n in sorted(P):
        p = P[n]; m = M.get(str(n), {})
        try:
            paras = read_page(n)
        except OSError:
            paras = [p['plot']]
        stub = p['status'] in ('sketch', 'blank')
        road = m.get('road'); rn = {k: nm for k, nm, d in ROADS}.get(road, '')
        bits = []
        if p['kind'] == 'knot': bits.append('a big knot')
        elif n in (209, 210, 211, 212): bits.append('a small knot')
        if rn: bits.append(rn)
        if m.get('bucket') and p['kind'].startswith('end'): bits.append(BNAME.get(m['bucket'], ''))
        if m.get('arc'): bits.append('redemption' if m['arc'] == 'redemption' else 'a softer turn')
        if m.get('branch'): bits.append('a side branch')
        h.append('<section class="page" id="p%d"><h2>Page %d: %s%s</h2>' % (n, n, escape(p['title']), '<span class="stub">stub</span>' if stub else ''))
        if bits: h.append('<p class="meta">%s</p>' % escape(' · '.join(b for b in bits if b)))
        for t in paras:
            h.append('<p>%s</p>' % inline(t))
        if p['choices']:
            h.append('<ul class="choices">')
            for c in p['choices']:
                nd = ' <span class="needs">(needs %s)</span>' % escape(c['needs']) if c['needs'] else ''
                h.append('<li>→ <a href="#p%d">Page %d</a>: %s%s</li>' % (c['target'], c['target'], inline(c['text']), nd))
            h.append('</ul>')
        else:
            h.append('<p class="end">The end. (In the game you can go back to the last knot, or start a new life.)</p>')
        if frm.get(n):
            h.append('<p class="from">Reached from: %s</p>' % ', '.join('<a href="#p%d">%d</a>' % (q, q) for q in sorted(set(frm[n]))[:14]))
        h.append('</section>')
    h.append('</main></body></html>')
    out = os.path.join(B4, 'reading-copy', 'book-4-reading-copy.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write('\n'.join(h))
    print('wrote', os.path.relpath(out, ROOT), '%d pages, %.0f KB' % (len(P), os.path.getsize(out) / 1024))


main()
