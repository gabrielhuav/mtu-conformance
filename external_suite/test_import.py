"""Pruebas de procedencia y semántica. No leen datos de ningún experimento."""
import unittest
from collections import Counter

from tools.machine import LIMIT
from . import canonical, cases, checked, replay, source_text, witnesses


class ImportedTables(unittest.TestCase):
    def test_selection(self):
        meta = witnesses()
        ids = {f"bb2_{i:04d}" for i in range(1, 11)}
        ids |= {f"bb3_{i:04d}" for i in range(1, 26) if i != 11}
        self.assertEqual(set(meta), ids)
        self.assertEqual(len(list(cases())), len(ids))
        self.assertEqual(Counter(w["states"] for w in meta.values()), {2: 10, 3: 24})
        self.assertEqual(sum(w["steps"] for w in meta.values()), 442)
        self.assertEqual(sum(w["ones"] for w in meta.values()), 126)

    def test_semantics(self):
        meta = witnesses()
        for tag, m, word in cases():
            with self.subTest(case=tag):
                w = meta[tag]
                self.assertEqual(word, "")
                self.assertEqual(len(m.rules), 2 * w["states"])
                self.assertEqual({(q, s) for q, s, *_ in m.rules},
                                 {(q, s) for q in m.states[:-1] for s in "B1"})
                self.assertEqual(sum(q == "H" for *_, q in m.rules), 1)
                self.assertEqual(replay(m), (w["steps"], w["ones"]))
                last = list(m.direct(word))[-1]
                if w["steps"] <= LIMIT:
                    self.assertEqual((last[1], int(last[0]), last[4].count(":1")),
                                     ("ACCEPT", w["steps"], w["ones"]))
                else:
                    self.assertEqual((last[1], int(last[0])), ("READY", LIMIT))

    def test_integrity_and_limits(self):
        with self.assertRaises(ValueError):
            checked(2, b"!" + source_text(2).encode("ascii")[1:])
        with self.assertRaises(ValueError):
            canonical(2, "1RA---_1LB1RZ")
        with self.assertRaises(ValueError):
            canonical(2, "1RC1RA_1LB1RZ")
        m = next(m for tag, m, _ in cases() if tag == "bb3_0001")
        with self.assertRaises(ValueError):
            replay(m, bound=20)
        self.assertEqual(replay(m, bound=21), (21, 5))


if __name__ == "__main__":
    unittest.main()
