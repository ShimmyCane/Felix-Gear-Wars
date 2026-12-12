#!/usr/bin/env python3
"""Book 4's ten major roads as one schematic: planning/schematics/book-4-roads.svg (parchment style, like the others).

    python3 -I tools/make_roads_schematic.py

Reads planning/tree.md and planning/story-meta.json (road, bucket, arc, side branch of each page); no walk, so it runs in a second.
Lanes are the ten roads (green good, blue neutral, red evil, purple the dancer); columns are the four acts with the small knots and the
four big knots between them; the right edge counts each road's endings by bucket (A happy, B somewhat happy, C serious, D special)
and marks the redemption and softening arcs. Side branches are dashed boxes under the act they hover over.
"""
import heapq, json, os, sys
from collections import defaultdict, Counter
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'cyoa'))
import cyoa_lib as L

ROOT = os.path.dirname(HERE)
PLAN = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer', 'planning')
OUT = os.path.join(ROOT, 'planning', 'schematics', 'book-4-roads.svg')
BIG = [11, 22, 31, 38]
SMALL = [209, 210, 211, 212]
ROADS = [('warden', 'The Warden', 'Attacker', 'Good'), ('voice', 'The Voice', 'Charisma', 'Good'), ('sage', 'The Sage-Healer', 'Wisdom', 'Good'),
         ('counting', 'The Counting House', 'Financier', 'Neutral'), ('maker', 'The Master Maker', 'Craftsman', 'Neutral'),
         ('rune', 'The Rune-Reader', 'Spellcaster', 'Neutral'), ('broker', 'The Shadow Broker', 'Financier', 'Evil'),
         ('grave', 'The Grave Lord', 'Spellcaster', 'Evil'), ('captain', 'The Iron Captain', 'Attacker', 'Evil'),
         ('goBetween', 'The Go-Between', 'Charisma', 'Dancer')]
FILL = {'Good': '#cfe5c4', 'Neutral': '#cfdcee', 'Evil': '#efc3bd', 'Dancer': '#dcc8ec'}
BUCKET = {'A': '#9fd19a', 'B': '#e8d27a', 'C': '#e39a95', 'D': '#c9a6e0'}
INK = '#2b1a12'


def stages(P):
    """How many big knots a page is after, on its longest road from the start (0 = Act 1 ... 4 = after the last knot)."""
    start = [n for n, p in P.items() if p['kind'] == 'start'][0]
    memo, order, seen = {}, [], set()

    def visit(n):                                 # depth-first, post-order: the reverse is a topological order of the (acyclic) tree
        seen.add(n)
        for c in P[n]['choices']:
            if c['target'] not in seen: visit(c['target'])
        order.append(n)
    sys.setrecursionlimit(10000); visit(start)
    dist = {start: 0}
    for n in reversed(order):
        for c in P[n]['choices']:
            nd = dist.get(n, 0) + (1 if n in BIG else 0)
            if nd > dist.get(c['target'], -1): dist[c['target']] = nd
    return dist


def main():
    book = L.load(os.path.join(PLAN, 'tree.md'), os.path.join(PLAN, 'cyoa_config.json')); P = book['pages']
    M = json.load(open(os.path.join(PLAN, 'story-meta.json'), encoding='utf-8'))['pages']
    st = stages(P)
    lane_w, act_w, knot_w, end_w = 190, 330, 52, 330
    # columns: lane label | act1 | small209 | K11 | act2 | 210 | K22 | act3 | 211 | K31 | act4 | 212 | K38 | endings
    xs = {}; x = lane_w + 20
    for a in range(4):
        xs[('act', a)] = x; x += act_w
        xs[('small', a)] = x; x += knot_w
        xs[('big', a)] = x; x += knot_w
    xs['end'] = x + 10
    W = xs['end'] + end_w + 20
    lane_h, top = 156, 110
    H = top + lane_h * len(ROADS) + 130
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Georgia, serif">' % (W, H, W, H),
           '<rect width="%d" height="%d" fill="#f4e7c4"/>' % (W, H),
           '<text x="30" y="40" font-size="26" font-weight="700" fill="%s">Book 4: the ten major roads (version 12)</text>' % INK,
           '<text x="30" y="66" font-size="14" font-style="italic" fill="%s">Three good, three neutral, three evil, one dancer. Left to right: Act 1 to Act 4, a small knot and a big knot between acts, then the endings. Dashed boxes are side branches.</text>' % INK]
    # act headings and knots
    for a, nm in enumerate(['Act 1: the meadow (Campaign 1)', 'Act 2: the long road (Campaign 2)', 'Act 3: the gate war (Campaign 3)', 'Act 4: the valley (Campaign 4)']):
        out.append('<text x="%d" y="96" font-size="15" font-weight="700" fill="#b3261e">%s</text>' % (xs[('act', a)], nm))
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="#f6dc94" stroke="%s" stroke-width="1.5"/>' % (xs[('small', a)] + 6, top, knot_w - 12, lane_h * len(ROADS), INK))
        out.append('<text transform="translate(%d,%d) rotate(-90)" font-size="13" fill="%s">small knot %d</text>' % (xs[('small', a)] + 30, top + lane_h * len(ROADS) / 2 + 40, INK, SMALL[a]))
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="#f0c85a" stroke="%s" stroke-width="2.5"/>' % (xs[('big', a)] + 6, top, knot_w - 12, lane_h * len(ROADS), INK))
        out.append('<text transform="translate(%d,%d) rotate(-90)" font-size="14" font-weight="700" fill="%s">knot %d</text>' % (xs[('big', a)] + 30, top + lane_h * len(ROADS) / 2 + 30, INK, BIG[a]))
    out.append('<text x="%d" y="96" font-size="15" font-weight="700" fill="#b3261e">Endings by bucket</text>' % xs['end'])
    bypath = defaultdict(lambda: defaultdict(list)); ends = defaultdict(Counter); arcs = defaultdict(Counter)
    for k, m in M.items():
        n = int(k)
        if n not in P or 'road' not in m: continue
        p = P[n]
        if p['kind'].startswith('end') or m.get('bucket') and not p['choices']:
            ends[m['road']][m.get('bucket', '?')] += 1
            if m.get('arc'): arcs[m['road']][m['arc']] += 1
        elif n not in SMALL + BIG and p['kind'] != 'start':
            a = min(3, st.get(n, 0)); bypath[m['road']][(a, bool(m.get('branch')))].append(n)
    for i, (key, name, dim, al) in enumerate(ROADS):
        y = top + i * lane_h
        out.append('<rect x="20" y="%d" width="%d" height="%d" rx="10" fill="%s" opacity="0.55" stroke="%s" stroke-width="1"/>' % (y + 4, W - 40, lane_h - 8, FILL[al], INK))
        out.append('<text x="34" y="%d" font-size="17" font-weight="700" fill="%s">%s</text>' % (y + 34, INK, escape(name)))
        out.append('<text x="34" y="%d" font-size="13" fill="%s">%s · %s</text>' % (y + 54, INK, dim, 'Dancer: good 3 + evil 3' if al == 'Dancer' else al))
        for a in range(4):
            cx = xs[('act', a)]
            main_ids = sorted(bypath[key].get((a, False), [])); br = sorted(bypath[key].get((a, True), []))
            lines = ['%d %s' % (n, P[n]['title']) for n in main_ids]
            shown = lines[:6] or ['(no pages tagged on this road in this act yet)']
            out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="#fbf3dc" stroke="%s" stroke-width="1"/>' % (cx + 4, y + 10, act_w - 14, lane_h - 54 if br else lane_h - 20, INK))
            for j, t in enumerate(shown):
                out.append('<text x="%d" y="%d" font-size="10.5" fill="%s">%s</text>' % (cx + 10, y + 26 + j * 14, INK, escape(t[:46])))
            if len(lines) > 6:
                out.append('<text x="%d" y="%d" font-size="10.5" font-style="italic" fill="%s">+ %d more pages</text>' % (cx + 10, y + 26 + 6 * 14, INK, len(lines) - 6))
            if br:
                tt = '%d to %d: %s ...' % (br[0], br[-1], P[br[0]]['title'][:26])
                out.append('<rect x="%d" y="%d" width="%d" height="38" rx="6" fill="#fff7e0" stroke="%s" stroke-width="1.2" stroke-dasharray="5 3"/>' % (cx + 4, y + lane_h - 42, act_w - 14, INK))
                out.append('<text x="%d" y="%d" font-size="10" font-weight="700" fill="%s">side branch (%d pages)</text>' % (cx + 10, y + lane_h - 28, INK, len(br)))
                out.append('<text x="%d" y="%d" font-size="10" fill="%s">%s</text>' % (cx + 10, y + lane_h - 15, INK, escape(tt)))
        # endings chips
        ex = xs['end']; c = ends[key]
        for j, b in enumerate('ABCD'):
            bx = ex + j * 78
            out.append('<rect x="%d" y="%d" width="70" height="52" rx="8" fill="%s" stroke="%s" stroke-width="1.2"/>' % (bx, y + 18, BUCKET[b], INK))
            out.append('<text x="%d" y="%d" font-size="22" font-weight="700" text-anchor="middle" fill="%s">%d</text>' % (bx + 35, y + 46, INK, c[b]))
            out.append('<text x="%d" y="%d" font-size="11" text-anchor="middle" fill="%s">%s</text>' % (bx + 35, y + 62, INK, b))
        ar = arcs[key]
        notes = []
        if ar.get('redemption'): notes.append('%d redemption endings' % ar['redemption'])
        if ar.get('soft'): notes.append('%d softened endings' % ar['soft'])
        out.append('<text x="%d" y="%d" font-size="12" fill="%s">%d endings in all</text>' % (ex, y + 94, INK, sum(c.values())))
        for j, t in enumerate(notes):
            out.append('<text x="%d" y="%d" font-size="12" font-style="italic" fill="#7a2a1a">%s</text>' % (ex, y + 112 + j * 16, t))
    # legend and footer
    ly = top + lane_h * len(ROADS) + 24
    out.append('<text x="30" y="%d" font-size="13" font-weight="700" fill="%s">How to read it</text>' % (ly, INK))
    out.append('<text x="30" y="%d" font-size="12" fill="%s">Each lane is a road a reader can walk; the cream box lists its main pages in that act (page number and title). Gold bars are the small knots (a supper, a fire, a table, the lanterns) and the four big knots.</text>' % (ly + 20, INK))
    out.append('<text x="30" y="%d" font-size="12" fill="%s">Endings: A happy and young; B somewhat happy (suboptimal, and the redeemed with a small scar); C a serious problem; D special (hero, a twist, a hook). Redemption and softening are the author\'s arcs for the evil roads and the warriors.</text>' % (ly + 38, INK))
    tot = sum(sum(c.values()) for c in ends.values())
    out.append('<text x="30" y="%d" font-size="11" font-style="italic" fill="%s">Made by tools/make_roads_schematic.py from lore/books/book-4-the-newcomer/planning/tree.md and story-meta.json. %d pages in the tree, %d tagged endings.</text>' % (ly + 70, INK, len(P), tot))
    out.append('</svg>')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write('\n'.join(out))
    print('wrote', os.path.relpath(OUT, ROOT), '%dx%d' % (W, H), len(P), 'pages')


main()
