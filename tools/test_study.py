"""Pruebas del contrato y de la medición, sin JAR."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build import MODEL, build
from machine import Machine, read_machine
from import_jff import from_jff
from study import EX, cases, diagnose, mutants, words


class Tests(unittest.TestCase):
    def setUp(self):
        self.slide = read_machine(EX / "slide225.json")

    def test_course(self):
        a, b = [list(self.slide.direct(w))[-1] for w in ("0101", "0000")]
        self.assertEqual(a[:4], ("2", "ACCEPT", "10", "2"))
        self.assertEqual(b[:4], ("4", "REJECT", "01", "4"))
        self.assertEqual(self.slide.encode("0"), "i0p00Nr00c00R01Nr01c00R01Nr01c11R10Ae")

    def test_total(self):
        for w in words(8):
            self.assertEqual(list(self.slide.direct(w))[-1][1] == "ACCEPT",
                             w.startswith("0") and "1" in w)

    def test_detection(self):
        before = read_machine(EX / "recovery.json")
        after = replace(before, rules=[["start", "0", "0", "S", "check"], *before.rules[1:]])
        a, b = [list(m.direct("0")) for m in (before, after)]
        self.assertEqual(a[-1], b[-1])
        self.assertEqual(diagnose(a, b), [0, 0, 0, 1, "1", "data"])

    def test_invalid(self):
        m = self.slide
        for bad in (replace(m, start="other"), replace(m, finals=["q1"]),
                    replace(m, rules=m.rules * 2),
                    replace(m, rules=[["q1", "", "1", "R", "q2"]]),
                    replace(m, rules=[["q1", "1", "1", "?", "q2"]])):
            with self.assertRaises(ValueError):
                bad.encode("")
        with self.assertRaises(ValueError):
            m.encode("B")

    def test_zero_steps(self):
        m = Machine(("ok",), "ok", ("ok",), ())
        self.assertEqual(list(m.direct("")), [("0", "ACCEPT", "0", "0", "", "")])

    def test_reorder(self):
        m = self.slide
        other = replace(m, rules=m.rules[::-1])
        self.assertNotEqual(m.encode("00"), other.encode("00"))
        for w in words(4):
            self.assertEqual(list(m.direct(w)), list(other.direct(w)))

    def test_limit_and_origin(self):
        lookup = {k: list(m.direct(w)) for k, m, w in cases() if k in ("loop", "two_left")}
        self.assertEqual(lookup["loop"][-1][:2], ("20", "READY"))
        self.assertEqual(diagnose(lookup["loop"], lookup["loop"])[:3], ["NA"] * 3)
        self.assertEqual(lookup["two_left"][-1][3:5], ("-1", "-2:X,-1:0,1:1"))

    def test_jff_import(self):
        xml = ('<structure><type>turing</type><automaton>'
               '<state id="8" name="work"><initial/></state>'
               '<state id="4" name="ok"><final/></state>'
               '<transition><from>8</from><to>4</to><read/><write>X</write><move>S</move></transition>'
               '</automaton></structure>')
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "one.jff"
            f.write_text(xml)
            self.assertEqual(from_jff(f).encode(""), "ip0Nr0cBXS1Ae")
            f.write_text(xml.replace("<read/>", "<read>B</read>"))
            with self.assertRaises(ValueError):
                from_jff(f)

    def test_rebuild(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "fixed.jff"
            build(f)
            self.assertEqual(f.read_bytes(), MODEL.read_bytes())
            self.assertEqual(len(mutants(Path(tmp) / "mutants")), 54)


if __name__ == "__main__":
    unittest.main()
