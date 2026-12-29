"""Synthetic controls for unary endpoint checks. No JFLAP files are needed."""
import unittest

from architecture.study import Record, View
from architecture.test_study import frame
from tools.machine import Machine
from v2experiment.unary.posthoc import missing_separator
from v2experiment.unary.study import NA, SCORES, pair


class UnaryChecks(unittest.TestCase):
    machine = Machine(("q", "H"), "q", ("H",), (("q", "B", "1", "S", "H"),))
    blank = View("q", (), 0)
    final = View("H", ((0, "1"),), 0)

    def score(self, frames, ref=None):
        for micro, row in enumerate(frames, 1):
            row["micro"] = str(micro)
            row["control"] = "fixture"
        expected = ref or Record([self.blank, self.final], "A")
        return pair("control", "test", "1", self.machine, frames, expected, True, False)

    def test_locally_valid_exit_after_corruption(self):
        row = self.score([frame(0, "0:00000"), frame(1, "0:00", state="00"),
                          frame(1, "0:00", "A", "00")])
        self.assertEqual([row[s] for s in SCORES], [NA]*6)
        self.assertEqual((row["u_end"], row["invalid_step"], row["reason"]), ("INVALID", "0", "Cinta Rico"))
        self.assertEqual((row["raw_D"], row["local_valid"], row["local_match"]), (0, 1, 1))

    def test_invalid_repeated_exit(self):
        row = self.score([frame(0, "0:000"), frame(1, "0:00", state="00"),
                          frame(1, "0:00", "A", "000")])
        self.assertEqual((row["invalid_phase"], row["invalid_step"], row["views"]), ("A", "1", 2))
        self.assertEqual((row["raw_D"], row["local_valid"], row["local_reason"], row["local_match"]),
                         (0, 0, "Estado Rico", NA))

    def test_no_exit_and_no_reference_verdict(self):
        for phase in ("STUCK", "BOUND", "LIMIT"):
            row = self.score([frame(0, "0:000", phase)])
            self.assertEqual((row["status"], row["D"], row["raw_D"], row["local_valid"]), (phase, NA, NA, NA))
        row = self.score([frame(0, "0:000"), frame(0, "0:000", "R")], Record([self.blank], "BOUND"))
        self.assertEqual((row["status"], row["raw_D"], row["local_valid"], row["local_match"]),
                         ("ref_bound", NA, 1, NA))

    def test_rejection_does_not_increment_counter(self):
        row = self.score([frame(0, "0:000"), frame(0, "0:000", "R")], Record([self.blank], "R"))
        self.assertEqual((row["u_steps"], row["ref_steps"], row["FC"]), (0, 0, 0))

    def test_fc_and_reconstructed_moves(self):
        # Same relative final tape and head. One extra stay changes FC.
        row = self.score([frame(0, "0:000"), frame(1, "0:000"), frame(2, "0:00", state="00"),
                          frame(2, "0:00", "A", "00")])
        self.assertEqual([row[s] for s in SCORES], [0, 0, 1, 1, 1, 1])
        # The observed R,L replaces the expected L,R. Equal lengths and endpoints.
        row = self.score([frame(0, "0:000"), frame(1, "4:0001000"), frame(2, "0:001000", state="00"),
                          frame(2, "0:001000", "A", "00")],
                         Record([self.blank, View("q", (), -1), self.final], "A"))
        self.assertEqual([row[s] for s in SCORES], [0, 0, 0, 1, 1, 1])

    def test_local_read_does_not_fix_absolute_head(self):
        row = self.score([frame(0, "0:000"), frame(1, "4:000100", state="00"),
                          frame(1, "4:000100", "A", "00")])
        self.assertEqual((row["local_match"], row["F"]), (1, 1))

    def test_missing_separator_is_literal_and_position_specific(self):
        clean = "5:__001000"
        self.assertTrue(missing_separator(clean, "5:__00_000"))
        for altered in (clean, "4:__00_000", "5:__00_000_", "5:__000000", "5:__0__000"):
            self.assertFalse(missing_separator(clean, altered))

    def test_load_and_later_discrepancy(self):
        for first, second, expected in [("00", "000", [0, 0, 0, 0, 1, 1]),
                                        ("000", "00", [0, 0, 0, 0, 0, 1])]:
            row = self.score([frame(0, "0:"+first), frame(1, "0:"+second),
                              frame(2, "0:00", state="00"), frame(2, "0:00", "A", "00")],
                             Record([self.blank, self.blank, self.final], "A"))
            self.assertEqual([row[s] for s in SCORES], expected)
