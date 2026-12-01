#!/usr/bin/env python3
"""Campaign 4 building art, low density only: ten voxels per cell, no building larger than two by two cells.

Each design is written as boxes in ten-per-cell units (a hut is 10 by 10, a two-by-two building is 20 by 20).
Roofs are set inside the walls so the walls show. The Town hall carries the Great Heart gear on its front.

Writes:
  assets/specs/campaign4-buildings.json  the source: description, prompt, boxes and the animation plan
  js/c4-building-art.js                  the same boxes as a script the page can load from a local file

Run: python3 tools/make_building_art.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

PALETTE = {
    'cream': 'f3e6c8', 'roof': 'b9472f', 'darkRoof': '6b3b2c', 'stone': 'd6c9ad', 'wood': 'a86a3c',
    'barnWood': 'b9643a', 'dark': '4a2e1e', 'glass': '8fc3d9', 'hay': 'e4c25a', 'trunk': '7a4b2a',
    'planks': 'dcae72', 'crate': 'c08a4c', 'steel': 'b8bcc2', 'handle': '8a5a2e', 'grass': '8fbf5a',
    'water': '4f8fb8', 'brick': 'a8553a', 'cloth': '9a7ab8', 'green': '3f7a5a', 'gold': 'f4c542',
    'milk': 'fbf7ec', 'cheese': 'e5c75a', 'soil': '8a6242', 'wheat': 'd9b45a', 'sail': 'efe6d0',
}


class Grid:
    def __init__(self):
        self.boxes = []

    def box(self, x0, y0, z0, x1, y1, z1, col):
        self.boxes.append([x0, y0, z0, x1, y1, z1, col])

    def roof(self, x0, y0, x1, y1, z, col, layers):
        """A stepped roof: each layer sits one voxel inside the one below, so the walls show at the edge."""
        for k in range(layers):
            if x0 + k >= x1 - k or y0 + k >= y1 - k:
                break
            self.box(x0 + k, y0 + k, z + k, x1 - k, y1 - k, z + k + 1, col)

    def gear_front(self, cx, cz, y, r, col='steel'):
        """A gear on a wall that faces the viewer (the plane of x and z): a disc, eight teeth and a gold hub."""
        self.box(cx - r + 1, y, cz - r + 1, cx + r - 1, y + 1, cz + r - 1, col)
        for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r), (r - 1, r - 1), (-(r - 1), r - 1), (r - 1, -(r - 1)), (-(r - 1), -(r - 1))):
            self.box(cx + dx - 1, y, cz + dz - 1, cx + dx + 1, y + 1, cz + dz + 1, col)
        self.box(cx - 1, y, cz - 1, cx + 1, y + 1, cz + 1, 'gold')


def hut(g):
    g.box(1, 1, 0, 9, 9, 5, 'cream')
    g.roof(1, 1, 9, 9, 5, 'roof', 4)
    g.box(4, 8, 0, 6, 9, 3, 'dark')
    g.box(1, 4, 2, 2, 6, 4, 'glass')


def shack(g):
    g.box(1, 1, 0, 9, 9, 4, 'wood')
    g.box(0, 0, 4, 10, 10, 5, 'darkRoof')
    g.box(1, 1, 5, 9, 9, 6, 'darkRoof')
    g.box(4, 8, 0, 6, 9, 3, 'dark')
    g.box(7, 2, 1, 9, 3, 3, 'steel')              # a stove pipe


def cottage(g):
    g.box(1, 1, 0, 19, 19, 6, 'cream')
    g.roof(1, 1, 19, 19, 6, 'roof', 5)
    g.box(8, 18, 0, 12, 20, 3, 'dark')
    g.box(1, 5, 2, 2, 9, 4, 'glass')
    g.box(1, 13, 2, 2, 17, 4, 'glass')
    g.box(15, 4, 6, 18, 7, 13, 'brick')           # chimney
    g.box(15, 4, 13, 18, 7, 14, 'dark')


def manor(g):
    g.box(1, 1, 0, 19, 19, 6, 'stone')
    g.box(2, 2, 6, 18, 18, 12, 'cream')
    g.roof(2, 2, 18, 18, 12, 'roof', 6)
    g.box(8, 18, 0, 12, 20, 4, 'dark')
    g.box(3, 18, 8, 6, 19, 10, 'glass')
    g.box(14, 18, 8, 17, 19, 10, 'glass')
    g.box(0, 0, 6, 4, 4, 16, 'stone')            # a corner tower
    g.box(0, 0, 16, 4, 4, 18, 'roof')


def townhall(g):
    g.box(1, 1, 0, 19, 19, 12, 'stone')          # walls end at the front face, y = 19
    g.box(0, 0, 12, 20, 20, 13, 'darkRoof')      # a flat roof: no tower
    g.box(4, 4, 13, 16, 16, 14, 'darkRoof')
    g.gear_front(10, 9, 19, 4)                   # the Great Heart gear, on the front wall
    g.box(8, 19, 0, 12, 20, 4, 'dark')           # door, under the gear
    g.box(1, 4, 4, 2, 8, 8, 'glass')
    g.box(18, 4, 4, 19, 8, 8, 'glass')


def farm(g):
    g.box(0, 0, 0, 20, 20, 1, 'grass')
    for px in range(2):
        for py in range(2):
            x0, y0 = px * 10 + 1, py * 10 + 1
            if px == 1 and py == 1:
                g.box(12, 12, 1, 19, 19, 5, 'barnWood')   # the shed on the fourth plot
                g.roof(12, 12, 19, 19, 5, 'darkRoof', 3)
                continue
            g.box(x0, y0, 1, x0 + 8, y0 + 8, 2, 'soil')
            g.box(x0 + 1, y0 + 1, 2, x0 + 7, y0 + 7, 3, 'wheat')


def store(g):
    g.box(1, 1, 0, 19, 19, 3, 'planks')
    g.box(2, 2, 3, 8, 8, 7, 'crate')
    g.box(10, 4, 3, 17, 10, 6, 'crate')
    g.box(4, 12, 3, 12, 18, 5, 'crate')


def barn(g):
    g.box(0, 1, 0, 20, 19, 6, 'barnWood')
    g.roof(0, 1, 20, 19, 6, 'darkRoof', 5)
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(14, 1, 0, 19, 8, 3, 'hay')


def mill(g):
    g.box(4, 4, 0, 16, 16, 10, 'stone')
    g.roof(4, 4, 16, 16, 10, 'roof', 4)
    g.box(8, 15, 0, 12, 16, 3, 'dark')
    g.box(16, 9, 6, 17, 11, 16, 'wood')          # sails: one upright and one across
    g.box(15, 9, 10, 19, 11, 12, 'wood')


def bakery(g):
    g.box(1, 1, 0, 19, 19, 5, 'stone')
    g.roof(1, 1, 19, 19, 5, 'roof', 3)
    g.box(14, 14, 7, 17, 17, 14, 'stone')
    g.box(14, 14, 14, 17, 17, 15, 'dark')
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(3, 19, 3, 6, 20, 6, 'glass')


def brewery(g):
    g.box(1, 1, 0, 19, 19, 5, 'stone')
    g.roof(1, 1, 19, 19, 5, 'roof', 3)
    g.box(3, 13, 5, 8, 18, 9, 'trunk')          # two barrels
    g.box(12, 13, 5, 17, 18, 9, 'trunk')
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(14, 14, 7, 17, 17, 12, 'brick')       # the brew kettle's chimney


def sawmill(g):
    g.box(0, 1, 0, 20, 19, 4, 'wood')
    g.roof(0, 1, 20, 19, 4, 'darkRoof', 2)
    g.box(14, 6, 0, 17, 12, 7, 'steel')          # the saw frame
    g.gear_front(15, 12, 12, 2, 'steel')         # a small gear on the frame, turning with the blade
    g.box(1, 2, 0, 6, 8, 3, 'trunk')             # logs
    g.box(1, 10, 0, 6, 16, 2, 'planks')          # planks


def smithy(g):
    g.box(1, 1, 0, 19, 19, 5, 'stone')
    g.roof(1, 1, 19, 19, 5, 'darkRoof', 3)
    g.box(4, 14, 5, 9, 18, 7, 'steel')           # anvil
    g.box(12, 15, 0, 17, 19, 4, 'brick')         # the forge
    g.box(14, 14, 7, 17, 17, 12, 'stone')
    g.box(14, 14, 12, 17, 17, 13, 'dark')
    g.box(8, 19, 0, 12, 20, 4, 'dark')


def fishery(g):
    g.box(1, 1, 0, 19, 12, 4, 'wood')
    g.roof(0, 0, 20, 13, 4, 'darkRoof', 2)
    g.box(0, 13, 0, 20, 20, 1, 'water')
    g.box(16, 14, 1, 17, 15, 7, 'wood')          # net poles
    g.box(3, 14, 1, 4, 15, 6, 'wood')
    g.box(6, 14, 4, 13, 14, 5, 'dark')           # the net line


def hunting(g):
    g.box(1, 1, 0, 19, 19, 4, 'trunk')
    g.roof(0, 0, 20, 20, 4, 'darkRoof', 4)
    g.box(8, 19, 0, 12, 20, 3, 'dark')
    g.box(17, 8, 5, 18, 12, 8, 'handle')         # a bow on the wall


def pasture(g):
    g.box(0, 0, 0, 20, 20, 1, 'grass')
    for x in (0, 9, 18):
        g.box(x, 0, 1, x + 1, 1, 4, 'wood')
        g.box(x, 19, 1, x + 1, 20, 4, 'wood')
    for y in (0, 9, 18):
        g.box(0, y, 1, 1, y + 1, 4, 'wood')
        g.box(19, y, 1, 20, y + 1, 4, 'wood')
    g.box(0, 0, 2, 20, 1, 3, 'wood')
    g.box(0, 19, 2, 20, 20, 3, 'wood')
    g.box(12, 3, 1, 18, 5, 3, 'steel')           # trough
    for cx, cy in ((3, 7), (11, 12)):
        g.box(cx, cy, 2, cx + 5, cy + 4, 5, 'milk')
        g.box(cx + 5, cy + 1, 4, cx + 7, cy + 3, 6, 'milk')
        g.box(cx, cy, 1, cx + 1, cy + 1, 2, 'dark')
        g.box(cx + 4, cy + 3, 1, cx + 5, cy + 4, 2, 'dark')


def cheesemaker(g):
    g.box(1, 1, 0, 19, 19, 5, 'cream')
    g.roof(1, 1, 19, 19, 5, 'roof', 3)
    g.box(3, 13, 5, 8, 18, 8, 'steel')           # the vat
    g.box(12, 13, 5, 17, 18, 7, 'cheese')        # the cheese wheels
    g.box(8, 19, 0, 12, 20, 4, 'dark')


def tailor(g):
    g.box(1, 1, 0, 19, 19, 5, 'cream')
    g.roof(1, 1, 19, 19, 5, 'cloth', 4)
    g.box(4, 19, 2, 8, 20, 6, 'cloth')           # cloth in the window
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(14, 14, 0, 16, 16, 5, 'handle')        # a bolt on the rack


def apothecary(g):
    g.box(1, 1, 0, 19, 19, 4, 'stone')
    g.roof(1, 1, 19, 19, 4, 'green', 3)
    g.box(12, 14, 4, 14, 18, 7, 'glass')         # bottles
    g.box(16, 14, 4, 18, 18, 6, 'glass')
    g.box(7, 19, 6, 13, 20, 8, 'gold')           # hanging sign
    g.box(8, 19, 0, 12, 20, 3, 'dark')


# id, name, cells across, design, description, prompt, animation plan (id, frames, fps, what)
BUILDINGS = [
    ('house', 'Hut', 1, hut,
     'The first home: one room for a couple and their children. Cream walls, a red roof, a dark door and a glass window.',
     'A small storybook hut, one room, cream plaster walls, a steep red tile roof, a dark wooden door and one round glass window, warm afternoon light, hand-painted folk style, seen from a three-quarter view.',
     [('hearth', 2, 2, 'flicker in the window, two frames')]),
    ('shack', 'Shack', 1, shack,
     'A plain home for a family with two children, with a stove pipe and a lean-to roof. A little bigger than a hut.',
     'A weathered wooden shack, one room, grey-brown planks, a dark sloping roof, a dark doorway and a stove pipe, folk storybook style.',
     [('smoke', 2, 2, 'smoke from the stove pipe, two frames')]),
    ('cottage', 'Cottage', 2, cottage,
     'Two rooms round a yard. Tailors work here, and families are happier.',
     'A two-by-two cottage with cream walls, a deep red roof, a brick chimney, a central dark door and glass windows, folk storybook style.',
     [('smoke', 2, 2, 'chimney puffs, two frames')]),
    ('manor', 'Manor', 2, manor,
     'The top home: several apartments under one roof, with a stone ground floor and a corner tower. Apothecaries live here.',
     'A two-by-two manor, stone ground floor, cream upper storey with tall glass windows, a red roof and a small corner tower, storybook folk style.',
     [('windows', 2, 1, 'lamps light the windows at dusk, two frames')]),
    ('townhall', 'Town hall', 2, townhall,
     'The Works gathers here. A stone hall with no tower: the Great Heart gear is set in its front, and it turns to keep the year. Everyone is a little happier for it.',
     'A two-by-two town hall: stone walls, a flat dark roof with no tower, a large steel gear set in the front wall with a gold hub, a dark door below it, storybook folk style.',
     [('gear', 4, 2, 'the gear on the front turns one tooth at a time'), ('windows', 2, 1, 'lamps light the windows at dusk')]),
    ('farm', 'Farm', 2, farm,
     'Four plots of wheat, two by two. A farmer plants them, one plant for every two plots, and brings the harvest in. A small shed keeps the tools.',
     'A two-by-two farm seen from above: four soil plots in a square, two sown with golden wheat, green grass round them, a small red-roofed shed on the fourth plot, storybook folk style.',
     [('wheat', 4, 2, 'wheat sways on the sown plots'), ('plots', 4, 1, 'each plot steps to its next stage')]),
    ('store', 'Store', 2, store,
     'A second stockpile near the workplaces: crates and planks where carriers drop their loads.',
     'A two-by-two stockpile yard: stacked wooden crates on a plank floor, no roof, warm storybook folk style.',
     [('stack', 2, 1, 'a carrier drops a crate on the stack')]),
    ('barn', 'Barn', 2, barn,
     'Where grain is threshed and kept. A dark wooden barn with a red roof and hay by the door.',
     'A two-by-two timber barn, orange-brown boards, a dark red roof, a wide dark door and a stack of golden hay beside it, storybook folk style.',
     [('dust', 2, 2, 'dust drifts from the door while threshing')]),
    ('mill', 'Mill', 2, mill,
     'Grinds grain into flour. A stone tower with a red cap and wooden sails.',
     'A two-by-two stone windmill, round stone tower, red conical cap, wooden sails, a dark door at the base, storybook folk style.',
     [('sails', 4, 2, 'the sails turn in four steps'), ('flour', 3, 3, 'flour puffs from the door')]),
    ('bakery', 'Bakery', 2, bakery,
     'Flour becomes bread here. A stone bakehouse with a chimney and a warm oven.',
     'A two-by-two stone bakehouse, red roof, a tall chimney with a dark top, a dark door and a window glowing warm from the oven, storybook folk style.',
     [('oven', 2, 2, 'the oven glow pulses, two frames'), ('smoke', 3, 2, 'chimney smoke')]),
    ('brewery', 'Brewery', 2, brewery,
     'Two grain make a jug of beer. Stone walls, two barrels and a brick chimney.',
     'A two-by-two brewery: stone walls, a red roof, two oak barrels by the door and a brick chimney, storybook folk style.',
     [('bubbles', 3, 3, 'the kettle bubbles, three frames')]),
    ('sawmill', 'Sawmill', 2, sawmill,
     'Logs become planks. An open shed with a steel saw blade, a small gear on the frame, and a stack of logs.',
     'A two-by-two open sawmill shed on wooden posts, a steel saw frame with a small gear, a stack of logs on one side and fresh planks on the other, storybook folk style.',
     [('blade', 4, 4, 'the saw blade flicks up and down'), ('gear', 4, 2, 'the small gear turns')]),
    ('smithy', 'Smithy', 2, smithy,
     'Wood and stone make tools for the workers. Stone walls, a forge and an anvil.',
     'A two-by-two smithy: stone walls, a dark roof, a glowing forge at the front, an anvil and a brick chimney, storybook folk style.',
     [('sparks', 3, 4, 'sparks fly from the anvil'), ('forge', 3, 3, 'the forge flickers')]),
    ('fishery', 'Fishery', 2, fishery,
     'Fish and game for the table. A drying shed on the edge of a blue pond with net poles.',
     'A two-by-two fishery: a wooden drying shed with a dark roof, a blue pond at the front and two wooden net poles with a net, storybook folk style.',
     [('water', 3, 1, 'the pond ripples, three frames'), ('net', 2, 1, 'the net sways on its poles')]),
    ('hunting', 'Hunting lodge', 2, hunting,
     'A hunter brings in game from the woods. A brown lodge with a bow on the wall.',
     'A two-by-two hunting lodge of dark logs, a brown roof, a dark doorway and a bow hanging on the outside wall, storybook folk style.',
     [('bow', 2, 2, 'the bow shivers on the wall')]),
    ('pasture', 'Pasture', 2, pasture,
     'A two-by-two field inside a wooden fence, with a water trough. Cows graze here and give milk.',
     'A two-by-two pasture: green grass inside a wooden fence, a steel water trough, two white cows grazing, storybook folk style.',
     [('cows', 3, 1, 'the cows shift their weight and swish their tails')]),
    ('cheesemaker', 'Cheese maker', 2, cheesemaker,
     'Two milk make a cheese. Cream walls, a steel vat and cheese wheels on the shelf.',
     'A two-by-two cheese maker: cream plaster walls, a red roof, a steel vat at the side and round golden cheese wheels on a shelf, storybook folk style.',
     [('vat', 2, 1, 'the vat lid rises and falls')]),
    ('tailor', 'Tailor', 2, tailor,
     'Cloth for the valley. A workshop with a purple roof and cloth hanging in the window.',
     'A two-by-two tailor workshop: cream walls, a purple roof, purple cloth hanging in the front window, a bolt of cloth on a rack, storybook folk style.',
     [('cloth', 2, 1, 'the cloth in the window flutters')]),
    ('apothecary', 'Apothecary', 2, apothecary,
     'Remedies from herbs. A stone shop with a green roof, glass bottles and a gold sign.',
     'A two-by-two apothecary: stone walls, a green tiled roof, glass bottles in the window, a gold hanging sign, storybook folk style.',
     [('pot', 2, 2, 'the pot bubbles, two frames')]),
]


def main():
    out = {'id': 'campaign4-buildings', 'version': 4,
           'unit': {'voxels_per_cell': 10, 'largest_building_cells': 2},
           'note': 'Low density only. Boxes are [x0, y0, z0, x1, y1, z1, colour] in voxels; a building one cell across is 10 voxels wide, '
                   'two cells across is 20. Generated by tools/make_building_art.py.',
           'palette': PALETTE, 'buildings': []}
    for bid, name, cells, design, description, prompt, anim in BUILDINGS:
        g = Grid()
        design(g)
        out['buildings'].append({'id': bid, 'name': name, 'size': cells, 'description': description, 'prompt': prompt,
                                 'boxes': g.boxes,
                                 'animations': [{'id': a[0], 'frames': a[1], 'fps': a[2], 'what': a[3]} for a in anim]})
    path = ROOT / 'assets' / 'specs' / 'campaign4-buildings.json'
    path.write_text(json.dumps(out, indent=1) + '\n')
    js = ROOT / 'js' / 'c4-building-art.js'
    js.write_text('// Generated by tools/make_building_art.py from assets/specs/campaign4-buildings.json. Do not edit by hand.\n'
                  '(function (root) {\n  root.C4PALETTE = ' + json.dumps(PALETTE, separators=(',', ':')) + ';\n'
                  '  root.C4TEXTURED = [];\n'
                  '  root.C4BUILDINGS = ' + json.dumps({b['id']: b for b in out['buildings']}, separators=(',', ':')) +
                  ';\n})(typeof globalThis !== "undefined" ? globalThis : this);\n')
    print('wrote', path.name, 'and', js.name, 'with', len(out['buildings']), 'buildings')
    for b in out['buildings']:
        print(f"  {b['id']:12s} {b['size']} x {b['size']} cells, {len(b['boxes']):2d} boxes")


if __name__ == '__main__':
    main()
