"""The staff of a building, drawn into its yard: a villager (any trade, man or woman) put in as state tags and given a 'staff' animation
that plays the building's own 'work' animation with the worker doing the job. In the game the sim's villagers walk to the building and work
(they are drawn as villagers), so the staff in the hi-res drawing are for the viewer and for review; the game's work animation has none.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c4_hires_creatures as cr  # noqa: E402
from c4_hires_huts import person_spec  # noqa: E402

Z0 = 3
STRIKE = [(-2, 7), (-3, 9), (-1, 5), (3, 1), (3, 0), (3, 0), (1, 3), (-1, 6)]
STIR = [(0, 3), (2, 2), (3, 0), (2, -2), (0, -3), (-2, -2), (-3, 0), (-2, 2)]
BEND = [0, -1, -2, -3, -3, -2, -1, 0]


def embed(sp, prefix, role, sex, tool, x, y, face=1):
    """Copies a villager into the drawing at (x, y) as state tags prefix+tag. face -1 turns the person to face -y (towards a wall or machine)."""
    ps = person_spec(role, sex, tool)
    dx, dy, dz = x - 20, y - 20, Z0
    for p in ps.parts:
        q = list(p['p'])
        if face < 0:                                  # a half turn about the person's centre column: x and y both mirror
            if p['s'] == 'box':
                q = [39 - q[3] + 1, 39 - q[4] + 1, q[2], 39 - q[0] + 1, 39 - q[1] + 1, q[5]]
            else:
                q = [39 - q[0], 39 - q[1], q[2], q[3], q[4], q[5]]
        if p['s'] == 'box':
            q = [q[0] + dx, q[1] + dy, q[2] + dz, q[3] + dx, q[4] + dy, q[5] + dz]
        else:
            q = [q[0] + dx, q[1] + dy, q[2] + dz, q[3], q[4], q[5]]
        sp.parts.append({'s': p['s'], 'p': q, 'c': p['c'], 't': prefix + p['t']})
    tags = {prefix + t for t in ps.tags()}
    sp.mark_state(*tags)
    style = cr.hat_style(role, sex, False)
    hat = prefix + 'hat_' + style if style else None
    tl = prefix + 'tool_' + tool if tool in cr.TOOLS else None
    sign = 1 if face > 0 else -1

    def pose(arm=(0, 0, 0), lean=(0, 0, 0), armL=(0, 0, 0)):
        f = lambda v: (v[0] * sign, v[1] * sign, v[2])
        d = {prefix + 'body': f(lean), prefix + 'head': f(lean), prefix + 'legA': (0, 0, 0), prefix + 'legB': (0, 0, 0),
             prefix + 'armL': f(armL), prefix + 'armR': f(arm), prefix + 'apron': f(lean)}
        if hat:
            d[hat] = f(lean)
        if tl:
            d[tl] = f(arm)
        return d
    return pose


def motion(kind, f):
    """(arm, lean, armL) for a named job movement at frame f."""
    k = f % 8
    if kind == 'strike':
        return (0, STRIKE[k][0], STRIKE[k][1]), (0, [0, 0, 0, 1, 1, 1, 0, 0][k], 0), (0, 0, 0)
    if kind == 'stir':
        return (0, STIR[k][0], STIR[k][1]), (0, 1, 0), (0, 1, 0)
    if kind == 'bend':
        return (0, 2, int(BEND[k] * 1.6)), (0, [0, 1, 2, 2, 2, 1, 1, 0][k], BEND[k]), (0, 1, BEND[k])
    if kind == 'cut':                                 # shears or a knife: short, quick strokes
        return (0, [2, 0, 2, 0][k % 4], [1, 3, 1, 3][k % 4]), (0, 0, 0), (0, 0, 0)
    if kind == 'wave':
        return (0, 0, [3, 6, 8, 6][k % 4]), (0, 0, 0), (0, 0, 0)
    if kind == 'sway':                                # a slow lean, as when watching and leaning on a stick
        return (0, 1, 0), (0, [0, 0, 1, 1][k % 4], 0), (0, 0, 0)
    if kind == 'shuttle':                             # passing the shuttle hand to hand at a loom
        return (0, [0, 3, 5, 3][k % 4], 2), (0, 1, 0), (0, [5, 3, 0, 3][k % 4], 2)
    return (0, 0, 0), (0, 0, 0), (0, 0, 0)


def add_staff(sp, members, frames=None, fps=None, text='The worker at the job, with the building at work.'):
    """members: list of dicts {prefix, role, sex, tool, x, y, move, face}. Adds the people and a 'staff' animation from the building's 'work' animation."""
    poses = []
    for m in members:
        p = embed(sp, m['prefix'], m['role'], m.get('sex', 'm'), m.get('tool', 'none'), m['x'], m['y'], m.get('face', 1))
        poses.append((p, m['move'], m.get('phase', 0)))
    W = sp.anims['work']
    F = frames or W['frames']

    def fn(f):
        d = {}
        for tag, seq in W['o'].items():
            d[tag] = tuple(seq[min(f % W['frames'], len(seq) - 1)])
        for (p, kind, ph) in poses:
            arm, lean, armL = motion(kind, f + ph)
            d.update(p(arm=arm, lean=lean, armL=armL))
        return d
    sp.anim('staff', F, fps or W['fps'], text, fn, True)
    return sp
