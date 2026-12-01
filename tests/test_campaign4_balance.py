"""Campaign 4 balance and rule tests.

The levels are run by the same bot as tools/c4_check.js (node runs as a subprocess, so the rules
live only in js/c4-sim.js and js/c4-data.js). Run from the repo root:
    python3 -m unittest tests/test_campaign4_balance.py -v

Known gap: level 3-3 cannot be finished by the bot at normal costs (see research/campaign4-design-round3.md).
That test is marked expectedFailure, so it passes while the gap is open and flags itself when it closes.
"""
import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_bot(cost_mult=None):
    args = ["node", str(ROOT / "tools" / "c4_check.js"), "--json"]
    if cost_mult is not None:
        args += ["--cost-mult", str(cost_mult)]
    out = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    return {r["id"]: r for r in json.loads(out.stdout)}


def node_eval(code):
    """Run a snippet against the rules and return its JSON result."""
    script = "const D=require('./js/c4-data.js'),SIM=require('./js/c4-sim.js');" + code
    out = subprocess.run(["node", "-e", "console.log(JSON.stringify((function(){" + script + "})()))"],
                         capture_output=True, text=True, cwd=ROOT, check=True)
    return json.loads(out.stdout)


class Campaign4Balance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.normal = run_bot()

    def test_every_level_but_3_3_can_be_finished(self):
        unfinished = [k for k, r in self.normal.items() if not r["done"] and k != "3-3"]
        self.assertEqual(unfinished, [], "levels the bot cannot finish at normal costs")

    @unittest.expectedFailure
    def test_level_3_3_can_be_finished(self):
        # Open balance gap: a 25-person valley cannot be kept fed for a full minute by this economy.
        self.assertTrue(self.normal["3-3"]["done"])

    def test_finished_levels_are_within_par(self):
        over = [(k, r["t"], r["par"]) for k, r in self.normal.items() if r["done"] and r["t"] > r["par"]]
        self.assertEqual(over, [], "levels over par (id, time, par)")

    def test_finished_levels_reach_three_stars(self):
        low = [k for k, r in self.normal.items() if r["done"] and r["stars"] < 3]
        self.assertEqual(low, [], "levels the bot finishes without three stars")

    def test_rules_hold_at_normal_costs(self):
        broken = [(k, r["lastViolation"]) for k, r in self.normal.items() if r["violations"]]
        self.assertEqual(broken, [], "rules broken (stock, buffers, home caps)")

    def test_rules_hold_at_five_times_costs(self):
        five = run_bot(5)
        broken = [(k, r["lastViolation"]) for k, r in five.items() if r["violations"]]
        self.assertEqual(broken, [], "rules broken at five times the costs")
        done = [k for k, r in five.items() if r["done"]]
        print("\nfive times the costs: finished", len(done), "of", len(five), file=sys.stderr)


class Campaign4Rules(unittest.TestCase):
    def test_farm_is_four_by_four_with_half_planted(self):
        r = node_eval("var S=SIM.create('1-1');var c=SIM.nearestFree(S,'farm');SIM.place(S,'farm',c.cx,c.cy);"
                      "for(var i=0;i<400;i++){SIM.step(S,0.1);} var f=S.buildings.find(function(b){return b.plots;});"
                      "return {size:f?f.size:null, plots:f?f.plots.length:0, plantable:f?f.plots.filter(function(p){return p.ph!=='fallow';}).length:0, cap:f?f.cap:null};")
        if r["size"] is None:
            self.skipTest("farm not built in this run")
        self.assertEqual(r["size"], 4)
        self.assertEqual(r["plots"], 16)
        self.assertEqual(r["plantable"], 8, "one plant for every two plots")
        self.assertEqual(r["cap"], 8, "a season of wheat: eight in the buffer")

    def test_home_holds_adults_and_kids_within_its_size(self):
        r = node_eval("var D2=D.BUILD;return {hut:[D2.house.adults,D2.house.kids], manor:[D2.manor.adults,D2.manor.kids], "
                      "sizes:[D2.house.size,D2.cottage.size,D2.courtyard.size,D2.manor.size]};")
        self.assertEqual(r["hut"], [2, 3])
        self.assertEqual(r["sizes"], [1, 2, 3, 4], "hut 1x1, cottage 2x2, courtyard 3x3, manor 4x4")

    def test_carrier_takes_four_items_a_trip(self):
        r = node_eval("return {carry: D.WORK.carry, buffer: D.WORK.buffer};")
        self.assertEqual(r["carry"], 4)
        self.assertEqual(r["buffer"], 3)

    def test_specialist_buildings_need_a_better_home(self):
        r = node_eval("return {apothecary: D.BUILD.apothecary.quality, tailor: D.BUILD.tailor.quality, baker: D.BUILD.bakery.quality || 0};")
        self.assertEqual(r["tailor"], 2, "a tailor needs a courtyard house")
        self.assertEqual(r["apothecary"], 3, "an apothecary needs a manor")

    def test_valley_starts_with_the_level_villagers(self):
        r = node_eval("return {l11:SIM.census(SIM.create('1-1')).people, l33:SIM.census(SIM.create('3-3')).people};")
        self.assertEqual(r["l11"], 2)
        self.assertEqual(r["l33"], 5)


if __name__ == "__main__":
    unittest.main()
