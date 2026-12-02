"""Who works where in the hi-res drawings (see c4_hires_staff.py). STAFF[id](tier) -> the people to draw. Added in batches, as the queue reaches them."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_staff import add_staff  # noqa: E402


def P(prefix, role, x, y, move, sex='m', tool='none', face=1, phase=0):
    return {'prefix': prefix, 'role': role, 'sex': sex, 'tool': tool, 'x': x, 'y': y, 'move': move, 'face': face, 'phase': phase}


STAFF = {
    # batch A: the second batch of the queue
    'tailor': lambda t: [P('s1_', 'tailor', 46, 44, 'cut', 'f', 'shears')] + ([P('s2_', 'tailor', 64, 31, 'stir', 'm', 'none', -1, 2)] if t >= 2 else []),
    'apothecary': lambda t: [P('s1_', 'apothecary', 40, 38, 'stir', 'm', 'bottle')] + ([P('s2_', 'apothecary', 30, 40, 'bend', 'f', 'none', 1, 3)] if t >= 2 else []),
    'sheepfold': lambda t: [P('s1_', 'shepherd', 44, 62, 'sway', 'm', 'stick', -1)] + ([P('s2_', 'shepherd', 22, 34, 'sway', 'f', 'stick', 1, 2)] if t >= 3 else []),
    'weaver': lambda t: [P('s1_', 'weaver', 21, 40, 'shuttle', 'f', 'none', -1)] + ([P('s2_', 'weaver', 38, 40, 'shuttle', 'm', 'none', -1, 2)] if t >= 2 else []),
    'coop': lambda t: [P('s1_', 'poultry keeper', 50, 38, 'bend', 'f')] + ([P('s2_', 'poultry keeper', 20, 38, 'bend', 'm', 'none', 1, 3)] if t >= 3 else []),
}


def apply(bid, tier, spec):
    """The builder's drawing with its staff added (a 'staff' animation) when the building has staff listed."""
    if bid in STAFF:
        add_staff(spec, STAFF[bid](tier))
    return spec
