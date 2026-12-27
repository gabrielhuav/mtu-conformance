"""Controles del compilador y de la proyección de fronteras, sin JAR."""
from dataclasses import replace
from itertools import product
import unittest

from blocks import Logical, compile_machine, load
from verify import HERE, LABELS, boundaries, cases, direct


def physical_rows(p, word):
    fields = ("step", "phase", "state", "head", "data", "trace")
    return [dict(zip(fields, f)) for f in p.physical.direct(p.pack(word))]


class Tests(unittest.TestCase):
    def setUp(self):
        self.source, self.word = load(HERE / "example.json")
        self.p = compile_machine(self.source)

    def test_example(self):
        self.assertEqual(self.p.width, 3)
        self.assertEqual(self.p.pack(self.word), "001100")
        self.assertEqual(self.p.codes["□"], "BBB")
        self.assertEqual(self.p.codes["X"], "011")
        self.assertEqual(list(direct(self.source, self.word))[-1],
                         ("ACCEPT", "acepta", 2, {-1: "β", 1: "α", 2: "X"}, "LRRRS"))

    def test_roundtrip_alphabets(self):
        for size in (1, 2, 3, 4, 5, 8, 9, 16, 17, 31, 32, 33, 256, 257):
            tokens = [f"σ_{k}" for k in range(1, size)]
            p = compile_machine(Logical([*tokens, "□"], "□", ["q"], "q", [], []))
            b = max(1, (size-1).bit_length())
            self.assertEqual(p.width, b)
            self.assertEqual(len(set(p.codes.values())), size)
            self.assertEqual(p.codes["□"], "B"*b)
            self.assertEqual(p.unpack(dict(enumerate(p.pack(tokens)))), dict(enumerate(tokens)))
            self.assertEqual(p.unpack({}), {})
            self.assertEqual(p.encode([]), p.physical.encode(""))

    def test_roundtrip_sparse_negative(self):
        p = compile_machine(Logical(LABELS, "□", ["q"], "q", ["q"], []))
        values = {-3: "fin de palabra", -2: "e\u0301", -1: "é", 2: "B", 3: "01"}
        self.assertNotEqual(p.codes[values[-1]], p.codes[values[-2]])
        bits = {j*p.width+k: v for j, a in values.items() for k, v in enumerate(p.codes[a])}
        self.assertEqual(p.unpack(bits), values)
        self.assertEqual(p.decode("ACCEPT", "Q0", -12, bits), ("ACCEPT", "q", -3, values))

    def test_invalid_blocks(self):
        for code in ("0BB", "01B", "B00", "000", "111", "XX0"):
            with self.assertRaises(ValueError):
                self.p.unpack(dict(enumerate(code, -3)))
        for bad in ("α", ["□"], ["fin", "de", "palabra"], ["desconocido"], [None]):
            with self.assertRaises(ValueError):
                self.p.pack(bad)

    def test_malformed_programs(self):
        m = self.source
        for bad in (replace(m, alphabet=["□", "□"]), replace(m, blank="inexistente"),
                    replace(m, alphabet=["□", ""]), replace(m, states=["q", "q"]),
                    replace(m, finals=["inicio"]), replace(m, finals=["otro"]),
                    replace(m, rules=m.rules*2), replace(m, rules=["abcde"]),
                    replace(m, rules=[["inicio", "α", "β", "RL", "acepta"]]),
                    replace(m, rules=[["inicio", "α", "B", "S", "acepta"]])):
            with self.assertRaises(ValueError):
                compile_machine(bad)

    def test_rejection_alignment(self):
        self.assertEqual(self.p.decode("REJECT", "DQ0", -1, {}), ("REJECT", "inicio", -1, {}))
        for phase, state, pos in (("REJECT", "DQ0", -2), ("REJECT", "Q0", 2),
                                  ("READY", "DQ0", 0), ("READY", "Q0", -1),
                                  ("ACCEPT", "Q0", 0), ("READY", "Q5", 0)):
            with self.assertRaises(ValueError):
                self.p.decode(phase, state, pos, {})

    def test_every_short_case(self):
        # machine.direct está acotada a 20 pasos. El ejemplo largo lo cubre verify.py.
        for name, m, word in cases():
            if name == "unicode":
                continue
            with self.subTest(name=name):
                p = compile_machine(m)
                actual = [value for value, _ in boundaries(p, physical_rows(p, word))]
                self.assertEqual(actual, list(direct(m, word)))

    def test_shared_prefixes_and_paths(self):
        a = ["0", "1", "X", "□"]
        m = Logical(a, "□", ["Q0", "DQ0"], "Q0", ["DQ0"],
                    [("Q0", x, "X", "R", "DQ0") for x in a])
        p = compile_machine(m)
        self.assertEqual(p.dead, {})
        keys = [(r[0], r[1]) for r in p.physical.rules]
        self.assertEqual(len(keys), len(set(keys)))
        for x, y in product(a[:-1], repeat=2):
            actual = [cfg for cfg, _ in boundaries(p, physical_rows(p, [x, y]))]
            self.assertEqual(actual, list(direct(m, [x, y])))

    def test_first_hidden_write(self):
        m = Logical(("□", "α", "β"), "□", ("a", "b", "z"), "a", ("z",),
                    (("a", "α", "β", "S", "b"), ("b", "β", "α", "S", "z"),
                     ("b", "α", "α", "S", "z")))
        bad = replace(m, rules=(("a", "α", "α", "S", "b"), *m.rules[1:]))
        p = compile_machine(bad)
        got = [value for value, _ in boundaries(p, physical_rows(p, ["α"]))]
        ref = list(direct(m, ["α"]))
        self.assertEqual(ref[-1], got[-1])
        self.assertEqual(ref[1][3], {0: "β"})
        self.assertEqual(got[1][3], {0: "α"})


if __name__ == "__main__":
    unittest.main()
