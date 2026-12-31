"""Tests for the helpers shared by the version 2 scripts (spec.md section 18.2). Run with:
    python -m unittest -v test_v2_common
"""

import unittest

import numpy as np
import pandas as pd

import v2_common as C


def make_events(dg):
    n = len(dg)
    return pd.DataFrame({"RP_5": np.zeros(n), "RN_5": -np.asarray(dg, float), "dg_5": dg,
                         "log_gap": np.full(n, -0.004)})


class TestMissingOutcomes(unittest.TestCase):
    def test_missing_outcome_is_removed_and_counted(self):
        kept, n_removed = C.drop_missing_outcomes(make_events([0.004, np.nan, 0.0]))
        self.assertEqual((len(kept), n_removed), (2, 1))

    def test_missing_outcome_is_never_counted_as_narrowed(self):
        kept, _ = C.drop_missing_outcomes(make_events([0.004, np.nan, 0.0]))
        self.assertEqual(C.narrowed(kept)["dg_5"].tolist(), [0.004])

    def test_narrowed_refuses_missing_outcomes(self):
        with self.assertRaises(ValueError):
            C.narrowed(make_events([0.004, np.nan]))

    def test_narrowed_includes_exactly_a_quarter_of_the_gap(self):
        self.assertEqual(len(C.narrowed(make_events([0.001, 0.000999]))), 1)


class TestBootstrapSummaries(unittest.TestCase):
    def test_p_value_doubles_the_smaller_tail(self):
        self.assertAlmostEqual(C.bootstrap_p(np.array([-1.0] + [1.0] * 9)), 0.2)

    def test_p_value_is_capped_at_one(self):
        self.assertEqual(C.bootstrap_p(np.zeros(5)), 1.0)

    def test_p_value_ignores_undefined_draws(self):
        self.assertAlmostEqual(C.bootstrap_p(np.array([np.nan, -1.0, 1.0, 1.0, 1.0])), 0.5)

    def test_interval_uses_the_central_95_percent(self):
        lo, hi = C.percentile_ci(np.append(np.arange(1001.0), np.nan))
        self.assertEqual((lo, hi), (25.0, 975.0))

    def test_zero_p_value_is_reported_as_a_bound(self):
        self.assertEqual(C.format_p(0.0), "p < 0.0002")

    def test_nonzero_p_value_is_reported_as_a_number(self):
        self.assertEqual(C.format_p(0.0312), "p = 0.031")

    def test_small_nonzero_p_value_keeps_four_decimals(self):
        self.assertEqual(C.format_p(0.0004), "p = 0.0004")


class TestVerdict(unittest.TestCase):
    def test_held_when_the_condition_is_met(self):
        self.assertEqual(C.verdict(True, [10, 28]), "held")

    def test_failed_when_the_condition_is_not_met(self):
        self.assertEqual(C.verdict(False, [10, 28]), "failed")

    def test_underpowered_overrides_a_met_condition(self):
        self.assertEqual(C.verdict(True, [9, 28]), "underpowered")


class TestKeptEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kept, cls.n_removed = C.load_kept_events()

    def test_kept_events_match_version_1(self):
        self.assertEqual(len(self.kept), 212)

    def test_no_version_1_event_has_a_missing_outcome(self):
        self.assertEqual(self.n_removed, 0)

    def test_narrowed_events_match_version_1(self):
        self.assertEqual(len(C.narrowed(self.kept)), 192)


if __name__ == "__main__":
    unittest.main()
