#!/usr/bin/env python3
"""Campaign 4 input balance: checks what a sub-level's plan needs, and whether its supply keeps up.

For one sub-level (or all of them) it works out, from js/c4-data.js and js/c4-worlds.js:
  1. Materials: the cost of every building the plan places, against the stock the level starts with.
  2. Housing: the people the valley has, the homes it has, and the adults the workplaces need.
  3. Food: what the people eat per minute, and what the planned farms, hunting, fishing and
     bakeries can make per minute (grain to flour to bread; game and fish as meat; the barn, pasture
     and cheese maker for milk and cheese).
Each gap comes with a suggestion: more homes (shacks), another workplace, or a second farm.

These are estimates from the rules (one food item a meal, a meal about every three minutes for a
family that has eaten one kind of food). The replay (tools/c4_replay.py) and the optimiser are the
check: run them after a change.

Usage:
  python3 -I tools/c4_balance_inputs.py            every sub-level in the chapters with plans
  python3 -I tools/c4_balance_inputs.py 2-2        one sub-level
  python3 -I tools/c4_balance_inputs.py --json 2-2 the numbers as JSON (for other tools)
"""
import argparse
import json
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The food the people eat (js/c4-sim.js FOOD). Corn is eaten straight off the cob.
FOOD = ['bread', 'meat', 'cheese', 'eggs', 'sausages', 'fancybread', 'corn']
MEAL_BASE = 180.0          # seconds a meal lasts (WORK.hungry); each kind of food eaten adds a little (varietyBonus)

# A farm: four plots, each plot cycles about every 34 seconds (sprout 8 + grow 16 + rest 10 + harvest 2 ... roughly)
# and yields three grain. Estimate only.
FARM_PLOTS = 4
FARM_CYCLE = 34.0
PLOT_YIELD = 3.0


def export_data():
    """Reads the Campaign 4 data and the plans and layouts with Node, so the rules are not copied here."""
    code = r"""
const fs = require('fs'), path = require('path');
const R = process.argv[1];
new Function('root', fs.readFileSync(path.join(R, 'js', 'c4-worlds.js'), 'utf8'))(globalThis);
const D = require(path.join(R, 'js', 'c4-data.js'));
const W = globalThis.C4WORLDS || {};
const build = {};
Object.keys(D.BUILD).forEach(k => { const b = D.BUILD[k]; build[k] = { size: b.size || 1, cost: b.cost, every: b.every || null,
  uses: b.uses || null, makes: b.makes || null, home: !!b.home, adults: b.adults || 0, kids: b.kids || 0, farm: !!b.farm, hunt: !!b.hunt,
  fish: !!b.fish, role: b.role || null, woodBuilt: !!b.woodBuilt }; });
const levels = D.LEVELS.map(l => ({ id: l.id, title: l.title, par: l.par, start: l.start, goals: l.goals, villagers: l.villagers, ch: l.ch }));
process.stdout.write(JSON.stringify({ build: build, levels: levels, tier2: D.TIER2, tier3: D.TIER3, costMult: D.WORK.costMult || 1,
  hungry: D.WORK.hungry, adultAge: D.WORK.adultAge, plans: W.plans || {}, layouts: W.layouts || {} }));
"""
    out = subprocess.run(['node', '-e', code, ROOT], capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.stderr.write(out.stderr)
        sys.exit(2)
    return json.loads(out.stdout)


def cost_of(data, btype):
    """The build cost in stock units, the same rule as costOf() in js/c4-sim.js."""
    b = data['build'][btype]
    tier = btype in data['tier2'] or btype in data['tier3']
    advanced = tier and not b['woodBuilt']
    out = {}
    for k, v in (b['cost'] or {}).items():
        key = 'planks' if advanced and k == 'wood' else k
        out[key] = out.get(key, 0) + math.ceil(v * data['costMult'])
    return out


def plan_types(data, lid):
    """The buildings the plan places: the saved plan's order, or the goals' building counts if there is no plan."""
    plan = data['plans'].get(lid)
    if plan:
        return list(plan['order'])
    lv = next(l for l in data['levels'] if l['id'] == lid)
    out = []
    for g in lv['goals']:
        if g['t'] == 'built':
            out += [g['b']] * g['n']
    return out


def homes_of(data, lid, extra):
    """Adults and children the homes hold: the saved layout's homes, plus the ones the plan adds."""
    lay = data['layouts'].get(lid)
    counts = {}
    if lay:
        for b in lay['buildings']:
            counts[b['type']] = counts.get(b['type'], 0) + 1
    for t in extra:
        counts[t] = counts.get(t, 0) + 1
    adults = kids = 0
    for t, n in counts.items():
        d = data['build'].get(t, {})
        if d.get('home'):
            adults += d['adults'] * n
            kids += d['kids'] * n
    return counts, adults, kids


def people_of(data, lid):
    lay = data['layouts'].get(lid)
    if lay:
        vs = lay['villagers']
        adults = sum(1 for v in vs if v['age'] >= data['adultAge'])
        return len(vs), adults
    lv = next(l for l in data['levels'] if l['id'] == lid)
    n = lv.get('villagers') or 2
    return n, n


def analyse(data, lid):
    lv = next(l for l in data['levels'] if l['id'] == lid)
    types = plan_types(data, lid)
    # 1. materials: what the plan costs, against the start stock
    need = {}
    for t in types:
        for k, v in cost_of(data, t).items():
            need[k] = need.get(k, 0) + v
    stock = dict(lv['start'] or {})
    if data['layouts'].get(lid):
        stock = {k: v for k, v in data['layouts'][lid]['stock'].items() if v}
    shortfall = {k: need[k] - stock.get(k, 0) for k in need if need[k] > stock.get(k, 0)}
    # 2. housing and workers
    people, adults = people_of(data, lid)
    workplaces = [t for t in types if data['build'].get(t, {}).get('every') or data['build'].get(t, {}).get('farm')]
    workers_needed = len(workplaces)
    # The homes the plan adds (shacks, houses) bring their own people.
    homes_added = [t for t in types if data['build'].get(t, {}).get('home')]
    _, cap_adults, cap_kids = homes_of(data, lid, [])
    _, plan_adults, plan_kids = homes_of(data, lid, homes_added)
    spare_adults = adults - workers_needed
    housing_gap = max(0, workers_needed - adults)
    # 3. food: demand and supply per minute
    family_meal = MEAL_BASE + 60.0 * 1          # one kind of food: the base meal (variety would add more)
    demand = people * 60.0 / family_meal
    n = lambda t: sum(1 for x in types if x == t)
    lay_count = {}
    if data['layouts'].get(lid):
        for b in data['layouts'][lid]['buildings']:
            lay_count[b['type']] = lay_count.get(b['type'], 0) + 1
    def count(t):
        return lay_count.get(t, 0) + n(t)
    farms = count('farm')
    grain_rate = farms * FARM_PLOTS * PLOT_YIELD * 60.0 / FARM_CYCLE
    mills = count('mill')
    flour_rate = min(mills * 20.0, grain_rate / 2.0)            # a mill: two grain to one flour, every three seconds
    bakeries = count('bakery')
    bread_rate = min(bakeries * 20.0, flour_rate)                # a bakery: one flour to one bread, every three seconds
    meat_rate = count('hunting') * 60.0 / 9.0 + count('fishery') * 60.0 / 6.0 + count('sty') * 60.0 / 12.0
    cheese_rate = min(count('cheesemaker') * 10.0, count('pasture') * 60.0 / 8.0 / 2.0)   # two milk make a cheese
    food_rate = bread_rate + meat_rate + cheese_rate
    food_gap = max(0.0, demand - food_rate)
    suggest = []
    if shortfall:
        suggest.append('start stock is short by ' + ', '.join('%s %d' % (k, v) for k, v in sorted(shortfall.items())) + ': the plan must earn it from trees, rocks, the mason and the forester first')
    if housing_gap:
        suggest.append('%d more adults needed for the workplaces: add shacks (two adults and two children each)' % housing_gap)
    if food_gap > 0.5:
        if bread_rate < demand * 0.6 and farms == 0:
            suggest.append('no farm: the grain chain cannot make bread; add a farm, a mill and a bakery')
        elif bread_rate < demand * 0.6:
            suggest.append('bread is short (%.1f a minute made, %.1f eaten): a second bakery or a second farm' % (bread_rate, demand))
        else:
            suggest.append('food is short by %.1f a minute: add a hunting lodge or a fishery' % food_gap)
    if flour_rate > 0 and bakeries == 0 and farms > 0:
        suggest.append('flour is made but nothing bakes it yet: add a bakery')
    if not suggest:
        suggest.append('balanced: materials, housing and food cover the plan')
    # the additions that would fix the gaps, in the order they should be placed (before the plan's own later buildings)
    adds = []
    if housing_gap:
        adds += ['shack'] * math.ceil(housing_gap / 2.0)
    if food_gap > 0.5 and bread_rate >= demand * 0.6:
        adds += ['fishery']
    elif food_gap > 0.5 and farms == 0:
        adds += ['farm', 'mill', 'bakery']
    elif food_gap > 0.5:
        adds += ['bakery']
    if flour_rate > 0 and bakeries == 0 and farms > 0:
        adds += ['bakery']
    return {
        'additions': adds,
        'id': lid, 'title': lv['title'], 'par': lv['par'], 'people': people, 'adults': adults,
        'plan': types, 'need': need, 'stock': stock, 'shortfall': shortfall,
        'workers_needed': workers_needed, 'homes_have': cap_adults + cap_kids, 'homes_added': homes_added,
        'food_demand_per_min': round(demand, 2), 'food_made_per_min': round(food_rate, 2),
        'grain_per_min': round(grain_rate, 2), 'flour_per_min': round(flour_rate, 2), 'bread_per_min': round(bread_rate, 2),
        'meat_per_min': round(meat_rate, 2), 'cheese_per_min': round(cheese_rate, 2), 'suggest': suggest,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('levels', nargs='*', help='sub-level ids (default: every level with a plan)')
    ap.add_argument('--json', action='store_true', help='print JSON instead of the report')
    ap.add_argument('--propose', action='store_true', help='print a plan with the additions that close the gaps (for tools/c4_optimize.js to start from)')
    args = ap.parse_args()
    data = export_data()
    ids = args.levels or sorted(data['plans'].keys())
    results = [analyse(data, lid) for lid in ids]
    if args.json:
        print(json.dumps(results, indent=1))
        return
    if args.propose:
        for r in results:
            # the additions go in front of the plan's own order, so the people are housed and fed before the rest is built
            print(json.dumps({'id': r['id'], 'order': r['additions'] + r['plan'], 'additions': r['additions']}))
        return
    for r in results:
        print('%s %s  (par %ss)' % (r['id'], r['title'], r['par']))
        print('  people %d (adults %d), workplaces need %d, homes hold %d' % (r['people'], r['adults'], r['workers_needed'], r['homes_have']))
        print('  food: eaten %.1f a minute, made %.1f (bread %.1f, meat %.1f, cheese %.1f); grain %.1f a minute' % (
            r['food_demand_per_min'], r['food_made_per_min'], r['bread_per_min'], r['meat_per_min'], r['cheese_per_min'], r['grain_per_min']))
        print('  materials needed: ' + ', '.join('%s %d' % (k, v) for k, v in sorted(r['need'].items())))
        for s in r['suggest']:
            print('  - ' + s)
        print()


if __name__ == '__main__':
    main()
