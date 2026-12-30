"""Tests for the price-share summaries (median, aggregate share, bp contributions) in analysis.py
(`python analysis.py --price-share-robust`). Run with:
    python -m unittest -v test_price_share_robust
"""

import math
import unittest

import numpy as np
import pandas as pd

import analysis as A


def three_events():
    """RP, dg in log units; no distributions, so RN = RP - dg."""
    RP = np.array([0.01, -0.02, 0.003])
    dg = np.array([0.01, 0.002, 0.006])
    return RP, RP - dg, dg, RP / dg              # shares 1, -10, 0.5


class TestSummaries(unittest.TestCase):
    def test_mean_median_and_aggregate_share_differ(self):
        RP, RN, dg, share = three_events()
        r = A.week_bootstrap(RP, RN, dg, share, ["w1", "w2", "w3"], n_boot=200)
        self.assertAlmostEqual(r["mean_share"], (1 - 10 + 0.5) / 3)
        self.assertAlmostEqual(r["median_share"], 0.5)
        self.assertAlmostEqual(r["agg_share"], (0.01 - 0.02 + 0.003) / 0.018)
        self.assertAlmostEqual(r["mean_RP_bp"], (100 - 200 + 30) / 3)
        self.assertAlmostEqual(r["mean_negRN_bp"], -RN.mean() * 1e4)

    def test_point_estimates_pool_events_not_weekly_averages(self):
        # week A: 3 events with share 1; week B: 1 event with share 0
        RP = np.array([0.01, 0.01, 0.01, 0.0])
        dg = np.array([0.01, 0.01, 0.01, 0.01])
        r = A.week_bootstrap(RP, RP - dg, dg, RP / dg, ["A", "A", "A", "B"], n_boot=100)
        self.assertAlmostEqual(r["mean_share"], 0.75)   # averaging weekly averages would give 0.5

    def test_both_price_and_nav_fall(self):
        # price -300bp, NAV -400bp: the gap narrows 100bp, the price share is -3 (not clipped)
        RP, RN = np.array([-0.03, 0.002]), np.array([-0.04, -0.001])
        dg = RP - RN
        r = A.week_bootstrap(RP, RN, dg, RP / dg, ["w1", "w2"], n_boot=100)
        self.assertAlmostEqual(RP[0] / dg[0], -3.0)
        self.assertAlmostEqual(r["mean_RP_bp"], (-300 + 20) / 2)
        self.assertAlmostEqual(r["mean_negRN_bp"], (400 + 10) / 2)
        self.assertAlmostEqual(r["mean_share"], (-3.0 + 2 / 3) / 2)
        self.assertAlmostEqual(r["agg_share"], -0.028 / 0.013)


class TestWeekBootstrap(unittest.TestCase):
    def test_draws_equal_statistics_on_explicitly_pooled_rows(self):
        # unequal week sizes (3, 1, 2, 1 events); check every resample against a direct rebuild
        RP = np.array([0.01, -0.004, 0.02, 0.003, 0.006, -0.01, 0.015])
        dg = np.array([0.012, 0.004, 0.01, 0.009, 0.003, 0.002, 0.02])
        RN = RP - dg
        share = RP / dg
        weeks = ["a", "a", "a", "b", "c", "c", "d"]
        B, seed = 300, 7
        r = A.week_bootstrap(RP, RN, dg, share, weeks, n_boot=B, seed=seed)
        codes, uniq = pd.factorize(pd.Series(weeks))
        pick = np.random.default_rng(seed).integers(0, len(uniq), size=(B, len(uniq)))
        saw_repeat = False
        for b in range(B):
            rows = np.concatenate([np.flatnonzero(codes == g) for g in pick[b]])
            saw_repeat |= len(set(pick[b])) < len(pick[b])
            self.assertAlmostEqual(r["draws"]["mean_share"][b], share[rows].mean())
            self.assertAlmostEqual(r["draws"]["median_share"][b], np.median(share[rows]))
            self.assertAlmostEqual(r["draws"]["agg_share"][b], RP[rows].sum() / dg[rows].sum())
            self.assertAlmostEqual(r["draws"]["mean_RP_bp"][b], RP[rows].mean() * 1e4)
            self.assertAlmostEqual(r["draws"]["mean_negRN_bp"][b], -RN[rows].mean() * 1e4)
        self.assertTrue(saw_repeat)
        lo, hi = np.percentile(r["draws"]["agg_share"], [2.5, 97.5])
        self.assertAlmostEqual(r["agg_share_ci_low"], lo)
        self.assertAlmostEqual(r["agg_share_ci_high"], hi)

    def test_reproducible_with_fixed_seed(self):
        RP, RN, dg, share = three_events()
        w = ["w1", "w2", "w3"]
        r1 = A.week_bootstrap(RP, RN, dg, share, w, n_boot=500, seed=42)
        r2 = A.week_bootstrap(RP, RN, dg, share, w, n_boot=500, seed=42)
        r3 = A.week_bootstrap(RP, RN, dg, share, w, n_boot=500, seed=43)
        np.testing.assert_array_equal(r1["draws"]["median_share"], r2["draws"]["median_share"])
        self.assertFalse(np.array_equal(r1["draws"]["mean_share"], r3["draws"]["mean_share"]))

    def test_empty_group(self):
        e = np.array([])
        r = A.week_bootstrap(e, e, e, e, [], n_boot=100)
        self.assertEqual((r["n_events"], r["n_weeks"]), (0, 0))
        self.assertTrue(np.isnan(r["mean_share"]))
        self.assertEqual(r["status"], "no eligible events")

    def test_single_week_gives_estimate_but_no_interval(self):
        RP, RN, dg, share = three_events()
        r = A.week_bootstrap(RP, RN, dg, share, ["w1"] * 3, n_boot=100)
        self.assertAlmostEqual(r["median_share"], 0.5)
        self.assertNotIn("median_share_ci_low", r)
        self.assertIn("no interval", r["status"])

    def test_few_weeks_flagged_as_limited(self):
        RP, RN, dg, share = three_events()
        r = A.week_bootstrap(RP, RN, dg, share, ["w1", "w2", "w3"], n_boot=100)
        self.assertIn("limited information", r["status"])

    def test_invalid_aggregate_is_reported_not_dropped(self):
        RP = np.array([0.01, 0.01])
        dg = np.array([0.01, -0.01])                    # sum(dg) = 0
        r = A.week_bootstrap(RP, RP - dg, dg, RP / dg, ["w1", "w2"], n_boot=200)
        self.assertFalse(np.isfinite(r["agg_share"]))
        self.assertGreater(r["n_invalid"]["agg_share"], 0)


def fund_panel(closes_after, navs_after, ticker, category, start):
    closes = [98.0] * 6 + list(closes_after)
    navs = [100.0] * 6 + list(navs_after)
    df = pd.DataFrame({"ticker": ticker, "category": category,
                       "date": pd.bdate_range(start, periods=len(closes)),
                       "close": closes, "nav": navs, "div": 0.0})
    df["discount"] = df["close"] / df["nav"] - 1
    df["log_gap"] = np.log(df["close"] / df["nav"])
    df["event"] = df.index == 5
    df["event_q5"] = False
    return df


class TestTable(unittest.TestCase):
    def setUp(self):
        parts = [fund_panel([100] * 5, [100] * 5, "AAA", "High yield", "2021-03-01"),   # price only
                 fund_panel([95] * 5, [96] * 5, "BBB", "High yield", "2021-06-01"),     # both fall
                 fund_panel([97] * 5, [100] * 5, "CCC", "Muni", "2021-09-01")]          # widened
        rp = A.add_returns(pd.concat(parts, ignore_index=True))
        self.ev = A.event_table(rp, "event")
        self.tab = A.price_share_robust_table(self.ev, n_boot=300).set_index(["predictor", "level"])

    def test_uses_existing_narrowed_filter_and_definitions(self):
        allrow = self.tab.loc[("all", "all narrowed events")]
        self.assertEqual(allrow["n_events"], 2)                       # widened event excluded
        nar = self.ev[self.ev["group_5"] == "narrowed"]
        self.assertAlmostEqual(allrow["mean_share"], nar["price_share_5"].mean())
        self.assertAlmostEqual(allrow["agg_share"], nar["RP_5"].sum() / nar["dg_5"].sum())
        both = nar[nar.ticker == "BBB"].iloc[0]
        self.assertAlmostEqual(both["RP_5"], math.log(95 / 98))
        self.assertAlmostEqual(both["RN_5"], math.log(0.96))
        self.assertLess(both["price_share_5"], 0)                     # price fell, not clipped

    def test_every_existing_level_appears_including_empty_ones(self):
        for term in A.ROBUST_TERMS:
            for lev in A.LEVELS[term]:
                self.assertIn((term, lev), self.tab.index)
        muni = self.tab.loc[("category", "Muni")]
        self.assertEqual(muni["n_events"], 0)
        self.assertEqual(muni["flag"], "no eligible events")

    def test_mean_share_matches_existing_group_means_function(self):
        gm = A.group_means(self.ev, 5, "baseline").set_index(["predictor", "level"])
        self.assertAlmostEqual(self.tab.loc[("all", "all narrowed events"), "mean_share"],
                               gm.loc[("all", "all narrowed events"), "mean_price_share"])

    def test_group_result_does_not_depend_on_other_groups(self):
        nar = self.ev[self.ev["group_5"] == "narrowed"]
        alone = A.week_bootstrap(nar["RP_5"], nar["RN_5"], nar["dg_5"], nar["price_share_5"], nar["week"], 300, 42)
        row = self.tab.loc[("all", "all narrowed events")]
        self.assertAlmostEqual(row["agg_share_ci_low"], alone["agg_share_ci_low"])


class TestRelabel(unittest.TestCase):
    """spec.md change log 2026-11-30: median, aggregate share and bp contributions are the
    primary summaries; the mean share and the price_share regression are secondary."""

    def setUp(self):
        parts = [fund_panel([100] * 5, [100] * 5, "AAA", "High yield", "2021-03-01"),
                 fund_panel([95] * 5, [96] * 5, "BBB", "High yield", "2021-06-01")]
        self.ev = A.event_table(A.add_returns(pd.concat(parts, ignore_index=True)), "event")
        self.tab = A.price_share_robust_table(self.ev, n_boot=100)

    def test_robust_outputs_are_labelled_primary_not_exploratory(self):
        self.assertNotIn("EXPLORATORY", A.ROBUST_STATUS.upper())
        self.assertIn("primary", A.ROBUST_STATUS.lower())
        self.assertTrue((self.tab["status"] == A.ROBUST_STATUS).all())

    def test_doc_opening_disclosure(self):
        doc = A.price_share_robust_doc(self.tab)
        head = " ".join(doc.split("## ")[0].split())          # Markdown line wraps are not breaks
        self.assertNotIn("EXPLORATORY", doc.upper().split("## WHAT IT DOES")[0])
        for phrase in ("original plan used the mean", "unstable when the gap change is small",
                       "-0.20", "0.80", "19:56 on 2026-11-30", "committed 20:04",
                       "after the first results were seen", "including the medians by condition"):
            self.assertIn(phrase, head)

    def test_doc_table_leads_with_primary_summaries(self):
        doc = A.price_share_robust_doc(self.tab)
        self.assertIn("Group | Events | Weeks | Median share | Aggregate share | Mean share (secondary)", doc)

    def test_mean_based_tables_are_labelled_secondary(self):
        gm = A.group_means(self.ev, 5, "baseline")
        tab, _ = A.event_regression(self.ev, 5, "baseline")
        self.assertTrue((gm["summary_role"] == A.SECONDARY_ROLE).all())
        self.assertTrue((tab["summary_role"] == A.SECONDARY_ROLE).all())
        self.assertIn("secondary", A.SECONDARY_ROLE)


if __name__ == "__main__":
    unittest.main()
