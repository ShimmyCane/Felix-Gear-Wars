#!/usr/bin/env python3
"""Campaign 4 building art: one parametric design per building, drawn at two resolutions.

Each design is written in ten-voxel units per cell (the low design). The high design (30 voxels per cell)
is the same shape scaled by three, with texture added (a hash-based speckle on walls, roofs and planks),
so the two versions match in silhouette and differ in detail.

Writes:
  assets/specs/campaign4-buildings.json  the source: description, prompt, and both designs as voxel runs
  js/c4-building-art.js                  the same data as a script the page can load from a local file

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
TEXTURED = {'cream', 'stone', 'wood', 'barnWood', 'planks', 'brick', 'roof', 'darkRoof', 'trunk', 'crate', 'hay', 'soil', 'grass'}


# Animation plans per building, at each quality. Low moves in whole voxels at a few frames a second;
# high moves in finer steps at more frames, and adds small extras (smoke, dust, ripples) that low leaves out.
# Workers animate at ten voxels per cell at both qualities (their poses are in js/c4-art.js).
ANIMS = {
    'house':       {'low': [('hearth', 2, 2, 'flicker in the window, two frames')],
                    'high': [('hearth', 6, 6, 'soft flicker and a wisp of smoke from the chimney')]},
    'shack':       {'low': [('door', 2, 1, 'door swings open and shut when someone comes in')],
                    'high': [('door', 6, 4, 'door swings on its hinge with a shadow shift'), ('smoke', 4, 3, 'smoke from the stove pipe')]},
    'cottage':     {'low': [('smoke', 2, 2, 'chimney puffs, two frames')],
                    'high': [('smoke', 6, 4, 'chimney smoke drifts and thins'), ('washing', 4, 2, 'washing on the line sways')]},
    'manor':       {'low': [('flag', 2, 2, 'flag on the tower flicks, two frames')],
                    'high': [('flag', 6, 4, 'flag rippling in the wind'), ('windows', 3, 1, 'lamps light up in the windows at dusk')]},
    'farm':        {'low': [('plots', 4, 1, 'each plot steps to its next stage, one stage a few seconds')],
                    'high': [('plots', 8, 3, 'plot stages change with a soft tint'), ('wheat', 8, 4, 'wheat sways in the wind'), ('birds', 4, 2, 'a bird lands on a plot and leaves')]},
    'store':       {'low': [('stack', 2, 1, 'a carrier drops a crate on the stack')],
                    'high': [('stack', 4, 2, 'crate lowered onto the stack'), ('dust', 3, 3, 'dust puff on landing')]},
    'barn':        {'low': [('door', 2, 1, 'barn door creaks open, two frames')],
                    'high': [('door', 6, 4, 'barn door swings'), ('dust', 3, 3, 'dust drifts out of the door while threshing')]},
    'mill':        {'low': [('sails', 4, 2, 'sails turn in four steps')],
                    'high': [('sails', 12, 8, 'sails turn smoothly'), ('flour', 4, 4, 'flour puffs from the hopper')]},
    'bakery':      {'low': [('oven', 2, 2, 'oven glow pulses, two frames')],
                    'high': [('oven', 6, 6, 'oven glow pulses and flickers'), ('smoke', 4, 3, 'chimney smoke with warm steam')]},
    'sawmill':     {'low': [('blade', 4, 4, 'saw blade flicks up and down')],
                    'high': [('blade', 10, 8, 'saw blade spins with a blur'), ('sawdust', 4, 4, 'sawdust falls from the blade')]},
    'fishery':     {'low': [('water', 3, 1, 'pond ripples, three frames')],
                    'high': [('water', 8, 4, 'ripples spread across the pond'), ('net', 4, 2, 'net sways on its poles')]},
    'hunting':     {'low': [('door', 2, 1, 'door swings shut')],
                    'high': [('door', 6, 4, 'door swings'), ('bow', 4, 2, 'bow shivers on the wall')]},
    'pasture':     {'low': [('cows', 3, 1, 'cows shift their weight, three frames')],
                    'high': [('cows', 6, 3, 'cows graze, heads dip, tails swish'), ('grass', 6, 3, 'grass moves in the breeze')]},
    'cheesemaker': {'low': [('vat', 2, 1, 'vat lid rises and falls')],
                    'high': [('vat', 4, 2, 'vat stirred, steam rising'), ('steam', 6, 4, 'warm steam drifts from the vat')]},
    'tailor':      {'low': [('cloth', 2, 1, 'cloth in the window sways')],
                    'high': [('cloth', 6, 3, 'cloth flutters in the breeze'), ('thread', 4, 2, 'thread on the spool turns')]},
    'apothecary':  {'low': [('pot', 2, 2, 'pot bubbles, two frames')],
                    'high': [('pot', 6, 5, 'pot bubbles and sends up a little steam'), ('sign', 4, 2, 'gold sign swings gently')]},
}


def hexrgb(c):
    return int(PALETTE[c], 16)


class Grid:
    """Voxels of one building at one resolution. Coordinates are given in ten-per-cell units."""

    def __init__(self, res, size):
        self.res = res
        self.k = res / 10.0
        self.size = size
        self.cells = {}
        self.boxes = []

    @property
    def hi(self):
        return self.res >= 30

    def box(self, x0, y0, z0, x1, y1, z1, col):
        self.boxes.append([x0, y0, z0, x1, y1, z1, col])
        k = self.k
        for x in range(round(x0 * k), round(x1 * k)):
            for y in range(round(y0 * k), round(y1 * k)):
                for z in range(round(z0 * k), round(z1 * k)):
                    self.cells[(x, y, z)] = col

    def shell_runs(self):
        """Keep the voxels that show (a neighbour is empty), texture the high design, and merge into runs along x."""
        keep = {}
        for (x, y, z), c in self.cells.items():
            if any((x + dx, y + dy, z + dz) not in self.cells
                   for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                keep[(x, y, z)] = c
        runs = []
        for (x, y, z) in sorted(keep, key=lambda p: (p[1], p[2], p[0])):
            c = keep[(x, y, z)]
            col = hexrgb(c)
            if self.hi and c in TEXTURED:
                h = (x * 73856093 ^ y * 19349663 ^ z * 83492791) & 0xffff
                shade = 0.92 + (h % 16) / 100.0        # 0.92 to 1.07 brightness
                r, g, b = (col >> 16) & 255, (col >> 8) & 255, col & 255
                col = (min(255, int(r * shade)) << 16) | (min(255, int(g * shade)) << 8) | min(255, int(b * shade))
            if runs and runs[-1][1] == y and runs[-1][2] == z and runs[-1][0] + runs[-1][3] == x and runs[-1][4] == col:
                runs[-1][3] += 1
            else:
                runs.append([x, y, z, 1, col])
        return runs

    def top(self):
        return max((z for (_, _, z) in self.cells), default=0) + 1


def house(g):
    g.box(1, 1, 0, 9, 9, 5, 'cream')
    for k in range(4):
        g.box(1 + k, 1 + k, 5 + k, 9 - k, 9 - k, 6 + k, 'roof')
    g.box(4, 8, 0, 6, 9, 3, 'dark')
    g.box(1, 4, 2, 2, 6, 4, 'glass')
    if g.hi:
        g.box(1, 5, 2, 2, 5, 4, 'dark')                 # window bar
        g.box(4, 9, 3, 6, 10, 3, 'handle')              # door latch
        g.box(4, 8, 2, 6, 9, 2, 'wood')                  # step

def shack(g):
    g.box(1, 1, 0, 19, 19, 4, 'wood')
    for k in range(4):
        g.box(k, k, 4 + k, 20 - k, 20 - k, 5 + k, 'darkRoof')
    g.box(8, 18, 0, 12, 20, 3, 'dark')
    g.box(1, 6, 1, 2, 10, 3, 'glass')
    if g.hi:
        g.box(15, 2, 4, 18, 3, 8, 'trunk')              # chimney pipe
        g.box(1, 8, 1, 2, 8, 3, 'dark')

def cottage(g):
    g.box(1, 1, 0, 29, 29, 6, 'cream')
    for k in range(12):
        if 1 + k > 14:
            break
        g.box(1 + k, 1 + k, 6 + k, 29 - k, 29 - k, 7 + k, 'roof')
    g.box(13, 28, 0, 17, 30, 3, 'dark')
    g.box(1, 6, 2, 2, 10, 4, 'glass')
    g.box(1, 18, 2, 2, 22, 4, 'glass')
    g.box(22, 4, 10, 25, 7, 18, 'brick')                # chimney
    if g.hi:
        g.box(1, 8, 3, 2, 8, 4, 'dark')
        g.box(1, 20, 3, 2, 20, 4, 'dark')
        g.box(13, 28, 3, 17, 30, 4, 'trunk')            # lintel

def manor(g):
    g.box(1, 1, 0, 39, 39, 8, 'stone')
    g.box(3, 3, 8, 37, 37, 16, 'cream')
    for k in range(10):
        if 3 + k > 18:
            break
        g.box(3 + k, 3 + k, 16 + k, 37 - k, 37 - k, 17 + k, 'roof')
    g.box(16, 38, 0, 24, 40, 4, 'dark')
    for x0 in (5, 30):
        g.box(x0, 38, 4, x0 + 4, 40, 8, 'glass')
    g.box(0, 0, 8, 8, 8, 24, 'stone')                   # tower
    g.box(0, 0, 24, 8, 8, 30, 'roof')
    if g.hi:
        g.box(12, 38, 4, 16, 40, 8, 'glass')
        g.box(26, 38, 4, 30, 40, 8, 'glass')

def farm(g):
    g.box(0, 0, 0, 40, 40, 1, 'grass')
    for px in range(4):
        for py in range(4):
            if px == 3 and py == 3:
                continue                                  # the farmhouse corner
            x0, y0 = px * 10 + 1, py * 10 + 1
            g.box(x0, y0, 1, x0 + 8, y0 + 8, 2, 'soil')
            if (px + py) % 2 == 0:
                g.box(x0 + 1, y0 + 1, 2, x0 + 7, y0 + 7, 3, 'wheat')
    g.box(28, 28, 1, 39, 39, 6, 'barnWood')
    for k in range(4):
        g.box(28 + k, 28 + k, 6 + k, 39 - k, 39 - k, 7 + k, 'darkRoof')
    g.box(32, 38, 1, 36, 40, 4, 'dark')

def store(g):
    g.box(1, 1, 0, 19, 19, 3, 'planks')
    g.box(2, 2, 3, 8, 8, 7, 'crate')
    g.box(10, 4, 3, 17, 10, 6, 'crate')
    g.box(4, 12, 3, 12, 18, 5, 'crate')
    if g.hi:
        g.box(3, 3, 7, 7, 7, 8, 'planks')
        g.box(11, 5, 6, 16, 9, 7, 'planks')

def barn(g):
    g.box(0, 1, 0, 20, 19, 6, 'barnWood')
    for k in range(5):
        g.box(k, 1 + k, 6 + k, 20 - k, 19 - k, 7 + k, 'darkRoof')
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(14, 1, 0, 19, 8, 3, 'hay')
    if g.hi:
        g.box(3, 1, 2, 6, 1, 5, 'dark')                 # plank door lines

def mill(g):
    g.box(1, 1, 0, 19, 19, 5, 'stone')
    g.box(5, 5, 5, 15, 15, 9, 'stone')
    for k in range(4):
        g.box(5 + k, 5 + k, 9 + k, 15 - k, 15 - k, 10 + k, 'roof')
    g.box(19, 5, 8, 20, 16, 10, 'wood')                 # sails
    g.box(8, 19, 0, 12, 20, 3, 'dark')
    if g.hi:
        g.box(19, 9, 8, 20, 12, 10, 'sail')

def bakery(g):
    g.box(1, 1, 0, 19, 19, 5, 'stone')
    for k in range(2):
        g.box(1 + k, 1 + k, 5 + k, 19 - k, 19 - k, 6 + k, 'roof')
    g.box(14, 14, 5, 17, 17, 12, 'stone')
    g.box(14, 14, 12, 17, 17, 13, 'dark')
    g.box(8, 19, 0, 12, 20, 3, 'dark')
    if g.hi:
        g.box(3, 0, 2, 6, 1, 4, 'glass')
        g.box(13, 18, 2, 14, 19, 3, 'gold')             # oven glow

def sawmill(g):
    g.box(0, 1, 0, 20, 19, 4, 'wood')
    g.box(0, 1, 4, 20, 19, 5, 'darkRoof')
    g.box(14, 6, 0, 17, 12, 7, 'steel')
    g.box(1, 2, 0, 6, 8, 3, 'trunk')
    g.box(1, 10, 0, 6, 16, 2, 'planks')
    if g.hi:
        g.box(15, 7, 7, 16, 11, 8, 'steel')

def fishery(g):
    g.box(1, 1, 0, 19, 12, 4, 'wood')
    g.box(0, 0, 4, 20, 13, 5, 'darkRoof')
    g.box(0, 13, 0, 20, 20, 1, 'water')
    g.box(16, 14, 1, 17, 15, 7, 'wood')
    g.box(3, 14, 1, 4, 15, 6, 'wood')
    if g.hi:
        g.box(6, 14, 2, 13, 14, 2, 'dark')              # net line
        g.box(6, 14, 2, 6, 19, 2, 'dark')

def hunting(g):
    g.box(1, 1, 0, 19, 19, 4, 'trunk')
    for k in range(4):
        g.box(k, k, 4 + k, 20 - k, 20 - k, 5 + k, 'darkRoof')
    g.box(8, 19, 0, 12, 20, 3, 'dark')
    g.box(17, 8, 5, 18, 12, 8, 'handle')                # bow on the wall
    if g.hi:
        g.box(3, 1, 2, 5, 1, 3, 'glass')

def pasture(g):
    g.box(0, 0, 0, 30, 30, 1, 'grass')
    for i in range(0, 30, 6):
        g.box(i, 0, 1, i + 1, 1, 4, 'wood')
        g.box(i, 29, 1, i + 1, 30, 4, 'wood')
        g.box(0, i, 1, 1, i + 1, 4, 'wood')
        g.box(29, i, 1, 30, i + 1, 4, 'wood')
    g.box(0, 0, 2, 30, 1, 3, 'wood')
    g.box(0, 29, 2, 30, 30, 3, 'wood')
    g.box(10, 20, 1, 20, 23, 3, 'steel')                # trough
    for cx, cy in ((4, 8), (16, 14)):
        g.box(cx, cy, 2, cx + 5, cy + 6, 5, 'milk')     # cow body
        g.box(cx + 5, cy + 1, 4, cx + 7, cy + 5, 6, 'milk')  # head
        g.box(cx, cy, 1, cx + 1, cy + 1, 2, 'dark')     # legs
        g.box(cx + 4, cy + 5, 1, cx + 5, cy + 6, 2, 'dark')
    if g.hi:
        g.box(5, 9, 5, 7, 10, 6, 'dark')                # spots
        g.box(17, 15, 5, 19, 16, 6, 'dark')

def cheesemaker(g):
    g.box(1, 1, 0, 19, 19, 5, 'cream')
    for k in range(3):
        g.box(k, k, 5 + k, 20 - k, 20 - k, 6 + k, 'roof')
    g.box(3, 14, 5, 8, 18, 8, 'steel')                  # vat
    g.box(12, 14, 5, 16, 18, 7, 'cheese')               # cheese wheels
    g.box(8, 19, 0, 12, 20, 3, 'dark')
    if g.hi:
        g.box(4, 15, 8, 7, 17, 8, 'milk')

def tailor(g):
    g.box(1, 1, 0, 29, 29, 5, 'cream')
    for k in range(10):
        if 1 + k > 14:
            break
        g.box(1 + k, 1 + k, 5 + k, 29 - k, 29 - k, 6 + k, 'cloth')
    g.box(18, 28, 3, 24, 30, 5, 'cloth')                # cloth in the window
    g.box(13, 28, 0, 17, 30, 3, 'dark')
    g.box(3, 4, 0, 4, 5, 8, 'handle')                    # bolt on a rack
    if g.hi:
        g.box(19, 28, 1, 23, 30, 2, 'gold')

def apothecary(g):
    g.box(1, 1, 0, 19, 19, 4, 'stone')
    for k in range(3):
        g.box(k, k, 4 + k, 20 - k, 20 - k, 5 + k, 'green')
    g.box(12, 14, 4, 14, 18, 7, 'glass')                # bottles
    g.box(16, 14, 4, 18, 18, 6, 'glass')
    g.box(7, 19, 8, 13, 20, 9, 'gold')                  # sign
    g.box(8, 19, 0, 12, 20, 3, 'dark')
    if g.hi:
        g.box(12, 14, 7, 14, 18, 8, 'handle')

BUILDINGS = [
    # id, name, size, design, description, prompt
    ('house', 'Hut', 1, house,
     'The first home: one room for a couple and their children. Cream walls, a red roof, a dark door and a glass window.',
     'A small storybook hut, one room, cream plaster walls, a steep red tile roof, a dark wooden door and one round glass window, warm afternoon light, hand-painted folk style, seen from a three-quarter view.'),
    ('shack', 'Shack', 2, shack,
     'A bigger hut for a family with two children. Weathered wood walls under a lean-to roof.',
     'A weathered wooden shack, two rooms, grey-brown planks, a dark sloping roof, a dark doorway and a small glass window, a little rain barrel by the door, folk storybook style.'),
    ('cottage', 'Cottage', 3, cottage,
     'A three-by-three home with several rooms round a yard. Families are happier here, and tailors work in the big rooms.',
     'A three-by-three cottage with cream walls, a deep red roof, a brick chimney, a central dark door with a wooden lintel and glass windows on both sides, a little garden of stones, folk storybook style.'),
    ('manor', 'Manor', 4, manor,
     'The top home: stone ground floor, a cream upper storey, a red roof and a tower. Apothecaries and teachers live here.',
     'A four-by-four manor house, stone ground floor, cream upper storey with tall glass windows, a red roof and a square tower at the corner, a great dark door, storybook folk style.'),
    ('farm', 'Farm', 4, farm,
     'A four-by-four farm: sixteen plots, every other one planted. The shed in the corner keeps the tools and the seed.',
     'A four-by-four farm seen from above: sixteen soil plots in a grid, some sown with golden wheat, green grass between, a small barn shed in one corner with a red roof, storybook folk style.'),
    ('store', 'Store', 2, store,
     'A second stockpile near the workplaces. Crates and planks, where carriers drop their loads.',
     'A two-by-two stockpile yard: stacked wooden crates and plank floor, a few crates on top, no roof, warm storybook folk style.'),
    ('barn', 'Barn', 2, barn,
     'Where grain is kept. A dark wooden barn with a red roof, a door and hay by the entrance.',
     'A two-by-two timber barn, orange-brown boards, a dark red roof, a wide dark door and a stack of golden hay beside it, storybook folk style.'),
    ('mill', 'Mill', 2, mill,
     'Grinds grain into flour. A stone tower with a red cap and wooden sails.',
     'A two-by-two stone windmill, round stone tower, red conical cap, four wooden sails turning, a dark door at the base, storybook folk style.'),
    ('bakery', 'Bakery', 2, bakery,
     'Flour becomes bread here. A stone bakehouse with a chimney and a warm oven.',
     'A two-by-two stone bakehouse, red roof, a tall chimney with a dark top, a dark door and a small window glowing warm from the oven, storybook folk style.'),
    ('sawmill', 'Sawmill', 2, sawmill,
     'Logs become planks. An open shed with a steel saw blade and a stack of logs.',
     'A two-by-two open sawmill shed on wooden posts, a steel saw blade hanging in the frame, a stack of logs on one side and fresh planks on the other, storybook folk style.'),
    ('fishery', 'Fishery', 2, fishery,
     'Fish and game for the table. A drying shed on the edge of a blue pond with net poles.',
     'A two-by-two fishery: a wooden drying shed with a dark roof, a blue pond at the front and two wooden net poles with a net, storybook folk style.'),
    ('hunting', 'Hunting lodge', 2, hunting,
     'A hunter brings in game from the woods. A brown lodge with a bow on the wall.',
     'A two-by-two hunting lodge of dark logs, a brown roof, a dark doorway and a bow hanging on the outside wall, storybook folk style.'),
    ('pasture', 'Pasture', 3, pasture,
     'A three-by-three field with a fence and a water trough. Cows graze here and give milk.',
     'A three-by-three pasture: green grass inside a wooden fence, a steel water trough, two white cows with dark spots grazing, storybook folk style.'),
    ('cheesemaker', 'Cheese maker', 2, cheesemaker,
     'Two milk make a cheese. Cream walls, a steel vat and cheese wheels stacked on the shelf.',
     'A two-by-two cheese maker: cream plaster walls, a red roof, a steel vat at the side and round golden cheese wheels on a shelf, storybook folk style.'),
    ('tailor', 'Tailor', 3, tailor,
     'Cloth for the valley. A three-by-three workshop with a purple roof and cloth in the window.',
     'A three-by-three tailor workshop: cream walls, a purple roof, purple cloth hanging in the front window, a bolt of cloth on a rack, storybook folk style.'),
    ('apothecary', 'Apothecary', 2, apothecary,
     'Remedies from herbs. A stone shop with a green roof, glass bottles and a gold sign.',
     'A two-by-two apothecary: stone walls, a green tiled roof, glass bottles in the window, a gold hanging sign, storybook folk style.'),
]


def design_boxes(size, design):
    g = Grid(10, size)                       # the design is written once, in ten-per-cell units
    design(g)
    return g.boxes


def voxel_count(res, size, design):
    g = Grid(res, size)
    design(g)
    return sum(r[3] for r in g.shell_runs())


def main():
    out = {'id': 'campaign4-buildings', 'version': 3,
           'unit': {'cell_voxels': {'low': 10, 'high': 30}},
           'note': 'Boxes are [x0, y0, z0, x1, y1, z1, colour] in ten-voxel units per cell, from the design in tools/make_building_art.py. '
                   'The page draws the low design at 10 voxels per cell and the high design at 30, by scaling the boxes by 3 and adding texture to the high design.',
           'palette': PALETTE, 'buildings': []}
    for bid, name, size, design, description, prompt in BUILDINGS:
        out['buildings'].append({'id': bid, 'name': name, 'size': size, 'description': description,
                                 'prompt': prompt, 'footprint_cells': size, 'boxes': design_boxes(size, design),
                                 'animations': {q: [{'id': x[0], 'frames': x[1], 'fps': x[2], 'what': x[3]} for x in ANIMS[bid][q]] for q in ('low', 'high')},
                                 'voxels': {'low': voxel_count(10, size, design), 'high': voxel_count(30, size, design)}})
    path = ROOT / 'assets' / 'specs' / 'campaign4-buildings.json'
    path.write_text(json.dumps(out, indent=1) + '\n')
    js = ROOT / 'js' / 'c4-building-art.js'
    js.write_text('// Generated by tools/make_building_art.py from assets/specs/campaign4-buildings.json. Do not edit by hand.\n'
                  '(function (root) {\n  root.C4PALETTE = ' + json.dumps(PALETTE, separators=(',', ':')) + ';\n'
                  '  root.C4TEXTURED = ' + json.dumps(sorted(TEXTURED)) + ';\n'
                  '  root.C4BUILDINGS = ' + json.dumps({b['id']: {k: v for k, v in b.items() if k not in ('voxels',)} for b in out['buildings']}, separators=(',', ':')) +
                  ';\n})(typeof globalThis !== "undefined" ? globalThis : this);\n')
    print('wrote', path.name, 'and', js.name, 'with', len(out['buildings']), 'buildings')
    for b in out['buildings']:
        print(f"  {b['id']:12s} {len(b['boxes']):3d} boxes  low {b['voxels']['low']:6d} voxels  high {b['voxels']['high']:6d} voxels")


if __name__ == '__main__':
    main()
