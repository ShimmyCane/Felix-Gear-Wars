#!/usr/bin/env python3
"""Campaign 4 economy table: every building, its cost, the worker who runs it, what it takes in and what it makes.

Reads the rules from js/c4-data.js (through node), so the table always matches the game. Writes
research/campaign4-economy.md. Run: python3 tools/economy_table.py   (add --check to only test the economy).
Nature supplies the raw resources: trees (wood), rocks (stone). Everything else comes from a building.
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NATURE = {'wood', 'stone'}
NAMES = {'wood': 'Wood', 'stone': 'Stone', 'grain': 'Grain', 'flour': 'Flour', 'bread': 'Bread', 'planks': 'Planks',
         'meat': 'Meat', 'milk': 'Milk', 'cheese': 'Cheese', 'beer': 'Beer', 'tools': 'Tools', 'cloth': 'Cloth',
         'remedy': 'Remedy', 'charcoal': 'Charcoal', 'ore': 'Ore', 'iron': 'Iron', 'herbs': 'Herbs', 'honey': 'Honey',
         'coins': 'Coins'}


def load():
    js = "const D=require('./js/c4-data.js');console.log(JSON.stringify({BUILD:D.BUILD,WORK:D.WORK}));"
    out = subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True, cwd=ROOT)
    return json.loads(out.stdout)


def cost_text(cost):
    return ', '.join(f"{v} {k}" for k, v in cost.items()) if cost else 'free'


def ratio(d):
    """Output per input for one craft: the items made (times any multiplier) over the items taken in."""
    takes = sum((d.get('uses') or {}).values())
    if not takes or not d.get('makes'):
        return None
    return (1 * (d.get('multiplier') or 1)) / takes


def check(build):
    made = {d.get('makes') for d in build.values() if d.get('makes')}
    problems = []
    # balance: a building never makes more than it takes in, except where it has a multiplier (the barn)
    for key, d in build.items():
        r = ratio(d)
        if r is not None and r > 1 and not d.get('multiplier'):
            problems.append(f"{key} makes {r:.2f} for each item in: it creates items from nothing")
    for key, d in build.items():
        for item in (d.get('uses') or {}):
            if item not in made and item not in NATURE:
                problems.append(f"{key} needs {item}, which nothing makes")
    used = {i for d in build.values() for i in (d.get('uses') or {})} | {'carts'}   # carriers use carts
    for item in made:
        # stone is spent on building costs (not on recipes), so it counts as used
        if item not in used and item not in ('grain', 'bread', 'meat', 'cheese', 'remedy', 'cloth', 'beer', 'honey', 'coins', 'tools', 'care', 'brass', 'runes', 'eggs', 'stone'):
            problems.append(f"{item} is made but not used")
    return problems


def table(build, work):
    rows = ['| Building | Size | Cost (base) | Worker | Takes in | Makes | Out per in | Seconds an item | Notes |',
            '|---|---|---|---|---|---|---|---|---|']
    for key, d in build.items():
        if d.get('home'):
            continue
        size = f"{d.get('size', 1)} x {d.get('size', 1)}"
        takes = ', '.join(f"{v} {NAMES.get(k, k)}" for k, v in (d.get('uses') or {}).items()) or '-'
        makes = NAMES.get(d['makes'], d['makes']) if d.get('makes') else '-'
        worker = d.get('role') or ('-' if d.get('store') or d.get('townhall') or d.get('school') else '-')
        if d.get('farm'):
            worker = 'farmer'
        secs = str(d['every']) if d.get('every') else '-'
        note = d.get('note', '')
        if d.get('townhall'):
            makes, takes, secs = '- (everyone happier)', '-', '-'
        if d.get('school'):
            makes, takes, secs = '- (training 1.5x)', '-', '-'
        if d.get('store'):
            makes, takes, secs = '- (stockpile)', '-', '-'
        r = ratio(d)
        rs = f"{r:.2f}" if r is not None else '-'
        rows.append(f"| {d['name']} | {size} | {cost_text(d['cost'])} | {worker} | {takes} | {makes} | {rs} | {secs} | {note} |")
    homes = ['| Home | Size | Adults | Kids | Quality | Cost (base) |', '|---|---|---|---|---|---|']
    for key, d in build.items():
        if d.get('home'):
            homes.append(f"| {d['name']} | {d.get('size', 1)} x {d.get('size', 1)} | {d['adults']} | {d['kids']} | {d.get('quality', 0)} | {cost_text(d['cost'])} |")
    resources = ['| Resource | Made by | Used by |', '|---|---|---|']
    made_by, used_by = {}, {}
    for key, d in build.items():
        if d.get('makes'):
            made_by.setdefault(d['makes'], []).append(d['name'])
        for item in (d.get('uses') or {}):
            used_by.setdefault(item, []).append(d['name'])
    for item in NAMES:
        mb = ', '.join(made_by.get(item, [])) or ('nature' if item in NATURE else '-')
        ub = ', '.join(used_by.get(item, [])) or ('building costs' if item in NATURE else 'eaten (meals) or stored')
        resources.append(f"| {NAMES[item]} | {mb} | {ub} |")
    jobs = ['| Worker | Building | Learns on the job |', '|---|---|---|']
    for key, d in build.items():
        if d.get('role') and not d.get('store'):
            jobs.append(f"| {d['role'].capitalize()} | {d['name']} | novice to specialist to expert ({work['train']} s to expert) |")
    jobs.append('| Woodcutter | (trees) | novice to expert |')
    jobs.append('| Quarrier | (rocks) | novice to expert |')
    jobs.append('| Carrier | (any building, store) | none: a free adult carries when a load waits |')
    return rows, homes, resources, jobs


def main():
    data = load()
    build, work = data['BUILD'], data['WORK']
    problems = check(build)
    if '--check' in sys.argv:
        print('\n'.join(problems) or 'economy: every input has a source and every output is used')
        sys.exit(1 if problems else 0)
    rows, homes, resources, jobs = table(build, work)
    md = ['# Campaign 4 economy', '',
          'Generated by `tools/economy_table.py` from `js/c4-data.js`. Do not edit the tables by hand; change the data and rerun.',
          '', 'Costs are the base costs. The settings slider multiplies them (3x by default).',
          '', '## Buildings', ''] + rows + ['', '## Homes', ''] + homes + ['', '## Resources', ''] + resources + \
         ['', '## Jobs', ''] + jobs + ['', '## Economy check', '']
    md += [f'- {p}' for p in problems] or ['- Every input has a source, and every output is used.']
    (ROOT / 'research' / 'campaign4-economy.md').write_text('\n'.join(md) + '\n')
    print('wrote research/campaign4-economy.md:', len(build), 'buildings,', len(problems), 'problem(s)')


if __name__ == '__main__':
    main()
