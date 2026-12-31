"""Tests for test B, NAV contribution against the 10-year yield change (spec.md section 18.4). Run with:
    python -m unittest -v test_v2_b_rates
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import v2_b_rates as B

# Thursday 3 July 2025 to Tuesday 8 July; Friday 4 July is a holiday with no value.
HOLIDAY_YIELDS = pd.DataFrame({
    "observation_date": pd.to_datetime(["2025-07-02", "2025-07-03", "2025-07-04", "2025-07-07", "2025-07-08"]),
    "DGS10": [4.30, 4.35, np.nan, 4.40, 4.42]})
# Friday 11 July to Monday 14 July.
WEEKEND_YIELDS = pd.DataFrame({
    "observation_date": pd.to_datetime(["2025-07-11", "2025-07-14"]), "DGS10": [4.43, 4.40]})


def make_events(dates, nav_returns=None):
    n = len(dates)
    return pd.DataFrame({"ticker": "LQD", "category": "Investment grade", "date": pd.to_datetime(dates),
                         "week": "2025-07-07", "conditions": "calm",
                         "RN_5": np.zeros(n) if nav_returns is None else nav_returns})


class TestRateChange(unittest.TestCase):
    def test_change_after_a_holiday_uses_the_last_day_with_a_value(self):
        data, _ = B.build_regression_data(make_events(["2025-07-07"]), HOLIDAY_YIELDS)
        self.assertAlmostEqual(data["rate_change_bp"].item(), 5.0)

    def test_change_after_a_holiday_spans_two_weekdays(self):
        data, _ = B.build_regression_data(make_events(["2025-07-07"]), HOLIDAY_YIELDS)
        self.assertEqual(data["n_weekdays_spanned"].item(), 2)

    def test_change_over_a_weekend_runs_from_friday(self):
        data, _ = B.build_regression_data(make_events(["2025-07-14"]), WEEKEND_YIELDS)
        self.assertAlmostEqual(data["rate_change_bp"].item(), -3.0)

    def test_change_over_a_weekend_spans_one_weekday(self):
        data, _ = B.build_regression_data(make_events(["2025-07-14"]), WEEKEND_YIELDS)
        self.assertEqual(data["n_weekdays_spanned"].item(), 1)

    def test_event_on_a_day_without_a_value_is_dropped_and_counted(self):
        data, n_dropped = B.build_regression_data(make_events(["2025-07-04", "2025-07-08"]), HOLIDAY_YIELDS)
        self.assertEqual((data["date"].dt.day.tolist(), n_dropped), ([8], 1))

    def test_event_on_a_day_absent_from_the_file_is_dropped_and_counted(self):
        data, n_dropped = B.build_regression_data(make_events(["2025-07-08", "2025-07-09"]), HOLIDAY_YIELDS)
        self.assertEqual((data["date"].dt.day.tolist(), n_dropped), ([8], 1))

    def test_nav_contribution_is_the_sign_flipped_nav_return_in_bp(self):
        data, _ = B.build_regression_data(make_events(["2025-07-08"], [-0.0025]), HOLIDAY_YIELDS)
        self.assertAlmostEqual(data["nav_contribution_bp"].item(), 25.0)


class TestLoading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 12 sessions; events at positions 2 and 9. The second has only 2 later sessions, so no 5-day outcome.
        dates = pd.bdate_range("2025-07-07", periods=12)
        nav = np.array([100.0] * 5 + [99.0] * 7)
        panel = pd.DataFrame({"ticker": "LQD", "category": "Investment grade", "date": dates,
                              "close": nav * 0.996, "nav": nav, "div": 0.0, "discount": -0.004,
                              "log_gap": np.log(0.996), "event": np.isin(np.arange(12), [2, 9])})
        yields = pd.DataFrame({"observation_date": dates, "DGS10": 4.0 + 0.01 * np.arange(12)})
        with tempfile.TemporaryDirectory() as folder:
            panel.to_csv(Path(folder) / "panel.csv", index=False)
            yields.to_csv(Path(folder) / "yields.csv", index=False)
            cls.data, cls.counts = B.load_regression_data(Path(folder) / "panel.csv", Path(folder) / "yields.csv")

    def test_event_with_a_missing_outcome_is_not_used(self):
        self.assertEqual(self.data["date"].dt.strftime("%Y-%m-%d").tolist(), ["2025-07-09"])

    def test_event_with_a_missing_outcome_is_counted(self):
        self.assertEqual(self.counts["events_removed_missing_outcome"], 1)

    def test_nav_contribution_comes_from_the_five_day_nav_return(self):
        self.assertAlmostEqual(self.data["nav_contribution_bp"].item(), -1e4 * np.log(0.99))


COUNTS = {"events_kept": 62, "events_removed_missing_outcome": 1, "events_dropped_no_yield": 2,
          "events_used": 60, "rate_changes_spanning_multiple_weekdays": 3}


def make_data(slope=2.0, noise=20.0, n_weeks=15):
    """Four events a week: five weeks of rate stress, one of credit stress, then calm."""
    rng = np.random.default_rng(0)
    dates = pd.date_range("2022-11-28", periods=n_weeks, freq="7D").repeat(4) + pd.to_timedelta(
        np.tile([0, 1, 2, 3], n_weeks), unit="D")
    n = len(dates)
    change = rng.normal(2, 6, n)
    shared = rng.normal(0, 1, n_weeks).repeat(4)
    return pd.DataFrame({
        "ticker": "LQD", "category": np.tile(["Investment grade", "High yield", "Muni"], n)[:n], "date": dates,
        "week": pd.Series(dates[::4].strftime("%Y-%m-%d")).repeat(4).to_numpy(),
        "conditions": np.select([np.arange(n) < 20, np.arange(n) < 24], ["rate stress", "credit stress"], "calm"),
        "rate_change_bp": change,
        "n_weekdays_spanned": 1,
        "nav_contribution_bp": 10 + slope * change + noise * (shared + rng.normal(0, 1, n))})


def compute_cr1(y, X, weeks):
    """Coefficients and CR1 covariance written out week by week, without analysis.py."""
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    bread = np.linalg.inv(X.T @ X)
    labels = sorted(set(weeks))
    meat = sum(np.outer(X[weeks == w].T @ resid[weeks == w], X[weeks == w].T @ resid[weeks == w]) for w in labels)
    n, k, g = len(y), X.shape[1], len(labels)
    return beta, g / (g - 1) * (n - 1) / (n - k) * bread @ meat @ bread, g


def row_of(results, analysis, statistic, group="all events"):
    match = results[(results["analysis"] == analysis) & (results["statistic"] == statistic)
                    & (results["group"] == group)]
    return match.iloc[0] if len(match) == 1 else None


class TestPrimaryRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = make_data()
        cls.results = B.run_regressions(cls.data, COUNTS)
        cls.row = row_of(cls.results, "primary", B.SLOPE)
        X = np.column_stack([np.ones(60), cls.data["rate_change_bp"]])
        cls.beta, cls.cov, cls.g = compute_cr1(cls.data["nav_contribution_bp"].to_numpy(), X,
                                               cls.data["week"].to_numpy())

    def test_known_slope_is_recovered_when_there_is_no_noise(self):
        exact = make_data(slope=2.0, noise=0.0)
        row = row_of(B.run_regressions(exact, COUNTS), "primary", B.SLOPE)
        self.assertAlmostEqual(row["estimate"], 2.0)

    def test_known_intercept_is_recovered_when_there_is_no_noise(self):
        exact = make_data(slope=2.0, noise=0.0)
        row = row_of(B.run_regressions(exact, COUNTS), "primary", B.INTERCEPT)
        self.assertAlmostEqual(row["estimate"], 10.0)

    def test_slope_matches_an_independent_regression(self):
        self.assertAlmostEqual(self.row["estimate"], self.beta[1])

    def test_interval_matches_an_independent_cr1_computation(self):
        half = stats.t.ppf(0.975, self.g - 1) * np.sqrt(self.cov[1, 1])
        np.testing.assert_allclose([self.row["ci_low"], self.row["ci_high"]],
                                   [self.beta[1] - half, self.beta[1] + half])

    def test_p_value_matches_an_independent_cr1_computation(self):
        expected = 2 * stats.t.sf(abs(self.beta[1]) / np.sqrt(self.cov[1, 1]), self.g - 1)
        np.testing.assert_allclose(self.row["p_value"], expected)

    def test_standard_error_is_in_the_note(self):
        self.assertIn(f"SE {np.sqrt(self.cov[1, 1]):.4f}", self.row["note"])

    def test_only_the_primary_slope_is_primary_and_has_a_verdict(self):
        marked = self.results[(self.results["role"] == "primary") | (self.results["verdict"] != "")]
        self.assertEqual(marked["statistic"].tolist(), [B.SLOPE])

    def test_columns_follow_the_shared_layout(self):
        self.assertEqual(self.results.columns.tolist(),
                         ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value",
                          "n_events", "n_weeks", "n_undefined_draws", "verdict", "note"])

    def test_counts_are_reported(self):
        self.assertEqual(self.results.loc[self.results["analysis"] == "counts", "estimate"].tolist(),
                         [62, 1, 2, 60, 3])


class TestVerdict(unittest.TestCase):
    def verdict_for(self, **kwargs):
        return row_of(B.run_regressions(make_data(**kwargs), COUNTS), "primary", B.SLOPE)["verdict"]

    def test_clearly_positive_slope_is_held(self):
        self.assertEqual(self.verdict_for(slope=5.0, noise=1.0), "held")

    def test_clearly_negative_slope_is_failed(self):
        self.assertEqual(self.verdict_for(slope=-5.0, noise=1.0), "failed")

    def test_positive_slope_with_an_interval_containing_zero_is_failed(self):
        self.assertEqual(self.verdict_for(slope=2.0, noise=300.0), "failed")

    def test_fewer_than_ten_weeks_is_underpowered(self):
        self.assertEqual(self.verdict_for(slope=5.0, noise=1.0, n_weeks=9), "underpowered")


class TestSecondaryRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = make_data()
        cls.results = B.run_regressions(cls.data, COUNTS)
        cls.stress = cls.data["conditions"] == "rate stress"

    def fit_separately(self, is_selected):
        selected = self.data[is_selected]
        return np.polyfit(selected["rate_change_bp"], selected["nav_contribution_bp"], 1)

    def test_fixed_effects_slope_equals_the_within_class_demeaned_slope(self):
        means = self.data.groupby("category")[["rate_change_bp", "nav_contribution_bp"]].transform("mean")
        x = self.data["rate_change_bp"] - means["rate_change_bp"]
        y = self.data["nav_contribution_bp"] - means["nav_contribution_bp"]
        row = row_of(self.results, "asset-class fixed effects", B.SLOPE)
        self.assertAlmostEqual(row["estimate"], (x @ y) / (x @ x))

    def test_slope_in_rate_stress_equals_a_regression_on_those_events_alone(self):
        row = row_of(self.results, "rate-stress interaction", B.SLOPE, "rate stress")
        self.assertAlmostEqual(row["estimate"], self.fit_separately(self.stress)[0])

    def test_slope_outside_rate_stress_equals_a_regression_on_those_events_alone(self):
        row = row_of(self.results, "rate-stress interaction", B.SLOPE, "outside rate stress")
        self.assertAlmostEqual(row["estimate"], self.fit_separately(~self.stress)[0])

    def test_interaction_is_the_difference_between_the_two_slopes(self):
        row = row_of(self.results, "rate-stress interaction", B.SLOPE_DIFFERENCE)
        self.assertAlmostEqual(row["estimate"],
                               self.fit_separately(self.stress)[0] - self.fit_separately(~self.stress)[0])

    def test_indicator_is_the_difference_between_the_two_intercepts(self):
        row = row_of(self.results, "rate-stress interaction", B.INDICATOR)
        self.assertAlmostEqual(row["estimate"],
                               self.fit_separately(self.stress)[1] - self.fit_separately(~self.stress)[1])

    def test_in_stress_inference_matches_a_model_with_a_separate_line_per_condition(self):
        # Same fit, other parameterization: the stress slope is then a single coefficient.
        change, inside = self.data["rate_change_bp"], self.stress.astype(float)
        X = np.column_stack([1 - inside, inside, change * (1 - inside), change * inside])
        beta, cov, g = compute_cr1(self.data["nav_contribution_bp"].to_numpy(), X, self.data["week"].to_numpy())
        se = np.sqrt(cov[3, 3])
        half = stats.t.ppf(0.975, g - 1) * se
        row = row_of(self.results, "rate-stress interaction", B.SLOPE, "rate stress")
        np.testing.assert_allclose(row[["ci_low", "ci_high", "p_value"]].astype(float),
                                   [beta[3] - half, beta[3] + half, 2 * stats.t.sf(abs(beta[3]) / se, g - 1)])

    def test_condition_slopes_report_their_own_events_and_weeks(self):
        rows = self.results[(self.results["analysis"] == "rate-stress interaction")
                            & (self.results["statistic"] == B.SLOPE)].set_index("group")
        self.assertEqual(rows[["n_events", "n_weeks"]].to_dict("index"),
                         {"outside rate stress": {"n_events": 40, "n_weeks": 10},
                          "rate stress": {"n_events": 20, "n_weeks": 5}})

    def test_only_the_condition_with_fewer_than_ten_weeks_is_flagged(self):
        flagged = self.results[self.results["note"].str.contains("fewer than 10 weeks")]
        self.assertEqual(flagged["group"].tolist(), ["rate stress"])


class TestOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = make_data()
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.root = Path(cls.folder.name)
        B.write_outputs(data, B.run_regressions(data, COUNTS), cls.root / "out", cls.root / "fig")

    def test_results_file_has_every_statistic(self):
        results = B.run_regressions(make_data(), COUNTS)
        self.assertEqual(pd.read_csv(self.root / "out/v2_b_rates.csv")["statistic"].tolist(),
                         results["statistic"].tolist())

    def test_event_file_has_the_regression_data(self):
        saved = pd.read_csv(self.root / "out/v2_b_rates_events.csv")
        self.assertEqual((saved.columns.tolist(), len(saved)),
                         (["ticker", "date", "week", "conditions", "category", "rate_change_bp",
                           "nav_contribution_bp"], 60))

    def test_figure_is_written_as_a_png(self):
        self.assertEqual((self.root / "fig/v2_b_rates.png").read_bytes()[:4], b"\x89PNG")


class TestFittedLine(unittest.TestCase):
    def test_band_at_zero_change_is_the_interval_of_the_intercept(self):
        data = make_data()
        row = row_of(B.run_regressions(data, COUNTS), "primary", B.INTERCEPT)
        line, low, high = B.predict_line(B.fit_primary(data), np.array([0.0]))
        np.testing.assert_allclose([line[0], low[0], high[0]], row[["estimate", "ci_low", "ci_high"]].astype(float))


if __name__ == "__main__":
    unittest.main()
