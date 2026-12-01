#!/usr/bin/env python3
"""Schematic diagrams for the three campaigns and the three books, written to planning/schematics/.

Sources (read every run, nothing is typed in by hand):
  campaigns: js/data.js (F.CHAPTERS, F.B2_CHAPTERS, F.B3_CHAPTERS, F.B2_LV, F.B3_LV), read through Node
  book 1:    lore/books/book-1-the-waking-heart/arc.md ("Three acts", "The ten chapters at a glance")
  book 2:    lore/books/book-2-the-gear-works/arc.md (acts, gameplay echoes) and published chapter titles
  book 3:    lore/books/book-3-the-lanes/arc.md (acts, the chapter table) and published chapter titles
  book 4:    the map block in outline-a/b/c, and the pages block of outline-d (the published 50 pages), in lore/books/book-4-the-newcomer/outline-drafts/;
             the whole framework (book-4-tree, book-4-charts) from lore/books/book-4-the-newcomer/planning/tree.md
  lore workflow: tools/lore.py (the steps), CHANGELOG.md (0.17.0 and 0.18.0)
Also copies the art and music pipeline schematics from creative/schematics/ (run tools/make_assets.py first).

    python3 tools/make_planning_schematics.py
"""
import datetime, json, os, re, shutil, subprocess, sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schematic_lib import Canvas, FILL, INK, wrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'planning', 'schematics')
TODAY = datetime.date.today().isoformat()
FOOT = 'Made by tools/make_planning_schematics.py on %s. Source: %s'


def read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


def campaign_data():
    js = "require('./js/data.js');const F=globalThis.FGW;process.stdout.write(JSON.stringify({CH:F.CHAPTERS,B2:F.B2_CHAPTERS,B3:F.B3_CHAPTERS,B2_LV:F.B2_LV,B3_LV:F.B3_LV}))"
    out = subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def save(name, svg):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(svg)


def grid(c, items, x0, y0, cols, bw, bh, gx=24, gy=34, fill_for=None, arrows=True, drawer=None):
    """Lay items out in rows of `cols`, left to right, with arrows along each row and a line down to the next row."""
    pos = []
    for i, it in enumerate(items):
        r, k = divmod(i, cols)
        x, y = x0 + k * (bw + gx), y0 + r * (bh + gy)
        pos.append((x, y))
        drawer(c, i, it, x, y, bw, bh)
        if arrows and k < cols - 1 and i + 1 < len(items):
            c.arrow(x + bw + 3, y + bh // 2, x + bw + gx - 3, y + bh // 2)
    for i in range(len(items) - 1):
        r1, k1 = divmod(i, cols); r2, k2 = divmod(i + 1, cols)
        if r2 != r1 and arrows:
            (xa, ya), (xb, yb) = pos[i], pos[i + 1]
            ymid = ya + bh + gy // 2
            c.path([(xa + bw // 2, ya + bh), (xa + bw // 2, ymid), (xb + bw // 2, ymid), (xb + bw // 2, yb)], colour=INK, dashed=False)
    return pos


# ---- campaigns ---------------------------------------------------------------------------------------
def campaign_1(d):
    chs = d['CH']
    c = Canvas(1100, 'Campaign 1: The Waking Heart', '%d chapters, %d levels each. Each chapter brings a new fighter.' % (len(chs), 3))
    def draw(c, i, ch, x, y, w, h):
        sub = 'Fighter: %s. Biome: %s. Boss: %s.' % (ch['fighter'], ch['biome'], ch['boss'])
        if ch.get('pool'): sub += ' Teaches: %s.' % ' and '.join(ch['pool'])
        if ch.get('special'): sub += ' Special: %s.' % ch['special']
        c.box(x, y, w, h, 'Chapter %d: %s' % (ch['n'], ch['title']), sub, FILL['home'] if i < 5 else FILL['open'], title_size=14, sub_size=12, extra=['3 levels'])
    grid(c, chs, 30, 100, 5, 188, 170, drawer=draw)
    c.band(30, 500, 1040, 80, ['Unlock', 'Campaign 2 opens when chapter %d, level 3 is beaten.' % len(chs), 'The stars on each level (1 to 3) do not change what is unlocked.'], FILL['gold'])
    c.h = 610
    return c.svg(FOOT % (TODAY, 'js/data.js (F.CHAPTERS)'))


def campaign_2(d):
    chs, lv = d['B2'], d['B2_LV']
    c = Canvas(1100, 'Campaign 2: The Gear Works', '%d chapters, %d levels each. Each chapter adds one unit and its terrain.' % (len(chs), lv))
    def draw(c, i, ch, x, y, w, h):
        kinds = sorted({t['kind'] for t in ch['terrain']}) or ['open ground']
        sub = 'New unit: %s. Terrain: %s.' % (ch['unit'], ', '.join(kinds))
        c.box(x, y, w, h, 'Chapter %d: %s' % (ch['n'], ch['title']), sub, FILL['home'] if ch['n'] <= 5 else (FILL['open'] if ch['n'] <= 10 else FILL['stone']), title_size=14, sub_size=12, extra=['%d levels, level %d has the crown' % (lv, lv)])
    grid(c, chs, 30, 100, 5, 188, 150, drawer=draw)
    c.band(30, 650, 1040, 80, ['Unlocks', 'Campaign 2 opens after campaign 1, chapter 10, level 3.', 'Campaign 3 opens after chapter %d, level %d of this campaign.' % (len(chs), lv)], FILL['gold'])
    c.h = 760
    return c.svg(FOOT % (TODAY, 'js/data.js (F.B2_CHAPTERS, F.B2_LV)'))


def campaign_3(d):
    chs, lv = d['B3'], d['B3_LV']
    c = Canvas(1100, 'Campaign 3: The Lanes', '%d chapters, %d levels each. Three lanes, and buildings that are placed for you.' % (len(chs), lv))
    def draw(c, i, ch, x, y, w, h):
        c.box(x, y, w, h, 'Chapter %d: %s' % (ch['n'], ch['title']), 'Three lanes. Prebuilt buildings you can upgrade.', FILL['home'] if i < 5 else FILL['open'], title_size=14, sub_size=12, extra=['%d levels' % lv])
    grid(c, chs, 30, 100, 5, 188, 150, drawer=draw)
    c.band(30, 470, 1040, 80, ['Unlocks', 'Campaign 3 opens after campaign 2, chapter %d, level %d.' % (len(d['B2']), d['B2_LV']), 'Chapter %d is the last chapter in the build.' % len(chs)], FILL['gold'])
    c.h = 580
    return c.svg(FOOT % (TODAY, 'js/data.js (F.B3_CHAPTERS, F.B3_LV)'))


# ---- books -------------------------------------------------------------------------------------------
def book_1():
    arc = read('lore/books/book-1-the-waking-heart/arc.md')
    chapters = {int(m.group(1)): (m.group(2), m.group(3).strip()) for m in re.finditer(r'^(\d+)\. \*\*(.+?)\.\*\* (.+)$', arc, re.M)}
    acts = [('Act one: the wheel wakes', 'Chapters 1 to 2', 1, 2), ('Act two: the captains on the road', 'Chapters 3 to 8', 3, 8), ('Act three: the old king', 'Chapters 9 to 10', 9, 10)]
    c = Canvas(1100, 'Book 1: The Waking Heart', 'Ten chapters. Ivo meets one captain at a time, and learns to share the wheel.')
    aw = 326
    for i, (t, s, a, b) in enumerate(acts):
        c.box(30 + i * (aw + 30), 90, aw, 96, t, s, FILL['gold'] if i == 1 else FILL['open'], title_size=15, sub_size=12)
    def act_of(n): return 0 if n <= 2 else (1 if n <= 8 else 2)
    def draw(c, i, item, x, y, w, h):
        n = i + 1
        title, desc = chapters[n]
        c.box(x, y, w, h, 'Chapter %d: %s' % (n, title), desc, FILL['home'] if act_of(n) != 1 else FILL['open'], title_size=13, sub_size=11, extra=[acts[act_of(n)][0].split(':')[0]])
    items = list(range(10))
    grid(c, items, 30, 230, 5, 188, 200, drawer=draw)
    c.h = 720
    return c.svg(FOOT % (TODAY, 'lore/books/book-1-the-waking-heart/arc.md'))


def book_2():
    arc = read('lore/books/book-2-the-gear-works/arc.md')
    echo = {int(m.group(1)): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r'^\| (\d+) \| (.+?) \| (.+?) \|$', arc, re.M)}
    titles = {}
    for n in range(1, 11):
        first = read('lore/books/book-2-the-gear-works/published/current/chapter-%02d.md' % n).split('\n')[0]
        titles[n] = re.sub(r'^#\s*Chapter \d+:\s*', '', first).strip()
    acts = [('Act one: the road starts', 'Chapters 1 to 3: Mara counts alone', 1, 3), ('Act two: the road is hard', 'Chapters 4 to 8: Mara counts with the village', 4, 8), ('Act three: the road ends', 'Chapters 9 to 10: Mara lets others keep the count', 9, 10)]
    c = Canvas(1100, 'Book 2: The Long Road', 'Ten chapters. Each one shows a piece of how the Gear Works plays.')
    aw = 326
    for i, (t, s, a, b) in enumerate(acts):
        c.box(30 + i * (aw + 30), 90, aw, 96, t, s, FILL['gold'] if i == 1 else FILL['open'], title_size=15, sub_size=12)
    def act_of(n): return 0 if n <= 3 else (1 if n <= 8 else 2)
    def draw(c, i, item, x, y, w, h):
        n = i + 1
        story, game = echo.get(n, ('', ''))
        c.box(x, y, w, h, 'Chapter %d: %s' % (n, titles[n]), 'Game: ' + game, FILL['home'] if act_of(n) != 1 else FILL['open'], title_size=13, sub_size=11, extra=[acts[act_of(n)][0].split(':')[0]])
    grid(c, list(range(10)), 30, 230, 5, 188, 200, drawer=draw)
    c.h = 720
    return c.svg(FOOT % (TODAY, 'lore/books/book-2-the-gear-works/arc.md, published chapters, world.json'))


def book_3():
    """Book 3 from its arc (acts, the chapter table with each game chapter and boss) and the published chapter titles."""
    arc = read('lore/books/book-3-the-lanes/arc.md')
    echo = {int(m.group(1)): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r'^\| (\d+) \| (.+?) \| (.+?) \|$', arc, re.M)}
    acts = [(m.group(1).capitalize(), int(m.group(2)), int(m.group(3)), ' '.join(m.group(4).split())) for m in
            re.finditer(r'^- \*\*(Act \w+, [^(]+?) \(chapters (\d+) to (\d+)\):\*\* (.+?)(?=\n- |\n\n|\Z)', arc, re.M | re.S)]
    titles = {}
    for n in range(1, 11):
        first = read('lore/books/book-3-the-lanes/published/current/chapter-%02d.md' % n).split('\n')[0]
        titles[n] = re.sub(r'^#\s*Chapter \d+:\s*', '', first).strip()
    c = Canvas(1100, 'Book 3: The Gate War', 'Ten chapters, one for each Campaign 3 chapter, with its boss and new units. Three roads; four squads a turn at first.')
    aw = 326
    for i, (name, a, b, text) in enumerate(acts):
        text = text[0].upper() + text[1:]
        sub = 'Chapters %d to %d. ' % (a, b) + (text if len(text) <= 330 else text[:327].rsplit(' ', 1)[0] + '...')
        c.box(30 + i * (aw + 30), 90, aw, 140, name, sub, FILL['gold'] if i == 1 else FILL['open'], title_size=15, sub_size=11)
    def act_of(n): return next((i for i, (_, a, b, _) in enumerate(acts) if a <= n <= b), 0)
    def draw(c, i, item, x, y, w, h):
        n = i + 1
        story, game = echo.get(n, ('', ''))
        part, boss = (game.rsplit(';', 1) + [''])[:2] if ';' in game else (game, '')
        m = re.match(r'(.+?) \((.+)\)$', boss.strip())
        boss = '%s, %s' % (m.group(2), m.group(1)) if m else boss.strip()
        units = part.split(':', 1)[1].strip() if ':' in part else ''
        c.box(x, y, w, h, 'Chapter %d: %s' % (n, titles[n]), story + ('. New: ' + units if units else ''), FILL['home'] if act_of(n) != 1 else FILL['open'], title_size=13, sub_size=11,
              extra=['Boss: ' + boss] if boss else None)
    grid(c, list(range(10)), 30, 260, 5, 188, 160, drawer=draw)
    c.h = 700
    return c.svg(FOOT % (TODAY, 'lore/books/book-3-the-lanes/arc.md, published chapters'))


def book4_map(letter, fname):
    """A branch-and-knot diagram of a book 4 outline, from the ```map block in lore/books/book-4-the-newcomer/outline-drafts/<fname>.
    Rows run top to bottom. Start green, choices and scenes sand, knots gold and wide (branches meet again there), endings stone.
    A dashed red line is a later return, a thing carried into another life, or a choice to wait."""
    rel = 'lore/books/book-4-the-newcomer/outline-drafts/' + fname
    text = read(rel)
    title = text.split('\n')[0].lstrip('# ').strip()
    one = re.search(r'\*\*One line:\*\* (.+)', text)
    block = re.search(r'```map\n(.*?)```', text, re.S).group(1)
    acts, nodes, order = {}, {}, []
    for line in block.strip().split('\n'):
        if line.startswith('@act'):
            row, label = line[4:].split('|', 1); acts[int(row)] = label.strip(); continue
        row, nid, kind, label, targets = [s.strip() for s in line.split('|')]
        nodes[nid] = dict(row=int(row), kind=kind, label=label, targets=[x.strip() for x in targets.split(',') if x.strip()])
        order.append(nid)
    W, top, NH, GAP, M = 1100, 130, 64, 58, 30
    fill = {'start': FILL['home'], 'choice': FILL['open'], 'scene': FILL['plain'], 'knot': FILL['gold'], 'end': FILL['stone']}
    sub = (one.group(1) if one else '')
    sub = sub[0].upper() + sub[1:] if sub else sub
    c = Canvas(W, title, sub if len(sub) <= 118 else sub[:115].rsplit(' ', 1)[0] + '...')
    rows = sorted({n['row'] for n in nodes.values()})
    y_of = {r: top + i * (NH + GAP) for i, r in enumerate(rows)}
    for r in rows:
        ids = [i for i in order if nodes[i]['row'] == r]
        if len(ids) == 1 and nodes[ids[0]]['kind'] in ('knot', 'start'):
            w = int((W - 2 * M - 40) * 0.72); xs = [(W - w) // 2]; ws = [w]
        else:
            n = len(ids); w = min(250, (W - 2 * M - 40 - (n - 1) * 18) // n)
            total = n * w + (n - 1) * 18; x0 = (W - 40 - total) // 2
            xs = [x0 + k * (w + 18) for k in range(n)]; ws = [w] * n
        for i, x, w in zip(ids, xs, ws):
            nodes[i].update(x=x, y=y_of[r], w=w)
    # edges first, boxes on top
    lane = 0
    for i in order:
        a = nodes[i]
        for t in a['targets']:
            dashed = t.startswith('~'); b = nodes[t.lstrip('~')]
            adjacent = rows.index(b['row']) == rows.index(a['row']) + 1
            if adjacent and not dashed:
                x1 = a['x'] + a['w'] // 2; x2 = b['x'] + b['w'] // 2
                if b['kind'] == 'knot': x2 = max(b['x'] + 20, min(b['x'] + b['w'] - 20, x1))
                if a['kind'] == 'knot': x1 = max(a['x'] + 20, min(a['x'] + a['w'] - 20, x2))
                c.arrow(x1, a['y'] + NH + 1, x2, b['y'] - 3)
            elif a is max((n for n in nodes.values() if n['row'] == a['row']), key=lambda n: n['x']) and b['x'] + b['w'] > W - 200:
                # the last box in its row, going down the right-hand side: route along the edge
                lane += 1; xm = W - 26 + (lane % 3) * 7 - 7
                ya, yb = a['y'] + NH // 2 + (lane % 2) * 8, b['y'] + NH // 2 - (lane % 2) * 8
                c.path([(a['x'] + a['w'], ya), (xm, ya), (xm, yb), (b['x'] + b['w'] + 4, yb)], colour='#b5482f', dashed=dashed)
            else:
                # a short direct line between neighbours, clipped to the two boxes' edges
                ax, ay, bx, by = a['x'] + a['w'] / 2, a['y'] + NH / 2, b['x'] + b['w'] / 2, b['y'] + NH / 2
                def clip(cx, cy, w, h, dx, dy):
                    s = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
                    return cx + dx * s, cy + dy * s
                dx, dy = bx - ax, by - ay
                x1, y1 = clip(ax, ay, a['w'], NH, dx, dy); x2, y2 = clip(bx, by, b['w'] + 8, NH + 8, -dx, -dy)
                c.path([(x1, y1), (x2, y2)], colour='#b5482f' if dashed else INK, dashed=dashed)
    for i in order:
        a = nodes[i]
        c.box(a['x'], a['y'], a['w'], NH, a['label'], '', fill[a['kind']], title_size=13 if a['kind'] == 'knot' else 12)
    for r, label in acts.items():                           # act labels last, with a paper-coloured edge so arrows don't cross them
        c.parts.append('<text x="%d" y="%d" font-size="13" font-weight="700" fill="#b5482f" stroke="#f4e7c4" stroke-width="5" paint-order="stroke">%s</text>'
                       % (M, y_of[r] - 14, label.replace('&', '&amp;').replace('<', '&lt;')))
    yl = top + len(rows) * (NH + GAP) - 10
    c.band(M, yl, W - 2 * M, 66, ['How to read it', 'Green: the start. Sand: a choice or a scene. Gold: a knot, where every path still in the story meets again. Stone: an ending.',
                                  'Solid arrows: the next station. Dashed red: a later return, something carried into the next life, or a choice to wait.'], fill=FILL['plain'])
    c.h = yl + 66 + 44
    return c.svg(FOOT % (TODAY, rel + ' (the map block)'), height=c.h)


def book4_pages(fname):
    """Book 4 outline D as a page tree: every page a box, every choice an arrow, read left to right. Knots are gold, endings stone,
    early endings rust. Under a page reached through a knot: what you need to take that road. Early endings are tags, not arrows.
    Source: the ```pages block of lore/books/book-4-the-newcomer/outline-drafts/<fname> (parsed by tools/lore_cyoa.py)."""
    import lore_cyoa
    rel = 'lore/books/book-4-the-newcomer/outline-drafts/' + fname
    pages = lore_cyoa.parse_plan(os.path.join(ROOT, rel))
    early = sorted(lore_cyoa.EARLY)
    cols = [[1], [2, 3, 4], list(range(5, 11)), [11], [12, 13, 14], list(range(15, 22)), [22], list(range(23, 31)), [31],
            list(range(32, 38)), [38], [n for n in range(39, 51)]]
    heads = ['Start', 'Act 1', 'Campaign 1', '', 'Act 2', 'Campaign 2', '', 'Act 3: the gate', '', 'Act 4: the town', '', 'Endings']
    W, M, G = 1900, 30, 34
    widths = [118 if len(col) > 1 or col[0] == 1 else 92 for col in cols]
    widths[-1] = 150
    G = (W - 2 * M - sum(widths)) // (len(cols) - 1)
    top, BH, BG = 120, 66, 12
    rows = max(len(col) for col in cols)
    height = rows * (BH + BG)
    c = Canvas(W, 'Book 4, Option D: fifty pages, every page a decision',
               'Read left to right. Every arrow is a choice; gold knots are where the Heart moves on; what you have learned decides which roads open.')
    # what each page needs (the needs on the choice that leads to it, when it is gated), and its early exits
    need, exits, incoming = {}, {}, {}
    for n, p in pages.items():
        for ch in p['choices']:
            if ch['target'] in early and not (p['kind'] == 'knot'):
                exits.setdefault(n, []).append(ch['target'])
            else:
                incoming.setdefault(ch['target'], []).append(ch['needs'])
    for t, ns in incoming.items():   # shown only when every road in is gated (otherwise someone walks in freely)
        if all(ns):
            need[t] = ns[0]
    pos, x = {}, M
    for i, col in enumerate(cols):
        w = widths[i]
        if heads[i]:
            c.text(x + w // 2, top - 12, heads[i], 13, 700, 'middle', fill='#b5482f')
        knot = pages[col[0]]['kind'] == 'knot'
        if knot:
            c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s" stroke-width="2"/>' % (x, top, w, height - BG, FILL['gold'], INK))
            pos[col[0]] = (x, top, w, height - BG)
            title = pages[col[0]]['title'].replace('Knot ', 'Knot ')
            c.parts.append('<text transform="translate(%d,%d) rotate(-90)" font-size="15" font-weight="700" text-anchor="middle" fill="%s">%d  %s</text>'
                           % (x + w // 2 + 5, top + (height - BG) // 2, INK, col[0], title))
        else:
            y0 = top + (height - len(col) * (BH + BG)) // 2
            for k, n in enumerate(col):
                pos[n] = (x, y0 + k * (BH + BG), w, BH)
        x += w + G
    # arrows first (behind the boxes): one per page pair, curved
    pairs = set()
    for n, p in pages.items():
        for ch in p['choices']:
            t = ch['target']
            if (t in early and p['kind'] != 'knot') or (n, t) in pairs:
                continue
            if p['kind'] == 'knot' and t in early and n != 38:
                continue
            pairs.add((n, t))
            x1, y1, w1, h1 = pos[n]; x2, y2, w2, h2 = pos[t]
            ya = y1 + h1 // 2 if pages[n]['kind'] != 'knot' else y2 + h2 // 2
            yb = y2 + h2 // 2 if pages[t]['kind'] != 'knot' else ya
            if pages[n]['kind'] == 'knot' and pages[t]['kind'] != 'knot':
                ya = yb
            xa, xb = x1 + w1, x2 - 3
            if xb <= xa:   # a choice that goes back or sideways (none in the plan, but draw it plainly)
                xa, xb = x1 + w1 // 2, x2 + w2 // 2
            mid = (xa + xb) // 2
            c.parts.append('<path d="M %d %d C %d %d, %d %d, %d %d" fill="none" stroke="%s" stroke-width="1.6" opacity=".75" marker-end="url(#ah)"/>'
                           % (xa, ya, mid, ya, mid, yb, xb, yb, INK))
    # boxes
    for n, p in pages.items():
        if p['kind'] == 'knot':
            continue
        x0, y0, w, h = pos[n]
        fill = FILL['home'] if n == 1 else (FILL['red'] if n in early else (FILL['stone'] if p['kind'] == 'end' else FILL['plain']))
        c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="9" fill="%s" stroke="%s" stroke-width="1.6"/>' % (x0, y0, w, h, fill, INK))
        lines = wrap('%d %s' % (n, p['title']), 11.5, w + 6)[:2]
        for k, line in enumerate(lines):
            c.text(x0 + w // 2, y0 + 16 + k * 13, line, 11.5, 700, 'middle')
        yy = y0 + 18 + len(lines) * 13
        if n in need:
            for line in wrap('needs ' + need[n], 9.5, w + 8)[:2]:
                c.text(x0 + w // 2, yy, line, 9.5, 400, 'middle', fill='#5a4632', italic=True); yy += 11
        if n in exits:
            c.text(x0 + w - 6, y0 + h - 6, ' '.join('✕%d' % t for t in exits[n]), 10, 700, 'end', fill='#b5482f')
        if n in early:
            c.text(x0 + w // 2, y0 + h - 8, 'open at every knot' if n == 50 else 'an early end', 9.5, 400, 'middle', fill='#5a4632', italic=True)
    yl = top + height + 14
    c.band(M, yl, W - 2 * M, 84, ['How to read it',
        'Each box is one page of the book and ends with a choice; arrows are the choices. Gold columns are the knots: every reader still alive passes through all four, and what you have learned (your sheet) decides which roads open there.',
        'Italic lines under a page: what you need to take that road. ✕47 Fallen, ✕48 Lost, ✕49 Exiled: a risky choice that ends the story early (rust boxes). 50 A Quiet Life is open at every knot.'], fill=FILL['plain'])
    c.h = yl + 84 + 44
    return c.svg(FOOT % (TODAY, rel + ' (the pages block, checked by tools/lore_cyoa.py)'), height=c.h)


KIND_FILL = {'start': FILL['home'], 'page': FILL['plain'], 'knot': FILL['gold'], 'end:life': FILL['stone'], 'end:early': FILL['red'],
             'end:trap': '#d9c0e3', 'end:small': '#cfe0c0'}
KIND_NAME = {'end:life': 'a life ending', 'end:early': 'an early end', 'end:trap': 'a trap', 'end:small': 'a small life'}


def book4_tree_data():
    """Book 4's framework as JSON: planning/book.json and planning/analysis.json (made by tools/cyoa: python3 -I tools/lore_cyoa.py tree)."""
    d = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer', 'planning')
    book = json.load(open(os.path.join(d, 'book.json'), encoding='utf-8'))
    an = json.load(open(os.path.join(d, 'analysis.json'), encoding='utf-8'))
    return {p['id']: p for p in book['pages']}, an


STATUS_FILL = {'blank': '#ffffff', 'sketch': '#f3e3c0', 'outline': '#cfe0ef', 'draft': '#f0d488', 'polished': '#a9cf8e'}
STATUS_DASH = {'blank': ' stroke-dasharray="2 3"', 'sketch': ' stroke-dasharray="6 3"', 'outline': ' stroke-dasharray="9 3 2 3"', 'draft': '', 'polished': ''}
STATUS_TEXT = [('blank', 'blank: other pages lead here, not written'), ('sketch', 'sketch: a few sentences'),
               ('outline', 'outline: beginning, middle, end, hook'), ('draft', 'draft: written in full'), ('polished', 'polished: ready for audio')]


def book4_tree(pages, an, by_status=False):
    """The whole framework of book 4 as a tree, read left to right: columns by act (from tools/cyoa's layout), gold knots, endings
    coloured by kind, stubs dashed. Source: planning/book.json and analysis.json."""
    rel = 'lore/books/book-4-the-newcomer/planning/book.json and analysis.json'
    pos = {int(k): v for k, v in an['pages'].items() if 'col' in v}
    W_BOX, H_BOX, GX, GY = 112, 44, 26, 10
    rows = [v['row'] for v in pos.values() if not v['knot_column']]
    lo, hi = min(rows), max(rows)
    top, height = 110, int((hi - lo + 1) * (H_BOX + GY))
    W = 60 + (max(v['col'] for v in pos.values()) + 1) * (W_BOX + GX)
    counts = {k: sum(p['status'] == k for p in pages.values()) for k, _ in STATUS_TEXT}
    if by_status:
        c = Canvas(W, 'Book 4: how far each page has come', 'Every page by status: ' + ', '.join('%d %s' % (counts[k], k) for k, _ in STATUS_TEXT) +
                   '. Read left to right; colour is the status, the border shows it too.')
    else:
        c = Canvas(W, 'Book 4: the whole tree (framework)', 'Every page written or planned: %d pages, %d endings. Read left to right; the border shows how far a page has come (dotted blank, dashed sketch, dash-dot outline, thin draft, thick polished).'
                   % (len(pages), sum(p['kind'].startswith('end') for p in pages.values())))
    x_of = {n: 30 + v['col'] * (W_BOX + GX) for n, v in pos.items()}
    y_of = {n: (top + height // 2 if v['knot_column'] else top + int((v['row'] - lo) * (H_BOX + GY)) + H_BOX // 2) for n, v in pos.items()}
    for n, p in pages.items():
        if p['kind'] == 'knot' and n in pos:
            x = x_of[n]
            c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s" stroke-width="2"/>' % (x, top, W_BOX, height, FILL['gold'], INK))
            c.parts.append('<text transform="translate(%d,%d) rotate(-90)" font-size="15" font-weight="700" text-anchor="middle" fill="%s">%d  %s</text>'
                           % (x + W_BOX // 2 + 5, top + height // 2, INK, n, escape(p['title'])))
    for n, p in pages.items():          # arrows behind the boxes
        for ch in p['choices']:
            t = ch['to']
            if n not in pos or t not in pos:
                continue
            x1 = x_of[n] + W_BOX; x2 = x_of[t] - 2
            y2 = y_of[t] if pages[t]['kind'] != 'knot' else y_of[n]
            y1 = y2 if p['kind'] == 'knot' else y_of[n]
            mid = (x1 + x2) / 2
            col = '#b5482f' if pages[t]['kind'] in ('end:early', 'end:trap') else INK
            c.parts.append('<path d="M %d %d C %d %d, %d %d, %d %d" fill="none" stroke="%s" stroke-width="1.1" opacity=".55" marker-end="url(#ah)"/>'
                           % (x1, y1, mid, y1, mid, y2, x2, y2, col))
    for n, p in pages.items():
        if p['kind'] == 'knot' or n not in pos:
            continue
        x, y = x_of[n], y_of[n] - H_BOX // 2
        dash = STATUS_DASH.get(p['status'], '')
        fill = STATUS_FILL.get(p['status'], FILL['open']) if by_status else KIND_FILL.get(p['kind'], FILL['open'])
        c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="7" fill="%s" stroke="%s" stroke-width="%s"%s/>'
                       % (x, y, W_BOX, H_BOX, fill, INK, '2.8' if p['status'] == 'polished' else '1.4', dash))
        for k, line in enumerate(wrap('%d %s' % (n, p['title']), 9.5, W_BOX + 14)[:3]):
            c.text(x + W_BOX // 2, y + 13 + k * 11, line, 9.5, 700 if k == 0 else 600, 'middle')
    yl = top + height + 16
    legend = [('start', 'start'), ('page', 'a page with a choice'), ('knot', 'a knot: every road still alive passes through'), ('end:life', 'a life ending'),
              ('end:early', 'an early end'), ('end:trap', 'a trap (looks tempting, ends badly)'), ('end:small', 'a small life')]
    x = 30
    if not by_status:
        for k, label in legend:
            c.parts.append('<rect x="%d" y="%d" width="22" height="16" rx="4" fill="%s" stroke="%s"/>' % (x, yl, KIND_FILL[k], INK))
            c.text(x + 28, yl + 13, label, 13); x += 40 + len(label) * 7
        yl += 24; x = 30
    for k, label in STATUS_TEXT:
        c.parts.append('<rect x="%d" y="%d" width="22" height="16" rx="4" fill="%s" stroke="%s" stroke-width="%s"%s/>'
                       % (x, yl, STATUS_FILL[k] if by_status else 'none', INK, '2.8' if k == 'polished' else '1.4', STATUS_DASH[k]))
        c.text(x + 28, yl + 13, '%s (%d)' % (label, counts[k]), 13); x += 52 + len(label) * 7
    c.text(30, yl + 38, 'Red arrows lead to an early end or a trap. The interactive version (click a page, heat map, colour by status, flags) is planning/tree.html.', 13)
    c.h = yl + 80
    return c.svg(FOOT % (TODAY, rel), height=c.h)


def book4_charts(pages, an):
    """The tree's numbers against the targets: choices per page, endings by kind, road lengths, and the predicted share of readers
    at each ending (the wording rubric). Source: planning/analysis.json (tools/cyoa)."""
    T = an['targets']
    W = 1500
    c = Canvas(W, 'Book 4: the tree in numbers', 'The framework (planning/tree.md) against the targets (planning/targets.md). Bars: the tree now; black lines: the target.')
    def bars(x0, y0, w, h, title, rows, maxv, fmt, colours=None, note=''):
        c.text(x0, y0, title, 16, 700)
        if note:
            c.text(x0, y0 + 18, note, 12, 400, italic=True)
        top = y0 + 34; bh = min(26, (h - 40) // max(1, len(rows)) - 4)
        lw = 210
        for i, (label, v, tgt) in enumerate(rows):
            y = top + i * (bh + 4)
            c.text(x0 + lw - 8, y + bh - 7, label, 12, 600, 'end')
            bw = (w - lw - 60) * v / maxv
            c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" stroke="%s" stroke-width="1"/>' % (x0 + lw, y, max(1, bw), bh, (colours or {}).get(label, '#c9a25a'), INK))
            c.text(x0 + lw + bw + 6, y + bh - 7, fmt(v), 12)
            if tgt is not None:
                tx = x0 + lw + (w - lw - 60) * tgt / maxv
                c.parts.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="3"/>' % (tx, y - 2, tx, y + bh + 2, INK))
    dist = {int(k): v for k, v in an['dist'].items()}; n_cp = sum(dist.values())
    rows = [('%s choices' % k if k < 4 else '4 or more', dist[k] / n_cp, T['choices'][str(k)]) for k in (2, 3, 4)]
    bars(40, 110, 700, 170, 'Choices per page', rows, 1.0, lambda v: '%d%%' % round(v * 100), note='%d choice pages' % n_cp)
    kc = {'life': FILL['stone'], 'early': FILL['red'], 'trap': '#d9c0e3', 'small': '#cfe0c0'}
    nends = len(an['endings'])
    rows = [(k, an['kinds'].get(k, 0), T['kinds'][k]) for k in ('life', 'early', 'trap', 'small')]
    bars(760, 110, 700, 170, 'Endings by kind', rows, 20, lambda v: str(v), colours=kc, note='%d endings (target %d to %d)' % (nends, T['endings'][0], T['endings'][1]))
    st = an.get('statuses', [])
    if st:
        rows = [(x['name'], x['count'], None) for x in st]
        bars(40, 250, 700, 190, 'Pages by status', rows, max(1, max(x['count'] for x in st)) * 1.15, lambda v: str(v),
             colours={k: v for k, v in STATUS_FILL.items()}, note='blank, sketch, outline, draft, polished')
    y0 = 470
    c.text(40, y0, 'Road lengths: choice pages from page 1 to an ending', 16, 700)
    c.text(40, y0 + 18, 'Share of all %d roads a reader can walk, by length and by the kind of ending. Target: a full life in %d to %d pages, none over %d.'
           % (an['roads_total'], T['full_length'][0], T['full_length'][1], T['longest']), 12, 400, italic=True)
    by = {int(d): v for d, v in an['lengths'].items()}
    tot = an['roads_total']; maxd = max(26, an['longest'] + 1)
    peak = max(sum(v.values()) for v in by.values()) / tot
    gx0, gy0, gw, gh = 90, y0 + 40, 1360, 260
    c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="%s" stroke-width="1"/>' % (gx0 - 2, gy0, gw + 4, gh, FILL['plain'], INK))
    for d in range(maxd + 1):
        x = gx0 + d * gw / (maxd + 1); bw = gw / (maxd + 1) - 6; yb = gy0 + gh
        for k in ('life', 'small', 'trap', 'early'):
            hh = gh * 0.92 * (by.get(d, {}).get(k, 0) / tot) / peak
            if hh > 0:
                c.parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="%s" stroke-width=".6"/>' % (x + 3, yb - hh, bw, hh, kc[k], INK))
            yb -= hh
        c.text(x + 3 + bw / 2, gy0 + gh + 15, str(d), 11, 400, 'middle')
    for lim, lab in ((T['full_length'][0], 'a full life from here'), (T['longest'], 'longest allowed')):
        x = gx0 + (lim + 0.5) * gw / (maxd + 1) - 3
        c.parts.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2" stroke-dasharray="6 4"/>' % (x, gy0, x, gy0 + gh, INK))
        c.text(x + 4, gy0 + 14, lab, 12, 700)
    lx = gx0
    for k in ('life', 'small', 'trap', 'early'):
        c.parts.append('<rect x="%d" y="%d" width="16" height="12" fill="%s" stroke="%s"/>' % (lx, gy0 + gh + 26, kc[k], INK)); c.text(lx + 22, gy0 + gh + 37, k, 12); lx += 90
    y0 = gy0 + gh + 70
    ends = an['endings']; half = (len(ends) + 1) // 2
    c.text(40, y0, 'Predicted readers at each ending (the wording rubric)', 16, 700)
    c.text(40, y0 + 18, 'Readers pick open choices in proportion to how tempting the wording is (curiosity, reward, danger, doing right, staying safe). Line: the %d%% cap.' % (T['max_share'] * 100), 12, 400, italic=True)
    colours = {('%d %s' % (e['id'], e['title']))[:30]: kc.get(e['kind'][4:], FILL['open']) for e in ends}
    top_v = max(0.12, max(e['predicted'] for e in ends) * 1.05)
    for j, part in enumerate((ends[:half], ends[half:])):
        rows = [(('%d %s' % (e['id'], e['title']))[:30], e['predicted'], T['max_share']) for e in part]
        bars(40 + j * 730, y0 + 10, 720, 30 + len(rows) * 22, '', rows, top_v, lambda v: '%.1f%%' % (v * 100), colours=colours)
    c.h = y0 + 60 + half * 22 + 60
    return c.svg(FOOT % (TODAY, 'lore/books/book-4-the-newcomer/planning/analysis.json (tools/cyoa)'), height=c.h)


def lore_workflow():
    """The chapter-book workflow: before version 0.18, now (tools/lore.py), and the story cards beside it.
    Source: tools/lore.py (the steps), CHANGELOG.md (0.17.0 and 0.18.0)."""
    for need in ['tools/lore.py', 'tools/lore_check.py', 'tools/audio_status.py', 'tools/lore_voices.json']:
        if not os.path.exists(os.path.join(ROOT, need)):
            raise SystemExit('lore-workflow.svg needs ' + need)
    W = 1300
    c = Canvas(W, 'Chapter books: how text becomes the Lore page', 'Before version 0.18, and now. Edit by hand; each step is one command.')
    gap, n = 30, 6
    bw = (W - 60 - gap * (n - 1)) // n

    def row(y, h, items, arrows=True, last_arrow=True):
        xs = []
        for i, (title, sub, fill) in enumerate(items):
            x = 30 + i * (bw + gap)
            c.box(x, y, bw, h, title, sub, fill, title_size=14, sub_size=12)
            if arrows and i and (last_arrow or i < len(items) - 1):
                c.arrow(x - gap + 2, y + h // 2, x - 4, y + h // 2)
            xs.append(x)
        return xs

    # ---- before ----
    c.text(30, 100, 'Before (0.17): five separate tools, no checks', 16, 700)
    row(112, 112, [
        ('Edit draft-3', 'drafts/chapter-NN-draft-3.md, by hand', FILL['plain']),
        ('publish_lore.py', 'copies drafts to published/, archives the old version', FILL['open']),
        ('make_lore_voice.py', 'one voice for everyone, American accent, sound words read out', FILL['red']),
        ('make_lore.py', 'builds the Lore page data', FILL['open']),
        ('Lore page', 'highlight guessed from paragraph length; no sounds, no music', FILL['stone']),
        ('Nothing checks', 'pronouns, old names and two-places mistakes reached the page', FILL['red']),
    ], arrows=True, last_arrow=False)

    # ---- now ----
    y = 270
    c.text(30, y - 12, 'Now (0.18): one command, tools/lore.py <step>', 16, 700)
    xs = row(y, 130, [
        ('1. Edit draft-3', 'the story, by hand, in each book\'s drafts folder: chapter-NN-draft-3.md', FILL['plain']),
        ('2. lore.py check', 'pronouns, retired names, unpublished drafts, stale speaker fixes', FILL['gold']),
        ('3. lore.py publish', 'checks, publishes, archives the old version, rebuilds the page', FILL['home']),
        ('4. lore.py voices', 'who says each line; only the guesses are shown', FILL['home']),
        ('5. lore.py record', 'a voice per character, British accent, sound cues, timing', FILL['home']),
        ('Lore page', 'exact follow-along, synthesized sounds, quiet music', FILL['home']),
    ])
    mid = lambda i: xs[i] + bw // 2
    # feedback loops (dashed red)
    c.path([(mid(1), y + 130), (mid(1), y + 150), (mid(0), y + 150), (mid(0), y + 132)], label='errors: fix the text', label_at=((mid(0) + mid(1)) // 2, y + 170))
    c.path([(mid(5), y), (mid(5), y - 22), (mid(4) + 30, y - 22), (mid(4) + 30, y - 2)], label='lore.py status: what to record again', label_at=(mid(4) + 40, y - 30))

    # inputs and outputs under the steps
    yi = y + 215
    c.text(30, yi + 20, 'Files the steps read and write', 14, 700)
    c.text(30, yi + 40, '(speakers.json and lore_voices.json', 13)
    c.text(30, yi + 58, 'are edited by hand too)', 13)
    files = [
        (3, 'speakers.json', 'lore/books/<book>/: who says a line, where the guess is wrong', FILL['open']),
        (4, 'lore_voices.json', 'tools/: the narrator and a voice for each character', FILL['open']),
        (2, 'published/', 'current/ is what the page and the voice read; archive/ keeps every version', FILL['stone']),
        (5, 'audio/lore/', 'chapter .mp3 plus a .json with paragraph times and cues', FILL['stone']),
    ]
    for col, title, sub, fill in files:
        x = xs[col]
        c.box(x, yi, bw, 104, title, sub, fill, title_size=13, sub_size=11)
    for col, target in [(3, 3), (4, 4)]:
        c.arrow(mid(col), yi - 2, mid(target), y + 134)            # read by the step above
    c.arrow(mid(2), y + 132, mid(2), yi - 4)                        # written by publish
    c.arrow(mid(4) + 40, y + 132, mid(5) - 20, yi - 4)              # record writes audio
    c.arrow(mid(5), yi - 2, mid(5), y + 134)                         # the page reads audio

    # story cards
    yc = yi + 150
    c.text(30, yc - 12, 'Story cards in the game (beside the books)', 14, 700)
    row(yc, 96, [
        ('Edit js/data.js', 'F.STORIES, F.B2_STORIES, F.B3_STORIES', FILL['plain']),
        ('lore.py check', 'card pronouns match the cast', FILL['gold']),
        ('make_voice.py', 'British accent, same loudness as the books', FILL['open']),
        ('Game story screen', 'the card is read aloud before a level', FILL['home']),
    ])

    yb = yc + 126
    c.band(30, yb, W - 60, 92, [
        'Going forward',
        'Edit the story only in drafts/chapter-NN-draft-3.md (never in published/: publishing copies over it). Then: check, publish, voices, record.',
        'A new book (book 3) uses the same steps: write the ten draft-3 chapters, add its cast to lore_voices.json, then lore.py publish 3.',
        'lore.py status (or tools/audio_status.py) lists what still needs recording; the old tools still work on their own.',
    ])
    c.h = yb + 92 + 50
    return c.svg(FOOT % (TODAY, 'tools/lore.py, CHANGELOG.md (0.17.0, 0.18.0)'), height=c.h)


def main():
    d = campaign_data()
    files = {
        'campaign-1.svg': campaign_1(d), 'campaign-2.svg': campaign_2(d), 'campaign-3.svg': campaign_3(d),
        'book-1.svg': book_1(), 'book-2.svg': book_2(), 'book-3.svg': book_3(),
        'lore-workflow.svg': lore_workflow(),
        'book-4-a.svg': book4_map('a', 'outline-a-the-long-life.md'),
        'book-4-b.svg': book4_map('b', 'outline-b-four-lives.md'),
        'book-4-c.svg': book4_map('c', 'outline-c-the-town-desk.md'),
        'book-4-d.svg': book4_pages('outline-d-one-life-many-trades.md'),
    }
    tree, ta = book4_tree_data()                 # book 4's framework: planning/book.json and analysis.json (tools/cyoa)
    files['book-4-tree.svg'] = book4_tree(tree, ta)
    files['book-4-status.svg'] = book4_tree(tree, ta, by_status=True)
    files['book-4-charts.svg'] = book4_charts(tree, ta)
    for name, svg in files.items():
        save(name, svg)
    for name in ['art-pipeline.svg', 'music-pipeline.svg']:
        src = os.path.join(ROOT, 'creative', 'schematics', name)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(OUT, name))
    print('wrote', ', '.join(sorted(os.listdir(OUT))))


if __name__ == '__main__':
    main()
