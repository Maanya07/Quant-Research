"""Tests for merge_data.py. Run with:  python -m unittest -v test_merge_data
(pytest also works if you have it installed.)"""

import contextlib
import io
import math
import sys
import tempfile
import types
import unittest
from unittest import mock
from pathlib import Path

import numpy as np
import pandas as pd

import merge_data as md


SPREADSHEETML = """<?xml version="1.0"?>
<ss:Workbook xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">
 <ss:Worksheet ss:Name="Overview">
  <ss:Table>
   <ss:Row><ss:Cell><ss:Data ss:Type="String">iShares Fund & Co</ss:Data></ss:Cell></ss:Row>
  </ss:Table>
 </ss:Worksheet>
 <ss:Worksheet ss:Name="Historical">
  <ss:Table>
   <ss:Row>
    <ss:Cell><ss:Data ss:Type="String">As Of</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="String">NAV per Share</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="String">Shares Outstanding</ss:Data></ss:Cell>
   </ss:Row>
   <ss:Row>
    <ss:Cell><ss:Data ss:Type="String">Mar 20, 2020</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="Number">115.25</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="Number">1000</ss:Data></ss:Cell>
   </ss:Row>
   <ss:Row>
    <ss:Cell><ss:Data ss:Type="String">Mar 19, 2020</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="Number">116.50</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="Number">1000</ss:Data></ss:Cell>
   </ss:Row>
   <ss:Row>
    <ss:Cell><ss:Data ss:Type="String">Mar 18, 2020</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="String">--</ss:Data></ss:Cell>
    <ss:Cell><ss:Data ss:Type="Number">1000</ss:Data></ss:Cell>
   </ss:Row>
  </ss:Table>
 </ss:Worksheet>
</ss:Workbook>
"""


class TestLoadNav(unittest.TestCase):
    def test_reads_historical_sheet_from_spreadsheetml_with_bare_ampersand(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "LQD_fund.xls"
            p.write_text(SPREADSHEETML)
            nav = md.load_ishares_nav(p)
        self.assertEqual(list(nav.columns), ["date", "nav"])
        self.assertEqual(len(nav), 2)  # the "--" row is dropped
        self.assertEqual(nav["date"].iloc[0], pd.Timestamp("2020-03-19"))  # sorted ascending
        self.assertAlmostEqual(nav["nav"].iloc[0], 116.50)

    def test_reads_historical_sheet_from_real_xlsx(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "HYG_fund.xlsx"
            with pd.ExcelWriter(p) as w:
                pd.DataFrame({"x": [1]}).to_excel(w, sheet_name="Holdings", index=False)
                pd.DataFrame({"As Of": ["01/03/2017", "01/04/2017"],
                              "NAV per Share": [86.1, "-"]}).to_excel(w, sheet_name="Historical", index=False)
            nav = md.load_ishares_nav(p)
        self.assertEqual(len(nav), 1)
        self.assertEqual(nav["date"].iloc[0], pd.Timestamp("2017-01-03"))
        self.assertAlmostEqual(nav["nav"].iloc[0], 86.1)

    def test_reads_resaved_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "SHY.csv"
            p.write_text("As Of,NAV per Share\n2021-06-01,86.20\n2021-06-02,86.21\n")
            nav = md.load_ishares_nav(p)
        self.assertEqual(len(nav), 2)


class TestPrices(unittest.TestCase):
    def test_uses_raw_close_not_adjusted_close_from_multiindex_frame(self):
        idx = pd.DatetimeIndex(["2020-03-19", "2020-03-20"], name="Date")
        cols = pd.MultiIndex.from_product([["Adj Close", "Close", "Volume"], ["LQD"]],
                                          names=["Price", "Ticker"])
        raw = pd.DataFrame([[100.0, 110.0, 5], [101.0, 111.0, 6]], index=idx, columns=cols)
        close = md.normalize_close(raw)
        self.assertEqual(list(close.values), [110.0, 111.0])

    def test_dividend_index_becomes_tz_naive_dates(self):
        idx = pd.DatetimeIndex(["2020-03-02 00:00:00-05:00"]).tz_convert("America/New_York")
        divs = pd.Series([0.25], index=idx)
        out = md.normalize_dividends(divs)
        self.assertEqual(out.index[0], pd.Timestamp("2020-03-02"))
        self.assertIsNone(out.index.tz)


class TestBondHolidays(unittest.TestCase):
    def test_columbus_and_weekday_veterans_day(self):
        h = md.bond_market_holidays(2020, 2020)
        self.assertIn(pd.Timestamp("2020-10-12"), h)  # 2nd Monday of October
        self.assertIn(pd.Timestamp("2020-11-11"), h)  # Wednesday

    def test_veterans_day_sunday_observed_monday_saturday_skipped(self):
        h = md.bond_market_holidays(2018, 2023)
        self.assertIn(pd.Timestamp("2018-11-12"), h)      # Nov 11 2018 was a Sunday
        self.assertNotIn(pd.Timestamp("2023-11-10"), h)   # Nov 11 2023 was a Saturday
        self.assertIn(pd.Timestamp("2023-10-09"), h)


class TestMerge(unittest.TestCase):
    def _inputs(self):
        dates = pd.to_datetime(["2020-10-09", "2020-10-12", "2020-10-13", "2020-10-14"])
        close = pd.Series([97.0, 98.0, 99.0, 100.0], index=dates)
        nav = pd.DataFrame({"date": dates, "nav": [100.0, 100.0, 100.0, 100.0]})
        divs = pd.Series([0.30], index=pd.to_datetime(["2020-10-12"]))  # lands on Columbus Day
        return close, nav, divs

    def test_computes_discount_and_log_gap(self):
        close, nav, divs = self._inputs()
        out = md.merge_fund("TEST", close, nav, divs, holidays=set())
        first = out.iloc[0]
        self.assertAlmostEqual(first["discount"], -0.03)
        self.assertAlmostEqual(first["log_gap"], math.log(0.97))

    def test_drops_bond_holiday_and_moves_its_dividend_to_next_day(self):
        close, nav, divs = self._inputs()
        out = md.merge_fund("TEST", close, nav, divs, holidays={pd.Timestamp("2020-10-12")})
        self.assertNotIn(pd.Timestamp("2020-10-12"), set(out["date"]))
        self.assertAlmostEqual(out.loc[out["date"] == "2020-10-13", "div"].iloc[0], 0.30)
        self.assertAlmostEqual(out["div"].sum(), 0.30)

    def test_dividends_before_sample_start_are_not_piled_onto_first_day(self):
        close, nav, _ = self._inputs()
        divs = pd.Series([0.50, 0.40, 0.30],
                         index=pd.to_datetime(["2002-09-03", "2020-10-08", "2020-10-13"]))
        out = md.merge_fund("TEST", close, nav, divs, holidays=set())
        self.assertAlmostEqual(out["div"].iloc[0], 0.0)
        self.assertAlmostEqual(out["div"].sum(), 0.30)


class TestCorrections(unittest.TestCase):
    def test_excluded_close_stays_out_even_when_a_nav_exists_for_that_date(self):
        dates = pd.to_datetime(["2026-11-17", "2026-11-18", "2026-11-19"])
        close = pd.Series([103.0, 103.15, 103.035], index=dates)
        nav = pd.DataFrame({"date": dates, "nav": [103.0, 103.12, 103.05]})  # NAV supplied later
        excl = pd.DataFrame({"ticker": ["LQD", "HYG"], "date": pd.to_datetime(["2026-11-19", "2026-11-18"])})
        kept = md.apply_price_exclusions(close, "LQD", excl)
        out = md.merge_fund("LQD", kept, nav, pd.Series(dtype=float), holidays=set())
        self.assertEqual(list(out["date"]), list(dates[:2]))  # other tickers' exclusions ignored

    def test_dividend_supplement_fills_gap_without_double_counting(self):
        cache = pd.Series([0.208517, 0.225735], index=pd.to_datetime(["2016-02-01", "2016-05-02"]))
        supp = pd.DataFrame({"ticker": ["SHYG", "SHYG", "LQD"],
                             "ex_date": pd.to_datetime(["2016-03-01", "2016-05-02", "2016-03-01"]),
                             "amount": [0.209028, 9.99, 1.0]})
        out = md.apply_dividend_supplements(cache, "SHYG", supp)
        self.assertEqual(len(out), 3)
        self.assertAlmostEqual(out[pd.Timestamp("2016-03-01")], 0.209028)
        self.assertAlmostEqual(out[pd.Timestamp("2016-05-02")], 0.225735)  # cache value kept

    def test_missing_corrections_file_means_no_corrections(self):
        with tempfile.TemporaryDirectory() as d:
            df = md.load_corrections(Path(d) / "nope.csv", "date")
        self.assertTrue(df.empty)


def _panel(disc, ticker="A"):
    return pd.DataFrame({"ticker": ticker, "date": pd.bdate_range("2021-01-01", periods=len(disc)),
                         "discount": np.asarray(disc, dtype=float)})


def _flagged(arr):
    return [int(i) for i in np.flatnonzero(arr)]


class TestEventRules(unittest.TestCase):
    """spec.md section 8, via mark_events (one fund, session order)."""

    def test_threshold_boundary_is_inclusive_at_minus_25bp(self):
        disc = np.zeros(40)
        disc[10] = -0.0025          # exactly -0.25% qualifies
        disc[20] = -0.002499        # just above the cutoff: no event
        disc[30] = -0.0026
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [10, 30])

    def test_only_first_session_of_a_continuous_episode(self):
        disc = np.zeros(60)
        disc[10:30] = -0.01         # 20-session episode -> one event, on day 10
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [10])

    def test_spacing_previous_event_must_be_t_minus_6_or_earlier(self):
        disc = np.zeros(40)
        disc[[10, 15]] = -0.01      # 15 - 10 = 5 sessions: blocked
        disc[[25, 31]] = -0.01      # 31 - 25 = 6 sessions: allowed
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [10, 25, 31])

    def test_blocked_episode_never_fires_later_in_the_same_episode(self):
        disc = np.zeros(40)
        disc[10] = -0.01
        disc[13:25] = -0.01         # starts 3 sessions after the event: no event at 13,
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [10])  # nor at 16+

    def test_needs_five_sessions_before(self):
        disc = np.zeros(30)
        disc[4] = -0.01             # only 4 sessions before: excluded
        disc[11] = -0.01
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [11])
        disc = np.zeros(30)
        disc[5] = -0.01             # exactly 5 sessions before: allowed
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [5])

    def test_left_censored_episode_does_not_fire_once_inside_the_sample(self):
        disc = np.zeros(30)
        disc[0:9] = -0.01           # episode already running at the sample start
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [])

    def test_needs_five_sessions_after(self):
        n = 30
        disc = np.zeros(n)
        disc[n - 5] = -0.01         # only 4 sessions after: excluded
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [])
        disc = np.zeros(n)
        disc[n - 6] = -0.01         # exactly 5 sessions after: allowed
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [n - 6])

    def test_edge_excluded_start_does_not_block_a_later_event(self):
        disc = np.zeros(30)
        disc[3] = -0.01             # too early, not an event ...
        disc[7] = -0.01             # ... so it cannot block this one (only 4 sessions later)
        self.assertEqual(_flagged(md.mark_events(disc, md.EVENT_THRESHOLD)), [7])


class TestFlagEvents(unittest.TestCase):
    def test_primary_cutoff_is_the_same_for_every_fund(self):
        disc = np.zeros(30)
        disc[10] = -0.003
        a = _panel(disc, "A")
        b = _panel(disc * 10, "B")
        out = md.flag_events(pd.concat([a, b]))
        self.assertEqual(_flagged(out.loc[out.ticker == "A", "event"]), [10])
        self.assertEqual(_flagged(out.loc[out.ticker == "B", "event"]), [10])

    def test_q5_threshold_is_computed_within_each_fund(self):
        dates = pd.bdate_range("2021-01-01", periods=40)
        a = pd.DataFrame({"ticker": "A", "date": dates, "discount": np.linspace(-0.001, 0.001, 40)})
        b = pd.DataFrame({"ticker": "B", "date": dates, "discount": np.linspace(-0.05, 0.05, 40)})
        out = md.flag_events(pd.concat([a, b]))
        q = out.groupby("ticker")["q5_threshold"].first()
        self.assertAlmostEqual(q["A"], a["discount"].quantile(0.05))
        self.assertAlmostEqual(q["B"], b["discount"].quantile(0.05))
        # A's discounts never reach -0.25%, so it has q5 events only; neither gets a primary
        # event here because the lowest values sit in the first 5 sessions (edge rule).
        self.assertFalse(out.loc[out.ticker == "A", "event"].any())

    def test_q5_uses_the_same_episode_spacing_and_edge_rules(self):
        disc = np.zeros(100)
        disc[10:16] = -0.0010       # bottom 6% of this fund: one episode -> one q5 event
        out = md.flag_events(_panel(disc))
        self.assertLess(out["q5_threshold"].iloc[0], 0)
        self.assertEqual(_flagged(out["event_q5"]), [10])
        self.assertFalse(out["event"].any())    # -0.10% is not a primary event

    def test_rows_are_sorted_by_date_within_fund_before_marking(self):
        disc = np.zeros(30)
        disc[12] = -0.01
        shuffled = _panel(disc).sample(frac=1, random_state=0)
        out = md.flag_events(shuffled)
        self.assertEqual(out.loc[out["event"], "date"].tolist(), [pd.bdate_range("2021-01-01", periods=30)[12]])


class TestCategoryAndWindow(unittest.TestCase):
    def test_category_mapping_matches_spec(self):
        self.assertEqual(md.category_for("TLT"), "Treasury")
        self.assertEqual(md.category_for("IGSB"), "Investment grade")
        self.assertEqual(md.category_for("SHYG"), "High yield")
        self.assertEqual(md.category_for("SUB"), "Muni")
        self.assertEqual(md.category_for("EMB"), "Emerging markets")
        self.assertEqual(set(md.CATEGORY), set(md.TICKERS))
        with self.assertRaises(KeyError):
            md.category_for("XYZ")

    def test_end_date_drops_later_prices_even_without_an_exclusion(self):
        dates = pd.to_datetime(["2014-12-31", "2015-01-02", "2026-11-18", "2026-11-19", "2026-11-25"])
        self.assertEqual(list(md.in_window(dates)), [False, True, True, False, False])
        self.assertEqual(md.END, "2026-11-18")


class _NoNetworkYfinance(types.ModuleType):
    """Stand-in for yfinance that fails the test if anything tries to use it."""
    def __getattr__(self, name):
        raise AssertionError(f"yfinance.{name} used without --refresh")


class TestOfflineByDefault(unittest.TestCase):
    """merge_data.py downloads only with an explicit --refresh (spec section 15)."""

    def _project(self, root: Path):
        dates = pd.bdate_range("2021-03-01", periods=30)
        nav = (root / "data/raw/nav"); nav.mkdir(parents=True)
        prices = (root / "data/raw/prices"); prices.mkdir(parents=True)
        pd.DataFrame({"As Of": dates.strftime("%Y-%m-%d"), "NAV per Share": 100.0}).to_csv(nav / "LQD.csv", index=False)
        pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "close": 99.9}).to_csv(prices / "LQD_close.csv", index=False)
        pd.DataFrame({"date": ["2021-03-15"], "div": [0.2]}).to_csv(prices / "LQD_dividends.csv", index=False)
        (prices / "LQD_pulled_on.txt").write_text("2021-05-01")
        return {f: f.read_bytes() for f in prices.iterdir()}

    def test_default_run_uses_only_cached_files(self):
        with tempfile.TemporaryDirectory() as d:
            before = self._project(Path(d))
            with mock.patch.dict(sys.modules, {"yfinance": _NoNetworkYfinance("yfinance")}):
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = md.main(["--root", d])
            self.assertEqual(rc, 0)
            self.assertEqual({f: f.read_bytes() for f in before}, before)   # cache untouched
            self.assertTrue((Path(d) / "data/clean/panel.csv").exists())

    def test_refresh_flag_requests_a_download(self):
        calls = []
        real = md.fetch_prices

        def record(ticker, start, cache_dir, offline):
            calls.append(offline)
            return real(ticker, start, cache_dir, True)               # never actually download
        with tempfile.TemporaryDirectory() as d:
            self._project(Path(d))
            with mock.patch.object(md, "fetch_prices", record), contextlib.redirect_stdout(io.StringIO()):
                md.main(["--root", d, "--refresh"])
                md.main(["--root", d])
                md.main(["--root", d, "--offline"])               # old flag still accepted, no-op
        self.assertEqual(calls, [False, True, True])


if __name__ == "__main__":
    unittest.main()
