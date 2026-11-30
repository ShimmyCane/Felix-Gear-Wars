#!/usr/bin/env python3
"""Builds everything for the asset inspector from assets/specs/*.json and the test worlds below.

Writes:
  assets/inspector.html      the live page (standalone, no server, opens from file://). Turn the
                             world, animate every asset, move walkers with the joystick, and
                             play the test worlds.
  assets/gallery/<id>.png    a still picture of each asset: eight turns, then the first frame of
                             every animation. Drawn in Python (Pillow), with the same projection
                             as the page.
  assets/gallery/index.html  a static page that shows those pictures (no script).
  assets/ASSETS.md           the index of every asset and its animations.

Run:  python3 tools/make_inspector.py
Needs the standard library; the gallery pictures also need Pillow (pip install pillow).
The page draws everything in code (no image files are used by the game).
"""
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(HERE, '..', 'assets')
SPECS_DIR = os.path.join(ASSETS_DIR, 'specs')
GALLERY_DIR = os.path.join(ASSETS_DIR, 'gallery')

S = 10                       # voxels across a cell
HW, HH, VS = 3.2, 1.6, 3.2   # a voxel: half-width, half-height, height (units)
CW, CH, OY = 100, 92, 65     # a sprite canvas
CAX, CAY = 50, 65            # the ground centre inside it


# ---- The test worlds: scripted playthroughs. Each track runs its steps in order; tracks run together. ----
# Steps: walk, run, act (anim, secs), wait, say, shoot, hit, die, hide.
WORLDS = [
    {
        'id': 'hunt', 'name': 'Hunt at the edge of the wood',
        'description': 'An archer draws a bow at a wild boar that is grazing in the open. The arrow hits, and the boar runs for the trees.',
        'grid': 7,
        'start': [
            {'as': 'archer', 'id': 'archer', 'x': 1.5, 'y': 3.5, 'H': 90},
            {'as': 'boar', 'id': 'boar', 'x': 5.5, 'y': 3.5, 'H': -90},
        ],
        'tracks': {
            'archer': [
                {'do': 'act', 'who': 'archer', 'anim': 'inspect', 'secs': 1.5},
                {'do': 'act', 'who': 'archer', 'anim': 'draw'},
                {'do': 'wait', 'secs': 0.4},
                {'do': 'shoot', 'who': 'archer'},
                {'do': 'act', 'who': 'archer', 'anim': 'idle', 'secs': 1.0},
            ],
            'boar': [
                {'do': 'wait', 'secs': 2.0},
                {'do': 'walk', 'who': 'boar', 'x': 4.5, 'y': 3.5},
                {'do': 'wait', 'secs': 1.0},
                {'do': 'hit', 'who': 'boar'},
                {'do': 'run', 'who': 'boar', 'x': 6.5, 'y': 3.5, 'anim': 'flee'},
            ],
            'captions': [
                {'do': 'say', 'text': 'Hunting at the edge of the wood.', 'secs': 3.0},
                {'do': 'say', 'text': 'The archer lets go.', 'secs': 2.0},
                {'do': 'say', 'text': 'A hit! The boar runs for the trees.', 'secs': 3.0},
            ],
        },
    },
    {
        'id': 'market', 'name': 'A morning at the storage pile',
        'description': 'A woman carries a basket of goods to the storage pile. An older adult strolls past, a child runs by, and a man checks the tools.',
        'grid': 7,
        'start': [
            {'as': 'store', 'id': 'storage', 'x': 1.5, 'y': 5.5},
            {'as': 'woman', 'id': 'woman', 'x': 5.5, 'y': 5.5, 'H': 180},
            {'as': 'elder', 'id': 'elder', 'x': 5.5, 'y': 2.5, 'H': 0},
            {'as': 'child', 'id': 'child', 'x': 3.5, 'y': 1.5, 'H': 0},
            {'as': 'man', 'id': 'man', 'x': 3.5, 'y': 4.5, 'H': 0},
        ],
        'tracks': {
            'woman': [
                {'do': 'walk', 'who': 'woman', 'x': 2.5, 'y': 4.5, 'carry': True},
                {'do': 'act', 'who': 'woman', 'anim': 'stock', 'secs': 0},
                {'do': 'walk', 'who': 'woman', 'x': 5.5, 'y': 5.5},
            ],
            'elder': [
                {'do': 'walk', 'who': 'elder', 'x': 4.5, 'y': 2.5},
                {'do': 'act', 'who': 'elder', 'anim': 'idle', 'secs': 2.0},
                {'do': 'walk', 'who': 'elder', 'x': 5.5, 'y': 4.5},
            ],
            'child': [
                {'do': 'run', 'who': 'child', 'x': 5.5, 'y': 0.5, 'anim': 'run'},
                {'do': 'run', 'who': 'child', 'x': 1.5, 'y': 0.5, 'anim': 'run'},
                {'do': 'act', 'who': 'child', 'anim': 'idle', 'secs': 1.0},
            ],
            'man': [
                {'do': 'act', 'who': 'man', 'anim': 'inspect', 'secs': 3.0},
                {'do': 'act', 'who': 'man', 'anim': 'hammer', 'secs': 2.0},
            ],
            'captions': [
                {'do': 'say', 'text': 'Morning at the storage pile.', 'secs': 3.0},
                {'do': 'say', 'text': 'The woman carries a basket of goods.', 'secs': 3.0},
                {'do': 'say', 'text': 'The child runs by. The man checks the tools.', 'secs': 4.0},
            ],
        },
    },
    {
        'id': 'guard', 'name': 'A boar charges the guard',
        'description': 'A wild boar charges. The soldier braces behind a shield, strikes, and the boar falls.',
        'grid': 7,
        'start': [
            {'as': 'soldier', 'id': 'soldier', 'x': 2.5, 'y': 3.5, 'H': 90},
            {'as': 'boar', 'id': 'boar', 'x': 6.2, 'y': 3.5, 'H': -90},
        ],
        'tracks': {
            'soldier': [
                {'do': 'wait', 'secs': 1.6},
                {'do': 'act', 'who': 'soldier', 'anim': 'attack', 'secs': 0},
                {'do': 'act', 'who': 'soldier', 'anim': 'idle', 'secs': 1.0},
            ],
            'boar': [
                {'do': 'wait', 'secs': 0.5},
                {'do': 'run', 'who': 'boar', 'x': 3.5, 'y': 3.5, 'anim': 'attack'},
                {'do': 'wait', 'secs': 0.6},
                {'do': 'hit', 'who': 'boar'},
                {'do': 'die', 'who': 'boar'},
            ],
            'captions': [
                {'do': 'say', 'text': 'A boar comes charging!', 'secs': 2.0},
                {'do': 'say', 'text': 'The soldier strikes.', 'secs': 2.5},
                {'do': 'say', 'text': 'Down goes the boar.', 'secs': 3.0},
            ],
        },
    },
    {
        'id': 'meadow', 'name': 'A bunny in the meadow',
        'description': 'A bunny sits, hops across the grass, and sits again. A child comes to watch.',
        'grid': 7,
        'start': [
            {'as': 'bunny', 'id': 'bunny', 'x': 1.5, 'y': 1.5, 'H': 0},
            {'as': 'child', 'id': 'child', 'x': 5.5, 'y': 5.5, 'H': 180},
        ],
        'tracks': {
            'bunny': [
                {'do': 'act', 'who': 'bunny', 'anim': 'idle', 'secs': 1.5},
                {'do': 'run', 'who': 'bunny', 'x': 3.5, 'y': 2.5, 'anim': 'hop'},
                {'do': 'act', 'who': 'bunny', 'anim': 'idle', 'secs': 1.0},
                {'do': 'run', 'who': 'bunny', 'x': 1.5, 'y': 4.5, 'anim': 'hop'},
                {'do': 'act', 'who': 'bunny', 'anim': 'idle', 'secs': 1.5},
            ],
            'child': [
                {'do': 'act', 'who': 'child', 'anim': 'inspect', 'secs': 2.0},
                {'do': 'walk', 'who': 'child', 'x': 3.5, 'y': 4.5},
                {'do': 'act', 'who': 'child', 'anim': 'idle', 'secs': 1.5},
            ],
            'captions': [
                {'do': 'say', 'text': 'A bunny sits in the meadow.', 'secs': 3.0},
                {'do': 'say', 'text': 'It hops off across the grass.', 'secs': 3.0},
                {'do': 'say', 'text': 'A child comes to watch.', 'secs': 3.0},
            ],
        },
    },
]


def load_specs():
    specs = {}
    for path in sorted(glob.glob(os.path.join(SPECS_DIR, '*.json'))):
        with open(path) as fh:
            spec = json.load(fh)
        specs[spec['id']] = spec
    order = sorted(specs, key=lambda k: (specs[k]['kind'], specs[k]['name']))
    return {'assets': specs, 'order': order, 'worlds': WORLDS}


def write_index(data):
    lines = ['# Assets', '',
             'Generated by `tools/make_inspector.py` from `assets/specs/*.json`. Read `schematic.md` for',
             'how these are described and animated. Open `inspector.html` to see them move, and',
             '`gallery/index.html` for still pictures.', '']
    for aid in data['order']:
        s = data['assets'][aid]
        lines += ['## %s  (`%s`)' % (s['name'], aid), '',
                  '*Kind:* %s. %s' % (s['kind'], s['description']), '']
        if s.get('speed'):
            lines += ['*Speed:* walk %s, run %s cells a second.' % (s['speed'].get('walk', '-'), s['speed'].get('run', '-')), '']
        lines += ['| Animation | Frames | Frames a second | Loops | What it looks like |',
                  '|---|---|---|---|---|']
        for name, a in s['anims'].items():
            lines.append('| `%s` | %d | %s | %s | %s |' % (name, a['frames'], a['fps'],
                                                       'yes' if a['loop'] else 'no', a['text']))
        lines.append('')
    lines += ['## Test worlds', '', 'Scripted playthroughs (the "Test world" menu in the inspector). Defined in `tools/make_inspector.py`.', '']
    for w in WORLDS:
        lines += ['### %s  (`%s`)' % (w['name'], w['id']), '', w['description'], '']
    with open(os.path.join(ASSETS_DIR, 'ASSETS.md'), 'w') as fh:
        fh.write('\n'.join(lines))


# ---- Still pictures in Python (Pillow), with the same projection as the page ----

def hex_int(c):
    return int(c[1:], 16)


def shade_rgba(c, f):
    r = min(255, ((c >> 16) & 255) * f)
    g = min(255, ((c >> 8) & 255) * f)
    b = min(255, (c & 255) * f)
    return (int(r), int(g), int(b), 255)


_base = {}


def base_voxels(spec):
    key = spec['id']
    if key in _base:
        return _base[key]
    vox = {}
    for p in spec['parts']:
        c = hex_int(p['c'])
        if p['s'] == 'box':
            x0, y0, z0, x1, y1, z1 = p['p']
            for z in range(z0, z1):
                for y in range(y0, y1):
                    for x in range(x0, x1):
                        vox[(x, y, z)] = (c, p['t'])
        else:
            cx, cy, cz, rx, ry, rz = p['p']
            for z in range(int(math.floor(cz - rz)), int(cz + rz) + 1):
                for y in range(int(math.floor(cy - ry)), int(cy + ry) + 1):
                    for x in range(int(math.floor(cx - rx)), int(cx + rx) + 1):
                        dx, dy, dz = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry, (z + 0.5 - cz) / rz
                        if dx * dx + dy * dy + dz * dz <= 1:
                            vox[(x, y, z)] = (c, p['t'])
    _base[key] = vox
    return vox


def frame_voxels(spec, anim, frame):
    A = spec['anims'].get(anim) or spec['anims']['idle']
    out = []
    for (x, y, z), (c, t) in base_voxels(spec).items():
        dx = dy = dz = 0
        offs = A['o'].get(t)
        if offs:
            dx, dy, dz = offs[min(frame, len(offs) - 1)]
        nx, ny, nz = x + dx, y + dy, z + dz
        if 0 <= nx < S and 0 <= ny < S and 0 <= nz < 12:
            out.append((nx, ny, nz, c))
    return out


def bake_image(spec, anim, frame, phi, scale):
    from PIL import Image, ImageDraw
    img = Image.new('RGBA', (CW * scale, CH * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cs, sn = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    faces = []
    for x, y, z, c in frame_voxels(spec, anim, frame):
        px, py = x + 0.5 - 5, y + 0.5 - 5
        depth = (px * cs - py * sn) + (px * sn + py * cs)

        def P(i, j, kk, x=x, y=y, z=z):
            qx, qy, zz = x + i - 5, y + j - 5, z + kk
            rx, ry = qx * cs - qy * sn, qx * sn + qy * cs
            return ((CAX + (rx - ry) * HW) * scale, (OY + (rx + ry) * HH - zz * VS) * scale)

        sides = [
            ((1, 0), [P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)]),
            ((-1, 0), [P(0, 0, 0), P(0, 1, 0), P(0, 1, 1), P(0, 0, 1)]),
            ((0, 1), [P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)]),
            ((0, -1), [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)]),
        ]
        for n, quad in sides:
            nx, ny = n[0] * cs - n[1] * sn, n[0] * sn + n[1] * cs
            if nx + ny <= 0:
                continue
            factor = 0.86 if (nx - ny) < 0 else 0.66
            faces.append((depth, z, 0, quad, shade_rgba(c, factor)))
        faces.append((depth, z, 1, [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], shade_rgba(c, 1.12)))
    faces.sort(key=lambda f: (f[0], f[1], f[2]))
    for _, _, _, quad, col in faces:
        d.polygon([(p[0], p[1]) for p in quad], fill=col, outline=col)
    return img


def make_gallery(data):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print('Pillow not installed: skipping the gallery pictures (pip install pillow)')
        return False
    os.makedirs(GALLERY_DIR, exist_ok=True)
    scale = 2
    cell_w, cell_h = CW * scale, CH * scale
    paper = (244, 234, 214, 255)
    ink = (63, 50, 36, 255)
    font = ImageFont.load_default()
    angles = [0, 45, 90, 135, 180, 225, 270, 315]
    items = []
    for aid in data['order']:
        spec = data['assets'][aid]
        names = list(spec['anims'].keys())
        rows = [[('%d deg' % a, spec, 'idle', 0, a) for a in angles]]
        for i in range(0, len(names), 8):
            rows.append([(n, spec, n, 0, 0) for n in names[i:i + 8]])
        width = max(len(r) for r in rows) * cell_w
        height = 22 + len(rows) * (cell_h + 18)
        img = Image.new('RGBA', (width, height), paper)
        dr = ImageDraw.Draw(img)
        dr.text((8, 4), '%s (%s): the turns, then each animation' % (spec['name'], aid), fill=ink, font=font)
        for r, row in enumerate(rows):
            for c, (label, sp, anim, frame, phi) in enumerate(row):
                y = 22 + r * (cell_h + 18)
                x = c * cell_w
                img.alpha_composite(bake_image(sp, anim, frame, phi, scale), (x, y))
                dr.text((x + 4, y + cell_h + 2), label, fill=ink, font=font)
        img.convert('RGB').save(os.path.join(GALLERY_DIR, aid + '.png'), optimize=True)
        items.append('<figure><img src="%s.png" alt="%s"><figcaption><strong>%s</strong> · %s</figcaption></figure>'
                     % (aid, spec['name'], spec['name'], spec['description']))
    html = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Asset gallery</title><style>'
            'body{margin:0;padding:16px;background:#f4ead6;color:#3f3224;font-family:system-ui,sans-serif}'
            'h1{font-size:20px}figure{margin:0 0 22px;background:#fffaf0;border:2px solid #b99a6b;border-radius:10px;padding:8px;overflow:auto}'
            'img{display:block;max-width:none}figcaption{font-size:14px;margin-top:6px}'
            '</style></head><body><h1>Asset gallery</h1>'
            '<p>Still pictures made by tools/make_inspector.py. Each row shows the turns, then each animation.</p>'
            + ''.join(items) + '</body></html>')
    with open(os.path.join(GALLERY_DIR, 'index.html'), 'w') as fh:
        fh.write(html)
    return True


# ---- The live page: the template file, filled with the data ----

TEMPLATE = os.path.join(HERE, 'inspector_template.html')


def write_inspector(data):
    payload = json.dumps(data, separators=(',', ':'))
    with open(TEMPLATE) as fh:
        html = fh.read().replace('__DATA__', payload)
    with open(os.path.join(ASSETS_DIR, 'inspector.html'), 'w') as fh:
        fh.write(html)


def main():
    data = load_specs()
    if not data['assets']:
        raise SystemExit('No specs in assets/specs. Run tools/asset_starter.py first.')
    write_inspector(data)
    write_index(data)
    made = make_gallery(data)
    print('wrote assets/inspector.html and assets/ASSETS.md for %d assets, %d test worlds%s' %
          (len(data['order']), len(WORLDS), ', and the gallery in assets/gallery/' if made else ''))


if __name__ == '__main__':
    main()
