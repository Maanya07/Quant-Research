"""Tests for version 2, test D (spec.md section 18.6), on synthetic data only. Run with:
    python -m unittest -v test_v2_d_taper
"""

import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A
import v2_common as C
import v2_d_taper as D

BP = 1e-4
TAPER, OUTSIDE = "taper tantrum", "outside window"


def make_fund(level_changes=(), dates=("2013-05-01", "2013-10-31")):
    """One fund with close = NAV = 100, then (date, close, nav) levels holding from each date on."""
    days = pd.bdate_range(*dates)
    levels = pd.DataFrame({"close": 100.0, "nav": 100.0}, index=days)
    for date, close, nav in level_changes:
        levels.loc[date:, ["close", "nav"]] = [close, nav]
    nav = levels["nav"].rename_axis("date").reset_index()
    return levels["close"], nav, pd.Series(dtype=float, index=pd.DatetimeIndex([]))


def make_inputs(**funds):
    return {"HYG": make_fund(), "LQD": make_fund(), "IGSB": make_fund()} | funds


def make_taper_inputs():
    """HYG closes through the NAV, LQD through both, IGSB through the price after the window."""
    return make_inputs(
        HYG=make_fund([("2013-06-12", 99.0, 100.0), ("2013-06-13", 99.0, 99.0)]),
        LQD=make_fund([("2013-06-20", 98.0, 100.0), ("2013-06-21", 99.0, 99.0)]),
        IGSB=make_fund([("2013-09-24", 99.0, 100.0), ("2013-09-25", 100.0, 100.0)]))


def make_events(price_bp, nav_bp, first_day="2013-05-22", fund="HYG", log_gap=-0.004):
    """One event a week with the given price and NAV contributions."""
    price, nav = np.asarray(price_bp, float) * BP, np.asarray(nav_bp, float) * BP
    dates = pd.date_range(first_day, periods=len(price), freq="7D")
    dg = price + nav
    return pd.DataFrame({"ticker": fund, "date": dates, "week": A.calendar_week(dates).to_numpy(),
                         "log_gap": log_gap, "RP_5": price, "RN_5": -nav, "dg_5": dg,
                         "price_share_5": price / dg, "group_5": A.closure_group(dg, log_gap),
                         "period": D.label_period(dates)})


def get_row(results, statistic, group=TAPER):
    rows = results[(results["statistic"] == statistic) & (results["group"] == group)]
    return rows.squeeze(axis=0)


def get_primary(results, column):
    return results.loc[results["role"] == "primary", column].tolist()


def write_input_files(root):
    """Input files for all six funds: flat at 100, with rows just outside the panel dates."""
    days = pd.DatetimeIndex(["2012-01-01", "2012-01-02", "2012-10-31", "2012-11-01", "2012-11-02",
                             "2014-12-31", "2015-01-01"], name="date")
    (root / "nav").mkdir()
    for fund in D.FUNDS:
        pd.DataFrame({"As Of": days, "NAV per Share": 100.0}).to_csv(root / "nav" / f"{fund}.csv", index=False)
        pd.Series(100.0, days, name="close").to_csv(root / f"{fund}_close.csv")
        pd.Series([0.3], days[4:5], name="div").to_csv(root / f"{fund}_dividends.csv")
    pd.DataFrame({"ticker": D.FUNDS, "ex_date": "2012-11-01", "amount": 0.5}).to_csv(
        root / "supplements.csv", index=False)


class TestPeriod(unittest.TestCase):
    def test_both_window_end_dates_are_inside(self):
        self.assertEqual(D.label_period(["2013-05-22", "2013-09-18"]).tolist(), [TAPER, TAPER])

    def test_day_before_and_day_after_are_outside(self):
        self.assertEqual(D.label_period(["2013-05-21", "2013-09-19"]).tolist(), [OUTSIDE, OUTSIDE])

    def test_event_on_the_last_day_belongs_to_the_window_although_its_outcome_ends_later(self):
        fund = make_fund([("2013-09-18", 99.0, 100.0), ("2013-09-19", 99.0, 99.0)])
        events, _ = D.find_events(D.build_panel(make_inputs(HYG=fund)))
        self.assertEqual(events["period"].tolist(), [TAPER])


class TestLoading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_input_files(root)
            cls.inputs = D.load_inputs(root / "nav", root, root / "supplements.csv")
        cls.panel = D.build_panel(cls.inputs)

    def test_all_six_funds_are_loaded(self):
        self.assertEqual(sorted(self.inputs), ["EMB", "HYG", "IGSB", "LQD", "MUB", "SUB"])

    def test_closes_are_cut_to_the_panel_dates(self):
        close = self.inputs["HYG"][0]
        self.assertEqual((close.index.min(), close.index.max()),
                         (pd.Timestamp("2012-01-02"), pd.Timestamp("2014-12-31")))

    def test_navs_are_cut_to_the_panel_dates(self):
        nav = self.inputs["HYG"][1]
        self.assertEqual((nav["date"].min(), nav["date"].max()),
                         (pd.Timestamp("2012-01-02"), pd.Timestamp("2014-12-31")))

    def test_supplement_enters_the_price_and_nav_returns_on_its_ex_date(self):
        returns = A.add_returns(self.panel)
        day = returns[(returns["ticker"] == "HYG") & (returns["date"] == "2012-11-01")]
        np.testing.assert_allclose(day[["rP", "rN"]].to_numpy()[0], [math.log(1.005)] * 2)

    def test_cached_distribution_is_kept_beside_the_supplement(self):
        fund = self.panel[self.panel["ticker"] == "HYG"]
        self.assertEqual(fund["div"].tolist(), [0.0, 0.0, 0.5, 0.3, 0.0])


class TestGuards(unittest.TestCase):
    def test_median_ratio_above_the_range_raises(self):
        with self.assertRaisesRegex(ValueError, "HYG.*close / NAV"):
            D.build_panel(make_inputs(HYG=make_fund([("2013-05-01", 102.1, 100.0)])))

    def test_median_ratio_below_the_range_raises(self):
        with self.assertRaisesRegex(ValueError, "LQD.*close / NAV"):
            D.build_panel(make_inputs(LQD=make_fund([("2013-05-01", 97.9, 100.0)])))

    def test_median_ratio_at_the_limits_passes(self):
        panel = D.build_panel(make_inputs(HYG=make_fund([("2013-05-01", 102.0, 100.0)]),
                                          LQD=make_fund([("2013-05-01", 98.0, 100.0)])))
        self.assertEqual(panel["ticker"].nunique(), 3)

    def test_igsb_missing_a_close_that_hyg_and_lqd_have_raises(self):
        close, nav, divs = make_fund()
        with self.assertRaisesRegex(ValueError, "IGSB.*2013-07-10"):
            D.build_panel(make_inputs(IGSB=(close.drop(pd.Timestamp("2013-07-10")), nav, divs)))

    def test_igsb_may_lack_a_close_that_lqd_also_lacks(self):
        close, nav, divs = make_fund()
        gap = (close.drop(pd.Timestamp("2013-07-10")), nav, divs)
        panel = D.build_panel(make_inputs(IGSB=gap, LQD=gap))
        self.assertEqual((panel["date"] == "2013-07-10").sum(), 1)


class TestPanel(unittest.TestCase):
    def test_bond_market_holidays_are_dropped(self):
        panel = D.build_panel(make_inputs())
        self.assertFalse((panel["date"] == "2013-10-14").any())

    def test_category_comes_from_the_version_1_table(self):
        panel = D.build_panel(make_inputs())
        self.assertEqual(panel.groupby("ticker")["category"].first().to_dict(),
                         {"HYG": "High yield", "IGSB": "Investment grade", "LQD": "Investment grade"})

    def test_saved_events_do_not_carry_the_version_1_conditions_label(self):
        events, _ = D.find_events(D.build_panel(make_taper_inputs()))
        self.assertNotIn("conditions", events.columns)


class TestEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events, cls.n_removed = D.find_events(D.build_panel(make_taper_inputs()))
        cls.results = D.summarize(cls.events, cls.n_removed)

    def test_events_and_periods(self):
        self.assertEqual(self.events[["ticker", "period", "group_5"]].to_numpy().tolist(),
                         [["HYG", TAPER, "narrowed"], ["IGSB", OUTSIDE, "narrowed"],
                          ["LQD", TAPER, "narrowed"]])

    def test_mean_nav_contribution(self):
        self.assertAlmostEqual(get_row(self.results, "mean_nav_contribution_bp")["estimate"],
                               1e4 * math.log(100 / 99))

    def test_mean_price_contribution(self):
        self.assertAlmostEqual(get_row(self.results, "mean_price_contribution_bp")["estimate"],
                               1e4 * math.log(99 / 98) / 2)

    def test_aggregate_price_share(self):
        price, nav = math.log(99 / 98), 2 * math.log(100 / 99)
        self.assertAlmostEqual(get_row(self.results, "agg_price_share")["estimate"], price / (price + nav))

    def test_median_and_mean_price_share(self):
        lqd_share = math.log(99 / 98) / math.log(100 / 98)
        np.testing.assert_allclose([get_row(self.results, "median_price_share")["estimate"],
                                    get_row(self.results, "mean_price_share")["estimate"]],
                                   [lqd_share / 2, lqd_share / 2], atol=1e-12)

    def test_outside_window_event_is_summarized_separately(self):
        np.testing.assert_allclose(
            [get_row(self.results, "mean_nav_contribution_bp", OUTSIDE)["estimate"],
             get_row(self.results, "mean_price_contribution_bp", OUTSIDE)["estimate"]],
            [0.0, 1e4 * math.log(100 / 99)], atol=1e-9)


class TestVerdict(unittest.TestCase):
    def test_held_when_both_parts_hold(self):
        results = D.summarize(make_events([5] * 10, [15] * 10), 0)
        self.assertEqual(get_primary(results, "verdict"), ["held", "held"])

    def test_failed_when_only_part_1_holds(self):
        results = D.summarize(make_events([15] * 10, [5] * 10), 0)
        self.assertEqual((get_primary(results, "note"), get_primary(results, "verdict")),
                         (["part 1 holds", "part 2 does not hold"], ["failed", "failed"]))

    def test_failed_when_only_part_2_holds(self):
        # One week carries the whole positive mean, so resamples without it are negative.
        results = D.summarize(make_events([0] + [12] * 9, [200] + [-1] * 9), 0)
        self.assertEqual((get_primary(results, "note"), get_primary(results, "verdict")),
                         (["part 1 does not hold", "part 2 holds"], ["failed", "failed"]))

    def test_significantly_negative_nav_contribution_does_not_hold(self):
        results = D.summarize(make_events([30] * 10, [-10] * 10), 0)
        self.assertEqual(get_primary(results, "note")[0], "part 1 does not hold")

    def test_aggregate_share_of_exactly_one_half_does_not_hold(self):
        half = 2.0 ** -10 / BP                    # a power of two keeps the sums exact
        results = D.summarize(make_events([half] * 10, [half] * 10), 0)
        share = get_row(results, "agg_price_share")
        self.assertEqual((share["estimate"], share["note"], share["verdict"]),
                         (0.5, "part 2 does not hold", "failed"))

    def test_part_2_uses_the_point_estimate_even_if_its_interval_crosses_one_half(self):
        results = D.summarize(make_events([1, 30] * 5, [40, 10] * 5), 0)
        share = get_row(results, "agg_price_share")
        self.assertEqual((share["ci_high"] > 0.5, share["note"]), (True, "part 2 holds"))

    def test_underpowered_at_nine_weeks(self):
        results = D.summarize(make_events([5] * 9, [15] * 9), 0)
        self.assertEqual(get_primary(results, "verdict"), ["underpowered", "underpowered"])

    def test_weeks_with_only_unnarrowed_events_do_not_count_towards_power(self):
        results = D.summarize(make_events([5] * 10, [15] * 9 + [0]), 0)
        self.assertEqual(get_primary(results, "verdict"), ["underpowered", "underpowered"])

    def test_outside_window_events_do_not_count_towards_power(self):
        events = pd.concat([make_events([5] * 9, [15] * 9),
                            make_events([5] * 12, [15] * 12, first_day="2014-01-06")], ignore_index=True)
        self.assertEqual(get_primary(D.summarize(events, 0), "verdict"), ["underpowered", "underpowered"])

    def test_verdict_appears_only_on_primary_rows(self):
        results = D.summarize(make_events([5] * 10, [15] * 10), 0)
        self.assertEqual(results.loc[results["role"] == "secondary", "verdict"].unique().tolist(), [""])


class TestTooFewWeeks(unittest.TestCase):
    def test_one_week_gives_an_estimate_without_an_interval(self):
        row = get_row(D.summarize(make_events([5], [15]), 0), "mean_nav_contribution_bp")
        self.assertEqual((round(row["estimate"], 9), row[["ci_low", "ci_high", "p_value"]].isna().all()),
                         (15.0, True))

    def test_one_week_is_underpowered_and_part_1_is_not_judged(self):
        results = D.summarize(make_events([5], [15]), 0)
        self.assertEqual((get_primary(results, "note"), get_primary(results, "verdict")),
                         (["part 1 not judged: no interval", "part 2 holds"], ["underpowered"] * 2))

    def test_no_taper_events_gives_empty_estimates(self):
        results = D.summarize(make_events([5] * 3, [15] * 3, first_day="2014-01-06"), 0)
        self.assertTrue(np.isnan(get_primary(results, "estimate")).all())

    def test_no_taper_events_is_underpowered_and_not_judged(self):
        results = D.summarize(make_events([5] * 3, [15] * 3, first_day="2014-01-06"), 0)
        self.assertEqual((get_primary(results, "note"), get_primary(results, "verdict")),
                         (["part 1 not judged: no events", "part 2 not judged: no events"],
                          ["underpowered"] * 2))


class TestMissingOutcomes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs = make_taper_inputs()
        close, nav, divs = inputs["HYG"]
        close = close.copy()
        close["2013-06-19"] = np.nan              # session t+5 of the HYG event
        cls.events, cls.n_removed = D.find_events(D.build_panel(inputs | {"HYG": (close, nav, divs)}))
        cls.results = D.summarize(cls.events, cls.n_removed)

    def test_event_with_a_missing_outcome_is_removed(self):
        self.assertEqual((self.events["ticker"].tolist(), self.n_removed), (["IGSB", "LQD"], 1))

    def test_event_with_a_missing_outcome_is_never_counted_as_narrowed(self):
        self.assertEqual(get_row(self.results, "n_narrowed", "taper tantrum, HYG")["estimate"], 0)

    def test_number_removed_is_reported(self):
        self.assertEqual(get_row(self.results, "n_removed_missing_outcome", "all events")["estimate"], 1)


class TestSecondary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # HYG: narrowed, widened, insufficiently narrowed. MUB: two narrowed, outside the window.
        cls.events = pd.concat([make_events([30, -20, 5], [10, 0, 0]),
                                make_events([10, 60], [30, 0], first_day="2014-02-03", fund="MUB")],
                               ignore_index=True)
        cls.results = D.summarize(cls.events, 0)

    def count(self, group):
        return [int(get_row(self.results, s, group)["estimate"])
                for s in ("n_events", "n_narrowed", "n_insufficiently_narrowed", "n_widened")]

    def test_counts_by_fund_and_period(self):
        self.assertEqual((self.count("taper tantrum, HYG"), self.count("outside window, MUB")),
                         ([3, 1, 1, 1], [2, 2, 0, 0]))

    def test_funds_without_events_are_counted_as_zero(self):
        self.assertEqual(self.count("taper tantrum, EMB"), [0, 0, 0, 0])

    def test_period_totals_cover_all_funds(self):
        self.assertEqual((self.count(TAPER), self.count(OUTSIDE)), ([3, 1, 1, 1], [2, 2, 0, 0]))

    def test_only_narrowed_events_enter_the_summaries(self):
        row = get_row(self.results, "mean_price_contribution_bp")
        self.assertEqual((round(row["estimate"], 9), row["n_events"], row["n_weeks"]), (30.0, 1, 1))

    def test_median_share_below_the_calm_median_is_noted(self):
        self.assertEqual(get_row(self.results, "median_price_share")["note"],
                         "below 0.99, the 2015-2026 calm median")

    def test_median_share_at_the_calm_median_is_not_below_it(self):
        results = D.summarize(make_events([99] * 3, [1] * 3).assign(price_share_5=0.99), 0)
        self.assertEqual(get_row(results, "median_price_share")["note"],
                         "not below 0.99, the 2015-2026 calm median")

    def test_outside_window_rows_are_marked_as_description(self):
        self.assertEqual(get_row(self.results, "median_price_share", OUTSIDE)["note"], "description only")

    def test_shares_have_no_p_value_and_contributions_do(self):
        shares = [get_row(self.results, s, OUTSIDE)["p_value"]
                  for s in ("agg_price_share", "median_price_share", "mean_price_share")]
        contributions = [get_row(self.results, s, OUTSIDE)["p_value"]
                         for s in ("mean_nav_contribution_bp", "mean_price_contribution_bp")]
        self.assertEqual((np.isnan(shares).all(), np.isfinite(contributions).all()), (True, True))


class TestBootstrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Unequal weeks: the first two events share one week."""
        events = make_events([10, 20, 5, 40], [30, -5, 25, 8])
        events.loc[1, "week"] = events.loc[0, "week"]
        cls.results = D.summarize(events, 0)
        weeks = [[(10, 30), (20, -5)], [(5, 25)], [(40, 8)]]
        picks = np.random.default_rng(42).integers(0, 3, size=(10_000, 3))
        pooled = [np.array(sum((weeks[i] for i in pick), [])) for pick in picks]
        cls.nav_draws = np.array([draw[:, 1].mean() for draw in pooled])
        cls.share_draws = np.array([draw[:, 0].sum() / draw.sum() for draw in pooled])

    def test_nav_interval_matches_a_brute_force_week_resample(self):
        row = get_row(self.results, "mean_nav_contribution_bp")
        np.testing.assert_allclose([row["ci_low"], row["ci_high"]],
                                   np.percentile(self.nav_draws, [2.5, 97.5]))

    def test_aggregate_share_interval_matches_a_brute_force_week_resample(self):
        row = get_row(self.results, "agg_price_share")
        np.testing.assert_allclose([row["ci_low"], row["ci_high"]],
                                   np.percentile(self.share_draws, [2.5, 97.5]))

    def test_nav_p_value_matches_a_brute_force_week_resample(self):
        self.assertAlmostEqual(get_row(self.results, "mean_nav_contribution_bp")["p_value"],
                               2 * (self.nav_draws <= 0).mean())


class TestOutputs(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, inputs):
        panel = D.build_panel(inputs)
        events, n_removed = D.find_events(panel)
        D.write_outputs(panel, events, D.summarize(events, n_removed), self.root / "out", self.root / "fig")

    def test_all_outputs_are_written(self):
        self.write(make_taper_inputs())
        self.assertEqual(sorted(p.name for p in self.root.glob("*/*")),
                         ["v2_d_taper.csv", "v2_d_taper.png", "v2_d_taper_events.csv",
                          "v2_d_taper_panel.csv"])

    def test_results_file_has_the_agreed_columns(self):
        self.write(make_taper_inputs())
        self.assertEqual(pd.read_csv(self.root / "out/v2_d_taper.csv").columns.tolist(),
                         ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high",
                          "p_value", "n_events", "n_weeks", "n_undefined_draws", "verdict", "note"])

    def test_events_file_has_the_period_and_closure_group(self):
        self.write(make_taper_inputs())
        saved = pd.read_csv(self.root / "out/v2_d_taper_events.csv")
        self.assertEqual(saved[["period", "group_5"]].iloc[0].tolist(), [TAPER, "narrowed"])

    def test_counts_are_saved_as_whole_numbers(self):
        self.write(make_taper_inputs())
        saved = pd.read_csv(self.root / "out/v2_d_taper.csv", dtype=str)
        self.assertEqual(saved.loc[0, ["n_events", "n_weeks", "n_undefined_draws"]].tolist(), ["2", "2", "0"])

    def test_outputs_are_written_when_there_are_no_events(self):
        self.write(make_inputs())
        self.assertTrue((self.root / "fig/v2_d_taper.png").exists())


if __name__ == "__main__":
    unittest.main()
