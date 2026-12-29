"""Regression and integrity tests for the archived external panel."""
import unittest
from dataclasses import replace

from . import analysis as a


class TestOutcomes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.report = a.analyze()
        cls.unary = a.load("unary", a.by_case(a.read(a.V2 / "programs.tsv")))

    def test_archived_outputs(self):
        for name, text in a.render(self.files, self.report):
            self.assertEqual((a.HERE / name).read_text(encoding="utf8"), text)

    def test_outcome_partition(self):
        self.assertEqual(len(self.unary), 7536)
        for group, counts in (("complete", [0, 0, 0, 417, 0]),
                              ("invalid", [1558, 321, 2880, 387, 91]),
                              ("other", [1267, 615, 0, 0, 0])):
            rows = [x for x in self.unary if x.group == group]
            self.assertEqual([sum(x.outcome == o for x in rows) for o in a.OUTCOMES[:5]], counts)
            self.assertEqual(len(rows), sum(counts))
        at_end = [x for x in self.unary if x.invalid_when == "at_end"]
        self.assertEqual(len(at_end), 408)
        self.assertTrue(all(x.outcome == "STUCK" for x in at_end))
        self.assertEqual(sum(x.invalid_when == "earlier" and x.outcome == "STUCK"
                             for x in self.unary), 1150)

    def test_physical_alerts_and_cutoffs(self):
        full = list(a.policies(self.unary, ["V", *a.FIELDS]))
        self.assertEqual([(r["usable"], r["alerts"], r["alert_variants"]) for r in full],
                         [(3775, 3684, 30), (6600, 6509, 42), (4711, 4620, 32), (7536, 7445, 42)])
        bad = [x for x in self.unary if x.group == "invalid"]
        self.assertEqual([r["alerts"] for r in a.policies(bad, ["V", *a.FIELDS])],
                         [3267, 4825, 3588, 5146])
        self.assertEqual([r["alerts"] for r in a.policies(bad, ["V"])],
                         [2880, 4438, 3201, 4759])

    def test_minimum_on_every_terminal(self):
        minimum = self.report["unary"]["posthoc"]
        self.assertEqual(minimum["singleton_witnesses"], {"micro": 5, "T2": 109})
        self.assertEqual(minimum["changed_verdict_also_diff_in_each"], 2880)
        for x in self.unary:
            self.assertEqual(bool(x.diff & {"micro", "T2"}), x.outcome.endswith("_diff"))
            self.assertEqual(bool(x.diff & {"V", "micro"}), bool(x.diff & {"V", "micro", "steps"}))
        self.assertEqual([x["alerts"] for x in a.policies(self.unary, ["V", "micro"])],
                         [3575, 6400, 4511, 7336])

    def test_omit(self):
        omitted = {x["omitted"]: x for x in self.files["omit"] if x["panel"] == "unary"}
        self.assertEqual(len(omitted), 42)
        self.assertEqual({k for k, r in omitted.items() if r["equal"] == 0}, {"erase_095"})
        self.assertEqual({k for k, r in omitted.items() if r["A"] == r["FC"]}, {"erase_007"})
        self.assertEqual(omitted["erase_007"]["A"], 365)
        self.assertEqual(sum(r["A"] == 417 for r in omitted.values()), 36)
        self.assertEqual(self.report["unary"]["FC_miss"], {"n": 9, "micro_diff": 9, "micro_only": 5})

    def test_prototype_and_controls(self):
        rows = {r["group"]: r for r in self.files["outcomes"] if r["panel"] == "prototype"}
        self.assertEqual(rows["other"]["BOUND"], 1335)
        self.assertEqual(rows["other"]["prefix_diff"], 1335)
        self.assertEqual(rows["complete"]["FC"], 3345)
        self.assertEqual(self.report["prototype"]["only_bound"], ["update_10_0"])
        self.assertEqual([(r["clean"], r["guard"]) for r in self.report["control_micro"].values()],
                         [(104, 25), (113, 81), (117, 81)])

    def test_reject_duplicate_and_insufficient_projection(self):
        row = {"case": "c", "variant": "v"}
        with self.assertRaises(ValueError):
            a.index([row, row])
        two = replace(self.unary[0], outcome="signature_diff", diff=frozenset(("T2", "T3")))
        with self.assertRaises(ValueError):
            a.minimum([two])


if __name__ == "__main__":
    unittest.main()
