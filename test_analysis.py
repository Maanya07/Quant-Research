"""Tests for analysis.py. Run with:  python -m unittest -v test_analysis

The outcome tests use tiny panels whose answers can be written down by hand: an event at
session 5 with a 2% discount (close 98, NAV 100) followed by five sessions of a chosen path.
"""

import math
import unittest

import numpy as np
import pandas as pd

import analysis as A

LN98 = math.log(0.98)


def fund(closes, navs, divs=None, ticker="LQD", category="Investment grade", event_pos=5,
         start="2021-03-01"):
    n = len(closes)
    df = pd.DataFrame({"ticker": ticker, "category": category,
                       "date": pd.bdate_range(start, periods=n),
                       "close": np.asarray(closes, float), "nav": np.asarray(navs, float),
                       "div": np.zeros(n) if divs is None else np.asarray(divs, float)})
    df["discount"] = df["close"] / df["nav"] - 1
    df["log_gap"] = np.log(df["close"] / df["nav"])
    df["event"] = False
    df["event_q5"] = False
    if event_pos is not None:
        df.loc[event_pos, "event"] = True
    return df


def outcome(closes_after, navs_after, divs_after=None):
    """Event at session 5 (close 98, NAV 100, flat before); return the h=1..5 event row."""
    closes = [98.0] * 6 + list(closes_after)
    navs = [100.0] * 6 + list(navs_after)
    divs = [0.0] * 6 + list(divs_after if divs_after is not None else [0.0] * len(closes_after))
    rp = A.add_returns(fund(closes, navs, divs))
    return A.event_table(rp, "event").iloc[0]


class TestKnownOutcomes(unittest.TestCase):
    def test_price_only_convergence(self):
        e = outcome([100] * 5, [100] * 5)
        self.assertAlmostEqual(e["RP_5"], math.log(100 / 98))
        self.assertAlmostEqual(e["RN_5"], 0.0)
        self.assertAlmostEqual(e["dg_5"], -LN98)
        self.assertAlmostEqual(e["price_share_5"], 1.0)
        self.assertAlmostEqual(e["nav_share_5"], 0.0)
        self.assertEqual(e["group_5"], "narrowed")

    def test_nav_only_convergence(self):
        e = outcome([98] * 5, [98] * 5)
        self.assertAlmostEqual(e["RP_5"], 0.0)
        self.assertAlmostEqual(e["RN_5"], LN98)
        self.assertAlmostEqual(e["price_share_5"], 0.0)
        self.assertAlmostEqual(e["nav_share_5"], 1.0)
        self.assertEqual(e["group_5"], "narrowed")

    def test_mixed_movement(self):
        e = outcome([99] * 5, [99] * 5)
        self.assertAlmostEqual(e["price_share_5"], math.log(99 / 98) / -LN98)
        self.assertAlmostEqual(e["nav_share_5"], -math.log(0.99) / -LN98)
        self.assertAlmostEqual(e["price_share_5"] + e["nav_share_5"], 1.0)   # no distribution

    def test_widening_gap(self):
        e = outcome([97] * 5, [100] * 5)
        self.assertLess(e["dg_5"], 0)
        self.assertEqual(e["group_5"], "widened")

    def test_distribution_without_economic_return(self):
        # Session 6 goes ex a $1 distribution; price and NAV fall by exactly the cash paid.
        e = outcome([97] * 5, [99] * 5, [1.0, 0, 0, 0, 0])
        self.assertAlmostEqual(e["RP_1"], 0.0, places=12)     # total returns are zero
        self.assertAlmostEqual(e["RN_1"], 0.0, places=12)
        expected_dg = math.log(97 / 99) - LN98                # the raw gap still moves
        self.assertAlmostEqual(e["dg_1"], expected_dg, places=12)
        self.assertNotAlmostEqual(e["dg_1"], 0.0, places=6)
        self.assertAlmostEqual(e["approx_resid_1"], -expected_dg, places=12)
        self.assertAlmostEqual(e["div_1"], 1.0)

    def test_overshoot_share_is_not_clipped(self):
        e = outcome([101] * 5, [100.5] * 5)
        self.assertGreater(e["price_share_5"], 1.0)
        self.assertLess(e["nav_share_5"], 0.0)

    def test_horizons_use_sessions_t_plus_1_to_t_plus_h(self):
        e = outcome([99, 100, 100, 100, 100], [100] * 5)
        self.assertAlmostEqual(e["RP_1"], math.log(99 / 98))
        self.assertAlmostEqual(e["RP_3"], math.log(100 / 98))


class TestClassifications(unittest.TestCase):
    def test_closure_group_boundaries(self):
        g0 = np.array([-0.02] * 4)
        dg = np.array([0.005, 0.005 - 1e-12, 0.0, -1e-12])  # 0.25 * |g0| = 0.005
        self.assertEqual(list(A.closure_group(dg, g0)),
                         ["narrowed", "insufficiently narrowed", "insufficiently narrowed", "widened"])

    def test_formation_rule(self):
        d5 = np.array([-0.01, -0.01, 0.0, 0.01, -0.01])
        d1 = np.array([-0.005, -0.0049, -0.02, -0.02, 0.002])
        self.assertEqual(list(A.formation(d1, d5)),
                         ["sudden", "slow buildup", "slow buildup", "slow buildup", "slow buildup"])

    def test_size_buckets(self):
        d = np.array([-0.001, -0.0025, -0.0049, -0.005, -0.01, -0.0101])
        self.assertEqual(list(A.size_bucket(d)),
                         ["<25bp", "25-50bp", "25-50bp", "50-100bp", "50-100bp", ">100bp"])

    def test_market_conditions_and_split(self):
        dates = ["2020-02-29", "2020-03-01", "2020-03-22", "2020-03-23", "2020-04-30",
                 "2020-05-01", "2022-01-01", "2022-12-31", "2023-01-02"]
        self.assertEqual(list(A.market_conditions(dates)),
                         ["calm", "credit stress", "credit stress", "credit stress", "credit stress",
                          "calm", "rate stress", "rate stress", "calm"])
        self.assertEqual(list(A.market_conditions(dates, split=True))[1:5],
                         ["credit stress, before 3/23", "credit stress, before 3/23",
                          "credit stress, from 3/23", "credit stress, from 3/23"])


class TestFundsStaySeparate(unittest.TestCase):
    def test_returns_and_windows_do_not_cross_fund_boundaries(self):
        a = fund([98] * 6 + [100] * 5, [100] * 11, ticker="AAA", event_pos=None)
        b = fund([50] * 11, [50] * 11, ticker="BBB", event_pos=None)
        rp = A.add_returns(pd.concat([a, b], ignore_index=True))
        first_b = rp[rp.ticker == "BBB"].iloc[0]
        last_a = rp[rp.ticker == "AAA"].iloc[-1]
        self.assertTrue(np.isnan(first_b["rP"]))       # not ln(50 / 100)
        self.assertTrue(np.isnan(last_a["RP_1"]))      # no forward data inside AAA
        self.assertTrue(np.isnan(rp[rp.ticker == "AAA"].iloc[-5]["RP_5"]))

    def test_cumulative_paths_known_values(self):
        rp = A.add_returns(fund([98] * 6 + [100] * 5, [100] * 11))
        keys = pd.DataFrame({"ticker": ["LQD"], "date": [rp.loc[5, "date"]]})
        d = A.cumulative_paths(rp, keys).set_index("k")
        self.assertAlmostEqual(d.loc[-5, "price"], 0.0)
        self.assertAlmostEqual(d.loc[0, "price"], 0.0)
        self.assertAlmostEqual(d.loc[1, "price"], math.log(100 / 98))
        self.assertAlmostEqual(d.loc[5, "nav"], 0.0)


class TestUncertainty(unittest.TestCase):
    def test_clustered_mean_matches_hand_formula(self):
        y = np.array([1.0, 2.0, 3.0, 10.0])
        m = A.clustered_mean(y, ["a", "a", "b", "c"])
        # residuals -3,-2,-1,6; cluster sums -5,-1,6; CR1 factor G/(G-1) = 1.5
        se = math.sqrt(1.5 * (25 + 1 + 36) / 16)
        self.assertAlmostEqual(m["mean"], 4.0)
        self.assertAlmostEqual(m["se"], se)
        self.assertAlmostEqual(m["ci_high"] - m["mean"], 4.302652729911275 * se, places=6)  # t(2)

    def test_clustered_mean_reports_insufficient_observations(self):
        m = A.clustered_mean([0.5, 0.7], ["w1", "w1"])
        self.assertTrue(np.isnan(m["ci_low"]))
        self.assertIn("insufficient", m["status"])

    def test_newey_west_matches_hand_formula(self):
        rng = np.random.default_rng(0)
        e = rng.normal(size=12)
        y = 3.0 + e
        X = np.ones((12, 1))
        beta, resid, XtX_inv = A.ols(y, X)
        dates = pd.bdate_range("2021-01-01", periods=12)
        V = A.cov_driscoll_kraay(X, resid, dates, 2, XtX_inv)
        S = resid @ resid
        for l, w in ((1, 2 / 3), (2, 1 / 3)):
            S += 2 * w * (resid[l:] @ resid[:-l])
        self.assertAlmostEqual(V[0, 0], S / 144)

    def test_driscoll_kraay_does_not_count_a_duplicated_fund_as_new_information(self):
        rng = np.random.default_rng(1)
        n = 40
        x = rng.normal(size=n)
        y = 0.5 * x + rng.normal(size=n)
        dates = pd.bdate_range("2021-01-01", periods=n)
        X1 = np.column_stack([np.ones(n), x])
        b1, e1, i1 = A.ols(y, X1)
        se1 = np.sqrt(A.cov_driscoll_kraay(X1, e1, dates, 3, i1)[1, 1])
        X2 = np.vstack([X1, X1])                     # same fund twice, same dates
        b2, e2, i2 = A.ols(np.r_[y, y], X2)
        se2 = np.sqrt(A.cov_driscoll_kraay(X2, e2, np.r_[dates, dates], 3, i2)[1, 1])
        self.assertAlmostEqual(se1, se2)
        # treating the stacked rows as independent would wrongly shrink the SE by sqrt(2)
        naive = np.sqrt(A.cov_cluster(X2, e2, np.arange(2 * n), i2)[1, 1])
        self.assertLess(naive, 0.8 * se2)

    def test_ratio_share_delta_method(self):
        theta = np.array([-0.2, 0.8])
        cov = np.diag([0.01, 0.04])
        share, se = A.ratio_share(theta, cov, np.array([1.0, 0]), np.array([0, 1.0]))
        self.assertAlmostEqual(share, 0.2)
        self.assertAlmostEqual(se, math.sqrt(0.8 ** 2 * 0.01 + 0.2 ** 2 * 0.04))

    def test_unidentified_terms_are_reported_not_silently_dropped(self):
        df = pd.DataFrame({"category": ["Investment grade", "High yield"] * 3,
                           "size": ["25-50bp"] * 6, "formation": ["sudden", "slow buildup"] * 3,
                           "conditions": ["calm"] * 6})
        X, names, dropped = A.dummies(df, ["category", "size", "formation", "conditions"])
        self.assertIn("category[High yield]", names)
        self.assertIn("conditions[credit stress]", dropped)
        self.assertIn("not identified", dropped["conditions[credit stress]"])
        # High yield and sudden are identical columns here -> one is reported as collinear
        self.assertIn("formation[sudden]", dropped)
        self.assertEqual(np.linalg.matrix_rank(X), X.shape[1])

    def test_regression_with_one_cluster_is_reported_not_estimable(self):
        X = np.column_stack([np.ones(4), [0, 1, 0, 1]])
        fit = A.fit_clustered(np.array([1.0, 2, 3, 4]), X, ["Intercept", "x"], ["w"] * 4)
        self.assertTrue(np.isnan(fit.beta).all())
        self.assertIn("not estimable", fit.notes[0])


class TestTreasuryTreatment(unittest.TestCase):
    """spec.md change log 2026-11-30: pre-2021-01-11 Treasury events outside the credit-stress
    window are timing-affected and leave every price-share summary."""

    def test_flag_rule_boundaries(self):
        dates = ["2020-02-28", "2020-03-01", "2020-04-30", "2020-05-01", "2021-01-08", "2021-01-11", "2018-06-01"]
        cats = ["Treasury"] * 6 + ["Investment grade"]
        self.assertEqual(list(A.treasury_timing_affected(cats, dates)),
                         [True, False, False, True, True, False, False])

    def _events(self):
        parts = [fund([98] * 6 + [100] * 5, [100] * 11, ticker="TLT", category="Treasury", start="2019-03-01"),
                 fund([98] * 6 + [99] * 5, [100] * 11, ticker="TLT", category="Treasury", start="2020-03-02"),
                 fund([98] * 6 + [99.5] * 5, [100] * 11, ticker="LQD", category="Investment grade", start="2019-03-01")]
        for i, p in enumerate(parts):                    # three separate funds, one event each
            p["ticker"] = ["TLT", "TLT2", "LQD"][i]
        rp = A.add_returns(pd.concat(parts, ignore_index=True))
        return A.event_table(rp, "event")

    def test_event_tables_carry_the_flag(self):
        ev = self._events().set_index("ticker")
        self.assertTrue(ev.loc["TLT", "treasury_timing_affected"])       # 2019, calm
        self.assertFalse(ev.loc["TLT2", "treasury_timing_affected"])     # inside credit stress
        self.assertFalse(ev.loc["LQD", "treasury_timing_affected"])

    def test_price_share_population_excludes_flagged(self):
        ev = self._events()
        self.assertEqual(sorted(A.price_share_population(ev)["ticker"]), ["LQD", "TLT2"])

    def test_robust_table_excludes_flagged_and_reports_them_separately(self):
        ev = self._events()
        tab = A.price_share_robust_table(ev, n_boot=200).set_index(["predictor", "level"])
        self.assertEqual(tab.loc[("all", "all narrowed events"), "n_events"], 2)
        flagged = tab.loc[("treasury_timing_affected", "flagged, excluded from price-share summaries")]
        self.assertEqual(flagged["n_events"], 1)
        self.assertAlmostEqual(flagged["median_share"], 1.0)              # price-only convergence
        self.assertAlmostEqual(flagged["agg_share"], 1.0)
        self.assertAlmostEqual(flagged["mean_RP_bp"], math.log(100 / 98) * 1e4)

    def test_flagged_summary_table(self):
        ev = self._events()
        s = A.treasury_flagged_summary(ev, ev.iloc[0:0], n_boot=200).set_index("threshold")
        row = s.loc["primary -0.25%"]
        self.assertEqual(row["n_flagged"], 1)
        self.assertEqual(row["n_flagged_narrowed"], 1)
        self.assertAlmostEqual(row["median_share"], 1.0)
        self.assertAlmostEqual(row["agg_share"], 1.0)
        self.assertAlmostEqual(row["mean_negRN_bp"], 0.0)
        self.assertEqual(s.loc["q5 robustness", "n_flagged"], 0)


def _random_fund(ticker, category, start="2019-06-03", end="2022-06-30", seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, end)
    n = len(dates)
    nav = 100 * np.exp(np.cumsum(rng.normal(0, 0.003, n)))
    close = nav * np.exp(rng.normal(-0.001, 0.002, n))
    df = pd.DataFrame({"ticker": ticker, "category": category, "date": dates, "close": close,
                       "nav": nav, "div": 0.0})
    df["discount"] = df["close"] / df["nav"] - 1
    df["log_gap"] = np.log(df["close"] / df["nav"])
    df["event"] = False
    df["event_q5"] = False
    return df


class TestTreasurySplit(unittest.TestCase):
    """spec.md change log 2026-11-30: Treasury all-days regressions split at 2021-01-11."""

    @classmethod
    def setUpClass(cls):
        panel = pd.concat([_random_fund("TLT", "Treasury", seed=1), _random_fund("IEF", "Treasury", seed=2),
                           _random_fund("LQD", "Investment grade", seed=3)], ignore_index=True)
        cls.rp = A.add_returns(panel)
        cls.base, cls.inter = A.alldays_regressions(cls.rp)

    def test_treasury_rows_are_split_and_others_are_full_sample(self):
        b = self.base
        tre = b[b.category == "Treasury"]
        self.assertEqual(set(tre["period"]), {"before 2021-01-11", "from 2021-01-11"})
        self.assertEqual(set(b.loc[b.category == "Investment grade", "period"]), {"full sample"})
        for h in A.HORIZONS:
            self.assertEqual(len(tre[tre.h == h]), 2)
            self.assertEqual(tre[tre.h == h]["n_obs"].sum(),
                             int(self.rp[(self.rp.category == "Treasury")][f"RP_{h}"].notna().sum()))

    def test_period_coefficients_equal_a_direct_fit_on_that_period(self):
        h = 5
        d = self.rp[(self.rp.category == "Treasury") & (self.rp.date >= "2021-01-11")].dropna(subset=["RP_5"])
        X = np.column_stack([np.ones(len(d)), d["log_gap"]])
        bP = np.linalg.lstsq(X, d["RP_5"].to_numpy(), rcond=None)[0][1]
        row = self.base[(self.base.category == "Treasury") & (self.base.h == h)
                        & (self.base.period == "from 2021-01-11")].iloc[0]
        self.assertAlmostEqual(row["bP"], bP)
        self.assertLess(d["date"].min(), pd.Timestamp("2021-01-12"))
        self.assertGreaterEqual(d["date"].min(), pd.Timestamp("2021-01-11"))

    def test_condition_without_days_in_a_period_is_not_identified(self):
        i = self.inter[(self.inter.category == "Treasury") & (self.inter.h == 5)]
        pre, post = i[i.period == "before 2021-01-11"], i[i.period == "from 2021-01-11"]
        self.assertTrue(pre.loc[pre.term == "g_x_rate", "estimate"].isna().all())
        self.assertTrue(pre.loc[pre.term == "g_x_rate", "status"].str.contains("not identified").all())
        self.assertTrue(pre.loc[pre.term == "g_x_credit", "estimate"].notna().all())
        self.assertTrue(post.loc[(post.kind == "implied share") & (post.term == "credit stress"), "estimate"].isna().all())
        self.assertTrue(post.loc[(post.kind == "implied share") & (post.term == "rate stress"), "estimate"].notna().all())
        lqd = self.inter[(self.inter.category == "Investment grade") & (self.inter.h == 5)]
        self.assertTrue((lqd["period"] == "full sample").all())
        self.assertTrue(lqd.loc[lqd.kind == "coefficient", "estimate"].notna().all())


class TestNeweyWestPanel(unittest.TestCase):
    """Newey-West with h-1 lags, autocovariances within each fund only (spec 11C, change log
    2026-11-30), reported next to Driscoll-Kraay."""

    def test_single_fund_equals_driscoll_kraay(self):
        rng = np.random.default_rng(5)
        n = 50
        X = np.column_stack([np.ones(n), rng.normal(size=n)])
        E = rng.normal(size=(n, 2))
        dates = pd.bdate_range("2021-01-01", periods=n)
        XtX_inv = np.linalg.inv(X.T @ X)
        np.testing.assert_allclose(A.cov_newey_west_panel(X, E, ["F"] * n, dates, 3, XtX_inv),
                                   A.cov_driscoll_kraay(X, E, dates, 3, XtX_inv), atol=1e-15)

    def test_lags_stay_within_each_fund_and_rows_are_ordered_by_date(self):
        # intercept-only: V = (1/N^2) * sum over funds of [sum e^2 + 2 sum_l w_l sum_t e_t e_{t-l}]
        eA = np.array([1.0, -2.0, 0.5, 1.5])
        eB = np.array([-1.0, 0.25, 2.0])
        dA, dB = pd.bdate_range("2021-01-01", periods=4), pd.bdate_range("2021-01-01", periods=3)
        e = np.r_[eA[::-1], eB]                       # fund A rows given in reverse date order
        funds = ["A"] * 4 + ["B"] * 3
        dates = np.r_[dA[::-1], dB]
        X = np.ones((7, 1))
        V = A.cov_newey_west_panel(X, e, funds, dates, 2, np.array([[1 / 7]]))

        def meat(x):
            m = x @ x
            for l, w in ((1, 2 / 3), (2, 1 / 3)):
                m += 2 * w * (x[l:] @ x[:-l])
            return m
        self.assertAlmostEqual(V[0, 0], (meat(eA) + meat(eB)) / 49)

    def test_duplicated_fund_differs_from_driscoll_kraay(self):
        rng = np.random.default_rng(6)
        n = 40
        x = rng.normal(size=n)
        e = rng.normal(size=n)
        X = np.column_stack([np.ones(2 * n), np.r_[x, x]])
        E = np.r_[e, e]
        dates = np.r_[pd.bdate_range("2021-01-01", periods=n), pd.bdate_range("2021-01-01", periods=n)]
        XtX_inv = np.linalg.inv(X.T @ X)
        nw = A.cov_newey_west_panel(X, E, ["A"] * n + ["B"] * n, dates, 2, XtX_inv)
        dk = A.cov_driscoll_kraay(X, E, dates, 2, XtX_inv)
        # NW ignores the perfect cross-fund correlation that DK keeps: variance is halved
        np.testing.assert_allclose(nw, dk / 2, rtol=1e-12)

    def test_alldays_tables_report_both_standard_errors(self):
        panel = pd.concat([_random_fund("TLT", "Treasury", seed=1), _random_fund("IEF", "Treasury", seed=2),
                           _random_fund("LQD", "Investment grade", seed=3)], ignore_index=True)
        base, inter = A.alldays_regressions(A.add_returns(panel))
        for col in ("bP_se_nw", "bN_se_nw", "share_se_nw", "share_ci_low_nw", "share_ci_high_nw"):
            self.assertIn(col, base.columns)
        self.assertTrue(base["bP_se_nw"].notna().all())
        lqd = base[base.category == "Investment grade"]         # one fund: NW equals DK
        np.testing.assert_allclose(lqd["bP_se_nw"], lqd["bP_se"], rtol=1e-10)
        tre = base[base.category == "Treasury"]
        self.assertFalse(np.allclose(tre["bP_se_nw"], tre["bP_se"]))
        est = inter[inter.status == "estimated"]
        self.assertTrue(est["se_nw"].notna().all())
        self.assertTrue(est.loc[est.kind != "implied share", "p_value_nw"].notna().all())


if __name__ == "__main__":
    unittest.main()
