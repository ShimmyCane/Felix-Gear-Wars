#!/usr/bin/env python3
"""Work clothes: the catalogue of outfit parts and jobs, the placeholder assets, and the schematic.

The catalogue below names every kind of work clothing and tool, and the jobs in the game that
wear them. Each job becomes a low-quality placeholder asset (assets/specs/<job>.json, 10 voxels
across, built on the same human rig as the other people). When the family makes a custom
character later, change its entry here (or replace its JSON) and run this again; the version
history in the file records the change.

Writes:
  assets/specs/<job>.json        one placeholder per job (versioned like every asset)
  assets/workwear.md             the schematic: clothing types, the jobs, and the placeholder list

Run:  python3 tools/workwear.py      (then asset_scale.py and make_inspector.py, see the schematic)
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from asset_starter import (human, box, HUMAN_ANIMS, SKIN, HAIR_BROWN, HAIR_GREY, STEEL,  # noqa: E402
                           WOOD, WOOD_LIGHT, bow_part)
from version_assets import stamp  # noqa: E402

ASSETS = os.path.join(HERE, '..', 'assets')
SPECS = os.path.join(ASSETS, 'specs')

# ---- The clothing and tool catalogue (the vocabulary of the schematic) ----

HEADGEAR = {
    'none': 'Bare head, hair showing.',
    'cap': 'A flat cap: a thin top layer with a short peak.',
    'straw hat': 'A wide straw hat with a brim all round.',
    'hard hat': 'A hard hat: covers the top and sides of the head.',
    'helmet': 'A metal helmet: covers the head to the brow.',
    'hood': 'A hood: a dark cover over the back of the head.',
    'bandana': 'A cloth tied round the forehead.',
}
TOPS = {
    'shirt': 'A plain shirt, sleeves to the wrist.',
    'tunic': 'A long, belted tunic.',
    'smock': 'A loose work smock, light and sand-coloured.',
    'vest': 'A sleeveless vest over a shirt.',
    'hi-vis': 'A bright orange shirt for building sites.',
}
BOTTOMS = {
    'trousers': 'Trousers to the ankle.',
    'breeches': 'Short, thick work trousers.',
    'overalls': 'Dungarees with a bib (drawn as a dark trouser).',
}
APRONS = {
    'none': 'No apron.',
    'leather': 'A leather apron: thick, dark, down to the knee.',
    'cloth': 'A cloth apron: tied at the waist, light.',
    'flour': 'A white flour apron: the baker and the miller.',
}
FOOTWEAR = {
    'boots': 'Work boots: the bottom of each leg is dark.',
    'waders': 'Waterproof waders: the legs are dark to the thigh.',
}
TOOLS = {
    'none': 'Nothing in the hand.',
    'axe': 'An axe: a wooden handle and a steel head.',
    'pick': 'A pick: a wooden handle and a steel head with two points.',
    'hammer': 'A hammer: a short handle and a steel head.',
    'sickle': 'A curved sickle for cutting grass and grain.',
    'crook': 'A shepherd\'s crook: a stick with a hooked top.',
    'rod': 'A fishing rod: a long, thin stick.',
    'peel': 'A bread peel: a long flat paddle.',
    'tongs': 'A pair of tongs for holding hot metal.',
    'bow': 'A longbow (used by hunters and archers).',
}
PACKS = {
    'none': 'Nothing on the back.',
    'sack': 'A sack of flour or grain on the back.',
    'basket': 'A basket carried on the back.',
    'quiver': 'A quiver of arrows on the back.',
}

# ---- The jobs in the game: each one's outfit, colours and tool ----
# The palette is for the placeholder only; the custom characters will replace it.

JOBS = [
    {'id': 'miner', 'name': 'Miner', 'kind': 'worker',
     'description': 'Digs stone and ore from the rock with a pick. Wears a hard hat and a sand-coloured smock.',
     'top': ('smock', '#5d6b7a'), 'bottom': ('trousers', '#3a3f4a'), 'headgear': ('hard hat', '#e0b84a'),
     'apron': ('none', None), 'footwear': ('boots', '#3b2a1e'), 'tool': 'pick', 'pack': ('none', None)},
    {'id': 'miller', 'name': 'Miller', 'kind': 'worker',
     'description': 'Grinds grain at the mill. A white floury apron, a cap, and a sack of flour on the back.',
     'top': ('shirt', '#f2efe6'), 'bottom': ('breeches', '#6b4f2e'), 'headgear': ('cap', '#f2efe6'),
     'apron': ('flour', '#e9e1cc'), 'footwear': ('boots', '#4a2e1e'), 'tool': 'none', 'pack': ('sack', '#d8c79a')},
    {'id': 'baker', 'name': 'Baker', 'kind': 'worker',
     'description': 'Bakes bread in the oven. A white cap and apron, and a long bread peel.',
     'top': ('shirt', '#f5f1e8'), 'bottom': ('trousers', '#4a4a52'), 'headgear': ('cap', '#f5f1e8'),
     'apron': ('flour', '#f5f1e8'), 'footwear': ('boots', '#3a2a22'), 'tool': 'peel', 'pack': ('none', None)},
    {'id': 'farmer', 'name': 'Farmer', 'kind': 'worker',
     'description': 'Grows grain and feeds the animals. A straw hat, a green shirt, and a sickle.',
     'top': ('shirt', '#6b8f3a'), 'bottom': ('breeches', '#6b4f2e'), 'headgear': ('straw hat', '#e0c46c'),
     'apron': ('none', None), 'footwear': ('boots', '#5a3b22'), 'tool': 'sickle', 'pack': ('none', None)},
    {'id': 'blacksmith', 'name': 'Blacksmith', 'kind': 'worker',
     'description': 'Shapes hot metal on the anvil. A leather apron, a bandana, heavy boots, and tongs.',
     'top': ('vest', '#6a5a4f'), 'bottom': ('trousers', '#2e2a28'), 'headgear': ('bandana', '#b6453a'),
     'apron': ('leather', '#5a3a24'), 'footwear': ('boots', '#2a2220'), 'tool': 'tongs', 'pack': ('none', None)},
    {'id': 'builder', 'name': 'Builder', 'kind': 'worker',
     'description': 'Builds the walls and roofs. A bright orange shirt, a hard hat, and a hammer.',
     'top': ('hi-vis', '#e6822a'), 'bottom': ('trousers', '#3a4a5a'), 'headgear': ('hard hat', '#f0c94a'),
     'apron': ('none', None), 'footwear': ('boots', '#2e2a28'), 'tool': 'hammer', 'pack': ('none', None)},
    {'id': 'carpenter', 'name': 'Carpenter', 'kind': 'worker',
     'description': 'Makes the wooden beams, doors and tables. A cap, a cloth apron, and a hammer.',
     'top': ('shirt', '#9b7b5b'), 'bottom': ('trousers', '#4a3a2a'), 'headgear': ('cap', '#6b4f2e'),
     'apron': ('cloth', '#c9b48a'), 'footwear': ('boots', '#3a2a1e'), 'tool': 'hammer', 'pack': ('none', None)},
    {'id': 'shepherd', 'name': 'Shepherd', 'kind': 'worker',
     'description': 'Looks after the sheep on the hill. A hooded smock and a shepherd\'s crook.',
     'top': ('smock', '#d8cfb8'), 'bottom': ('trousers', '#6b5a48'), 'headgear': ('hood', '#8a7a62'),
     'apron': ('none', None), 'footwear': ('boots', '#4a3a2a'), 'tool': 'crook', 'pack': ('none', None)},
    {'id': 'fisher', 'name': 'Fisher', 'kind': 'worker',
     'description': 'Fishes from the river. A straw hat, blue shirt, waders, and a fishing rod.',
     'top': ('shirt', '#3d7fa8'), 'bottom': ('trousers', '#3a4a52'), 'headgear': ('straw hat', '#d9c58a'),
     'apron': ('none', None), 'footwear': ('waders', '#2a3a44'), 'tool': 'rod', 'pack': ('none', None)},
]

PLACEHOLDER_NOTE = ('Placeholder, low quality (10 voxels across). Made from the catalogue in tools/workwear.py. '
                    'The custom version will replace it.')


def _headgear(kind, colour, L, B, HD, hair):
    """Head coverings, drawn over the head (tag head). hat_c in human() is the top layer."""
    z = L + B + HD          # the top layer of the head (the hat layer)
    parts = []
    if kind == 'straw hat':
        parts.append(box([1, 3, z - 1, 9, 7, z], colour, 'head'))          # a wide brim
    elif kind == 'hard hat':
        parts.append(box([2, 3, z - 2, 8, 7, z + 1], colour, 'head'))      # covers top and sides
    elif kind == 'helmet':
        parts.append(box([2, 3, z - 2, 8, 7, z + 1], STEEL, 'head'))
    elif kind == 'hood':
        parts.append(box([2, 6, z - 2, 8, 8, z + 1], colour, 'head'))      # over the back of the head
    elif kind == 'bandana':
        parts.append(box([3, 3, z - 1, 7, 4, z], colour, 'head'))          # a band across the brow
    return parts


def _apron(kind, colour, L, B):
    if kind == 'none' or colour is None:
        return []
    return [box([3, 3, L + 1, 7, 4, L + B - 1], colour, 'body')]


def _boots(kind, colour, L):
    depth = 2 if kind == 'waders' else 1
    return [box([3, 4, 0, 5, 6, depth], colour, 'legL'), box([5, 4, 0, 7, 6, depth], colour, 'legR')]


def _tool(kind):
    if kind == 'axe':
        return [box([8, 5, 5, 9, 6, 9], WOOD, 'tool'), box([8, 3, 8, 9, 5, 10], STEEL, 'tool')]
    if kind == 'pick':
        return [box([8, 5, 5, 9, 6, 9], WOOD, 'tool'), box([7, 3, 8, 10, 6, 9], STEEL, 'tool')]
    if kind == 'hammer':
        return [box([8, 5, 5, 9, 6, 8], WOOD, 'tool'), box([8, 3, 7, 9, 5, 9], STEEL, 'tool')]
    if kind == 'sickle':
        return [box([8, 5, 6, 9, 6, 8], WOOD, 'tool'), box([8, 5, 8, 10, 6, 9], STEEL, 'tool')]
    if kind == 'crook':
        return [box([8, 5, 0, 9, 6, 9], WOOD, 'tool'), box([8, 5, 9, 10, 6, 10], WOOD, 'tool')]
    if kind == 'rod':
        return [box([8, 5, 5, 9, 6, 12], WOOD, 'tool')]
    if kind == 'peel':
        return [box([8, 5, 3, 9, 6, 9], WOOD, 'tool'), box([8, 4, 9, 9, 6, 10], WOOD_LIGHT, 'tool')]
    if kind == 'tongs':
        return [box([8, 5, 4, 9, 6, 9], STEEL, 'tool'), box([8, 3, 4, 9, 4, 9], STEEL, 'tool')]
    if kind == 'bow':
        return bow_part()
    return []


def _pack(kind, colour):
    if kind == 'none' or colour is None:
        return []
    return [box([3, 2, 5, 7, 4, 8], colour, 'pack')]


def job_spec(job):
    """The placeholder for one job, on the shared human rig."""
    L, B, HD = 4, 4, 2
    top_kind, top_c = job['top']
    bottom_kind, bottom_c = job['bottom']
    hg_kind, hg_c = job['headgear']
    apron_kind, apron_c = job['apron']
    foot_kind, foot_c = job['footwear']
    extra = []
    extra += _headgear(hg_kind, hg_c, L, B, HD, HAIR_BROWN)
    extra += _apron(apron_kind, apron_c, L, B)
    extra += _boots(foot_kind, foot_c, L)
    extra += _tool(job['tool'])
    extra += _pack(job['pack'][0], job['pack'][1])
    if top_kind == 'vest':
        extra += [box([3, 4, L + 1, 7, 6, L + B - 1], '#3a3f4a', 'body')]   # the vest over the shirt
    spec = human(job['id'], job['name'], job['description'], job['kind'], top_c, bottom_c, hg_c,
                 extra=extra, anims=HUMAN_ANIMS, pack_c=None)
    spec['placeholder'] = True
    spec['quality'] = 'low'
    spec['outfit'] = {'headgear': hg_kind, 'top': top_kind, 'bottom': bottom_kind, 'apron': apron_kind,
                      'footwear': foot_kind, 'tool': job['tool'], 'pack': job['pack'][0]}
    spec['note'] = PLACEHOLDER_NOTE
    return spec


def write_specs():
    os.makedirs(SPECS, exist_ok=True)
    written = []
    for job in JOBS:
        spec = job_spec(job)
        path = os.path.join(SPECS, spec['id'] + '.json')
        previous = None
        if os.path.exists(path):
            with open(path) as fh:
                previous = json.load(fh)
        stamp(spec, previous)
        with open(path, 'w') as fh:
            json.dump(spec, fh, indent=1)
            fh.write('\n')
        written.append((spec['id'], spec['version'], spec['voxel_count']))
    return written


def write_schematic():
    lines = ['# Work clothes: schematic', '',
             'Status: the catalogue and the placeholders. Every job below has a low-quality placeholder '
             '(10 voxels across) that the game uses now. The custom, high-quality versions come later; '
             'until then, change the entry in `tools/workwear.py` (or the job file) and rebuild.', '',
             '## How an outfit is built', '',
             'A worker is the same human rig as every other person (`assets/schematic.md`, section 5). The '
             'outfit adds, in this order: head covering, apron, boots, tool, and pack. Later parts sit over '
             'earlier ones, so an apron covers the shirt and boots cover the bottom of the legs.', '',
             '## Head coverings', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in HEADGEAR.items()]
    lines += ['', '## Tops', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in TOPS.items()]
    lines += ['', '## Bottoms', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in BOTTOMS.items()]
    lines += ['', '## Aprons', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in APRONS.items()]
    lines += ['', '## Footwear', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in FOOTWEAR.items()]
    lines += ['', '## Tools', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in TOOLS.items()]
    lines += ['', '## Packs (on the back)', '', '| Type | What it looks like |', '|---|---|']
    lines += ['| `%s` | %s |' % (k, v) for k, v in PACKS.items()]
    lines += ['', '## The jobs', '',
              '| Job (asset id) | Head covering | Top | Bottom | Apron | Footwear | Tool | Pack | Version |',
              '|---|---|---|---|---|---|---|---|---|']
    versions = {}
    for job in JOBS:
        path = os.path.join(SPECS, job['id'] + '.json')
        if os.path.exists(path):
            with open(path) as fh:
                versions[job['id']] = json.load(fh).get('version', '?')
        lines.append('| %s (`%s`) | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            job['name'], job['id'], job['headgear'][0], job['top'][0], job['bottom'][0], job['apron'][0],
            job['footwear'][0], job['tool'], job['pack'][0], versions.get(job['id'], '?')))
    lines += ['', '## Placeholder list', '',
              'Each of these is a file in `assets/specs/`, low quality (10 voxels across), with its own version and history. '
              'Their 20-voxel versions are made by `tools/asset_scale.py`.', '']
    for job in JOBS:
        lines += ['- **%s** (`%s`): %s' % (job['name'], job['id'], job['description'])]
    lines += ['', '## How to make a custom one later', '',
              '1. Describe the outfit in the words above (head covering, top, bottom, apron, footwear, tool, pack), '
              'and the colours.',
              '2. Change the job\'s entry in `JOBS` in `tools/workwear.py`, or write a new one.',
              '3. Run `python3 tools/workwear.py`, then `python3 tools/asset_scale.py`, then `python3 tools/make_inspector.py`.',
              '4. The file\'s version rises, and its history records the change.', '',
              'The existing people (lumberjack, man, woman, older adult, child, archer, soldier) are in '
              '`tools/asset_starter.py`; they are not work-clothes placeholders.', '']
    with open(os.path.join(ASSETS, 'workwear.md'), 'w') as fh:
        fh.write('\n'.join(lines))


def main():
    for job_id, version, voxels in write_specs():
        print('%-11s v%s  %d voxels' % (job_id, version, voxels))
    write_schematic()
    print('wrote assets/workwear.md (%s)' % datetime.date.today().isoformat())


if __name__ == '__main__':
    main()
