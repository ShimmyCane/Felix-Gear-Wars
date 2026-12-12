"""Helpers for the Campaign 4 hi-res buildings (forty voxels per cell, so 80 across a two-by-two building).

A spec is the same shape the asset viewer reads (assets/specs/*.json): `parts` (boxes and ellipsoids with a colour and a tag),
`anims` (frames a second, and for each tag a [dx, dy, dz] move for every frame). The viewer only slides tags, it never turns
them, so two tricks are used here:
  * A tag can be a *state*: it is hidden (moved far below the ground) unless an animation shows it. Turning sails are six
    poses (sail0 .. sail5), each drawn once, and a frame shows one of them. Crop stages, smoke and glow work the same way.
  * Round and patterned things (a stone tower, a shingled cone, a brick dome) are drawn voxel by voxel in a Raster, then
    packed into the fewest boxes.

Front: the face the viewer sees most is the high-y side (the +y face is the lit one), so doors, sails and glow face +y.
Standard library only.
"""
import math

HIDE = (0, 0, -999)

PAL = {
    'barnWood': '#b9643a', 'wort': '#5a3410', 'pants': '#35405a', 'boot': '#3a2a1c', 'belt': '#5a3a24', 'skin': '#f0c49a', 'nose': '#241c18',
    # copper, hops, mud and pigs
    'copper': '#b8703a', 'copper2': '#d98a4a', 'copper3': '#8f5226', 'hop': '#8fb04a', 'mud': '#6b4a30', 'mud2': '#5a3d26', 'pig': '#eaa3a0', 'pig2': '#d98a88', 'pigD': '#b86c6c',
    'water': '#4f8fb8', 'rope': '#cdb98a', 'petal': '#e85d8a', 'petal2': '#f4c542', 'bunt1': '#c8323a', 'bunt2': '#f4c542', 'bunt3': '#4f78b8', 'lantern': '#ffd27a', 'foam': '#f6f1e0', 'beer': '#d9902a', 'beer2': '#f0b04a',
    # leaves and bark
    'leaf': '#4f9a4a', 'leaf2': '#7cb34b', 'pine': '#2f6b45', 'trunk': '#7a4b2a', 'bark': '#6b4a30', 'birch': '#efe9da', 'berry': '#c8323a', 'handle': '#8a5a2e',
    # stone and masonry
    'stone': '#d6c9ad', 'stone2': '#c9bb9c', 'stone3': '#e2d7bd', 'mortar': '#a99a7c', 'plinth': '#b3a584', 'slate': '#8f8a82',
    # roofs
    'roof': '#b9472f', 'roof2': '#a53f2a', 'roof3': '#cc5a3d', 'darkRoof': '#6b3b2c', 'thatch': '#d9b45a', 'thatch2': '#c49a3e',
    # wood
    'wood': '#a86a3c', 'wood2': '#8f5a30', 'wood3': '#c07e4a', 'dark': '#4a2e1e', 'door': '#5a3a24', 'beam': '#8a5a2e', 'beam2': '#6f4624',
    'planks': '#dcae72', 'crate': '#c08a4c',
    # glass and fire
    'glass': '#8fc3d9', 'glass2': '#a9d4e6', 'glow': '#ffb347', 'glow2': '#ffd27a', 'glow3': '#ff8a2a', 'ember': '#6b2a1c', 'soot': '#3a2c26',
    # cloth
    'sail': '#e9d8ac', 'sail2': '#d8c48e', 'sail3': '#f3e7c4', 'flour': '#fbf7ec', 'flour2': '#ece4d0', 'blue': '#4f78b8', 'red': '#c8323a', 'cream': '#f3e6c8',
    # ground
    'grass': '#8fbf5a', 'grass2': '#7fb04e', 'grass3': '#a2cc6a', 'path': '#d8c394', 'path2': '#c9b17f', 'pebble': '#b8a98a', 'dirt': '#9b7250',
    'soil': '#8a6242', 'soil2': '#6f4e34', 'soil3': '#9b7250',
    # crops
    'wheat': '#d9b45a', 'wheatD': '#c49a3e', 'wheatL': '#ebcd7c', 'green': '#4f9a4a', 'green2': '#7cb34b', 'sprout': '#9bd05a', 'straw': '#e4c25a',
    # brick and metal
    'brick': '#a8553a', 'brick2': '#b9644a', 'brick3': '#8f4630', 'steel': '#b8bcc2', 'iron': '#5e6168', 'gold': '#f4c542',
    # smoke
    'smoke': '#e8e8ec', 'smoke2': '#d3d3da', 'smoke3': '#bcbcc6', 'bread': '#d9903a', 'bread2': '#f2c36b', 'crow': '#2c2a33', 'beak': '#e0a030',
}


def col(name):
    if name in PAL:
        return PAL[name]
    if isinstance(name, str) and (name[:1] in '#@'):
        return name
    raise KeyError('unknown colour name: %r' % (name,))


def hf(*a):
    """A fixed pseudo-random number in [0, 1) from a few integers (so every build draws the same picture)."""
    h = 2166136261
    for v in a:
        h ^= (int(v) * 2654435761) & 0xFFFFFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFF) / 65536.0


class Raster:
    """Voxels placed one at a time, then packed into boxes (runs along x). Later writes win."""

    def __init__(self):
        self.v = {}

    def set(self, x, y, z, c):
        if x < 0 or y < 0 or z < 0 or x >= 80 or y >= 80:
            return
        self.v[(x, y, z)] = c

    def box(self, x0, y0, z0, x1, y1, z1, c):
        for z in range(z0, z1):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    self.set(x, y, z, c)

    def erase(self, x, y, z):
        self.v.pop((x, y, z), None)

    def boxes(self):
        rows = {}
        for (x, y, z), c in self.v.items():
            rows.setdefault((z, y), []).append((x, c))
        out = []
        for (z, y), xs in sorted(rows.items()):
            xs.sort()
            i = 0
            while i < len(xs):
                x0, c = xs[i]
                j = i
                while j + 1 < len(xs) and xs[j + 1][0] == xs[j][0] + 1 and xs[j + 1][1] == c:
                    j += 1
                out.append([x0, y, z, xs[j][0] + 1, y + 1, z + 1, c])
                i = j + 1
        # merge identical runs on neighbouring y rows into one wider box
        merged = {}
        for b in out:
            merged.setdefault((b[0], b[3], b[2], b[6]), []).append(b)
        res = []
        for _, lst in merged.items():
            lst.sort(key=lambda b: b[1])
            cur = None
            for b in lst:
                if cur and b[1] == cur[4]:
                    cur[4] = b[4]
                else:
                    if cur:
                        res.append(cur)
                    cur = list(b)
            if cur:
                res.append(cur)
        res.sort(key=lambda b: (b[2], b[1], b[0]))
        return res


class Spec:
    def __init__(self, sid, name, footprint=80):
        self.id, self.name, self.fp = sid, name, footprint
        self.parts = []
        self.state = set()
        self.anims = {}
        self.meta = {}

    # -- parts --
    def box(self, x0, y0, z0, x1, y1, z1, c, tag='body'):
        if x1 > x0 and y1 > y0 and z1 > z0:
            self.parts.append({'s': 'box', 'p': [x0, y0, z0, x1, y1, z1], 'c': col(c), 't': tag})

    def ell(self, cx, cy, cz, rx, ry, rz, c, tag='body'):
        self.parts.append({'s': 'ell', 'p': [cx, cy, cz, rx, ry, rz], 'c': col(c), 't': tag})

    def disc(self, cx, cy, z, rx, ry, c, tag='body', h=1):
        for k in range(h):
            self.parts.append({'s': 'ell', 'p': [cx, cy, z + k + 0.5, rx, ry, 0.5], 'c': col(c), 't': tag})

    def raster(self, R, tag='body'):
        for b in R.boxes():
            self.parts.append({'s': 'box', 'p': b[:6], 'c': col(b[6]), 't': tag})

    def mark_state(self, *tags):
        self.state.update(tags)

    def tags(self):
        return sorted({p['t'] for p in self.parts})

    # -- animation --
    def anim(self, name, frames, fps, text, fn, loop=True):
        """fn(frame) -> {tag: (dx, dy, dz)} for every tag that moves or is shown. A state tag that is not named is hidden."""
        o = {}
        per = [fn(f) for f in range(frames)]
        for tag in self.tags():
            seq = []
            for d in per:
                if tag in d:
                    seq.append(list(d[tag]))
                elif tag in self.state:
                    seq.append(list(HIDE))
                else:
                    seq.append([0, 0, 0])
            if any(s != [0, 0, 0] for s in seq):
                o[tag] = seq
        self.anims[name] = {'frames': frames, 'fps': fps, 'loop': loop, 'text': text, 'o': o}

    def to_json(self, extra=None):
        d = {'id': self.id, 'name': self.name, 'kind': 'building', 'footprint': self.fp}
        d.update(self.meta)
        if extra:
            d.update(extra)
        d['parts'] = self.parts
        d['anims'] = self.anims
        d['speed'] = {}
        return d


# ---------- shapes drawn into a Raster ----------

def lerp(a, b, t):
    return a + (b - a) * t


def solid_round(R, cx, cy, z0, z1, rfun, shell, fill, feat=None, ry_ratio=1.0, shell_w=1.5):
    """A solid round tower (or cone, or dome): radius rfun(z) at each layer. The outer skin is coloured by shell(x, y, z, ang, course);
    the inside is `fill`. feat(x, y, z, on_shell) may return a colour to override a voxel, or False to leave it empty."""
    for z in range(z0, z1):
        r = rfun(z)
        if r <= 0.3:
            continue
        ry = r * ry_ratio
        rin = max(0.0, r - shell_w)
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                dx, dy = (x + 0.5 - cx), (y + 0.5 - cy) / ry_ratio
                d2 = dx * dx + dy * dy
                if d2 > r * r:
                    continue
                on = d2 > rin * rin
                c = None
                if feat:
                    c = feat(x, y, z, on)
                    if c is False:
                        continue
                if c is None:
                    c = shell(x, y, z, math.atan2(dy, dx), z - z0) if on else fill
                R.set(x, y, z, c)


def masonry_color(ang, r, z, z0, stone=('stone', 'stone2', 'stone3'), course_h=4, block=6.0, mortar='mortar'):
    course = (z - z0) // course_h
    if (z - z0) % course_h == 0:
        return col(mortar)
    s = ang * r + (course % 2) * block / 2.0
    idx = math.floor(s / block)
    if (s % block) < 0.9:
        return col(mortar)
    return col(stone[int(hf(idx, course, 7) * len(stone))])


def brick_wall(R, x0, y0, z0, x1, y1, z1, faces=('x0', 'x1', 'y0', 'y1'), stone=('stone', 'stone2', 'stone3'), mortar='mortar',
               fill=None, course_h=4, block=6, plinth=3):
    """A box wall with courses of stone on its four faces. The inside is `fill` (default the first stone colour)."""
    fill = col(fill or stone[0])
    for z in range(z0, z1):
        for y in range(y0, y1):
            for x in range(x0, x1):
                on_x = x in (x0, x1 - 1)
                on_y = y in (y0, y1 - 1)
                if not (on_x or on_y):
                    R.set(x, y, z, fill)
                    continue
                course = (z - z0) // course_h
                u = (y if on_x else x) + (course % 2) * block // 2
                if z - z0 < plinth:
                    c = col('plinth') if (z - z0) < plinth - 1 or hf(x, y, z) < 0.5 else col('stone2')
                elif (z - z0) % course_h == 0 or u % block == 0:
                    c = col(mortar)
                else:
                    c = col(stone[int(hf(u // block, course, x if on_y else y) * len(stone))])
                R.set(x, y, z, c)


def gable_roof(R, x0, y0, x1, y1, z0, pitch=1.0, cols=('roof', 'roof2', 'roof3'), ridge='darkRoof', under='darkRoof', gable_fill='stone',
               overhang=2, tile=4):
    """A roof with its ridge along x. Each layer sits `pitch` voxels further in than the one below. Returns the top z."""
    k = 0
    ya, yb = y0 - overhang, y1 + overhang
    z = z0
    while True:
        inset = int(round(k * pitch))
        a, b = ya + inset, yb - inset
        if b - a <= 0:
            break
        w = int(round(pitch)) + 2 if pitch >= 1 else 3
        for y in range(a, b):
            edge = y < a + w or y >= b - w
            for x in range(x0 - 1, x1 + 1):
                if edge:
                    t = int(hf((x + (k % 2) * (tile // 2)) // tile, k, 3) * len(cols))
                    c = col(cols[t % len(cols)])
                    if (x + (k % 2) * (tile // 2)) % tile == 0:
                        c = col(cols[(t + 1) % len(cols)])
                else:
                    c = col(under)
                R.set(x, y, z, c)
        # the gable ends: a triangle of wall under the roof at each end
        if b - a > 2:
            for y in range(a + 1, b - 1):
                if z0 <= z:
                    for x in (x0, x1 - 1):
                        R.set(x, y, z, col(gable_fill))
        k += 1
        z += 1
    # ridge cap
    return z


def cone(R, cx, cy, z0, r0, h, cols=('roof', 'roof2', 'roof3'), under='darkRoof', block=4.0, overhang=0):
    def rfun(z):
        return r0 * (1.0 - (z - z0) / float(h)) + 0.4 if z < z0 + h else 0

    def shell(x, y, z, ang, course):
        r = max(1.0, rfun(z))
        k = course // 2
        s = ang * r + (k % 2) * block / 2.0
        idx = math.floor(s / block)
        t = int(hf(idx, k, 5) * len(cols))
        if course % 2 == 0:
            return col(cols[(t + 1) % len(cols)]) if (s % block) < 1 else col(cols[t])
        return col(cols[t])
    solid_round(R, cx, cy, z0, z0 + h, rfun, shell, col(under), shell_w=2.0)


def sail_pose(R, hx, hz, yp, angle_deg, length, width, thick=2, lattice=True, blades=4, cloth=('sail', 'sail2'), frame='beam', hub_r=3):
    """Windmill sails drawn into the plane of x and z at depth y = yp (and yp+1), turned by angle_deg (counter-clockwise on screen)."""
    base = math.radians(angle_deg)
    L, W = length, width
    for z in range(int(hz - L - 3), int(hz + L + 4)):
        for x in range(int(hx - L - 3), int(hx + L + 4)):
            dx, dz = x + 0.5 - hx, z + 0.5 - hz
            if z < 0:
                continue
            hit = None
            for m in range(blades):
                a = base + m * (2 * math.pi / blades)
                ux, uz = math.cos(a), math.sin(a)
                u = dx * ux + dz * uz
                v = -dx * uz + dz * ux
                if 2.5 <= u <= L and abs(v) <= 1.0:
                    hit = ('beam', u, v)
                    break
                if 7 <= u <= L - 0.5 and 1.0 < v <= 1.0 + W:
                    edge = (u < 8.5 or u > L - 2.0 or v > W - 0.2)
                    bar = lattice and (int(u - 7) % 5 == 0)
                    if edge or bar:
                        hit = ('frame', u, v)
                    else:
                        shade = col(cloth[int(hf(int(u // 3), int(v // 2), m) * len(cloth))])
                        hit = ('cloth', u, v, shade)
                    break
            if hit is None:
                continue
            if hit[0] == 'beam':
                for t in range(thick):
                    R.set(x, yp + t, z, col('beam2') if abs(hit[2]) > 0.55 else col('beam'))
            elif hit[0] == 'frame':
                for t in range(thick):
                    R.set(x, yp + t, z, col(frame))
            else:
                R.set(x, yp, z, hit[3])
    # the hub
    for z in range(int(hz - hub_r - 1), int(hz + hub_r + 2)):
        for x in range(int(hx - hub_r - 1), int(hx + hub_r + 2)):
            if (x + 0.5 - hx) ** 2 + (z + 0.5 - hz) ** 2 <= hub_r * hub_r:
                for t in range(thick + 1):
                    R.set(x, yp + t - 0, z, col('gold') if (x + 0.5 - hx) ** 2 + (z + 0.5 - hz) ** 2 <= 2.2 else col('beam2'))


# ---------- helpers shared by the buildings ----------

def grass_ground(sp, extra=None):
    sp.box(0, 0, 0, 80, 80, 2, 'grass')
    R = Raster()
    for y in range(80):
        for x in range(80):
            r = hf(x, y, 1)
            if r < 0.10:
                R.set(x, y, 1, col('grass2'))
            elif r < 0.17:
                R.set(x, y, 1, col('grass3'))
    sp.raster(R)


def tufts(sp, keep, n=70, seed=0):
    """Little tufts of taller grass and a few pebbles, wherever keep(x, y) allows."""
    R = Raster()
    for i in range(n * 4):
        x, y = int(hf(i, seed, 11) * 78) + 1, int(hf(i, seed, 12) * 78) + 1
        if not keep(x, y):
            continue
        r = hf(i, seed, 13)
        if r < 0.7:
            R.set(x, y, 2, col('grass2'))
            if r < 0.35:
                R.set(x, y, 3, col('grass3'))
                R.set(x + 1, y, 2, col('grass3'))
        else:
            R.set(x, y, 2, col('pebble'))
        if len(R.v) > n * 2:
            break
    sp.raster(R)


def smoke_states(sp, sources, ages=8, rise=3.4, drift=(1.3, 0.2), r0=2.0, grow=0.55, prefix='sm', cols=None):
    """Smoke puffs as `ages` state tags: puff of age a sits higher, wider and paler. A frame shows a few ages."""
    for a in range(ages):
        c = (cols or ['smoke', 'smoke', 'smoke2', 'smoke2', 'smoke3', 'smoke3', 'smoke3', 'smoke3'])[min(a, (len(cols) if cols else 8) - 1)]
        for (x, y, z) in sources:
            sp.ell(x + drift[0] * a, y + drift[1] * a, z + rise * a + r0, r0 + grow * a, r0 + grow * a, r0 + grow * a * 0.8, c, prefix + str(a))
    sp.mark_state(*[prefix + str(a) for a in range(ages)])


def smoke_frame(f, ages=8, prefix='sm', stagger=3, count=3):
    return {prefix + str((f + stagger * i) % ages): (0, 0, 0) for i in range(count)}


def loaf(sp, x, y, z, tag='body', big=1.0):
    sp.ell(x, y, z + 1.1 * big, 2.3 * big, 1.5 * big, 1.1 * big, 'bread', tag)
    sp.ell(x, y, z + 1.6 * big, 1.7 * big, 1.1 * big, 0.8 * big, 'bread2', tag)


def chimney(sp, cx0, cy0, w, hgt, z0=3, tag='body'):
    """A brick chimney w across and hgt tall from z0, with a dark cap and a sooty flue."""
    Ch = Raster()
    brick_wall(Ch, cx0, cy0, z0, cx0 + w, cy0 + w, z0 + hgt, stone=('brick', 'brick2', 'brick3'), mortar='soot', course_h=3, block=4, plinth=0)
    for x in range(cx0 - 1, cx0 + w + 1):
        for y in range(cy0 - 1, cy0 + w + 1):
            Ch.set(x, y, z0 + hgt, col('dark'))
            Ch.set(x, y, z0 + hgt + 1, col('darkRoof'))
    for x in range(cx0 + 1, cx0 + w - 1):
        for y in range(cy0 + 1, cy0 + w - 1):
            Ch.set(x, y, z0 + hgt + 1, col('soot'))
    sp.raster(Ch, tag)


# ---------- turning things drawn as poses ----------

def gear_pose(R, cx, cz, y, r, teeth, rot_deg, thick=2, body='steel', hub='gold'):
    """A gear on a wall that faces +y (the plane of x and z): a rim, three spokes, teeth and a gold hub, turned by rot_deg."""
    tooth = 2 * math.pi / teeth
    rot = math.radians(rot_deg)
    for z in range(int(cz - r - 3), int(cz + r + 4)):
        for x in range(int(cx - r - 3), int(cx + r + 4)):
            dx, dz = x + .5 - cx, z + .5 - cz
            d = math.hypot(dx, dz)
            if z < 0 or d > r + 2.4:
                continue
            a = (math.atan2(dz, dx) - rot) % (2 * math.pi)
            c = None
            if d <= 2.6:
                c = col(hub)
            elif d <= r - 0.6:
                third = a % (2 * math.pi / 3)
                if d >= r - 2.4 or min(third, 2 * math.pi / 3 - third) < 0.30:
                    c = col(body)
            elif (a % tooth) < tooth * 0.5:
                c = col(body)
            if c:
                for t in range(thick):
                    R.set(x, y + t, z, c)


def wheel_pose(R, x, cy, cz, r, rot_deg, width=6, paddles=8, rim='wood2', spoke='wood', pad='wood3'):
    """A water wheel in the plane of y and z, at x .. x + width, turned by rot_deg."""
    for z in range(int(cz - r - 4), int(cz + r + 5)):
        for y in range(int(cy - r - 4), int(cy + r + 5)):
            dy, dz = y + .5 - cy, z + .5 - cz
            d = math.hypot(dy, dz)
            if z < 0 or d > r + 3.2:
                continue
            ang = math.atan2(dz, dy) - math.radians(rot_deg)
            seg = (2 * math.pi / paddles)
            near = min(ang % seg, seg - ang % seg)
            c = None
            if r - 1.6 <= d <= r:
                for xx in (x, x + width - 1):
                    R.set(xx, y, z, col(rim))
            if d <= r - 1.6 and near < 0.16 and d > 2.2:
                R.set(x + width // 2 - 1, y, z, col(spoke))
                R.set(x + width // 2, y, z, col(spoke))
            if r < d <= r + 3.0 and near < 0.20:
                for xx in range(x, x + width):
                    R.set(xx, y, z, col(pad))
            if d <= 2.4:
                for xx in range(x, x + width):
                    R.set(xx, y, z, col('iron'))
