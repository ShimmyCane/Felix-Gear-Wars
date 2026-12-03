"""Builds the review page for the Campaign 4 hi-res buildings from tools/c4_hires_page.html.

The page draws with the asset viewer's own code: the geometry and sprite-baking section of tools/inspector_template.html is copied in
as it stands, with six changes so a 40-voxel-per-cell building keeps its detail (the viewer caps a drawing at 24 voxels to the cell):
  1. LOD 24 -> 96 (no grouping of voxels into blocks),
  2. the drawing may be taller than it is wide (the viewer clips at the grid width),
  3. the thin outline that hides seams is finer at large sizes,
  4. a smaller sprite cache (each sprite is bigger),
  5. room above the far corner of the ground for low drawings (they were clipped),
  6. a drawing may hold several tags on one voxel (poses, crop stages and glow overlap); one voxel per tag is kept, the later part wins.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
START = '// ---- Geometry.'
END = '// ---- The world, turned around its middle'


def engine():
    with open(os.path.join(HERE, 'inspector_template.html')) as fh:
        t = fh.read()
    a, b = t.index(START), t.index(END)
    e = t[a:b]
    patches = [
        ('const LOD = 24;', 'const LOD = 96;'),
        ('x >= g.G || y >= g.G || z >= g.G', 'x >= g.G || y >= g.G || z >= g.G * 2'),
        ('const outline = G <= 16;', 'const outline = true;'),
        ('k.lineWidth = 0.35;', 'k.lineWidth = G <= 16 ? 0.35 : 0.1;'),
        ('const CACHE_MAX = 240;', 'const CACHE_MAX = 90;'),
        ('const OY = maxZ * VS + 6,', 'const OY = maxZ * VS + G * HH + 6,'),
        # 5. state tags (poses, crop stages, glow) overlap in space: keep a voxel per tag, and let the later part win when drawn
        ('function voxelizeParts(spec, F) {\n    const map = new Map();', 'function voxelizeParts(spec, F) {\n    const map = new Map();\n    let ord = 0;'),
        ('out.push({ x: x, y: y, z: z, c: v.c });', 'out.push({ x: x, y: y, z: z, c: v.c, n: v.n || 0 });'),
        ('    return out;\n  }\n\n  // ---- Sprite baking', '    const seen = new Map();\n    for (const v of out) { const q = v.x + g.G * (v.y + g.G * v.z), o = seen.get(q); if (!o || v.n >= o.n) seen.set(q, v); }\n    return Array.from(seen.values());\n  }\n\n  // ---- Sprite baking'),
    ]
    for old, new in patches:
        if old not in e:
            raise SystemExit('the viewer code changed: cannot find ' + old)
        e = e.replace(old, new)
    key = "map.set(x + ',' + y + ',' + z, { x: x, y: y, z: z, c: c, t: p.t });"
    if e.count(key) != 2:
        raise SystemExit('the viewer code changed: voxelizeParts')
    e = e.replace(key, "map.set(x + ',' + y + ',' + z + ',' + p.t, { x: x, y: y, z: z, c: c, t: p.t, n: ord++ });")
    return e


def build(specs, olds, viewer_dir, groups):
    """index.html (small: the groups and names) and one data/<id>.js for every asset, loaded when it is called."""
    with open(os.path.join(HERE, 'c4_hires_page.html')) as fh:
        page = fh.read()
    assets = dict(specs)
    assets.update(olds)
    data = {'names': {k: v['name'] for k, v in assets.items()}, 'groups': groups}
    page = page.replace('/*__ENGINE__*/', engine())
    page = page.replace('__DATA__', json.dumps(data, separators=(',', ':')))
    os.makedirs(viewer_dir, exist_ok=True)
    ddir = os.path.join(viewer_dir, 'data')
    os.makedirs(ddir, exist_ok=True)
    for f in os.listdir(ddir):
        if f.endswith('.js'):
            os.remove(os.path.join(ddir, f))
    total = 0
    for aid, spec in assets.items():
        body = 'FGW_ASSET(' + json.dumps(spec, separators=(',', ':')) + ');\n'
        with open(os.path.join(ddir, aid + '.js'), 'w') as fh:
            fh.write(body)
        total += len(body)
    out = os.path.join(viewer_dir, 'index.html')
    with open(out, 'w') as fh:
        fh.write(page)
    print('wrote %s (%.0f KB) and %d data files (%.1f MB)' % (os.path.relpath(out), len(page) / 1e3, len(assets), total / 1e6))


def build_bundle(specs, olds, groups, keys, out_path, title, intro):
    """One self-contained page (every asset inside it, nothing to load) for just the groups in `keys`: for a review you send on its own."""
    with open(os.path.join(HERE, 'c4_hires_page.html')) as fh:
        page = fh.read()
    sub = {k: groups[k] for k in keys}
    ids = set()
    for g in sub.values():
        ids.update(g['ids'])
        if g.get('old'):
            ids.add(g['old'])
    assets = dict(specs)
    assets.update(olds)
    inline = [assets[i] for i in sorted(ids) if i in assets]
    data = {'names': {i['id']: i['name'] for i in inline}, 'groups': sub, 'inline': inline}
    page = page.replace('/*__ENGINE__*/', engine())
    page = page.replace('__DATA__', json.dumps(data, separators=(',', ':')))
    page = page.replace('<title>Asset viewer v2</title>', '<title>%s</title>' % title)
    page = page.replace('<h1>Asset viewer v2</h1>', '<h1>%s</h1>' % title)
    import re
    page = re.sub(r'(<h1>[^<]*</h1>\n<p class="muted">).*?(</p>)', lambda m: m.group(1) + intro + m.group(2), page, count=1, flags=re.S)
    with open(out_path, 'w') as fh:
        fh.write(page)
    print('wrote %s (%.1f MB, %d assets inside)' % (os.path.relpath(out_path), len(page) / 1e6, len(inline)))
