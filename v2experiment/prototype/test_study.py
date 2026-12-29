"""Check the scorer on synthetic views and the archived cohort without running JFLAP."""
import csv
from itertools import product
import unittest

from .study import HERE, MANIFEST, Run, SCORES, score


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


LOAD = ("0", "READY", "00", "0", "", "")
MID = ("1", "READY", "01", "-1", "", "L")
HALT = ("2", "ACCEPT", "11", "0", "", "LR")
REF = [LOAD, MID, HALT]


def example(views, outcome="A"):
    run = Run(outcome, int(views[-1][0]) if views else 0, 0, "", 0, 0, "", views)
    return score(REF, run)


class Scoring(unittest.TestCase):
    def test_separate_observations(self):
        self.assertEqual(example(REF), ([0] * 6, "", "", 0))
        short = ("1", "ACCEPT", "11", "0", "", "S")
        self.assertEqual(example([LOAD, short])[0], [0, 0, 1, 1, 1, 1])
        reversed_moves = [LOAD, ("1", "READY", "01", "1", "", "R"),
                          ("2", "ACCEPT", "11", "0", "", "RL")]
        self.assertEqual(example(reversed_moves)[0], [0, 0, 0, 1, 1, 1])
        initial = ("0", "READY", "01", "0", "", "")
        self.assertEqual(example([initial, MID, HALT]), ([0, 0, 0, 0, 1, 1], "0", "state", 1))
        interior = ("1", "READY", "01", "-1", "-1:1", "L")
        self.assertEqual(example([LOAD, interior, HALT]), ([0, 0, 0, 0, 0, 1], "1", "data", 1))

    def test_prefix_only(self):
        for outcome in ("INVALID", "STUCK", "LIMIT", "ERROR", "BOUND"):
            self.assertEqual(example([], outcome), (["NA"] * 6, "", "", 0))
            self.assertEqual(example([LOAD], outcome), (["NA"] * 6, "", "", 0))
            changed = ("1", "READY", "10", "-1", "", "L")
            self.assertEqual(example([LOAD, changed], outcome), (["NA"] * 6, "1", "state", 1))

    def test_refusal_does_not_increment_action_count(self):
        rejected = ("0", "REJECT", "00", "0", "", "")
        flags, first, fields, seen = example([LOAD, rejected], "R")
        self.assertEqual((flags, first, seen), ([1] * 6, "1", 1))
        self.assertIn("step", fields.split(","))

    def test_archived_cross_product(self):
        results = HERE / "results"
        cases = {r["program"] for r in read(MANIFEST)}
        variants = {r["variant"] for r in read(results / "variants.tsv")}
        pairs = read(results / "pairs.tsv")
        coverage = read(results / "coverage.tsv")
        keys = set(product(cases, variants))
        self.assertEqual((len(cases), len(variants)), (204, 82))
        for records in (pairs, coverage):
            self.assertEqual(len(records), len(keys))
            self.assertEqual({(r["case"], r["variant"]) for r in records}, keys)
        hits = {(r["case"], r["variant"]): int(r["hits"]) for r in coverage}
        for r in pairs:
            self.assertEqual(r["program"], r["case"])
            self.assertEqual(r["active"] == "1", hits[r["case"], r["variant"]] > 0)
            self.assertEqual(r["counter_checks"], r["views"])
            self.assertEqual(r["counter_disagreements"], "0")
            if r["status"] == "complete":
                values = [int(r[name]) for name in SCORES]
                self.assertEqual(sorted(values), values)
                self.assertEqual(r["D"] == "1", r["ref_end"] != r["u_end"])
                self.assertEqual(r["FC"] == "1", r["F"] == "1" or r["ref_steps"] != r["u_steps"])
                self.assertEqual(r["A"], r["prefix_diff"])
            else:
                self.assertTrue(all(r[k] == "NA" for k in SCORES))
            if r["prefix_diff"] == "1":
                self.assertEqual(r["active"], "1")
                self.assertTrue(r["first"] and r["fields"])


if __name__ == "__main__":
    unittest.main()
