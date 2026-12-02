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
    'leaf': '4f9a4a', 'leaf2': '7cb34b', 'pine': '2f6b45', 'birch': 'efe9da', 'berry': 'c8323a', 'bark': '6b4a30',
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


def charcoal(g):
    g.box(1, 1, 0, 19, 19, 4, 'soil')           # a kiln mound
    g.box(4, 4, 4, 16, 16, 6, 'dark')           # the stack, smoking
    g.box(8, 8, 6, 12, 12, 9, 'dark')
    g.box(0, 0, 0, 20, 1, 1, 'wood')            # logs round the edge
    g.box(0, 19, 0, 20, 20, 1, 'wood')


def mine(g):
    g.box(0, 0, 0, 20, 20, 5, 'stone')          # a hillside
    g.box(7, 0, 0, 13, 2, 4, 'dark')            # the adit
    g.box(6, 0, 4, 14, 1, 6, 'wood')            # the timber frame
    g.box(3, 12, 5, 9, 18, 7, 'trunk')          # a spoil heap


def forge(g):
    g.box(1, 1, 0, 19, 19, 5, 'stone')
    g.roof(1, 1, 19, 19, 5, 'darkRoof', 2)
    g.box(12, 14, 0, 18, 19, 6, 'brick')        # the furnace
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(2, 2, 6, 6, 6, 9, 'steel')            # bars of iron, stacked outside


def sty(g):
    g.box(0, 1, 0, 20, 19, 3, 'wood')           # the fence round the pen
    g.box(1, 2, 3, 19, 18, 4, 'trunk')          # the floor of the pen
    g.box(2, 3, 4, 8, 9, 6, 'brick')            # a pig
    g.box(11, 11, 4, 17, 16, 6, 'brick')        # a second pig
    g.box(4, 15, 4, 9, 18, 5, 'hay')            # straw in the corner


def herbs(g):
    g.box(0, 0, 0, 20, 20, 1, 'grass')
    g.box(2, 2, 1, 9, 9, 2, 'green')            # beds
    g.box(11, 2, 1, 18, 9, 2, 'green')
    g.box(2, 11, 1, 9, 18, 2, 'green')
    g.box(11, 11, 1, 18, 18, 2, 'green')
    g.box(0, 0, 2, 20, 1, 3, 'wood')            # a low border
    g.box(0, 19, 2, 20, 20, 3, 'wood')


def apiary(g):
    g.box(0, 0, 0, 20, 20, 1, 'grass')
    for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
        g.box(x, y, 1, x + 5, y + 5, 3, 'hay')  # straw skeps
        g.box(x + 1, y + 1, 3, x + 4, y + 4, 4, 'wheat')
    g.box(0, 0, 2, 20, 1, 3, 'wood')


def school(g):
    g.box(1, 1, 0, 19, 19, 6, 'cream')
    g.roof(1, 1, 19, 19, 6, 'darkRoof', 4)
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(3, 19, 3, 6, 20, 5, 'glass')
    g.box(15, 19, 3, 17, 20, 5, 'glass')
    g.box(9, 9, 11, 11, 11, 13, 'gold')          # a bell in a small cupola


def counting(g):
    g.box(1, 1, 0, 19, 19, 6, 'stone')
    g.roof(1, 1, 19, 19, 6, 'green', 3)
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(3, 19, 3, 6, 20, 6, 'glass')
    g.box(14, 19, 3, 17, 20, 6, 'glass')
    g.box(12, 6, 6, 16, 10, 7, 'planks')         # the ledger shelf inside, seen through the roof gap


# Trees: four designs, picked at random for each tree in a wood. Low density: ten voxels per cell.
def tree_round(g):
    g.box(4, 4, 0, 6, 6, 5, 'trunk')
    g.box(2, 2, 5, 8, 8, 8, 'leaf')
    g.box(1, 3, 6, 9, 7, 7, 'leaf2')


def tree_pine(g):
    g.box(4, 4, 0, 6, 6, 3, 'bark')
    g.box(3, 3, 3, 7, 7, 6, 'pine')
    g.box(2, 2, 6, 8, 8, 8, 'pine')
    g.box(3, 3, 8, 7, 7, 10, 'pine')


def tree_birch(g):
    g.box(4, 4, 0, 6, 6, 7, 'birch')
    g.box(2, 2, 6, 8, 8, 9, 'leaf2')
    g.box(3, 1, 7, 7, 9, 9, 'leaf2')


def tree_bush(g):
    g.box(1, 1, 0, 9, 9, 4, 'leaf')
    g.box(3, 3, 4, 4, 4, 5, 'berry')
    g.box(6, 5, 4, 7, 6, 5, 'berry')
    g.box(4, 7, 4, 5, 8, 5, 'berry')


def rubble(g):
    # a heap of stones and broken planks over a two by two cell footprint (the one-cell rubble is the same heap, smaller)
    g.box(1, 2, 0, 9, 9, 2, 'stone')
    g.box(10, 5, 0, 19, 17, 3, 'stone')
    g.box(3, 12, 0, 8, 18, 2, 'trunk')
    g.box(12, 2, 2, 17, 6, 4, 'planks')
    g.box(14, 11, 0, 18, 15, 3, 'darkRoof')


def rock(g):
    # a stand-in: the rock is redrawn at hi-res and tools/make_c4_hires.py --lowres supplies the boxes
    g.box(3, 3, 0, 7, 7, 3, 'stone')


NATURE = [
    ('rubble', 'Rubble', rubble), ('rock', 'Rock', rock),
    ('tree-round', 'Round tree', tree_round), ('tree-pine', 'Pine', tree_pine),
    ('tree-birch', 'Birch', tree_birch), ('tree-bush', 'Berry bush', tree_bush),
]


def hospital(g):
    g.box(1, 1, 0, 19, 19, 6, 'cream')
    g.roof(1, 1, 19, 19, 6, 'roof', 3)
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(9, 9, 6, 11, 11, 9, 'glass')            # a window with a cross
    g.box(4, 1, 0, 6, 2, 4, 'green')              # a bed in the yard


def keep(g):
    g.box(1, 1, 0, 19, 19, 8, 'stone')
    g.box(0, 0, 8, 20, 20, 9, 'darkRoof')        # a battlement
    g.box(3, 3, 9, 6, 6, 12, 'stone')
    g.box(14, 14, 9, 17, 17, 12, 'stone')
    g.box(8, 19, 0, 12, 20, 4, 'dark')           # the gate


def oilpress(g):
    g.box(1, 1, 0, 19, 19, 5, 'wood')
    g.roof(1, 1, 19, 19, 5, 'darkRoof', 2)
    g.box(12, 12, 1, 18, 18, 4, 'steel')         # the press
    g.box(3, 3, 0, 6, 6, 3, 'gold')              # jars of oil
    g.box(8, 19, 0, 12, 20, 4, 'dark')


def brassworks(g):
    g.box(1, 1, 0, 19, 19, 6, 'stone')
    g.roof(1, 1, 19, 19, 6, 'darkRoof', 3)
    g.box(4, 12, 0, 9, 18, 4, 'gold')            # brass fittings in a heap
    g.box(12, 14, 4, 17, 17, 9, 'brick')         # the furnace stack
    g.box(8, 19, 0, 12, 20, 4, 'dark')


def runetower(g):
    g.box(5, 5, 0, 15, 15, 12, 'stone')          # a tall stone tower
    g.roof(5, 5, 15, 15, 12, 'darkRoof', 3)
    g.box(8, 14, 0, 12, 15, 4, 'dark')
    g.box(9, 9, 6, 11, 10, 8, 'glass')           # a slit window with a rune stone inside
    g.box(14, 2, 0, 19, 6, 3, 'stone')           # a rune stone in the yard


def trading(g):
    g.box(0, 0, 0, 20, 20, 1, 'planks')          # an open square
    for x, y in ((2, 2), (12, 2)):
        g.box(x, y, 1, x + 6, y + 6, 4, 'wood')  # two stalls
        g.box(x - 1, y - 1, 4, x + 7, y + 7, 5, 'cloth')   # striped awnings
    g.box(3, 13, 0, 17, 17, 1, 'crate')          # crates for trade
    g.box(8, 10, 1, 12, 12, 3, 'steel')         # a weighing scale


def coop(g):
    g.box(1, 1, 0, 19, 19, 4, 'wood')           # a low coop
    g.roof(1, 1, 19, 19, 4, 'darkRoof', 2)
    g.box(4, 4, 0, 8, 8, 2, 'cream')            # hens' nest boxes
    g.box(12, 4, 0, 16, 8, 2, 'cream')
    g.box(8, 19, 0, 12, 20, 3, 'dark')          # the pop door


def sheepfold(g):
    g.box(1, 1, 0, 19, 19, 1, 'grass')
    g.box(1, 1, 0, 19, 2, 2, 'wood')            # a hurdle fold (replaced by the hi-res drawing)


def weaver(g):
    g.box(1, 1, 0, 19, 19, 5, 'cream')
    g.roof(1, 1, 19, 19, 5, 'cloth', 2)


def coop_yard(g):
    g.box(0, 0, 0, 20, 20, 1, 'grass')
    g.box(0, 0, 1, 20, 1, 2, 'wood')            # a fence round the run


def forester(g):
    g.box(1, 1, 0, 19, 19, 5, 'wood')           # a timber hut
    g.roof(1, 1, 19, 19, 5, 'darkRoof', 3)
    g.box(8, 19, 0, 12, 20, 4, 'dark')
    g.box(14, 14, 0, 17, 17, 3, 'green')        # seedlings in a tray
    g.box(15, 14, 3, 16, 17, 6, 'leaf')


# One-cell designs (ten voxels across): the forester's hut and the minor's hut, and a bridge over a river.
def forester_hut(g):
    g.box(1, 1, 0, 9, 9, 5, 'wood')
    g.roof(1, 1, 9, 9, 5, 'darkRoof', 3)
    g.box(4, 8, 0, 6, 9, 3, 'dark')
    g.box(7, 1, 0, 9, 3, 2, 'green')            # the seedling tray by the door
    g.box(8, 1, 2, 9, 2, 4, 'leaf')


def miner_hut(g):
    g.box(1, 1, 0, 9, 9, 5, 'stone')
    g.roof(1, 1, 9, 9, 5, 'darkRoof', 3)
    g.box(4, 8, 0, 6, 9, 3, 'dark')             # the adit door
    g.box(1, 1, 0, 3, 3, 2, 'crate')            # a heap of spoil


def mason_hut(g):
    g.box(1, 1, 0, 9, 9, 5, 'stone')
    g.roof(1, 1, 9, 9, 5, 'darkRoof', 3)
    g.box(6, 8, 0, 9, 9, 3, 'dark')             # the yard gate
    g.box(1, 1, 0, 4, 4, 3, 'stone')            # a stack of cut blocks by the wall


def bridge(g):
    g.box(0, 0, 3, 10, 10, 4, 'planks')         # the deck
    g.box(0, 0, 4, 10, 1, 5, 'dark')            # the rails
    g.box(0, 9, 4, 10, 10, 5, 'dark')


def tavern(g):
    g.box(0, 0, 0, 20, 20, 1, 'planks')          # the yard
    g.box(1, 2, 1, 18, 17, 7, 'wood')            # the house, two storeys of timber
    g.roof(1, 2, 18, 17, 7, 'darkRoof', 3)
    g.box(8, 0, 1, 12, 2, 4, 'dark')             # the door on the street side
    g.box(3, 4, 3, 6, 6, 5, 'glass')             # windows
    g.box(13, 4, 3, 16, 6, 5, 'glass')
    g.box(17, 12, 7, 18, 17, 10, 'handle')       # the sign pole
    g.box(14, 12, 9, 17, 14, 10, 'gold')         # the sign: a tankard


def cart(g):
    g.box(0, 2, 2, 20, 18, 4, 'wood')            # the bed of the cart
    g.box(0, 0, 4, 20, 2, 6, 'barnWood')         # the side rails
    g.box(0, 18, 4, 20, 20, 6, 'barnWood')
    g.box(2, 4, 0, 5, 6, 2, 'trunk')             # the wheels, two on this side
    g.box(15, 4, 0, 18, 6, 2, 'trunk')
    g.box(0, 14, 2, 4, 16, 4, 'wood')            # the shaft
    g.box(6, 6, 4, 14, 14, 6, 'hay')             # a load


def market(g):
    g.box(0, 0, 0, 20, 20, 1, 'planks')          # an open square
    g.box(2, 2, 1, 18, 7, 6, 'wood')             # the counting house
    g.roof(2, 2, 18, 7, 6, 'darkRoof', 2)
    g.box(3, 10, 1, 8, 16, 3, 'crate')           # crates of goods
    g.box(11, 10, 1, 16, 16, 3, 'steel')         # a weighing scale
    g.box(9, 17, 1, 11, 19, 6, 'cloth')          # a striped awning post


def butcher(g):
    g.box(0, 0, 0, 20, 20, 1, 'planks')          # the yard
    g.box(2, 2, 1, 18, 16, 6, 'stone')           # a stone shop
    g.roof(2, 2, 18, 16, 6, 'darkRoof', 2)
    g.box(8, 0, 1, 12, 2, 4, 'dark')             # the door
    g.box(4, 12, 1, 16, 14, 3, 'steel')          # the block and the hooks
    g.box(10, 14, 3, 11, 19, 6, 'handle')        # a hook on a rail


def chandlery(g):
    g.box(0, 0, 0, 20, 20, 1, 'planks')          # the yard
    g.box(2, 2, 1, 18, 16, 6, 'cream')           # a plaster house
    g.roof(2, 2, 18, 16, 6, 'roof', 2)
    g.box(8, 0, 1, 12, 2, 4, 'dark')             # the door
    g.box(3, 12, 1, 6, 14, 5, 'cheese')          # a vat of tallow
    g.box(14, 12, 1, 16, 14, 4, 'milk')          # the soap tub
    g.box(9, 14, 3, 11, 18, 7, 'gold')           # a row of candles on a shelf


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
    ('charcoal', 'Charcoal kiln', 2, charcoal,
     'Four logs slow-burned make one charcoal for the forge. A mound of earth and smoke.',
     'A two-by-two charcoal kiln: a low mound of earth with a dark stack of smoking charcoal, logs stacked round the edge, storybook folk style.',
     [('smoke', 3, 2, 'smoke from the stack in three steps')]),
    ('mine', 'Miner hut', 1, miner_hut,
     'Ore comes out of the hillside. A timber-framed adit, a spoil heap, and a miner at the face.',
     'A two-by-two mine built into a hill: stone face, a dark adit with a timber frame, a heap of spoil beside it, storybook folk style.',
     [('lamp', 2, 2, 'the miner lamp flickers in the adit')]),
    ('forge', 'Forge', 2, forge,
     'Two ore and a charcoal make a bar of iron. A stone forge with a brick furnace and bars stacked outside.',
     'A two-by-two forge: stone walls, a dark roof, a brick furnace glowing at the side and iron bars stacked outside, storybook folk style.',
     [('furnace', 3, 3, 'the furnace glows and flares'), ('sparks', 2, 3, 'sparks from the hammer')]),
    ('sty', 'Pig sty', 2, sty,
     'Pigs fatten on grain. A fenced pen with straw in the corner. Slow, but a good store of meat.',
     'A two-by-two pig sty: a wooden fence round a pen, two fat pigs and straw in the corner, storybook folk style.',
     [('pigs', 3, 1, 'the pigs root and shuffle in the straw')]),
    ('herbs', 'Garden hall', 2, herbs,
     'Herbs for the apothecary, in four beds with a low border. The garden hall keeps the herbs dry in the winter.',
     'A two-by-two herb garden: four green beds with a low wooden border, herbs in flower, storybook folk style.',
     [('leaves', 3, 2, 'the herbs sway in three steps')]),
    ('apiary', 'Apiary', 2, apiary,
     'Hives of bees. Honey keeps well and is traded.',
     'A two-by-two apiary: four straw skeps on a grass patch behind a low border, storybook folk style.',
     [('bees', 4, 4, 'a few bees circle the hives')]),
    ('school', 'School', 2, school,
     'Teachers train the workers, so people gain expertise faster in a valley with a school. A cream hall with a small bell.',
     'A two-by-two schoolhouse: cream walls, a dark roof, a small gold bell in a cupola, two tall windows and a door, storybook folk style.',
     [('bell', 3, 2, 'the small bell rings at the start of the day')]),
    ('counting', 'Counting house', 2, counting,
     'Clerks keep the books. Planks sold make coins. Stone walls, a green roof and a window on the ledgers.',
     'A two-by-two counting house: stone walls, a green roof, two tall windows and a door, a ledger shelf seen through the window, storybook folk style.',
     [('ledger', 2, 1, 'a page turns in the window')]),
    ('hospital', 'Hospital', 2, hospital,
     'Remedies and oil heal the hurt and the sick. A cream hall with a cross in the window and a bed in the yard.',
     'A two-by-two hospital: cream walls, a red roof, a glowing window with a cross, a dark door and a bed under a green canopy in the yard, storybook folk style.',
     [('lamp', 2, 1, 'a lamp burns in the window at night')]),
    ('keep', 'Keep', 2, keep,
     'The town watch. Stone walls with a battlement and a gate; the valley feels safer for it.',
     'A two-by-two keep: stone walls, a dark battlement roof, two small towers and a dark gate, storybook folk style.',
     [('watch', 2, 1, 'a watchman walks the battlement')]),
    ('oilpress', 'Oil press', 2, oilpress,
     'Two honey press one oil, for lamps and the hospital. A wooden press with jars of oil.',
     'A two-by-two oil press: a wooden shed, a steel press, golden jars of oil by the door, storybook folk style.',
     [('press', 3, 2, 'the press is turned in three steps')]),
    ('brassworks', 'Brass works', 2, brassworks,
     'Ore and iron make brass for fittings and gears. A stone works with a brick furnace stack.',
     'A two-by-two brass works: stone walls, a dark roof, a heap of golden brass fittings, a brick furnace stack, storybook folk style.',
     [('furnace', 3, 3, 'the furnace glows and the stack smokes')]),
    ('runetower', 'Rune tower', 2, runetower,
     'Rune stones are read and cut here. A tall stone tower with a slit window and a rune stone in the yard.',
     'A two-by-two rune tower: a tall stone tower with a dark roof, a slit window glowing blue, a rune stone in the yard, storybook folk style.',
     [('glow', 3, 2, 'the rune in the window glows')]),
    ('coop', 'Chicken coop', 2, coop,
     'Chickens eat feed and lay eggs. Eggs are food for the valley.',
     'A two-by-two chicken coop: a low wooden coop with a red-brown roof, cream nest boxes and a dark pop door, storybook folk style.',
     [('hens', 3, 2, 'the hens shuffle and peck in the run')]),
    ('sheepfold', 'Sheepfold', 2, sheepfold,
     'Sheep eat feed and give wool, one for one. A shepherd tends them.',
     'A two-by-two sheepfold: a hurdle fold on grass with woolly sheep, a shelter and a hay rack, storybook folk style.',
     [('sheep', 6, 2, 'the sheep graze and shake their tails')]),
    ('weaver', 'Cotton weaver', 2, weaver,
     'Two wool make a cloth.',
     'A two-by-two cotton weaver: a plaster workshop with an indigo roof, open on a loom, with a spinning wheel, storybook folk style.',
     [('loom', 8, 4, 'the shuttle runs across the loom')]),
    ('forester', 'Forester hut', 1, forester_hut,
     'A forester replants the stumps in the woods with seedlings, so the wood renews itself.',
     'A two-by-two forester hut: a timber hut with a dark roof, a tray of seedlings by the door, storybook folk style.',
     [('sapling', 3, 2, 'a seedling is set into the ground')]),
    ('mason', 'Stone mason hut', 1, mason_hut, 'A stone mason cuts the stone outcrops nearby, and goes out to find new ones.',
     'A one-cell stone mason hut: a grey stone hut with a dark roof and a stack of cut blocks by the wall, storybook folk style.',
     [('chisel', 2, 2, 'the mason taps the stone with a chisel')]),
    ('bridge', 'Bridge', 1, bridge, 'A bridge of planks over a river, so the far bank can be built on.',
     'A one-cell bridge: a plank deck over blue water with two dark rails, storybook folk style.',
     [('sway', 2, 1, 'the planks give a little under a walker')]),
    ('butcher', 'Butcher', 2, butcher, 'Two meat make lard, for candles and soap.',
     'A stone butcher shop with a steel block and hooks in the yard, storybook folk style.',
     [('hook', 2, 2, 'a carcass swings on its hook')]),
    ('chandlery', 'Chandlery', 2, chandlery, 'Lard makes candles for the homes at night, and soap, a luxury.',
     'A plaster chandlery with a vat, a soap tub and a shelf of candles, storybook folk style.',
     [('flame', 2, 2, 'the candle in the window flickers')]),
    ('bar', 'Tavern', 2, tavern, 'Open from the afternoon to the evening: people come for a sausage and a beer.',
     'A two-storey timber tavern on a yard with a door on the street and a tankard sign, storybook folk style.',
     [('sign', 2, 2, 'the tankard sign swings gently')]),
    ('cart', 'Cart', 2, cart, 'A two-wheeled cart: carries twice what a carrier carries on one trip.',
     'A two-wheeled wooden cart with a bed of timber, side rails and a load of hay, storybook folk style.',
     [('wheels', 2, 2, 'the wheels turn when the cart moves')]),
    ('market', 'Market', 2, market, 'The bank: a caravan comes in each year and takes surplus for coins.',
     'A counting house with a striped awning, crates of goods and a weighing scale on an open square, storybook folk style.',
     [('scale', 2, 2, 'the scale swings as coins are counted')]),
    ('trading', 'Trading post', 2, trading,
     'Buys what the valley is short of and sells what it has too much of. An open square with stalls, crates and a scale.',
     'A two-by-two trading post: a planked square, two stalls with striped awnings, crates and a steel scale, storybook folk style.',
     [('scale', 2, 1, 'the scale swings as goods change hands')]),
]


# Design descriptions for the next pass: the layout (a building and its yard, not just the footprint),
# what happens outdoors, and the parts that move. The drawings are a first pass and will be redone.
DETAIL = {
    'hospital': {'layout': 'A cream hall with a yard and a bench under the windows; the beds are in the yard under canopies.',
                 'outdoors': 'Carts of herbs coming in, a healer going from bed to bed.',
                 'moving': ['the lamp in the window', 'the healer', 'the canopy in the wind']},
    'keep': {'layout': 'A stone keep with a battlement and a gate, set at the edge of the square.',
             'outdoors': 'A watchman walking the battlement, the gate opening and closing.',
             'moving': ['the watchman', 'the gate']},
    'oilpress': {'layout': 'A wooden shed with a press in the yard and jars stacked by the door.',
                 'outdoors': 'Honey carried in, oil carried out in jars, the press turning.',
                 'moving': ['the press', 'the jars']},
    'brassworks': {'layout': 'A stone works with a yard of brass fittings in a heap and a brick furnace stack.',
                   'outdoors': 'Carts of ore coming in, brass fittings carried out, smoke from the stack.',
                   'moving': ['the furnace', 'the smoke from the stack']},
    'runetower': {'layout': 'A tall stone tower with a rune stone set in the yard.',
                  'outdoors': 'Readers coming down from the tower, a rune stone carried out for cutting.',
                  'moving': ['the rune in the window', 'the reader on the stair']},
    'trading': {'layout': 'An open planked square with two stalls, crates and a scale.',
                'outdoors': 'Carts unloading, goods weighed on the scale, coins changing hands.',
                'moving': ['the scale', 'the awnings']},
    'charcoal': {'layout': 'A round kiln of earth on a cleared patch of ground, with logs stacked round the edge.',
                 'outdoors': 'Logs carried in from the wood, a burner raking the mound, a smell of smoke.',
                 'moving': ['the smoke from the stack', 'the burner raking the mound']},
    'mason': {'layout': 'A stone hut with a yard, and a stack of cut blocks by the wall.',
              'outdoors': 'Blocks cut and stacked, a mason with a chisel and mallet.',
              'moving': ['the mason', 'the chisel']},
    'butcher': {'layout': 'A stone shop on a yard, with a steel block and hooks.',
                'outdoors': 'Meat carried in, carcasses hung on the hooks.',
                'moving': ['the carcass on the hook']},
    'chandlery': {'layout': 'A plaster house with a tallow vat, a soap tub and a shelf of candles.',
                  'outdoors': 'Tallow poured, candles dipped, soap set out to cool.',
                  'moving': ['the candle flame']},
    'bar': {'layout': 'A timber tavern on a yard, two storeys, with a door on the street and a tankard sign.',
            'outdoors': 'Benches in the yard, the sign swinging, people going in and out.',
            'moving': ['the sign', 'the door']},
    'cart': {'layout': 'A two-wheeled cart with a bed of timber and a load of hay.',
             'outdoors': 'The cart loaded and unloaded, the wheels turning.',
             'moving': ['the wheels']},
    'market': {'layout': 'A counting house with crates, a weighing scale and a striped awning, on an open square.',
               'outdoors': 'Coins counted on the scale, goods carried in, a caravan coming and going.',
               'moving': ['the scale', 'the awning']},
    'bridge': {'layout': 'A plank bridge over the river: a deck across one cell, with a dark rail on each side.',
               'outdoors': 'Water runs under the deck.',
               'moving': ['the planks give a little under a walker']},
    'mine': {'layout': 'A timber-framed adit into a hillside, with a spoil heap and a track down to the cart road.',
             'outdoors': 'Carts of ore going down the track, a miner coming out of the adit with a lamp.',
             'moving': ['the lamp in the adit', 'the ore carts on the track', 'the miner']},
    'forge': {'layout': 'A stone workshop with a brick furnace on one side and a yard of iron bars outside.',
              'outdoors': 'Iron bars stacked for carting, a bellows pumping at the door, sparks at the anvil.',
              'moving': ['the furnace glow', 'the bellows', 'the hammer']},
    'sty': {'layout': 'A fenced pen of planks with a small straw shelter, next to a trough.',
            'outdoors': 'Pigs root in the yard, a keeper carrying the feed bucket, the gate swinging.',
            'moving': ['the pigs', 'the gate', 'the feed bucket']},
    'herbs': {'layout': 'Four beds of herbs inside a low border, with a bench and a hut for the drying racks.',
              'outdoors': 'Herbs cut and tied for drying, a basket on the bench, bees visiting the flowers.',
              'moving': ['the herbs in the breeze', 'the gardener at the beds']},
    'apiary': {'layout': 'Four straw skeps on a grass patch, set apart from the paths.',
               'outdoors': 'Bees going in and out, a beekeeper in a veil, a comb being lifted from a skep.',
               'moving': ['the bees', 'the beekeeper']},
    'school': {'layout': 'A cream hall with a yard for the children, a bench under the windows and a bell in a cupola.',
               'outdoors': 'Children in the yard, a teacher at the door, the bell rung at the start of the day.',
               'moving': ['the bell', 'the children', 'the teacher']},
    'forester': {'layout': 'A timber hut at the edge of the woods, with a tray of seedlings by the door.',
                 'outdoors': 'The forester carries seedlings into the woods and sets them in the stumps.',
                 'moving': ['the seedlings', 'the forester']},
    'coop': {'layout': 'A low wooden coop with a run fenced in grass and nest boxes along one wall.',
             'outdoors': 'Hens scratching in the run, eggs gathered from the nest boxes, feed carried in.',
             'moving': ['the hens', 'the poultry keeper']},
    'sheepfold': {'layout': 'A hurdle fold on a grassy slope with a shelter and a hay rack.',
                  'outdoors': 'Sheep graze, wool bales stand by the gate.',
                  'moving': ['the sheep']},
    'weaver': {'layout': 'A plaster workshop open on a loom, a spinning wheel outside.',
               'outdoors': 'Wool bales by the wall, dyed yarn on a rack.',
               'moving': ['the shuttle', 'the spinning wheel']},
    'counting': {'layout': 'A stone office with a green roof, a door onto the square and a ledger shelf inside.',
                 'outdoors': 'Carts of planks being weighed, clerks coming and going with tallies.',
                 'moving': ['a page turning in the window', 'the clerk at the door']},
    'house': {
        'layout': 'One room in a small yard. A low fence of posts and rails runs round a patch of garden.',
        'outdoors': 'A washing line, a water butt by the door, and a hen or two pecking at the fence.',
        'moving': ['washing on the line', 'the door'],
    },
    'shack': {
        'layout': 'A single room with a lean-to roof, set among a few posts and a rail fence. Firewood is stacked against one wall.',
        'outdoors': 'Firewood split on a chopping block, a stove pipe smoking, a dog asleep by the step.',
        'moving': ['the stove pipe smoke', 'the door'],
    },
    'cottage': {
        'layout': 'Two rooms round a small yard, with a fence on the front and a gate. A separate woodshed stands at the back.',
        'outdoors': 'Children and a parent working in the garden, washing on a line, bread cooling on a sill.',
        'moving': ['the washing', 'the gate'],
    },
    'manor': {
        'layout': 'A compound: the main house, a walled courtyard with a gate, and a small garden. Apartments share the upper floors.',
        'outdoors': 'People crossing the courtyard, a cart being loaded at the gate, a flag on the tower.',
        'moving': ['the flag on the tower', 'the courtyard gate', 'lamps in the windows'],
    },
    'townhall': {
        'layout': 'A stone hall with no tower, set back from a square. A low wall and a bench run along the front.',
        'outdoors': 'A notice board by the door, people gathered on the square, the bell-less gear turning above the door.',
        'moving': ['the Great Heart gear on the front wall', 'the lamps'],
    },
    'farm': {
        'layout': 'Four plots of wheat in a square, a shed on the fourth plot, and a fence round the whole field.',
        'outdoors': 'A farmer planting and cutting by hand, a scarecrow between the plots, a cart at the gate.',
        'moving': ['wheat on the sown plots', 'the farmer', 'the plots as they ripen'],
    },
    'store': {
        'layout': 'An open yard of plank floor with stacks of crates, under a sloping awning. A fence keeps the yard in.',
        'outdoors': 'Carriers setting down loads, a cart backing in, a tally board by the gate.',
        'moving': ['carriers', 'the crates as they are stacked'],
    },
    'barn': {
        'layout': 'A tall barn with a wide door, a hay yard in front, and a low fence round the yard.',
        'outdoors': 'Hay pitched from a cart, a pen for the animals, dust from the threshing floor.',
        'moving': ['the barn door', 'the hay being pitched', 'dust from the threshing'],
    },
    'mill': {
        'layout': 'A stone tower on a raised mound, with a grinding house at its foot and a sack hoist on the wall.',
        'outdoors': 'A sack hoist lifting grain to the door, a cart of sacks waiting, flour on the path.',
        'moving': ['the sails, turned by the wind', 'the grinding stones inside, driven by the shaft', 'the sack hoist'],
    },
    'bakery': {
        'layout': 'A stone bakehouse with a yard at the back, a bread rack and a woodpile under a lean-to.',
        'outdoors': 'Loaves cooling on racks in the yard, a baker carrying a peel, wood carried in from the pile.',
        'moving': ['the oven door', 'smoke from the chimney', 'the baker at the peel'],
    },
    'brewery': {
        'layout': 'A stone brewhouse with a yard and a row of barrels under a roof. A brick chimney.',
        'outdoors': 'Barrels rolled into the yard, a cart taking jugs out, steam from the kettle.',
        'moving': ['the kettle bubbles', 'steam from the chimney', 'the barrels being moved'],
    },
    'sawmill': {
        'layout': 'An open-sided shed over a log bay, with the saw frame at the back and planks stacked at the front.',
        'outdoors': 'Logs rolled in from a cart, planks stacked to dry, sawdust on the ground.',
        'moving': ['the saw blade', 'the small gear on the frame, turned by the water wheel', 'logs on the carriage'],
    },
    'smithy': {
        'layout': 'A stone forge building with a yard in front for the anvil and a bellows on the wall.',
        'outdoors': 'A wagon wheel being fitted, tools hung on the wall, the forge glowing through the door.',
        'moving': ['the bellows', 'sparks from the anvil', 'the hammer'],
    },
    'fishery': {
        'layout': 'A drying shed on the bank of a small pond, with a jetty and two net poles.',
        'outdoors': 'Nets hung to dry, fish laid on racks, a boat on the pond.',
        'moving': ['the net on its poles', 'ripples on the pond', 'the boat on the water'],
    },
    'hunting': {
        'layout': 'A log lodge at the edge of a wood, with a fence of stakes round a drying yard.',
        'outdoors': 'Game hung from the eaves, a hunter coming in from the trees, a dog by the gate.',
        'moving': ['the bow on the wall', 'the game on the hooks', 'the hunter coming and going'],
    },
    'pasture': {
        'layout': 'A fenced field with a gate, a water trough and a small shelter for the cows.',
        'outdoors': 'Cows grazing, a cowherd walking the fence, a pail by the gate.',
        'moving': ['the cows grazing', 'the cowherd', 'the water in the trough'],
    },
    'cheesemaker': {
        'layout': 'A cream-walled dairy with a yard, a cold cellar door, and racks of cheese under a lean-to.',
        'outdoors': 'Milk pails carried in from the pasture, cheeses turned on the racks.',
        'moving': ['the vat lid', 'the cheeses turned on the racks', 'steam from the vat'],
    },
    'tailor': {
        'layout': 'A workshop with a yard for the drying cloth, a fence round it, and a rack of bolts by the door.',
        'outdoors': 'Cloth hung on lines to dry, a bolt carried to the door, thread on a spool.',
        'moving': ['the cloth on the lines', 'the spool', 'the shears'],
    },
    'apothecary': {
        'layout': 'A stone shop with a herb garden in a walled yard, and a shelf of jars at the door.',
        'outdoors': 'Herbs hung to dry, a basket of plants carried in, a gold sign swinging over the door.',
        'moving': ['the sign', 'the pot over the fire', 'herbs hung to dry'],
    },
}

# Each animation, described in full: what moves, how, and what the player sees at each quality.
ANIM_TEXT = {
    ('hospital', 'lamp'): 'The lamp in the window glows steadily; a healer crosses the yard, two frames.',
    ('keep', 'watch'): 'A watchman walks the battlement in two steps.',
    ('oilpress', 'press'): 'The press is turned in three steps, the jars rocking slightly.',
    ('brassworks', 'furnace'): 'The furnace glows and the stack smokes in three steps.',
    ('runetower', 'glow'): 'The rune in the window pulses blue in three steps.',
    ('trading', 'scale'): 'The scale swings as goods change hands, two steps.',
    ('charcoal', 'smoke'): 'Smoke rises from the stack in three steps, thinning as it goes.',
    ('mason', 'chisel'): 'The mason taps the stone with a chisel, two frames.',
    ('bridge', 'sway'): 'The planks give a little as a villager crosses.',
    ('bar', 'sign'): 'The tankard sign swings gently, two frames.',
    ('butcher', 'hook'): 'A carcass swings gently on its hook, two frames.',
    ('chandlery', 'flame'): 'The candle flame flickers in the window, two frames.',
    ('market', 'scale'): 'The scale swings as coins are counted, two frames.',
    ('mine', 'lamp'): 'The lamp in the adit flickers, two frames, as the miner moves inside.',
    ('forge', 'furnace'): 'The furnace glow brightens and dims in three steps.',
    ('forge', 'sparks'): 'Sparks fly from the hammer in two bursts.',
    ('sty', 'pigs'): 'The pigs root and shuffle in the straw, three steps.',
    ('herbs', 'leaves'): 'The herbs sway in the breeze in three steps.',
    ('apiary', 'bees'): 'A few bees circle the hives in four steps, going in and out.',
    ('school', 'bell'): 'The small bell rings at the start of the day, three swings.',
    ('counting', 'ledger'): 'A page turns in the window, two frames.',
    ('coop', 'hens'): 'The hens shuffle and peck in the run in three steps.',
    ('forester', 'sapling'): 'A seedling is set into a stump, one step at a time.',
    ('house', 'hearth'): 'The window flickers as if a fire is lit inside, two frames, a slow warm beat.',
    ('shack', 'smoke'): 'Smoke rises from the stove pipe in two puffs; the top curls to the side in the second frame.',
    ('cottage', 'smoke'): 'Two puffs from the chimney; the second drifts further up and thins.',
    ('manor', 'windows'): 'The windows go from dark to lamplit in two steps at dusk.',
    ('townhall', 'gear'): 'The gear on the front wall turns one tooth at a time, four frames, the hub stays still.',
    ('townhall', 'windows'): 'The lamps in the two front windows come on in two steps.',
    ('farm', 'wheat'): 'The wheat on the sown plots sways in four frames, leaning one way then the other.',
    ('farm', 'plots'): 'Each plot steps through its stages: bare, sprout, grown, ripe, and back to bare.',
    ('store', 'stack'): 'A carrier lowers a crate onto the stack in two frames.',
    ('barn', 'dust'): 'Dust puffs out of the door in three steps while the threshing goes on.',
    ('mill', 'sails'): 'The sails, turned by the wind, go round in four steps; the sack hoist lifts with them.',
    ('mill', 'flour'): 'Flour puffs out of the grinding house door in three steps.',
    ('bakery', 'oven'): 'The oven glow brightens and dims in two frames, the baker moving between them.',
    ('bakery', 'smoke'): 'Chimney smoke rises in three steps and drifts over the yard.',
    ('brewery', 'bubbles'): 'The kettle bubbles in three frames; steam lifts off it.',
    ('sawmill', 'blade'): 'The blade goes up and down in four steps; the planks shift on the carriage.',
    ('sawmill', 'gear'): 'The small gear on the frame turns one tooth at a time, four steps.',
    ('smithy', 'sparks'): 'Sparks fly from the anvil in three bursts, each one a little higher.',
    ('smithy', 'forge'): 'The forge flickers in three frames.',
    ('fishery', 'water'): 'Ripples spread across the pond in three frames, from the centre outward.',
    ('fishery', 'net'): 'The net on its poles sways in two frames.',
    ('hunting', 'bow'): 'The bow shivers on its hook in two frames, as if a breeze has caught it.',
    ('pasture', 'cows'): 'The cows shift their weight and swish their tails in three steps.',
    ('cheesemaker', 'vat'): 'The vat lid rises and falls in two frames; steam shows under it.',
    ('tailor', 'cloth'): 'The cloth in the window flutters in two frames.',
    ('apothecary', 'pot'): 'The pot bubbles in two frames and sends up a little steam.',
}


def lowres_overrides():
    """Buildings redrawn at hi-res (tools/make_c4_hires.py --lowres) bring their own 10-voxel boxes, which replace the drawing below."""
    path = ROOT / 'assets' / 'specs' / 'campaign4-lowres.json'
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    for k, v in data.get('palette_add', {}).items():
        PALETTE.setdefault(k, v)
    return {k: v['boxes'] for k, v in data.get('buildings', {}).items()}


def main():
    over = lowres_overrides()
    out = {'id': 'campaign4-buildings', 'version': 7,
           'unit': {'voxels_per_cell': 10, 'largest_building_cells': 2},
           'note': 'Low density only. Boxes are [x0, y0, z0, x1, y1, z1, colour] in voxels; a building one cell across is 10 voxels wide, '
                   'two cells across is 20. Generated by tools/make_building_art.py.',
           'palette': PALETTE, 'buildings': []}
    for bid, name, cells, design, description, prompt, anim in BUILDINGS:
        g = Grid()
        design(g)
        if bid in over:
            g.boxes = over[bid]
        d = DETAIL[bid]
        out['buildings'].append({'id': bid, 'name': name, 'size': cells, 'description': description, 'prompt': prompt,
                                 'design': {'layout': d['layout'], 'outdoors': d['outdoors'], 'moving_parts': d['moving'],
                                            'status': ('redrawn at hi-res; this 10-voxel version is made from it' if bid in over else 'first pass: the drawing is to be redone; the layout and yard are not yet drawn')},
                                 'boxes': g.boxes,
                                 'animations': [{'id': a[0], 'frames': a[1], 'fps': a[2],
                                                 'what': ANIM_TEXT.get((bid, a[0]), a[3])} for a in anim]})
    path = ROOT / 'assets' / 'specs' / 'campaign4-buildings.json'
    path.write_text(json.dumps(out, indent=1) + '\n')
    js = ROOT / 'js' / 'c4-building-art.js'
    nature = []
    for nid, nname, design in NATURE:
        g = Grid()
        design(g)
        if nid in over:
            g.boxes = over[nid]
        nature.append({'id': nid, 'name': nname, 'size': 1, 'boxes': g.boxes})
    out['nature'] = nature
    js.write_text('// Generated by tools/make_building_art.py from assets/specs/campaign4-buildings.json. Do not edit by hand.\n'
                  '(function (root) {\n  root.C4PALETTE = ' + json.dumps(PALETTE, separators=(',', ':')) + ';\n'
                  '  root.C4TEXTURED = [];\n'
                  '  root.C4BUILDINGS = ' + json.dumps({b['id']: b for b in out['buildings'] + nature}, separators=(',', ':')) +
                  ';\n})(typeof globalThis !== "undefined" ? globalThis : this);\n')
    print('wrote', path.name, 'and', js.name, 'with', len(out['buildings']), 'buildings')
    for b in out['buildings']:
        print(f"  {b['id']:12s} {b['size']} x {b['size']} cells, {len(b['boxes']):2d} boxes")


if __name__ == '__main__':
    main()
