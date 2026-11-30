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


# ---- Test worlds, made for each asset from its own animations ----
# Who it plays with: a partner asset for each one (fights, visits, work). Any asset not listed
# gets a default partner (a man, or the first asset available).
PARTNERS = {'boar': 'archer', 'bunny': 'child', 'archer': 'boar', 'soldier': 'boar',
            'child': 'bunny', 'elder': 'child', 'lumberjack': 'tree', 'man': 'mill',
            'woman': 'storage', 'tree': 'lumberjack', 'mill': 'man', 'storage': 'woman',
            'log': 'lumberjack', 'plank': 'man', 'arrow': 'boar'}
WORK = ('chop', 'hammer', 'mine', 'stock')


def build_worlds(specs, order):
    """Scripted worlds for each asset: still, free movement, fighting or working, falling, a visit."""
    worlds = []
    for aid in order:
        s = specs[aid]
        anims = s['anims']
        kind = s['kind']
        name = s['name']
        partner = PARTNERS.get(aid)
        if partner not in specs or partner == aid:
            partner = next((x for x in order if x != aid and specs[x]['kind'] in ('worker', 'villager', 'animal', 'soldier', 'archer')), order[0])
        pname = specs[partner]['name']
        mobile = 'walk' in anims and kind in ('worker', 'villager', 'soldier', 'archer', 'animal')
        start = [{'as': 'self', 'id': aid, 'x': 3.5, 'y': 3.5, 'H': 0},
                 {'as': 'partner', 'id': partner, 'x': 5.5, 'y': 5.5, 'H': 180}]

        def add(suffix, title, description, tracks, grid=7, st=start):
            worlds.append({'id': aid + '-' + suffix, 'asset': aid, 'group': name, 'name': title, 'description': description,
                           'grid': grid, 'start': st, 'tracks': tracks})

        # 1. Standing still.
        still = [{'do': 'act', 'who': 'self', 'anim': 'inspect', 'secs': 2.0}] if 'inspect' in anims else []
        still += [{'do': 'act', 'who': 'self', 'anim': 'idle' if kind not in ('building',) or 'work' not in anims else 'work', 'secs': 4.0}]
        add('still', name + ': standing still',
            'Stands still for a few seconds' + (', looking at its tool.' if 'inspect' in anims else '.'),
            {'self': still, 'captions': [{'do': 'say', 'text': name + ' stands still.', 'secs': 4.0}]})

        # 2. Free movement: walks a square, turns, and runs a leg if it can run.
        if mobile:
            leg = 'run' if 'run' in anims else 'walk'
            path = [{'do': 'walk', 'who': 'self', 'x': 1.5, 'y': 1.5},
                    {'do': 'walk', 'who': 'self', 'x': 5.5, 'y': 1.5},
                    {'do': 'run', 'who': 'self', 'x': 5.5, 'y': 5.5, 'anim': leg},
                    {'do': 'walk', 'who': 'self', 'x': 1.5, 'y': 5.5},
                    {'do': 'walk', 'who': 'self', 'x': 3.5, 'y': 3.5}]
            add('move', name + ': free movement',
                'Walks a square, turns at each corner' + (', then runs a leg.' if 'run' in anims else '.'),
                {'self': path, 'captions': [{'do': 'say', 'text': name + ' walks, turns and runs.', 'secs': 6.0}]})

        # 3. Fighting, shooting or working on something.
        if 'shoot' in anims:
            enemy = 'boar' if 'boar' in specs and aid != 'boar' else partner
            start3 = [{'as': 'self', 'id': aid, 'x': 1.5, 'y': 3.5, 'H': 90},
                      {'as': 'partner', 'id': enemy, 'x': 5.5, 'y': 3.5, 'H': -90}]
            add('shoot', name + ': shoots',
                'Draws, lets an arrow go toward the other, and the other runs off.',
                {'self': [{'do': 'act', 'who': 'self', 'anim': 'draw'}, {'do': 'wait', 'secs': 0.4},
                          {'do': 'shoot', 'who': 'self'}, {'do': 'act', 'who': 'self', 'anim': 'idle', 'secs': 1.0}],
                 'partner': [{'do': 'wait', 'secs': 3.0}, {'do': 'hit', 'who': 'partner'},
                             {'do': 'run', 'who': 'partner', 'x': 6.5, 'y': 3.5, 'anim': 'flee'}],
                 'captions': [{'do': 'say', 'text': name + ' takes aim.', 'secs': 2.5},
                              {'do': 'say', 'text': 'It lets go.', 'secs': 3.0}]},
                st=start3)
        elif 'attack' in anims:
            enemy = 'boar' if aid != 'boar' and 'boar' in specs else partner
            start3 = [{'as': 'self', 'id': aid, 'x': 2.5, 'y': 3.5, 'H': 90},
                      {'as': 'partner', 'id': enemy, 'x': 6.0, 'y': 3.5, 'H': -90}]
            add('fight', name + ': fights',
                'Runs at the other, strikes, and the other is hit.',
                {'self': [{'do': 'face', 'who': 'self', 'x': 6.0, 'y': 3.5},
                          {'do': 'run', 'who': 'self', 'x': 4.6, 'y': 3.5, 'anim': 'run'},
                          {'do': 'act', 'who': 'self', 'anim': 'attack'},
                          {'do': 'act', 'who': 'self', 'anim': 'idle', 'secs': 1.0}],
                 'partner': [{'do': 'wait', 'secs': 1.8}, {'do': 'hit', 'who': 'partner'},
                             {'do': 'act', 'who': 'partner', 'anim': 'idle', 'secs': 1.0}],
                 'captions': [{'do': 'say', 'text': name + ' charges in.', 'secs': 2.0},
                              {'do': 'say', 'text': 'A strike!', 'secs': 3.0}]},
                st=start3)
        elif any(a in anims for a in WORK):
            work = next(a for a in ('chop', 'hammer', 'mine', 'stock') if a in anims)
            add('work', name + ': at work',
                'Goes to the other and works on it.',
                {'self': [{'do': 'walk', 'who': 'self', 'x': 4.2, 'y': 4.2},
                          {'do': 'act', 'who': 'self', 'anim': work, 'secs': 4.0}],
                 'partner': [{'do': 'act', 'who': 'partner', 'anim': 'idle', 'secs': 6.0}],
                 'captions': [{'do': 'say', 'text': name + ' gets to work.', 'secs': 4.0}]})

        # 4. Falling: is hit and stays down.
        if 'die' in anims:
            attacker = 'soldier' if 'soldier' in specs and aid != 'soldier' else partner
            st4 = [{'as': 'self', 'id': aid, 'x': 3.5, 'y': 3.5, 'H': 0},
                   {'as': 'partner', 'id': attacker, 'x': 5.5, 'y': 3.5, 'H': 180}]
            add('fall', name + ': falls',
                'Is hit, falls over, and stays down.',
                {'self': [{'do': 'wait', 'secs': 1.6}, {'do': 'hit', 'who': 'self'}, {'do': 'die', 'who': 'self'}],
                 'partner': [{'do': 'wait', 'secs': 0.8}, {'do': 'act', 'who': 'partner', 'anim': 'attack' if 'attack' in specs[attacker]['anims'] else 'idle', 'secs': 0.8}],
                 'captions': [{'do': 'say', 'text': name + ' is struck.', 'secs': 2.4},
                              {'do': 'say', 'text': 'It falls and stays down.', 'secs': 3.0}]},
                st=st4)

        # 5. A visit: the partner comes up, looks, and goes off.
        if partner != aid:
            add('visit', name + ': with ' + pname.lower(),
                pname + ' comes up, looks, and walks away.',
                {'partner': [{'do': 'walk', 'who': 'partner', 'x': 4.5, 'y': 4.5},
                             {'do': 'act', 'who': 'partner', 'anim': 'inspect', 'secs': 1.5},
                             {'do': 'walk', 'who': 'partner', 'x': 5.5, 'y': 1.5}],
                 'self': [{'do': 'face', 'who': 'self', 'x': 5.5, 'y': 5.5}, {'do': 'act', 'who': 'self', 'anim': 'idle', 'secs': 6.0}],
                 'captions': [{'do': 'say', 'text': pname + ' comes to see.', 'secs': 3.0},
                              {'do': 'say', 'text': 'Then goes on its way.', 'secs': 3.0}]})
    return worlds


# Levels by type of asset: a new asset lands in the level for its kind, or in "Other" when its kind is new.
LEVEL_RULES = [
    ('people', 'Level 1: The people', 'Workers, villagers, soldiers and archers.',
     ['worker', 'villager', 'soldier', 'archer']),
    ('wild', 'Level 2: The wild', 'The animals of the valley.', ['animal']),
    ('places', 'Level 3: The places', 'Buildings and growing things.', ['building', 'plant']),
    ('goods', 'Level 4: The goods', 'Things that are made and carried, and what flies.', ['item', 'projectile']),
]


def categorize(specs, order):
    """Levels (categories) with their assets, from each asset's kind. Unknown kinds go to Other."""
    known = {k for _, _, _, kinds in LEVEL_RULES for k in kinds}
    levels = []
    for key, name, blurb, kinds in LEVEL_RULES:
        ids = [a for a in order if specs[a]['kind'] in kinds]
        if ids:
            levels.append({'id': key, 'name': name, 'blurb': blurb, 'ids': ids})
    rest = [a for a in order if specs[a]['kind'] not in known]
    if rest:
        levels.append({'id': 'other', 'name': 'Level 5: Other', 'blurb': 'Anything whose kind has no level yet.', 'ids': rest})
    return levels


def load_specs():
    specs = {}
    for path in sorted(glob.glob(os.path.join(SPECS_DIR, '*.json'))):
        with open(path) as fh:
            spec = json.load(fh)
        specs[spec['id']] = spec
    order = sorted(specs, key=lambda k: (specs[k]['kind'], specs[k]['name']))
    for path in sorted(glob.glob(os.path.join(ASSETS_DIR, 'variants', '*.json'))):
        with open(path) as fh:
            spec = json.load(fh)
        specs[spec['id'] + '@' + str(spec['footprint'])] = spec
    return {'assets': specs, 'order': order, 'worlds': build_worlds(specs, order)}


def write_index(data):
    lines = ['# Assets', '',
             'Generated by `tools/make_inspector.py` from `assets/specs/*.json`. Read `schematic.md` for',
             'how these are described and animated. Open `inspector.html` to see them move, and',
             '`gallery/index.html` for still pictures.', '']
    for aid in data['order']:
        s = data['assets'][aid]
        lines += ['## %s  (`%s`)' % (s['name'], aid), '',
                  '*Kind:* %s. %s' % (s['kind'], s['description']), '',
                  '*Version:* %s · %d voxels · content %s. History: %s' % (
                      s.get('version', '?'), s.get('voxel_count', 0), s.get('content_hash', '?'),
                      '; '.join('%s (%s): %s' % (h['version'], h['date'], h['note']) for h in s.get('history', []))), '']
        if s.get('speed'):
            lines += ['*Speed:* walk %s, run %s cells a second.' % (s['speed'].get('walk', '-'), s['speed'].get('run', '-')), '']
        lines += ['| Animation | Frames | Frames a second | Loops | What it looks like |',
                  '|---|---|---|---|---|']
        for name, a in s['anims'].items():
            lines.append('| `%s` | %d | %s | %s | %s |' % (name, a['frames'], a['fps'],
                                                       'yes' if a['loop'] else 'no', a['text']))
        lines.append('')
    lines += ['## Test worlds', '', 'Scripted playthroughs (the "Test world" menu in the inspector). Defined in `tools/make_inspector.py`.', '']
    for w in data['worlds']:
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
    """The stored voxel list of the asset file: {(x, y, z): (colour, tag)}."""
    key = spec['id']
    if key not in _base:
        _base[key] = {(v[0], v[1], v[2]): (hex_int(v[3]), v[4]) for v in spec['voxels']}
    return _base[key]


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


WOODY_IDS = ['tree', 'lumberjack', 'mill', 'storage', 'man', 'log', 'plank']


def index_data(data):
    """The index every page uses: levels, names, and the list of test worlds (no voxels)."""
    return {
        'order': data['order'],
        'names': {k: v['name'] for k, v in data['assets'].items()},
        'categories': categorize(data['assets'], data['order']),
        'worldIndex': [{'id': w['id'], 'name': w['name'], 'group': w['group'], 'asset': w['asset']} for w in data['worlds']],
        'woody': WOODY_IDS,
    }


def write_inspector(data):
    full = dict(index_data(data), assets=data['assets'], worlds=data['worlds'])
    payload = json.dumps(full, separators=(',', ':'))
    with open(TEMPLATE) as fh:
        html = fh.read().replace('<!--__INDEX_SCRIPT__-->', '').replace('__DATA__', payload)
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
          (len(data['order']), len(data['worlds']), ', and the gallery in assets/gallery/' if made else ''))


if __name__ == '__main__':
    main()
