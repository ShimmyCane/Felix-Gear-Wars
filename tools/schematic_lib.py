"""Shared drawing for schematic diagrams (SVG, parchment style). Used by tools/make_planning_schematics.py and tools/make_assets.py.

    from schematic_lib import Canvas
    c = Canvas(1100, 'Title of the diagram')
    c.box(30, 90, 180, 130, 'Title', 'a short line that wraps inside the box', '#c9d9a4')
    c.arrow(212, 155, 240, 155)
    c.svg('Source: js/data.js. Made by tools/make_planning_schematics.py.')
"""
import math
from xml.sax.saxutils import escape

INK = '#2b1a12'
PAPER = '#f4e7c4'
RED = '#b5482f'
# box colours by role, reused across diagrams so a reader can tell the parts apart
FILL = {'home': '#c9d9a4', 'open': '#e8d7a0', 'gold': '#f0c85a', 'stone': '#cdb8a0', 'water': '#a9c7d6', 'red': '#e9b3a0', 'plain': '#f8edd0'}


def wrap(text, size, width):
    """Split text into lines that fit in a box of the given width (characters are about 0.55 em wide)."""
    per = max(8, int((width - 16) / (0.55 * size)))
    words, lines, cur = str(text).split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > per and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur: lines.append(cur)
    return lines


class Canvas:
    def __init__(self, width, title, subtitle=None):
        self.w = width
        self.parts = []
        self.h = 0
        self.title = title
        self.subtitle = subtitle

    def text(self, x, y, s, size=14, weight=400, anchor='start', fill=INK, italic=False, opacity=1):
        style = ' font-style="italic"' if italic else ''
        self.parts.append('<text x="%d" y="%d" font-size="%s" font-weight="%d" text-anchor="%s" fill="%s"%s opacity="%s">%s</text>'
                          % (x, y, size, weight, anchor, fill, style, opacity, escape(str(s))))

    def box(self, x, y, w, h, title, sub='', fill=FILL['plain'], title_size=15, sub_size=12, extra=None):
        """A rounded box. Title first (bold), then the sub-lines wrapped to the box width. extra: lines at the bottom (smaller, bold)."""
        self.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, w, h, fill, INK))
        y0 = y + 24
        for line in wrap(title, title_size, w):
            self.text(x + w // 2, y0, line, title_size, 700, 'middle'); y0 += title_size + 4
        for line in wrap(sub, sub_size, w) if sub else []:
            self.text(x + w // 2, y0 + 4, line, sub_size, 400, 'middle'); y0 += sub_size + 3
        for line in (extra or []):
            self.text(x + w // 2, y + h - 12, line, sub_size - 1, 700, 'middle', RED)

    def arrow(self, x1, y1, x2, y2, dashed=False, colour=INK):
        dash = ' stroke-dasharray="6 5"' if dashed else ''
        self.parts.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"%s marker-end="url(#ah)"/>' % (x1, y1, x2, y2, colour, dash))

    def path(self, points, colour=RED, dashed=True, label=None, label_at=None):
        """An elbow line (for loops and feedback) with an arrow at the end."""
        d = 'M ' + ' L '.join('%d %d' % p for p in points)
        dash = ' stroke-dasharray="8 6"' if dashed else ''
        self.parts.append('<path d="%s" fill="none" stroke="%s" stroke-width="3"%s marker-end="url(#ah)"/>' % (d, colour, dash))
        if label:
            x, y = label_at or points[len(points) // 2]
            self.text(x, y, label, 14, 700, 'middle', colour)

    def band(self, x, y, w, h, lines, fill=FILL['gold']):
        """A wide note band for an unlock rule, a summary or a legend."""
        self.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, w, h, fill, INK))
        yy = y + 22
        for i, line in enumerate(lines):
            self.text(x + 16, yy, line, 14 if i == 0 else 13, 700 if i == 0 else 400); yy += 19

    def svg(self, footer, height=None):
        h = height or self.h or 600
        head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (self.w, h, self.w, h),
                '<defs><marker id="ah" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % INK,
                '<rect width="%d" height="%d" fill="%s"/>' % (self.w, h, PAPER)]
        head.append('<text x="30" y="42" font-size="22" font-weight="700" fill="%s">%s</text>' % (INK, escape(self.title)))
        if self.subtitle:
            head.append('<text x="30" y="66" font-size="14" fill="%s" font-style="italic">%s</text>' % (INK, escape(self.subtitle)))
        tail = ['<text x="30" y="%d" font-size="12" fill="%s">%s</text>' % (h - 16, INK, escape(footer)), '</svg>']
        return '\n'.join(head + self.parts + tail) + '\n'
