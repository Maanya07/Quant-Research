"""Tests for version 2 test A (spec.md section 18.3), on synthetic events only. Run with:
    python -m unittest -v test_v2_a_difference
"""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import v2_a_difference as D
import v2_common as C

DIFFERENCE = "rate stress minus calm"
STATISTICS = ["mean_nav_contribution_bp", "mean_price_contribution_bp", "median_price_share",
              "aggregate_price_share"]


def make_events(condition, price_bp, nav_bp, weeks=None):
    """Narrowed events with the given contributions; each event gets its own week by default."""
    price, nav = np.asarray(price_bp, float) / 1e4, np.asarray(nav_bp, float) / 1e4
    dg = price + nav
    weeks = range(len(dg)) if weeks is None else weeks
    return pd.DataFrame({"conditions": condition, "week": [f"{condition} {w}" for w in weeks],
                         "RP_5": price, "RN_5": -nav, "dg_5": dg, "log_gap": -np.abs(dg),
                         "price_share_5": price / dg})


def make_pair(calm_nav, stress_nav):
    """Both groups with a price contribution of 200bp and the given NAV contributions."""
    return pd.concat([make_events("calm", np.full(len(calm_nav), 200.0), calm_nav),
                      make_events("rate stress", np.full(len(stress_nav), 200.0), stress_nav)],
                     ignore_index=True)


def make_hand_example():
    return pd.concat([make_events("calm", [90, 80, 70], [10, 20, 30]),
                      make_events("rate stress", [100, 20], [100, 140])], ignore_index=True)


def make_uneven_example():
    """Unequal numbers of events per week, with weeks and conditions interleaved."""
    rng = np.random.default_rng(7)
    calm = make_events("calm", rng.normal(60, 40, 25), rng.normal(100, 20, 25), rng.integers(0, 12, 25))
    stress = make_events("rate stress", rng.normal(40, 60, 17), rng.normal(130, 20, 17),
                         rng.integers(0, 10, 17))
    return pd.concat([calm, stress]).sample(frac=1, random_state=3).reset_index(drop=True)


def pool_draw(week_frames, picks):
    pooled = pd.concat([week_frames[i] for i in picks])
    return [-pooled["RN_5"].mean() * 1e4, pooled["RP_5"].mean() * 1e4,
            np.median(pooled["RP_5"] / pooled["dg_5"]), pooled["RP_5"].sum() / pooled["dg_5"].sum()]


def rebuild_draws(events):
    """Draw every calm resample, then every rate-stress resample, and pool the rows one draw at a time."""
    rng = np.random.default_rng(42)
    draws = {}
    for condition in ("calm", "rate stress"):
        group = events[events["conditions"] == condition]
        frames = [group[group["week"] == week] for week in group["week"].unique()]
        picks = rng.integers(0, len(frames), size=(10_000, len(frames)))
        draws[condition] = np.array([pool_draw(frames, row) for row in picks])
    return draws


def pick_rows(results, group):
    return results[results["group"] == group].set_index("statistic").loc[STATISTICS]


def get_primary(results):
    return results[results["role"] == "primary"].iloc[0]


class TestEstimates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = D.run(make_hand_example(), 0)

    def test_differences_are_rate_stress_minus_calm(self):
        np.testing.assert_allclose(pick_rows(self.results, DIFFERENCE)["estimate"],
                                   [100, -20, 0.3125 - 0.8, 120 / 360 - 0.8])

    def test_calm_levels_match_hand_values(self):
        np.testing.assert_allclose(pick_rows(self.results, "calm")["estimate"], [20, 80, 0.8, 0.8])

    def test_rate_stress_levels_match_hand_values(self):
        np.testing.assert_allclose(pick_rows(self.results, "rate stress")["estimate"],
                                   [120, 60, 0.3125, 120 / 360])

    def test_only_the_nav_contribution_difference_is_primary(self):
        primary = self.results[self.results["role"] == "primary"]
        self.assertEqual(primary[["statistic", "group"]].to_numpy().tolist(),
                         [["mean_nav_contribution_bp", DIFFERENCE]])

    def test_only_the_primary_row_has_a_verdict(self):
        has_verdict = self.results["verdict"] != ""
        self.assertEqual(has_verdict.tolist(), (self.results["role"] == "primary").tolist())

    def test_differences_cover_exactly_the_specified_statistics(self):
        self.assertEqual(self.results.loc[self.results["group"] == DIFFERENCE, "statistic"].tolist(),
                         STATISTICS)

    def test_columns_follow_the_shared_layout(self):
        self.assertEqual(list(self.results.columns),
                         ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high",
                          "p_value", "n_events", "n_weeks", "n_undefined_draws", "verdict", "note"])


class TestCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        events = pd.concat([make_events("calm", [90, 80, 70], [10, 20, 30], [0, 0, 1]),
                            make_events("rate stress", [100, 20], [100, 140])], ignore_index=True)
        cls.primary = get_primary(D.run(events, 0))

    def test_difference_counts_are_totals(self):
        self.assertEqual((self.primary["n_events"], self.primary["n_weeks"]), (5, 4))

    def test_note_gives_the_counts_of_each_group(self):
        self.assertIn("calm: 3 events, 2 weeks; rate stress: 2 events, 2 weeks", self.primary["note"])


class TestDraws(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        events = make_uneven_example()
        cls.results = D.run(events, 0)
        draws = rebuild_draws(events)
        cls.stress = draws["rate stress"]
        cls.difference = draws["rate stress"] - draws["calm"]

    def test_difference_intervals_match_a_brute_force_rebuild(self):
        np.testing.assert_allclose(pick_rows(self.results, DIFFERENCE)[["ci_low", "ci_high"]].to_numpy(),
                                   np.percentile(self.difference, [2.5, 97.5], axis=0).T)

    def test_difference_p_values_match_a_brute_force_rebuild(self):
        tails = np.minimum((self.difference <= 0).mean(axis=0), (self.difference >= 0).mean(axis=0))
        np.testing.assert_allclose(pick_rows(self.results, DIFFERENCE)["p_value"].astype(float),
                                   np.minimum(1, 2 * tails))

    def test_rate_stress_intervals_come_from_the_continued_stream(self):
        np.testing.assert_allclose(pick_rows(self.results, "rate stress")[["ci_low", "ci_high"]].to_numpy(),
                                   np.percentile(self.stress, [2.5, 97.5], axis=0).T)

    def test_two_identical_groups_do_not_share_their_draws(self):
        # With a shared stream every difference would be exactly zero.
        primary = get_primary(D.run(make_pair(np.arange(12.0), np.arange(12.0)), 0))
        self.assertTrue(primary["ci_low"] < 0 < primary["ci_high"])


class TestUndefinedDraws(unittest.TestCase):
    def test_draw_is_undefined_when_either_group_is_undefined(self):
        calm = np.array([0.0, np.nan, 0.0, 0.0, 0.0, 0.0])
        stress = np.array([np.nan, 1.0, -1.0, 1.0, 1.0, 1.0])
        self.assertEqual(D.summarize_draws(stress - calm)["n_undefined_draws"], 2)

    def test_p_value_uses_only_defined_draws(self):
        self.assertAlmostEqual(D.summarize_draws(np.array([np.nan, -1.0, 1.0, 1.0, 1.0]))["p_value"], 0.5)

    def test_group_with_one_week_gives_an_estimate_without_an_interval(self):
        primary = get_primary(D.run(make_pair([10.0], [30.0, 50.0]), 0))
        self.assertEqual((round(primary["estimate"], 6), np.isnan(primary["ci_low"]), np.isnan(primary["p_value"]),
                          primary["n_undefined_draws"], primary["verdict"]),
                         (30.0, True, True, C.N_BOOT, "underpowered"))

    def test_empty_group_is_underpowered(self):
        self.assertEqual(get_primary(D.run(make_pair(np.arange(12.0), []), 0))["verdict"], "underpowered")


class TestVerdict(unittest.TestCase):
    def test_held_when_the_interval_is_above_zero(self):
        results = D.run(make_pair(np.arange(10.0), np.arange(10.0) + 100), 0)
        self.assertEqual(get_primary(results)["verdict"], "held")

    def test_zero_p_value_is_noted_as_a_bound(self):
        results = D.run(make_pair(np.arange(10.0), np.arange(10.0) + 100), 0)
        self.assertIn("p < 0.0002", get_primary(results)["note"])

    def test_failed_when_the_interval_includes_zero(self):
        results = D.run(make_pair(np.arange(10.0), np.arange(10.0) + 1), 0)
        self.assertEqual(get_primary(results)["verdict"], "failed")

    def test_failed_when_the_interval_only_touches_zero(self):
        self.assertEqual(get_primary(D.run(make_pair(np.zeros(10), np.zeros(10)), 0))["verdict"], "failed")

    def test_failed_when_the_interval_is_below_zero(self):
        results = D.run(make_pair(np.arange(10.0) + 100, np.arange(10.0)), 0)
        self.assertEqual(get_primary(results)["verdict"], "failed")

    def test_underpowered_when_calm_has_nine_weeks(self):
        results = D.run(make_pair(np.arange(9.0), np.arange(10.0) + 100), 0)
        self.assertEqual(get_primary(results)["verdict"], "underpowered")

    def test_underpowered_when_rate_stress_has_nine_weeks(self):
        results = D.run(make_pair(np.arange(10.0), np.arange(9.0) + 100), 0)
        self.assertEqual(get_primary(results)["verdict"], "underpowered")


class TestSample(unittest.TestCase):
    def test_credit_stress_events_are_left_out(self):
        credit = make_events("credit stress", [500, 600], [900, 800])
        pd.testing.assert_frame_equal(D.run(pd.concat([credit, make_hand_example()]), 0),
                                      D.run(make_hand_example(), 0))

    def test_events_that_did_not_narrow_enough_are_left_out(self):
        weak = make_events("rate stress", [10], [10]).assign(log_gap=-0.01)
        pd.testing.assert_frame_equal(D.run(pd.concat([weak, make_hand_example()]), 0),
                                      D.run(make_hand_example(), 0))

    def test_event_with_a_missing_outcome_is_never_used(self):
        missing = make_events("rate stress", [10], [500]).assign(dg_5=np.nan)
        kept, n_missing = C.drop_missing_outcomes(pd.concat([missing, make_hand_example()]))
        pd.testing.assert_frame_equal(D.run(kept, n_missing), D.run(make_hand_example(), 1))

    def test_run_refuses_an_event_with_a_missing_outcome(self):
        missing = make_events("rate stress", [10], [500]).assign(dg_5=np.nan)
        with self.assertRaises(ValueError):
            D.run(pd.concat([missing, make_hand_example()]), 0)

    def test_number_of_removed_events_is_reported(self):
        results = D.run(make_hand_example(), 3)
        self.assertEqual(results.loc[results["statistic"] == "n_events_missing_outcome_removed",
                                     "estimate"].tolist(), [3])


class TestOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = D.run(make_uneven_example(), 0)
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.out, cls.fig = Path(cls.folder.name) / "data/v2", Path(cls.folder.name) / "figures/v2"
        D.write_outputs(cls.results, cls.out, cls.fig)

    def test_results_csv_reads_back_unchanged(self):
        saved = pd.read_csv(self.out / "v2_a_difference.csv", keep_default_na=True)
        np.testing.assert_allclose(saved[["estimate", "ci_low", "ci_high"]],
                                   self.results[["estimate", "ci_low", "ci_high"]].astype(float))

    def test_figure_is_a_png(self):
        self.assertEqual((self.fig / "v2_a_difference.png").read_bytes()[:4], b"\x89PNG")


if __name__ == "__main__":
    unittest.main()
