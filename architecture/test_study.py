"""Controles sintéticos del lector y del criterio de comparación. No necesitan JFLAP."""
import unittest

from architecture.study import Record, View, compare, interpret
from tools.machine import Machine


def frame(i, tape, phase="step", state="0"):
    return dict(mode="rico", id="control", phase=phase, micro=str(i + 7),
                data=tape, state="0:" + state, step=str(i))


class ObservationTests(unittest.TestCase):
    machine = Machine(("q", "H"), "q", ("H",), (("q", "B", "1", "S", "H"),))
    blank = View("q", (), 0)
    one = View("q", ((0, "1"),), 0)
    final = View("H", ((0, "1"),), 0)

    def test_initial_difference_then_recovery(self):
        clean = Record([self.blank, self.final], "A")
        variant = interpret(self.machine, [frame(0, "1:_00_"), frame(1, "0:00", state="00"),
                                          frame(1, "0:00", "A", "00")])
        self.assertEqual(variant, Record([self.one, self.final], "A"))
        scores = compare(clean, variant)
        self.assertEqual((scores["first"], scores["all"], scores["terminal"]), (0, 1, 0))

    def test_invalid_view_overrides_raw_acceptance(self):
        record = interpret(self.machine, [frame(0, "0:000"), frame(1, "0:00000", state="00"),
                                          frame(1, "0:00", "A", "00")])
        self.assertEqual((record.views, record.end), ([self.blank], "INVALID"))
        self.assertEqual(compare(Record([self.blank], "R"), record)["decision"], "NA")

    def test_incomplete_prefix_is_not_a_terminal_score(self):
        for stop in ("STUCK", "BOUND", "LIMIT"):
            result = compare(Record([self.blank], "R"), Record([self.one], stop))
            self.assertEqual((result["prefix_diff"], result["all"]), (1, "NA"))

    def test_paths_differ_with_identical_endpoints(self):
        right, left = View("q", (), 1), View("q", (), -1)
        score = compare(Record([self.blank, right, self.final], "A"),
                        Record([self.blank, left, self.final], "A"))
        self.assertEqual((score["configuration"], score["terminal"]), (0, 1))
