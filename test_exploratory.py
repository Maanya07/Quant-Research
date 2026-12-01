"""Tests for exploratory.py (dollar outcomes per $100 of starting NAV).
Run with:  python -m unittest -v test_exploratory

Each example has an event at session 5 with close 98 and NAV 100 (a $2.00 discount per
$100 of NAV), flat before, then five sessions of a chosen path.
"""

import unittest

import numpy as np
import pandas as pd

import analysis as A
import exploratory as X


def panel(closes_after, navs_after, divs_after=None, ticker="LQD", start="2021-03-01"):
    closes = [98.0] * 6 + list(closes_after)
    navs = [100.0] * 6 + list(navs_after)
    divs = [0.0] * 6 + list(divs_after if divs_after is not None else [0.0] * len(closes_after))
    df = pd.DataFrame({"ticker": ticker, "category": "Investment grade",
                       "date": pd.bdate_range(start, periods=len(closes)),
                       "close": closes, "nav": navs, "div": divs})
    df["discount"] = df["close"] / df["nav"] - 1
    df["log_gap"] = np.log(df["close"] / df["nav"])
    df["event"] = df.index == 5
    df["event_q5"] = False
    return df


def event(closes_after, navs_after, divs_after=None):
    rp = A.add_returns(panel(closes_after, navs_after, divs_after))
    return X.event_dollar_table(rp).iloc[0]


class TestDollarOutcomes(unittest.TestCase):
    def test_price_recovers_nav_flat(self):
        e = event([100] * 5, [100] * 5)
        self.assertAlmostEqual(e["start_discount"], 2.0)
        self.assertAlmostEqual(e["price_change"], 2.0)
        self.assertAlmostEqual(e["nav_change"], 0.0)
        self.assertAlmostEqual(e["discount_change"], -2.0)
        self.assertEqual(e["direction"], "smaller")
        self.assertTrue(e["fully_closed"])

    def test_nav_falls_price_flat(self):
        e = event([98] * 5, [98] * 5)
        self.assertAlmostEqual(e["price_change"], 0.0)
        self.assertAlmostEqual(e["nav_change"], -2.0)
        self.assertAlmostEqual(e["discount_change"], -2.0)

    def test_both_fall_nav_falls_more(self):
        # price 98 -> 95 (-$3), NAV 100 -> 96 (-$4): the discount shrinks from $2 to $1,
        # even though the ETF price fell.
        e = event([95] * 5, [96] * 5)
        self.assertAlmostEqual(e["price_change"], -3.0)
        self.assertAlmostEqual(e["nav_change"], -4.0)
        self.assertAlmostEqual(e["end_discount"], 1.0)
        self.assertAlmostEqual(e["discount_change"], -1.0)
        self.assertEqual(e["direction"], "smaller")
        self.assertFalse(e["fully_closed"])

    def test_cash_distribution_is_not_a_loss(self):
        # $1 paid out on session 6; price and NAV fall by exactly the cash paid, nothing else.
        e = event([97] * 5, [99] * 5, [1.0, 0, 0, 0, 0])
        self.assertAlmostEqual(e["dist_cash"], 1.0)
        self.assertAlmostEqual(e["price_change"], 0.0)       # raw price change would be -1.00
        self.assertAlmostEqual(e["nav_change"], 0.0)
        self.assertAlmostEqual(e["discount_change"], 0.0)    # unlike the raw log gap, no drift
        self.assertEqual(e["direction"], "unchanged")

    def test_distribution_plus_real_moves(self):
        # $0.50 paid; price 98 -> 98.5 ex-cash, NAV 100 -> 99.0 ex-cash
        e = event([98.5] * 5, [99.0] * 5, [0.5, 0, 0, 0, 0])
        self.assertAlmostEqual(e["price_change"], 1.0)       # 98.5 - 98 + 0.5
        self.assertAlmostEqual(e["nav_change"], -0.5)        # 99.0 - 100 + 0.5
        self.assertAlmostEqual(e["discount_change"], -1.5)

    def test_widening_events_are_kept(self):
        e = event([97] * 5, [100] * 5)
        self.assertAlmostEqual(e["price_change"], -1.0)
        self.assertAlmostEqual(e["discount_change"], 1.0)
        self.assertEqual(e["direction"], "larger")
        self.assertEqual(e["spec_closure_group"], "widened")

    def test_identity_holds_for_every_row(self):
        rp = A.add_returns(panel([99, 97, 101, 96, 98.2], [99.5, 98, 100.4, 97, 99], [0, 0.3, 0, 0, 0.2]))
        d = X.dollar_outcomes(rp, 5).dropna(subset=["price_change"])
        np.testing.assert_allclose(d["discount_change"], d["nav_change"] - d["price_change"], atol=1e-12)
        np.testing.assert_allclose(d["start_discount"], -100 * d["discount"], atol=1e-12)

    def test_uses_session_t_plus_5_not_t_plus_4(self):
        e = event([98, 98, 98, 98, 100], [100] * 5)
        self.assertAlmostEqual(e["price_change"], 2.0)

    def test_forward_values_stay_within_each_fund(self):
        a = panel([100] * 5, [100] * 5, ticker="AAA")
        b = panel([50] * 5, [50] * 5, ticker="BBB")
        b["event"] = False
        rp = A.add_returns(pd.concat([a, b], ignore_index=True))
        d = X.dollar_outcomes(rp, 5)
        self.assertTrue(d[d.ticker == "AAA"].tail(5)["price_change"].isna().all())


class TestGroupsAndRegression(unittest.TestCase):
    def test_groups_include_every_event_and_count_directions(self):
        rows = []
        for i, (c, n) in enumerate([([100] * 5, [100] * 5), ([97] * 5, [100] * 5), ([95] * 5, [96] * 5)]):
            p = panel(c, n, ticker=f"F{i}", start=["2021-03-01", "2021-06-01", "2021-09-01"][i])
            p["category"] = "High yield"
            rows.append(p)
        rp = A.add_returns(pd.concat(rows, ignore_index=True))
        ev = X.event_dollar_table(rp)
        g = X.group_table(ev).set_index(["predictor", "level"])
        allrow = g.loc[("all", "all events")]
        self.assertEqual(allrow["n_events"], 3)                  # widened event included
        self.assertEqual((allrow["n_smaller"], allrow["n_larger"]), (2, 1))
        self.assertAlmostEqual(allrow["price_change_mean"], (2.0 - 1.0 - 3.0) / 3)
        self.assertAlmostEqual(allrow["discount_change_mean"], (-2.0 + 1.0 - 1.0) / 3)
        self.assertEqual(allrow["n_weeks"], 3)


if __name__ == "__main__":
    unittest.main()
