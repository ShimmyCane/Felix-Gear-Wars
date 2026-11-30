#!/usr/bin/env python3
"""Internal version control for each asset's voxels.

Every asset file (assets/specs/<id>.json) carries:
  version        e.g. "1.2.0"
  content_hash   a hash of the parts and animations (the authored content)
  voxels         the baked voxel list the page and the gallery draw: [x, y, z, "#rrggbb", tag]
  history        one entry per version: version, date, hash, note

When the content hash changes, the patch number goes up and a history entry is added, so every
change to an asset's voxels is recorded in its own file. Unchanged content keeps its version.

Run:  python3 tools/version_assets.py            (stamps every file in assets/specs)
Or call stamp(spec, previous) from another tool (tools/asset_starter.py does this).
"""
import datetime
import glob
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS_DIR = os.path.join(HERE, '..', 'assets', 'specs')
S = 10


def voxelize(spec):
    """The voxels of the base model, as sorted (x, y, z, colour, tag). Later parts overwrite earlier ones."""
    vox = {}
    for p in spec['parts']:
        c = int(p['c'][1:], 16)
        if p['s'] == 'box':
            x0, y0, z0, x1, y1, z1 = p['p']
            for z in range(z0, z1):
                for y in range(y0, y1):
                    for x in range(x0, x1):
                        vox[(x, y, z)] = (c, p['t'])
        else:
            cx, cy, cz, rx, ry, rz = p['p']
            for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                        dx, dy, dz = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry, (z + 0.5 - cz) / rz
                        if dx * dx + dy * dy + dz * dz <= 1 and 0 <= x < S and 0 <= y < S and z >= 0:
                            vox[(x, y, z)] = (c, p['t'])
    return sorted((x, y, z, c, t) for (x, y, z), (c, t) in vox.items())


def content_hash(spec):
    canon = json.dumps({'parts': spec['parts'], 'anims': spec['anims']}, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canon.encode('utf-8')).hexdigest()[:16]


def bump_patch(version):
    major, minor, patch = (int(n) for n in version.split('.'))
    return '%d.%d.%d' % (major, minor, patch + 1)


def stamp(spec, previous=None, note=None, today=None):
    """Return spec with its voxels, hash, version and history brought up to date."""
    today = today or datetime.date.today().isoformat()
    h = content_hash(spec)
    vox = voxelize(spec)
    spec['voxels'] = [[x, y, z, '#%06x' % c, t] for (x, y, z, c, t) in vox]
    spec['voxel_count'] = len(vox)
    history = list(previous.get('history', [])) if previous else []
    if not history:
        version = '1.0.0'
        history = [{'version': version, 'date': today, 'hash': h, 'note': note or 'first version'}]
    elif history[-1]['hash'] != h:
        version = bump_patch(history[-1]['version'])
        history.append({'version': version, 'date': today, 'hash': h,
                        'note': note or 'content changed (parts or animations)'})
    else:
        version = history[-1]['version']
    spec['version'] = version
    spec['content_hash'] = h
    spec['history'] = history
    return spec


def main():
    for path in sorted(glob.glob(os.path.join(SPECS_DIR, '*.json'))):
        with open(path) as fh:
            spec = json.load(fh)
        before = spec.get('version')
        stamp(spec, previous=spec)
        with open(path, 'w') as fh:
            json.dump(spec, fh, indent=1)
            fh.write('\n')
        change = '' if before == spec['version'] else '  (was %s)' % before
        print('%-12s v%s  %d voxels%s' % (spec['id'], spec['version'], spec['voxel_count'], change))


if __name__ == '__main__':
    main()
