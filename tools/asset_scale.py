#!/usr/bin/env python3
"""Scales every asset to another voxel footprint, so the viewer can be tested at any size.

An asset drawn on a 10 x 10 footprint can be made at 20 or 200 voxels across. Every coordinate
in its parts and every animation offset is multiplied by footprint / 10 (rounded), so the
picture stays the same and only the resolution changes. Writes
assets/variants/<id>@<footprint>.json. These variants carry their parts and animations only;
the viewer makes the voxels from the parts when the footprint is not 10.

Run:  python3 tools/asset_scale.py            (writes the 20-voxel (high quality) variant of every asset)
      python3 tools/asset_scale.py 64         (one other footprint)
"""
import copy
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS_DIR = os.path.join(HERE, '..', 'assets', 'specs')
VARIANTS_DIR = os.path.join(HERE, '..', 'assets', 'variants')
BASE = 10
SIZES = [20]          # the high-quality size; the low quality is the 10-voxel file itself


def _r(v, k):
    return int(round(v * k))


def scale_spec(spec, footprint):
    """A copy of spec at the given footprint (in voxels across one cell)."""
    k = footprint / float(spec.get('footprint', BASE))
    out = copy.deepcopy(spec)
    out.pop('voxels', None)
    out.pop('history', None)
    out['variant_of'] = spec['id']
    out['footprint'] = footprint
    for p in out['parts']:
        if p['s'] == 'box':
            x0, y0, z0, x1, y1, z1 = p['p']
            p['p'] = [_r(x0, k), _r(y0, k), _r(z0, k), max(_r(x0, k) + 1, _r(x1, k)),
                      max(_r(y0, k) + 1, _r(y1, k)), max(_r(z0, k) + 1, _r(z1, k))]
        else:
            cx, cy, cz, rx, ry, rz = p['p']
            p['p'] = [cx * k, cy * k, cz * k, max(0.5, rx * k), max(0.5, ry * k), max(0.5, rz * k)]
    for a in out['anims'].values():
        for tag, offs in a['o'].items():
            scaled = []
            for o in offs:
                row = []
                for d in o:
                    v = _r(d, k)
                    if d != 0 and v == 0:
                        v = 1 if d > 0 else -1          # a movement never vanishes entirely
                    row.append(v)
                scaled.append(row)
            a['o'][tag] = scaled
    return out


def main(argv):
    sizes = [int(a) for a in argv] or SIZES
    os.makedirs(VARIANTS_DIR, exist_ok=True)
    count = 0
    for path in sorted(glob.glob(os.path.join(SPECS_DIR, '*.json'))):
        with open(path) as fh:
            spec = json.load(fh)
        for size in sizes:
            v = scale_spec(spec, size)
            out = os.path.join(VARIANTS_DIR, '%s@%d.json' % (spec['id'], size))
            with open(out, 'w') as fh:
                json.dump(v, fh, indent=1)
                fh.write('\n')
            count += 1
    print('wrote %d variants to assets/variants/' % count)


if __name__ == '__main__':
    main(sys.argv[1:])
