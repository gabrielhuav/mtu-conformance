"""Controles locales del diseño y los resultados, sin conexión ni JAR."""
from collections import Counter
import csv
import json
import unittest

from .programs import FILES, HASHES, HERE, parse_jff, parse_text, prefix, reference, tasks
from replication.study_external import SCORES, compare, summarize


def read(name):
    with (HERE / "results" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class Protocol(unittest.TestCase):
    def test_domains(self):
        self.assertEqual(set(FILES.values()), set(HASHES))
        counts = {"inc": 30, "dup": 4, "add": 9, "sub": 10, "rev": 14, "ins": 30, "del": 30}
        for k, count in counts.items():
            self.assertEqual(len({w for w, _, _ in tasks(k)}), count)
        self.assertIn(("1111", "10000", -1), list(tasks("inc")))
        self.assertIn(("111X111", "", 3), list(tasks("sub")))
        self.assertIn(("0101", "10101", 0), list(tasks("ins")))

    def test_adapters(self):
        # Tablas sintéticas de una transición. La segunda arranca en el segundo bloque.
        txt = "init init0\nblank *\ninit0 * 1 L halt"
        xml = """<structure><type>turing</type><automaton>
        <block id="1" name="stop"><tag>A</tag><final/></block>
        <block id="0" name="start"><tag>B</tag><initial/></block>
        <transition><from>0</from><to>1</to><read/><write>b</write><move>L</move></transition>
        <A/><B/></automaton></structure>"""
        for m in (parse_text(txt), parse_jff(xml)):
            self.assertEqual(list(reference(m, ""))[-1][3:], ("-1", "0:1", "L"))
            self.assertEqual(list(reference(m, "0"))[-1][1], "REJECT")

    def test_prefix(self):
        a = parse_text("init q\nblank *\nq 1 1 R q\nq 0 0 S halt")
        for word in ("1"*31, "1"*32, "1"*33, "1"*31+"0"):
            trace = list(reference(a, word, 64))
            self.assertEqual(prefix(trace, 32), list(reference(a, word, 32)))
        stopped = list(reference(a, "1"*32, 64))
        bounded = prefix(stopped, 32)
        self.assertEqual(bounded[-1][1], "READY")
        self.assertEqual(compare(stopped, bounded)[0], ["NA"] * len(SCORES))

    def test_published_rows(self):
        summary = json.loads((HERE / "results/summary.json").read_text(encoding="utf8"))
        baseline = read("baseline.tsv")
        self.assertEqual(len(baseline), 127)
        previous = {}
        for b in (32, 64):
            rows = read(f"pairs{b}.tsv")
            self.assertEqual(len(rows), 10414)
            self.assertEqual(len({(r["case"], r["variant"]) for r in rows}), len(rows))
            for r in rows:
                for key in (*SCORES, "prefix_diff"):
                    if r[key] != "NA":
                        r[key] = int(r[key])
                k = r["case"], r["variant"]
                if k in previous:
                    self.assertEqual(r, previous[k])
                if r["terminal"] != "NA":
                    previous[k] = r
            self.assertEqual(summarize(rows), summary[str(b)]["pooled"])
            extra = {(r["case"], r["variant"]) for r in rows if r["all"] == 1 and r["terminal"] == 0}
            witness = read(f"witnesses{b}.tsv")
            self.assertEqual(Counter((r["case"], r["variant"]) for r in witness),
                             Counter({k: 4 for k in extra}))
            for i in range(0, len(witness), 4):
                def fields(j):
                    return tuple(witness[i+j][k] for k in ("step", "phase", "state", "head", "data", "trace"))
                self.assertNotEqual(fields(0), fields(2))
                self.assertEqual(fields(1), fields(3))

    def test_posthoc_recovery_cases(self):
        # Explicación formulada tras ver los resultados. No es una predicción previa.
        expected = {}
        for w, _, _ in tasks("inc"):
            if w.count("0") == 1:
                j, n = w.index("0")+1, len(w)
                expected["inc_"+w, "write_00_B"] = (j, 2*n+1-j)
        for w, _, _ in tasks("del"):
            if w[0] not in w[1:]:
                variant = "copy_0_1" if w[0] == "0" else "copy_1_0"
                expected["del_"+w, variant] = (0, 0)
        for bound in (32, 64):
            rows = read(f"pairs{bound}.tsv")
            recovered = {(r["case"], r["variant"]): r for r in rows
                         if r["all"] == "1" and r["terminal"] == "0"}
            self.assertEqual(recovered.keys(), expected.keys())
            for k, (start, end) in expected.items():
                row = recovered[k]
                self.assertEqual(int(row["first"]), start)
                self.assertEqual(row["fields"], "data")
                self.assertEqual(row["no_initial"] == "1", end > 0)
                for step in (2, 4):
                    covered = any(i % step == 0 for i in range(start, end+1))
                    self.assertEqual(row[f"every{step}"] == "1", covered)


if __name__ == "__main__":
    unittest.main()
