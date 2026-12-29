"""Offline regression, validation and small-domain tests. Run from any directory."""
import csv
import json
from itertools import product
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
COURSE = PAPER.parent / "research-audit" / "course"
sys.path.insert(0, str(HERE))
import audit


def read(path, delimiter=","):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def measured(cap):
    old = read(COURSE / "cases.tsv", "\t")
    new = read(COURSE / "both.tsv", "\t")
    out = []
    for x, y in zip(old, new, strict=True):
        if (x["word"], x["exact"], x["direct"]) != (y["word"], y["target"], y["slide_direct"]):
            raise ValueError("different case order or references")
        out.append(dict(case=x["word"], task=x["exact"], source=x["direct"],
                        old=x["historical"] if int(x["historical_micro"]) <= cap else "NA",
                        new=y["slide_prototype"] if int(y["slide_micro"]) <= cap else "NA"))
    return out


def literal_scores(rows):
    options = []
    for r in rows:
        alternatives = []
        for u, v in product(*["AR" if r[key] == "NA" else r[key] for key in ("old", "new")]):
            alternatives.append(tuple(int(u != r[ref]) - int(v != r[ref]) for ref in ("source", "task")))
        options.append(alternatives)
    return {tuple(map(sum, zip(*outcomes))) for outcomes in product(*options)}


class Tests(unittest.TestCase):
    def test_input(self):
        header = "case,task,source,old,new\n"
        for text in ("", header, "case,source,task,old,new\na,A,A,A,A\n",
                     header+"a,A,A,R,NA\na,A,R,A,R\n", header+"a,A,A,R,A\n\n",
                     header+"a,R,A,A\n", header+"a,R,A,A,A,A\n", header+"a,R,A,R,\n",
                     header+"a,NA,R,R,R\n", header+"a,R,NA,R,R\n", header+"a,A,R,?,A\n",
                     header+"a,R,A, A,A\n", header+",R,A,A,R\n", header+"  ,A,R,A,R\n",
                     header+'"unfinished,R,A,A,A\n'):
            with self.subTest(text=text), TemporaryDirectory() as temp:
                p = Path(temp) / "in.csv"
                p.write_text(text, encoding="utf-8", newline="")
                with self.assertRaises((ValueError, csv.Error)):
                    audit.audit(p, p.parent / "out")
                self.assertFalse((p.parent / "out").exists())

    def test_example_cli(self):
        words = {x["case"]: x for x in measured(452)}
        rows = audit.read_csv(HERE / "example.csv")
        self.assertEqual(rows, [words[x["case"]] for x in rows])
        with TemporaryDirectory() as temp:
            out = Path(temp) / "audit"
            cmd = [sys.executable, "-I", "-S", "-B", HERE / "audit.py",
                   HERE / "example.csv", "--out", out]
            subprocess.run(cmd, check=True, capture_output=True)
            report = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(report["bounds"], {"G": [1,2], "C": [4,4], "S": [5,6], "H": [-3,-2]})
            self.assertEqual(report["tradeoff"]["minimum_cells"], 7)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            repeated = audit.audit(out / "certificate.csv", out.parent / "again")
            self.assertTrue(repeated["tradeoff"]["forced"])

    def test_two_rows(self):
        alternatives = list(product("AR", "AR", ("A","R","NA"), ("A","R","NA")))
        for pair in product(alternatives, repeat=2):
            rows = [dict(zip(audit.COLUMNS, (str(i), *values))) for i, values in enumerate(pair)]
            observed, _ = audit.evaluate(rows)
            scores = literal_scores(rows)
            for name, k in (("weak", 0), ("strict", 1)):
                values = [min(s,h) >= k for s,h in scores]
                expected = "all" if all(values) else "some" if any(values) else "none"
                self.assertEqual(observed["joint"][name], expected)
            self.assertEqual(observed["tradeoff"]["forced"], all(s > 0 and h < 0 for s,h in scores))
            for j, key in enumerate(("S", "H")):
                vals = [score[j] for score in scores]
                self.assertEqual(observed["bounds"][key], [min(vals), max(vals)])

    def test_147_thresholds(self):
        reference = read(PAPER / "budget.csv")
        self.assertEqual(len(reference), 147)
        witnesses = read(PAPER / "witness.csv")
        comparison = {"G": ("Glo","Ghi"), "C": ("Clo","Chi"), "S": ("sim_lo","sim_hi"),
                      "H": ("task_lo","task_hi")}
        with TemporaryDirectory() as temp:
            base = Path(temp)
            path = base / "observed.csv"
            for row in reference:
                cap = int(row["cap"])
                data = measured(cap)
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=audit.COLUMNS)
                    writer.writeheader()
                    writer.writerows(data)
                out = base / str(cap)
                audit.audit(path, out)
                report = json.loads((out / "summary.json").read_text(encoding="utf-8"))
                self.assertEqual(report["n"], 511)
                for key, value in report["coverage"].items():
                    self.assertEqual(value, int(row[key]))
                for key, names in comparison.items():
                    self.assertEqual(report["bounds"][key], [int(row[name]) for name in names])
                for key, col in (("S","cc_sim"), ("H","cc_task")):
                    expected = None if row[col] == "NA" else int(row[col])
                    self.assertEqual(report["complete_pairs"][key], expected)
                for name in ("weak", "strict"):
                    self.assertEqual(report["joint"][name], row[name])
                forced = int(row["sim_lo"]) > 0 and int(row["task_hi"]) < 0
                self.assertEqual(report["tradeoff"]["forced"], forced)
                file = out / "certificate.csv"
                self.assertEqual(file.exists(), forced)
                if not forced:
                    self.assertIsNone(report["tradeoff"]["minimum_cells"])
                    continue
                mask = audit.read_csv(file)
                visible = set()
                for a,b in zip(data, mask, strict=True):
                    for k in ("case","task","source"):
                        self.assertEqual(a[k], b[k])
                    for k in ("old","new"):
                        if b[k] != "NA":
                            self.assertEqual(a[k], b[k])
                            visible.add((a["case"], k, b[k]))
                self.assertTrue(audit.evaluate(mask)[0]["tradeoff"]["forced"])
                self.assertEqual(len(visible), report["tradeoff"]["minimum_cells"])
                if cap in (452,1305):
                    self.assertEqual(len(visible), 770 if cap == 452 else 544)
                    self.assertEqual(visible, {(r["word"],r["side"],r["verdict"])
                                               for r in witnesses if int(r["cap"]) == cap})


if __name__ == "__main__":
    unittest.main(verbosity=2)
