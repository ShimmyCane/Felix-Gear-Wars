"""Who works where in the hi-res drawings (see c4_hires_staff.py). STAFF[id](tier) -> the people to draw. Added in batches, as the queue reaches them."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c4_hires_staff import add_staff  # noqa: E402


PREFIXES = ('s1_', 's2_', 's3_')


def P(prefix, role, x, y, move, sex='m', tool='none', face=1, phase=0):
    return {'prefix': prefix, 'role': role, 'sex': sex, 'tool': tool, 'x': x, 'y': y, 'move': move, 'face': face, 'phase': phase}


STAFF = {
    # batch A: the second batch of the queue
    'tailor': lambda t: [P('s1_', 'tailor', 46, 44, 'cut', 'f', 'shears')] + ([P('s2_', 'tailor', 64, 31, 'stir', 'm', 'none', -1, 2)] if t >= 2 else []),
    'apothecary': lambda t: [P('s1_', 'apothecary', 40, 38, 'stir', 'm', 'bottle')] + ([P('s2_', 'apothecary', 30, 40, 'bend', 'f', 'none', 1, 3)] if t >= 2 else []),
    'sheepfold': lambda t: [P('s1_', 'shepherd', 44, 62, 'sway', 'm', 'stick', -1)] + ([P('s2_', 'shepherd', 22, 34, 'sway', 'f', 'stick', 1, 2)] if t >= 3 else []),
    'weaver': lambda t: [P('s1_', 'weaver', 21, 40, 'shuttle', 'f', 'none', -1)] + ([P('s2_', 'weaver', 38, 40, 'shuttle', 'm', 'none', -1, 2)] if t >= 2 else []),
    'coop': lambda t: [P('s1_', 'poultry keeper', 50, 38, 'bend', 'f')] + ([P('s2_', 'poultry keeper', 20, 38, 'bend', 'm', 'none', 1, 3)] if t >= 3 else []),
    # batches B to E
    'smithy': lambda t: [P('s1_', 'ironsmith', 26, 51, 'strike', 'm', 'hammer', -1)] + ([P('s2_', 'ironsmith', 54, 56, 'strike', 'f', 'hammer', -1, 3)] if t >= 2 else []) + ([P('s3_', 'ironsmith', 68, 56, 'cut', 'm', 'none', -1, 1)] if t >= 3 else []),
    'forge': lambda t: [P('s1_', 'ironsmith', 17, 51, 'stir', 'm', 'none', -1)] + ([P('s2_', 'ironsmith', 35, 51, 'stir', 'f', 'none', -1, 3)] if t >= 2 else []) + ([P('s3_', 'ironsmith', 66, 52, 'cut', 'm', 'none', -1, 1)] if t >= 3 else []),
    'charcoal': lambda t: [P('s1_', 'charcoal burner', 34, 60, 'strike', 'm', 'stick', -1)] + ([P('s2_', 'charcoal burner', 54, 66, 'sway', 'f', 'stick', -1, 2)] if t >= 2 else []) + ([P('s3_', 'charcoal burner', 14, 70, 'sway', 'm', 'stick', -1, 1)] if t >= 3 else []),
    'herbs': lambda t: [P('s1_', 'herbalist', 19, 40, 'bend', 'f', 'sickle')] + ([P('s2_', 'herbalist', 42, 40, 'bend', 'm', 'sickle', 1, 3)] if t >= 2 else []) + ([P('s3_', 'herbalist', 62, 40, 'bend', 'f', 'sickle', 1, 5)] if t >= 3 else []),
    'apiary': lambda t: [P('s1_', 'beekeeper', 30, 40, 'bend', 'm')] + ([P('s2_', 'beekeeper', 50, 40, 'bend', 'f', 'none', 1, 3)] if t >= 2 else []) + ([P('s3_', 'beekeeper', 30, 58, 'bend', 'm', 'none', 1, 5)] if t >= 3 else []),
    'butcher': lambda t: [P('s1_', 'butcher', 26, 58, 'strike', 'm', 'axe', -1)] + ([P('s2_', 'butcher', 63, 36, 'sway', 'f', 'none', -1, 2)] if t >= 2 else []) + ([P('s3_', 'butcher', 66, 66, 'cut', 'm', 'none', -1, 1)] if t >= 3 else []),
    'chandlery': lambda t: [P('s1_', 'chandler', 60, 28, 'stir', 'f', 'none', -1)] + ([P('s2_', 'chandler', 66, 42, 'stir', 'm', 'none', -1, 3)] if t >= 2 else []) + ([P('s3_', 'chandler', 34, 62, 'cut', 'f', 'none', -1, 1)] if t >= 3 else []),
    'school': lambda t: [P('s1_', 'teacher', 57, 52, 'cut', 'f', 'none', -1)],
    'counting': lambda t: [P('s1_', 'clerk', 18, 46, 'cut', 'm', 'none', -1)] + ([P('s2_', 'clerk', 48, 56, 'cut', 'f', 'none', -1, 2)] if t >= 2 else []) + ([P('s3_', 'clerk', 66, 52, 'cut', 'm', 'none', -1, 1)] if t >= 3 else []),
    'market': lambda t: [P('s1_', 'trader', 37, 52, 'cut', 'f', 'none', -1), P('s2_', 'trader', 18, 62, 'cut', 'm', 'none', -1, 2)],
    'cart': lambda t: [P('s1_', 'wheelwright', 38 if t < 2 else 46, 29, 'strike', 'm', 'hammer', -1)] + ([P('s2_', 'wheelwright', 22, 29, 'strike', 'f', 'saw', -1, 3)] if t >= 2 else []) + ([P('s3_', 'wheelwright', 60, 58, 'cut', 'm', 'none', -1, 1)] if t >= 3 else []),
    'hospital': lambda t: [P('s1_', 'healer', 14, 50, 'bend', 'f', 'none', -1)] + ([P('s2_', 'healer', 32, 50, 'bend', 'm', 'none', -1, 3)] if t >= 2 else []) + ([P('s3_', 'healer', 50, 50, 'bend', 'f', 'none', -1, 5)] if t >= 3 else []),
    'keep': lambda t: [P('s1_', 'guard', 50, 72, 'sway', 'm', 'stick', 1)],
    'oilpress': lambda t: [P('s1_', 'pressman', 24, 34, 'stir', 'm', 'none', -1)] + ([P('s2_', 'pressman', 38, 34, 'stir', 'f', 'none', -1, 3)] if t >= 2 else []) + ([P('s3_', 'pressman', 52, 34, 'stir', 'm', 'none', -1, 5)] if t >= 3 else []),
    'brassworks': lambda t: [P('s1_', 'brassmaker', 17, 51, 'stir', 'm', 'none', -1)] + ([P('s2_', 'brassmaker', 35, 51, 'stir', 'f', 'none', -1, 3)] if t >= 2 else []) + ([P('s3_', 'brassmaker', 48, 56, 'strike', 'm', 'hammer', -1, 1)] if t >= 3 else []),
    'runetower': lambda t: [P('s1_', 'rune scholar', 40, 68, 'sway', 'f', 'none', -1)] + ([P('s2_', 'rune scholar', 24, 70, 'cut', 'm', 'none', -1, 2)] if t >= 2 else []),
    'sawmill': lambda t: [P('s1_', 'sawyer', 30, 62, 'strike', 'm', 'saw', -1)] + ([P('s2_', 'sawyer', 50, 64, 'strike', 'f', 'saw', -1, 3)] if t >= 2 else []) + ([P('s3_', 'sawyer', 14, 66, 'cut', 'm', 'none', -1, 1)] if t >= 3 else []),
    'pasture': lambda t: [P('s1_', 'cowherd', 36, 64, 'sway', 'f', 'stick', -1)] + ([P('s2_', 'cowherd', 56, 66, 'sway', 'm', 'stick', -1, 2)] if t >= 2 else []) + ([P('s3_', 'cowherd', 18, 62, 'sway', 'f', 'stick', -1, 1)] if t >= 3 else []),
    'cheesemaker': lambda t: [P('s1_', 'cheesemaker', 36, 58, 'stir', 'f', 'none', -1)] + ([P('s2_', 'cheesemaker', 56, 52, 'cut', 'm', 'none', -1, 2)] if t >= 2 else []) + ([P('s3_', 'cheesemaker', 20, 64, 'cut', 'f', 'none', -1, 1)] if t >= 3 else []),
    'barn': lambda t: [P('s1_', 'farmer', 48, 60, 'bend', 'm', 'sickle', 1)] + ([P('s2_', 'farmer', 30, 60, 'bend', 'f', 'sickle', 1, 3)] if t >= 2 else []) + ([P('s3_', 'farmer', 60, 70, 'bend', 'm', 'sickle', 1, 5)] if t >= 3 else []),
}


def apply(bid, tier, spec):
    """The builder's drawing with its staff added (a 'staff' animation) when the building has staff listed."""
    if bid in STAFF:
        add_staff(spec, STAFF[bid](tier))
    return spec
