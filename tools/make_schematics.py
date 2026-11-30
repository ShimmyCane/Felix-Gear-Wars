#!/usr/bin/env python3
"""Draw a narrative schematic (SVG) for each book 2 outline draft.

Each schematic shows: the tension curve across the ten chapters (1 calm to 5 peak), the characters' threads
(which chapters each one is in), the moral of each chapter, and the plants and payoffs as arcs.
Run: python3 tools/make_schematics.py  -> writes lore/books/book-2-the-gear-works/schematics/draft-N.svg and index.html
"""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'lore', 'books', 'book-2-the-gear-works', 'schematics')

MORALS = ['Notice what is missing', 'Small losses are signals', 'Being seen is a need', 'Shared bread lasts',
          'Hard work is fairer shared', 'Real names are respect', 'Harmony beats cleverness', 'Shine is for everybody',
          'Asking is strength', 'Applause for kindness']

DRAFTS = [
 dict(n=1, title='The Ledger', lead='Mara', tension=[2,3,4,3,3,4,3,3,4,5],
      threads={'Mara': range(1,11), 'Juno': [2,3,10], 'Dov': [1,4], 'Sela': [5,8], 'Pim': [5,9,10],
               'Wend': [6], 'Anselm': [7], 'Witch': [3], 'Lord of Pines': [6], 'Bell Keeper': [7], 'Warden': [8], 'Battlemage King': [10]},
      plants=[(1,9),(1,10),(3,10),(4,4)]),
 dict(n=2, title='The Lantern Detective', lead='Juno', tension=[2,3,4,4,3,4,3,3,4,5],
      threads={'Juno': range(1,11), 'Mara': [1,3,4,9,10], 'Sela': [5,8], 'Wend': [6], 'Anselm': [7], 'Witch': [3],
               'Lord of Pines': [6], 'Bell Keeper': [7], 'Warden': [8], 'Battlemage King': [10]},
      plants=[(2,10),(4,9)]),
 dict(n=3, title='The Whole Village', lead='The village', tension=[1,2,3,3,3,4,3,3,4,5],
      threads={'Dov': [1,4], 'Juno': [2,3], 'Mara': [3,9], 'Sela': [4,8], 'Pim': [5,10], 'Wend': [6],
               'Anselm': [7], 'Corvin': [8], 'Battlemage King': [10]},
      plants=[(1,10),(5,10)]),
 dict(n=4, title="Pim's Book", lead='Pim', tension=[2,2,3,4,3,4,3,3,4,5],
      threads={'Pim': range(1,11), 'Mara': [1,3,4,9], 'Juno': [2], 'Witch': [3], 'Sela': [5], 'Wend': [6],
               'Anselm': [7], 'Warden': [8], 'Battlemage King': [10]},
      plants=[(1,10),(3,10)]),
 dict(n=5, title='The Long Road', lead='Mara', tension=[2,3,4,3,3,4,3,3,4,5],
      threads={'Mara': range(1,11), 'Ivo': [1], 'Juno': [2], 'Witch': [3], 'Dov': [4], 'Sela': [5], 'Pim': [5,9],
               'Wend': [6], 'Bell Keeper': [7], 'Warden': [8], 'Battlemage King': [10]},
      plants=[(1,10),(2,10)]),
]

W, H = 1100, 0
LEFT, COL = 210, 76
def x(ch): return LEFT + (ch - 1) * COL + COL / 2

def draft_svg(d):
    rows = list(d['threads'].keys())
    top_curve, row_h = 120, 34
    y_curve_base = top_curve + 230
    y_threads = y_curve_base + 90
    y_moral = y_threads + row_h * len(rows) + 60
    h = y_moral + 150
    out = []
    o = out.append
    o(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" font-family="Trebuchet MS, Segoe UI, sans-serif">')
    o('<rect width="100%" height="100%" fill="#f4e7c4"/>')
    o(f'<text x="30" y="46" font-size="26" font-weight="800" fill="#2b1a12">Book 2 · draft {d["n"]}: {html.escape(d["title"])}</text>')
    o(f'<text x="30" y="72" font-size="15" fill="#2b1a12">Lead: {html.escape(d["lead"])}. Tension is shown as a curve (1 calm to 5 peak). Threads show who is in each chapter.</text>')
    # acts shading
    for a0, a1, lab in [(1,3,'Act one'), (4,8,'Act two'), (9,10,'Act three')]:
        x0 = LEFT + (a0-1)*COL; x1 = LEFT + a1*COL
        o(f'<rect x="{x0}" y="{top_curve-30}" width="{x1-x0}" height="{y_moral+120-top_curve+30}" fill="#e6d09a" opacity="{0.35 if a0 != 4 else 0.15}"/>')
        o(f'<text x="{(x0+x1)/2}" y="{top_curve-36}" text-anchor="middle" font-size="13" fill="#2b1a12" font-weight="700">{lab}</text>')
    # chapter numbers
    for ch in range(1, 11):
        o(f'<text x="{x(ch)}" y="{top_curve+62}" text-anchor="middle" font-size="14" font-weight="800" fill="#2b1a12">{ch}</text>')
    # tension curve
    pts = []
    for ch, t in enumerate(d['tension'], start=1):
        y = y_curve_base - (t - 1) * 30
        pts.append((x(ch), y))
    o('<polyline fill="none" stroke="#b5482f" stroke-width="4" points="' + ' '.join(f'{px},{py}' for px, py in pts) + '"/>')
    for (px, py), t in zip(pts, d['tension']):
        o(f'<circle cx="{px}" cy="{py}" r="7" fill="#b5482f"/>')
        o(f'<text x="{px}" y="{py-12}" text-anchor="middle" font-size="12" fill="#2b1a12">{t}</text>')
    o(f'<text x="{LEFT-14}" y="{y_curve_base-120}" text-anchor="end" font-size="14" font-weight="800" fill="#2b1a12">Tension</text>')
    # plants and payoffs, drawn as arcs above the curve
    yb = top_curve + 36
    for a, b in d['plants']:
        xa, xb = x(a), x(b); cy = yb - 14 - (b - a) * 4
        o(f'<path d="M {xa} {yb} Q {(xa+xb)/2} {cy} {xb} {yb}" fill="none" stroke="#2e6f5e" stroke-width="2.5" stroke-dasharray="6 4"/>')
        o(f'<circle cx="{xa}" cy="{yb}" r="3.5" fill="#2e6f5e"/><circle cx="{xb}" cy="{yb}" r="3.5" fill="#2e6f5e"/>')
    o(f'<text x="30" y="{top_curve+40}" font-size="13" fill="#2e6f5e" font-weight="700">dashed arc: plant to payoff</text>')
    # threads
    o(f'<text x="{LEFT-14}" y="{y_threads-26}" text-anchor="end" font-size="14" font-weight="800" fill="#2b1a12">Threads</text>')
    for r, name in enumerate(rows):
        y = y_threads + r * row_h
        o(f'<rect x="{LEFT-190}" y="{y-16}" width="{COL*10+200}" height="{row_h-4}" fill="{"#f8edd0" if r%2==0 else "#efe0b8"}" opacity="0.8"/>')
        o(f'<text x="{LEFT-14}" y="{y+5}" text-anchor="end" font-size="14" fill="#2b1a12">{html.escape(name)}</text>')
        chs = set(d['threads'][name])
        for ch in range(1, 11):
            if ch in chs:
                o(f'<circle cx="{x(ch)}" cy="{y}" r="8" fill="#d6a21e" stroke="#2b1a12" stroke-width="1.5"/>')
    # morals
    o(f'<text x="{LEFT-14}" y="{y_moral-10}" text-anchor="end" font-size="14" font-weight="800" fill="#2b1a12">Moral</text>')
    for ch in range(1, 11):
        o(f'<text x="{x(ch)}" y="{y_moral+8}" text-anchor="middle" font-size="12" fill="#2b1a12" font-weight="700">{ch}</text>')
        words = MORALS[ch-1].split()
        o(f'<text x="{x(ch)}" y="{y_moral+28}" text-anchor="middle" font-size="11.5" fill="#2b1a12">{html.escape(" ".join(words[:2]))}</text>')
        o(f'<text x="{x(ch)}" y="{y_moral+44}" text-anchor="middle" font-size="11.5" fill="#2b1a12">{html.escape(" ".join(words[2:]))}</text>')
    o('</svg>')
    return h, '\n'.join(out)

def main():
    os.makedirs(OUT, exist_ok=True)
    links = []
    for d in DRAFTS:
        h, svg = draft_svg(d)
        name = 'draft-%d.svg' % d['n']
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
            f.write(svg)
        links.append((name, d['title'], d['lead']))
    items = '\n'.join(f'<li><a href="{n}">Draft {i+1}: {html.escape(t)}</a> <small>(lead: {html.escape(l)})</small></li>' for i, (n, t, l) in enumerate(links))
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Book 2 schematics</title>
<style>body{{font-family:Trebuchet MS,Segoe UI,sans-serif;background:#f4e7c4;color:#2b1a12;max-width:900px;margin:24px auto;padding:0 16px}}img{{max-width:100%}}a{{color:#2b1a12;font-weight:700}}</style>
</head><body><h1>Book 2: narrative schematics</h1><p>One schematic per outline draft in <code>outline-drafts/</code>. Tension curve, character threads, morals and plants.</p><ul>{items}</ul></body></html>'''
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    print('wrote', len(links), 'schematics to', OUT)

if __name__ == '__main__':
    main()
