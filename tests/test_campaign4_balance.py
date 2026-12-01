"""Campaign 4 balance tests.

Runs every level through the same bot as tools/c4_check.js (node is run as a subprocess,
so the rules live only in js/c4-sim.js and js/c4-data.js). Run: python3 -m unittest tests/test_campaign4_balance.py
"""
import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_bot():
    out = subprocess.run(
        ["node", str(ROOT / "tools" / "c4_check.js"), "--json"],
        capture_output=True, text=True, check=True, cwd=ROOT,
    )
    return json.loads(out.stdout)


class Campaign4Balance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = {r["id"]: r for r in run_bot()}

    def test_every_level_can_be_finished(self):
        unfinished = [k for k, r in self.results.items() if not r["done"]]
        self.assertEqual(unfinished, [], "levels the bot cannot finish")

    def test_every_level_within_par(self):
        over = [(k, r["t"], r["par"]) for k, r in self.results.items() if r["t"] > r["par"]]
        self.assertEqual(over, [], "levels over par (time, par)")

    def test_three_stars_are_reachable(self):
        low = [k for k, r in self.results.items() if r["stars"] < 3]
        self.assertEqual(low, [], "levels the bot finishes without three stars")

    def test_stockpile_never_negative(self):
        for k, r in self.results.items():
            for item, n in r["stock"].items():
                self.assertGreaterEqual(n, 0, f"{k}: {item} went negative")


if __name__ == "__main__":
    unittest.main()
