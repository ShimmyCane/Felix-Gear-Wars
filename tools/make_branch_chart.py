#!/usr/bin/env python3
"""Book 4: how branches work, and where storylines could meet for a while (minor knots).

    python3 -I tools/make_branch_chart.py        # writes planning/schematics/book-4-branches.svg and lore/books/book-4-the-newcomer/planning/branch-chart.md

Top: the ten roads as lanes across the four acts. Dashed arcs are the side branches that hover over a page and rejoin (built from planning/tree.md
and story-meta.json). Capsules joining several lanes are the PROPOSED minor knots: a short shared stretch (two or three pages) where roads that
do not meet today walk together before they part. Bottom: how often roads cross in the tree today, and how the proposed minor knots would add to it.
"""
import heapq, json, os, sys
from collections import Counter, defaultdict
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'cyoa'))
import cyoa_lib as L

ROOT = os.path.dirname(HERE)
PLAN = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer', 'planning')
BIG = [11, 22, 31, 38]
SMALL = [209, 210, 211, 212]
ROADS = [('warden', 'Warden', 'Good'), ('voice', 'Voice', 'Good'), ('sage', 'Sage-Healer', 'Good'), ('counting', 'Counting House', 'Neutral'),
         ('maker', 'Maker', 'Neutral'), ('rune', 'Rune-Reader', 'Neutral'), ('broker', 'Broker', 'Evil'), ('grave', 'Grave Lord', 'Evil'),
         ('captain', 'Iron Captain', 'Evil'), ('goBetween', 'Go-Between', 'Dancer')]
FILL = {'Good': '#cfe5c4', 'Neutral': '#cfdcee', 'Evil': '#efc3bd', 'Dancer': '#dcc8ec'}
IDX = {r[0]: i for i, r in enumerate(ROADS)}
INK = '#2b1a12'

# Proposed minor knots: (name, act 0-3, position in the act 0-1, roads that meet, where it sits, what they share, how they part)
MINOR = [
 ('The Bell Rope Night', 0, .30, ['warden', 'sage', 'voice'], 'after The First Wave (5), before 209',
  'Everyone is on the hill when the bell will not stop: spears to the wall, bandages to Ivo, news to the square.', 'the wall, the wounded, the crowd'),
 ('Linnet\'s Oven', 0, .62, ['counting', 'broker', 'voice', 'sage'], 'after Bartle\'s Book (60) and The Inn\'s Back Door (61)',
  'The bakery after the wave: who pays for the flour, who is owed, who just wants bread.', 'honest sacks, back door, a warm word, a sore hand'),
 ('The Hill and the Field', 0, .88, ['rune', 'grave', 'maker'], 'between Under the Hill (64), Crow\'s Shovel (57) and The Pegboard (7)',
  'The three odd corners of the meadow share one evening: the old tower, the grave field, the pegboard; Oda, Crow and Cogsworth\'s notes.', 'the book, the shovel, the gear'),
 ('The Ford Crossing', 1, .22, ['warden', 'captain', 'goBetween', 'sage'], 'around The Ford (15) and The Ferry Rope (544)',
  'One bank, four ways to stand on it: hold, raid, bargain, carry the wounded across.', 'hold, raid, bargain, heal'),
 ('Brassback\'s Table', 1, .50, ['broker', 'counting', 'goBetween', 'captain'], 'after The Baron\'s Brass (110) and Brassback\'s Dinner (320)',
  'The Baron\'s long supper: clerk, smuggler, envoy and raiding captain at one table, each with something to sell.', 'books, brass, the truce, the raid'),
 ('The Fever Wagons', 1, .72, ['sage', 'rune', 'goBetween', 'grave'], 'around The Fever Camp (102)',
  'Fever on the road: the healer boils the water, the rune-reader tries a cure, the envoy crosses to the Horde camp, the grave-keeper digs.', 'water, rune, bridge, spade'),
 ('The Forge Opens', 1, .92, ['maker', 'warden', 'voice', 'rune'], 'around The Forge on the Hill (93) and The Apprentice (95)',
  'The Keep\'s first forge lights: a smith, a guard, a teacher and a wizard each need something made.', 'crossbows, a whistle, a rune plate, a gear'),
 ('The Night Before the Gate', 2, .20, ['warden', 'captain', 'voice', 'grave'], 'before The Last Hill (116)',
  'The fire the night before the Rust Gate: the squad, the mercenaries, the trainers and the one with the lantern, all awake.', 'the line, the pay, a song, the dead'),
 ('The Quartermaster\'s Tent', 2, .50, ['counting', 'broker', 'sage', 'maker'], 'after The Army\'s Ledger (117) and The Foundry Fire (195)',
  'Wagons, boots, bandages and brass: the army\'s supplies pass through one tent, and every road has a hand in it.', 'the count, the skim, the cure, the cart'),
 ('The Mist Field', 2, .82, ['rune', 'grave', 'captain', 'goBetween'], 'around The Mist Sortie (168)',
  'The field where the Horde steps out of the air: runes to read, bones underfoot, a marsh road to hold, a stranger to talk to.', 'the rune, the dead, the road, the word'),
 ('The Council Hall', 3, .25, ['goBetween', 'counting', 'voice', 'broker'], 'around The Vote (149) and The Council\'s Debt (187)',
  'The council meets: a seat for the Horde, a loan on the table, a speech to make, a purse in a drawer.', 'the vote, the loan, the speech, the purse'),
 ('The Hospital Garden', 3, .55, ['sage', 'grave', 'voice', 'rune'], 'around The Hospital (35) and The Dark Court (34)',
  'A walled garden with a lantern in it: the healer\'s herbs, the grave-keeper\'s roses, a class on the lawn, a tower window.', 'herbs, roses, lessons, light'),
 ('The Brass Works Floor', 3, .85, ['maker', 'counting', 'broker', 'warden'], 'around The Brass Works (33) and The Ladle (137)',
  'The works at midday: pourers, a ledger, a hidden share and a guard at the gate.', 'the ladle, the wage, the share, the gate'),
]


def stages(P):
    start = [n for n, p in P.items() if p['kind'] == 'start'][0]
    order, seen = [], set()

    def visit(n):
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
    road = lambda n: M.get(str(n), {}).get('road')
    st = stages(P)
    cross = Counter()
    skip = set(BIG + SMALL + [1])
    for n, p in P.items():
        if p['kind'].startswith('end') or n in skip: continue
        for c in p['choices']:
            a, b = road(n), road(c['target'])
            if a and b and a != b and c['target'] not in skip: cross[(a, b)] += 1
    # branches
    branches = defaultdict(list)
    for k, m in M.items():
        if m.get('branch') and int(k) in P: branches[m['branch']].append(int(k))
    # chart geometry
    lane_h, lx, act_w, top = 58, 150, 400, 120
    W = lx + 4 * act_w + 60
    mat_top = top + lane_h * 10 + 120
    cell = 66
    H = mat_top + cell * 8 + 120
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Georgia, serif">' % (W, H, W, H),
         '<rect width="%d" height="%d" fill="#f4e7c4"/>' % (W, H),
         '<text x="30" y="40" font-size="26" font-weight="700" fill="%s">Book 4: how branches work, and where storylines could meet</text>' % INK,
         '<text x="30" y="66" font-size="14" font-style="italic" fill="%s">Ten roads as lanes, left to right through four acts. Dashed arcs: side branches (hover over a page, then rejoin). Gold capsules: PROPOSED minor knots, a short shared stretch where roads that rarely meet walk together.</text>' % INK]
    for a, nm in enumerate(['Act 1', 'Act 2', 'Act 3', 'Act 4']):
        x = lx + a * act_w
        o.append('<text x="%d" y="100" font-size="15" font-weight="700" fill="#b3261e">%s</text>' % (x + 8, nm))
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2" opacity=".55"/>' % (x + act_w, top - 8, x + act_w, top + lane_h * 10, '#b8860b'))
        o.append('<text x="%d" y="%d" font-size="11" fill="#7a5a00" text-anchor="middle">knot %d</text>' % (x + act_w, top + lane_h * 10 + 14, BIG[a]))
    for i, (key, nm, al) in enumerate(ROADS):
        y = top + i * lane_h
        o.append('<rect x="20" y="%d" width="%d" height="%d" rx="8" fill="%s" opacity=".6"/>' % (y + 3, W - 40, lane_h - 6, FILL[al]))
        o.append('<text x="30" y="%d" font-size="14" font-weight="700" fill="%s">%s</text>' % (y + lane_h / 2 + 5, INK, nm))
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2" opacity=".5"/>' % (lx, y + lane_h / 2, lx + 4 * act_w, y + lane_h / 2, INK))
    # side branches: an arc above the lane at the hover page
    seen_pos = defaultdict(int)
    for key, ids in sorted(branches.items()):
        r = road(ids[0]); i = IDX[r]
        hover = [n for n, p in P.items() for c in p['choices'] if c['target'] == min(ids) and n not in ids]
        a = min(3, st.get(hover[0], 1)) if hover else 1
        k = seen_pos[(r, a)]; seen_pos[(r, a)] += 1
        x0 = lx + a * act_w + 60 + k * 180; y = top + i * lane_h + lane_h / 2
        o.append('<path d="M%d,%d C%d,%d %d,%d %d,%d" fill="none" stroke="#5a4a3d" stroke-width="2" stroke-dasharray="6 4"/>' % (x0, y, x0 + 10, y + 20, x0 + 90, y + 20, x0 + 100, y))
        o.append('<text x="%d" y="%d" font-size="9.5" text-anchor="middle" fill="%s">%s</text>' % (x0 + 50, y + 26, INK, escape(P[min(ids)]['title'][:22])))
    # minor knots: capsule over the lanes they join, dots on the lanes
    after = Counter()
    for n, a, t, rs, where, what, parts in MINOR:
        x = lx + a * act_w + 40 + t * (act_w - 80)
        ys = [top + IDX[r] * lane_h + lane_h / 2 for r in rs]
        o.append('<rect x="%d" y="%d" width="16" height="%d" rx="8" fill="#f0c85a" stroke="%s" stroke-width="1.6" stroke-dasharray="4 3"/>' % (x - 8, min(ys) - 14, max(ys) - min(ys) + 28, INK))
        for yy in ys: o.append('<circle cx="%d" cy="%d" r="7" fill="#b3261e" stroke="%s" stroke-width="1.2"/>' % (x, yy, INK))
        o.append('<text x="%d" y="%d" font-size="10.5" font-weight="700" fill="%s">%s</text>' % (x + 14, min(ys) - 4, INK, escape(n)))
        for i1 in range(len(rs)):
            for i2 in range(len(rs)):
                if i1 != i2: after[(rs[i1], rs[i2])] += 1
    # crossing matrix
    o.append('<text x="30" y="%d" font-size="19" font-weight="700" fill="%s">How often the roads cross today (and what the proposed minor knots add)</text>' % (mat_top - 34, INK))
    o.append('<text x="30" y="%d" font-size="12" font-style="italic" fill="%s">Rows lead into columns: a number is the count of choices that move a reader from a page on the row road to a page on the column road. A red "+n" is what the minor knots would add.</text>' % (mat_top - 16, INK))
    for j, (kj, nj, aj) in enumerate(ROADS):
        o.append('<text x="%d" y="%d" font-size="11" text-anchor="middle" fill="%s" transform="rotate(-30 %d %d)">%s</text>' % (lx + j * cell + cell / 2, mat_top + 2, INK, lx + j * cell + cell / 2, mat_top + 2, nj))
    mx = max(list(cross.values()) + [1])
    for i, (ki, ni, ai) in enumerate(ROADS):
        y = mat_top + 14 + i * cell * .8
        o.append('<text x="30" y="%d" font-size="12" font-weight="700" fill="%s">%s</text>' % (y + cell * .4, INK, ni))
        for j, (kj, nj, aj) in enumerate(ROADS):
            x = lx + j * cell
            v = cross.get((ki, kj), 0); add = after.get((ki, kj), 0)
            if i == j:
                o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#d9c9a0" opacity=".5"/>' % (x + 2, y + 2, cell - 4, cell * .8 - 4)); continue
            shade = int(255 - 150 * v / mx) if v else 251
            o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="4" fill="rgb(%d,%d,%d)" stroke="%s" stroke-width=".6"/>' % (x + 2, y + 2, cell - 4, cell * .8 - 4, 255, shade, max(120, shade - 10), INK))
            if v: o.append('<text x="%d" y="%d" font-size="15" font-weight="700" text-anchor="middle" fill="%s">%d</text>' % (x + cell / 2, y + cell * .4 + 5, INK, v))
            if add: o.append('<text x="%d" y="%d" font-size="11" font-weight="700" text-anchor="middle" fill="#b3261e">+%d</text>' % (x + cell - 14, y + 16, add))
    ly = mat_top + 14 + 10 * cell * .8 + 24
    o.append('<text x="30" y="%d" font-size="12" fill="%s">Today the roads that cross most are Warden to Captain and Broker to Counting House (the same ford, the same flour). Many pairs never meet: Voice and Maker, Rune-Reader and Sage-Healer, Grave Lord and Voice. Minor knots give those pairs a reason to be in the same room.</text>' % (ly, INK))
    o.append('<text x="30" y="%d" font-size="11" font-style="italic" fill="%s">Made by tools/make_branch_chart.py from planning/tree.md and story-meta.json. %d pages, %d side branches, %d crossing choices.</text>' % (ly + 22, INK, len(P), len(branches), sum(cross.values())))
    o.append('</svg>')
    out = os.path.join(ROOT, 'planning', 'schematics', 'book-4-branches.svg')
    open(out, 'w', encoding='utf-8').write('\n'.join(o))
    # the notes
    names = {r[0]: r[1] for r in ROADS}
    md = ['# Book 4: how branches work, and minor knots (2 December 2026)', '',
          'Chart: `planning/schematics/book-4-branches.svg` (made by `python3 -I tools/make_branch_chart.py`).', '',
          '## How the branches work today',
          '- **Big knots (11, 22, 31, 38):** every road passes through; what you have learned decides which doors are open.',
          '- **Small knots (209 to 212):** one gathering before each big knot; they introduce people by who you sit with.',
          '- **Side branches (20, four pages each):** a branch hovers over a page on its road, takes you through four pages, and rejoins the same road; no new road is created. The Warden has two (the Pine Hermit, the Ferryman\'s Daughter), and so does every other road.',
          '- **Crossings:** a few choices carry a reader from one road to a neighbouring one (a guard to a trainer, a clerk to a smuggler). There are %d today, concentrated in two pairs.' % sum(cross.values()), '',
          '## Opportunities for minor knots (proposed, not wired)',
          'A minor knot is a **shared stretch of two or three pages** where roads that do not meet today walk together for a while, then part. It is smaller than a small knot (which is a single page) and sits inside an act. Reserved ids 550 to 600.', '',
          '| # | Minor knot | Act | Roads that meet | Where it sits | What they share | How they part |', '|---|---|---|---|---|---|---|']
    for i, (n, a, t, rs, where, what, parts) in enumerate(MINOR, 1):
        md.append('| %d | **%s** | %d | %s | %s | %s | %s |' % (i, n, a + 1, ', '.join(names[r] for r in rs), where, what, parts))
    md += ['', '## Pairs of roads that never cross today, and the minor knot that would join them']
    never = [(a, b) for a in IDX for b in IDX if a != b and cross.get((a, b), 0) == 0 and cross.get((b, a), 0) == 0 and IDX[a] < IDX[b]]
    cover = {p: [] for p in never}
    for n, a, t, rs, where, what, parts in MINOR:
        for p in never:
            if p[0] in rs and p[1] in rs: cover[p].append(n)
    md.append('| Pair | Minor knot that joins them |'); md.append('|---|---|')
    unc = 0
    for p in never:
        if cover[p]: md.append('| %s and %s | %s |' % (names[p[0]], names[p[1]], '; '.join(cover[p])))
        else: unc += 1
    md += ['', '%d pairs never cross today. The %d minor knots join %d of them; the remaining %d are pairs with little in common (a candidate for a later knot or none).' % (len(never), len(MINOR), len(never) - unc, unc), '',
           '## Design rules for a minor knot',
           '- Two or three pages, then every road leaves through its own door; nobody is forced to meet anyone.',
           '- Each road gets one page of its own inside the stretch (so a reader keeps their trade) and one shared page where the roads see each other.',
           '- The shared page sets one small flag ("you met X") that a later ending or side branch can read. Flags are cheap; crossings of whole roads are not.',
           '- A minor knot never needs a sheet; it opens to everyone on the roads it joins, so it adds readers\' variety, not walls.',
           '- Keep them to about one a book-third per act so the four big knots still read as the big ones.', '']
    open(os.path.join(PLAN, 'branch-chart.md'), 'w', encoding='utf-8').write('\n'.join(md))
    print('wrote the chart and branch-chart.md;', len(never), 'pairs never cross;', unc, 'not joined')


main()
