import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

from .programs import prepared, reference
from .study_external import RESULTS, compare, variants, pilot, summarize, SCORES


def actions(path):
    def signature(node):
        return tuple((e.tag, e.get("tape"), e.text or "") for e in node)
    return [signature(t) for t in ET.parse(path).findall(".//transition")]


class Protocol(unittest.TestCase):
    def test_unchanged_programs_and_direct_oracle(self):
        for k, m, w, _, ref in prepared():
            previous = list(m.direct(w))
            self.assertEqual(previous, ref[:len(previous)], k)
            self.assertEqual(ref, list(reference(m, w)), k)

    def test_single_row_edits(self):
        before = actions(pilot.MODEL)
        with TemporaryDirectory() as t:
            folder = Path(t) / "edits"
            for name in variants(folder):
                after = actions(folder / (name+".jff"))
                changed = [(a,b) for a,b in zip(before, after, strict=True) if a!=b]
                self.assertEqual(len(changed), 1, name)
                a, b = changed[0]
                self.assertEqual(sum(x!=y for x,y in zip(a,b,strict=True)),
                                 2 if name.startswith("move") else 1)

    def test_even_sampling_can_miss_step_one(self):
        start = ("0", "READY", "00", "0", "0:0", "")
        end = ("2", "ACCEPT", "10", "0", "0:0", "SS")
        ref = [start, ("1", "READY", "01", "0", "0:1", "S"), end]
        got = [start, ("1", "READY", "01", "0", "0:0", "S"), end]
        self.assertEqual(compare(ref, got), ([0,0,0,0,0,1,1], "1", "data", True))
        self.assertEqual(compare(ref, got[:2]), (["NA"]*7, "1", "data", True))
        self.assertEqual(compare(ref, ref[:2]), (["NA"]*7, "", "", False))

    def test_initial_only(self):
        end = ("1", "ACCEPT", "1", "0", "0:0", "S")
        a = ("0", "READY", "0", "0", "", "")
        b = ("0", "READY", "0", "0", "0:1", "")
        self.assertEqual(compare([a, end], [b, end])[0], [0,0,0,1,1,0,1])

    def test_pair_aggregation(self):
        with (RESULTS/"pairs.tsv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(len(set((r["case"], r["variant"]) for r in rows)), 83*82)
        self.assertEqual(len(rows), 83*82)
        for r in rows:
            for col in (*SCORES, "prefix_diff"):
                if r[col] != "NA":
                    r[col] = int(r[col])
            self.assertEqual(r["all"]=="NA", "READY" in (r["ref_end"],r["u_end"]))
        result = summarize(rows)
        self.assertEqual(result["extra_pairs"], result["pairs"]["all"]-result["pairs"]["terminal"])
        self.assertEqual(result["completed"] + result["censored"], 83*82)


if __name__ == "__main__":
    unittest.main()
