import unittest

from source_case.palindrome import classify, load, parse, run, variant


class DirectSyntax(unittest.TestCase):
    def test_rule_priority(self):
        program = parse("* * * * halt-default\n* 0 * * halt-symbol\n"
                        "0 * * * halt-reject\n0 0 * * halt-accept ; prioridad exacta")
        self.assertEqual(run(program, "0")[0], "A")
        self.assertEqual(run(program, "1")[0], "R")

    def test_inconclusive(self):
        self.assertEqual(run({}, "")[0], "STUCK")
        self.assertEqual(run(parse("0 * * * *"), "", bound=2)[0], "LIMIT")
        self.assertEqual(run(parse("0 * * * halt"), "")[0], "OTHER_HALT")
        for label in ("STUCK", "LIMIT", "OTHER_HALT"):
            self.assertEqual(classify(label, "A"), label)
        self.assertEqual(run(parse("0 _ * * halt-accept"), "", bound=1)[0], "A")

    def test_single_edit(self):
        source = parse(load())
        hypothesis = variant(source)
        self.assertEqual(set(source), set(hypothesis))
        self.assertEqual([k for k in source if source[k] != hypothesis[k]], [("4i", "*")])
        for w in ("0010", "1011", "010010", "110011"):
            expected = "A" if w == w[::-1] else "R"
            self.assertNotEqual(run(source, w)[0], expected)
            self.assertEqual(run(hypothesis, w)[0], expected)
        self.assertEqual(run(source, "0010")[1][-1][0], 9)
        self.assertEqual(run(hypothesis, "0010")[1][-1][0], 10)


if __name__ == "__main__":
    unittest.main()
