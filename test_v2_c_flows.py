"""Tests for version 2 test C, share changes after discounts (spec.md section 18.5). Run with:
    python -m unittest -v test_v2_c_flows
Uses only small synthetic panels and NAV files.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A
import merge_data as M
import v2_c_flows as F
import v2_common as C

N_SESSIONS = 30
SESSIONS = pd.bdate_range("2016-02-01", periods=60)
WEEKS = [str(d.date()) for d in pd.date_range("2016-01-04", periods=12, freq="7D")]


def make_shares(rows):
    dates, values = zip(*rows)
    return pd.DataFrame({"date": pd.to_datetime(list(dates)), "shares": np.array(values, float)})


def make_panel(event_positions, ticker="HYG", category="High yield", n=N_SESSIONS):
    log_gap = np.where(np.isin(np.arange(n), event_positions), -0.004, 0.0)
    return pd.DataFrame({"ticker": ticker, "category": category, "date": SESSIONS[:n], "close": 100.0,
                         "nav": 100.0, "div": 0.0, "discount": log_gap, "log_gap": log_gap,
                         "event": np.isin(np.arange(n), event_positions)})


def make_kept(positions, ticker="HYG"):
    return pd.DataFrame({"ticker": ticker, "date": SESSIONS[list(positions)]})


def make_growing_shares(n_rows=N_SESSIONS):
    """Row k reports 100 + k shares, so every outcome identifies the two rows it used."""
    return pd.DataFrame({"date": SESSIONS[:n_rows], "shares": 100.0 + np.arange(n_rows)})


def get_start_positions(windows, is_event):
    starts = windows.loc[windows["is_event"] == is_event, "start_date"]
    return [int(SESSIONS.get_loc(d)) for d in starts]


def make_windows(rows):
    """rows: (ticker, week, is_event, outcome)."""
    w = pd.DataFrame(rows, columns=["ticker", "week", "is_event", "outcome_shifted_pct"])
    return w.assign(start_date=pd.to_datetime(w["week"]), conditions="calm",
                    outcome_unshifted_pct=w["outcome_shifted_pct"])


def make_verdict_windows(event_outcome, n_event_weeks, n_nonevent_weeks=12):
    return make_windows([("HYG", w, True, event_outcome) for w in WEEKS[:n_event_weeks]]
                        + [("HYG", w, False, 0.0) for w in WEEKS[:n_nonevent_weeks]])


def get_row(results, **match):
    hit = np.logical_and.reduce([results[k] == v for k, v in match.items()])
    return results[hit].squeeze(axis=0)


def make_uneven_windows():
    """Two funds, uneven weeks; week 2 has only events, so some draws are undefined. LQD's only
    non-event windows sit in week 4, so its fund-mix term is undefined more often."""
    return make_windows([
        ("HYG", WEEKS[0], True, -1.3), ("HYG", WEEKS[0], False, 0.4), ("HYG", WEEKS[0], False, 0.9),
        ("HYG", WEEKS[2], True, -2.1), ("LQD", WEEKS[2], True, 0.7), ("LQD", WEEKS[2], True, -0.2),
        ("HYG", WEEKS[1], False, 1.7), ("LQD", WEEKS[3], False, -0.6), ("LQD", WEEKS[3], False, 2.2)])


def rebuild_draws(windows, n_boot):
    """Brute force: concatenate the drawn weeks' rows and recompute each statistic from them."""
    weeks = sorted(windows["week"].unique())
    picks = np.random.default_rng(C.SEED).integers(0, len(weeks), size=(n_boot, len(weeks)))
    out = []
    for pick in picks:
        rows = pd.concat([windows[windows["week"] == weeks[i]] for i in pick])
        events, others = rows[rows["is_event"]], rows[~rows["is_event"]]
        share = events["ticker"].value_counts(normalize=True)
        fund_mean = others.groupby("ticker")["outcome_shifted_pct"].mean().reindex(share.index)
        matched = (share * fund_mean).sum(skipna=False) if len(events) else np.nan
        event_mean = events["outcome_shifted_pct"].mean()
        nonevent_mean = others["outcome_shifted_pct"].mean()
        out.append((event_mean, nonevent_mean, event_mean - nonevent_mean, event_mean - matched))
    return np.array(out)


def make_nav_xml(rows):
    def make_row(cells):
        return "<ss:Row>" + "".join(f'<ss:Cell><ss:Data ss:Type="String">{c}</ss:Data></ss:Cell>'
                                    for c in cells) + "</ss:Row>"
    body = "".join(make_row(r) for r in [("As Of", "NAV per Share", "Ex-Dividends", "Shares Outstanding"), *rows])
    return (f'<?xml version="1.0"?><ss:Workbook xmlns:ss="{M.SS_NS}"><ss:Worksheet ss:Name="Historical">'
            f"<ss:Table>{body}</ss:Table></ss:Worksheet></ss:Workbook>")


def write_nav_file(folder, ticker, rows):
    path = Path(folder) / f"{ticker}.xls"
    path.write_text(make_nav_xml(rows), encoding="utf-8")
    return path


class TestLoadShares(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            cls.shares = F.load_shares(write_nav_file(folder, "HYG", [
                ("Nov 19, 2026", "80", "--", "900"), ("Nov 18, 2026", "80", "--", "800"),
                ("Jan 05, 2015", "80", "--", "--"), ("Jan 02, 2015", "80", "--", "1,500,000"),
                ("Dec 31, 2014", "80", "--", "700")]))

    def test_only_rows_from_2015_to_the_frozen_end_are_kept_in_date_order(self):
        self.assertEqual(self.shares["date"].dt.strftime("%Y-%m-%d").tolist(),
                         ["2015-01-02", "2015-01-05", "2026-11-18"])

    def test_commas_are_stripped_and_non_numeric_values_are_missing(self):
        np.testing.assert_array_equal(self.shares["shares"], [1_500_000.0, np.nan, 800.0])


class TestAlignShares(unittest.TestCase):
    # Monday 2015-10-12 is Columbus Day: a row in the NAV file but not a session.
    sessions = pd.DatetimeIndex(["2015-10-09", "2015-10-13"])

    def test_shifted_value_comes_from_the_bond_holiday_row(self):
        shares = make_shares([("2015-10-09", 1), ("2015-10-12", 2), ("2015-10-13", 3), ("2015-10-14", 4)])
        self.assertEqual(F.align_shares(self.sessions, shares)[0].tolist(), [2.0, 4.0])

    def test_shifted_value_skips_a_row_with_no_value(self):
        shares = make_shares([("2015-10-09", 1), ("2015-10-12", np.nan), ("2015-10-13", 3), ("2015-10-14", 4)])
        self.assertEqual(F.align_shares(self.sessions, shares)[0].tolist(), [3.0, 4.0])

    def test_shifted_value_is_missing_when_no_later_row_exists(self):
        shares = make_shares([("2015-10-09", 1), ("2015-10-12", 2), ("2015-10-13", 3)])
        np.testing.assert_array_equal(F.align_shares(self.sessions, shares)[0], [2.0, np.nan])

    def test_unshifted_value_is_the_same_days_row_and_is_never_filled(self):
        shares = make_shares([("2015-10-09", np.nan), ("2015-10-12", 2), ("2015-10-13", 3)])
        np.testing.assert_array_equal(F.align_shares(self.sessions, shares)[1], [np.nan, 3.0])


class TestBuildWindows(unittest.TestCase):
    def build(self, event_positions, kept_positions, n_rows=N_SESSIONS):
        return F.build_windows(make_panel(event_positions), make_kept(kept_positions),
                               {"HYG": make_growing_shares(n_rows)})

    def test_event_windows_start_on_the_kept_events(self):
        self.assertEqual(get_start_positions(self.build([12], [12]), True), [12])

    def test_nonevent_start_five_sessions_away_is_excluded_and_six_is_included(self):
        self.assertEqual(get_start_positions(self.build([12], [12]), False), [*range(0, 7), *range(18, 25)])

    def test_nonevent_windows_avoid_events_that_were_excluded_from_the_kept_set(self):
        self.assertEqual(get_start_positions(self.build([12, 22], [12]), False), [*range(0, 7)])

    def test_excluded_event_is_not_an_event_window(self):
        self.assertEqual(get_start_positions(self.build([12, 22], [12]), True), [12])

    def test_fund_without_a_kept_event_contributes_no_windows(self):
        panel = pd.concat([make_panel([12]), make_panel([12], ticker="SHY", category="Treasury")])
        windows = F.build_windows(panel, make_kept([12]), {"HYG": make_growing_shares()})
        self.assertEqual(windows["ticker"].unique().tolist(), ["HYG"])

    def test_shifted_outcome_uses_the_rows_after_both_ends(self):
        event = self.build([12], [12]).query("is_event").iloc[0]
        self.assertAlmostEqual(event["outcome_shifted_pct"], 100 * (118 / 113 - 1))

    def test_unshifted_outcome_uses_the_rows_of_both_ends(self):
        event = self.build([12], [12]).query("is_event").iloc[0]
        self.assertAlmostEqual(event["outcome_unshifted_pct"], 100 * (117 / 112 - 1))

    def test_last_window_without_a_later_row_has_no_shifted_outcome(self):
        windows = self.build([12], [12])
        dropped = windows.loc[windows["outcome_shifted_pct"].isna(), "start_date"]
        self.assertEqual(dropped.tolist(), [SESSIONS[24]])

    def test_last_window_is_kept_when_a_later_row_exists(self):
        self.assertEqual(self.build([12], [12], n_rows=31)["outcome_shifted_pct"].isna().sum(), 0)


class TestBootstrapStatistics(unittest.TestCase):
    def test_draws_equal_a_rebuild_from_the_pooled_rows(self):
        windows = make_uneven_windows()
        draws = F.bootstrap_windows(windows, "outcome_shifted_pct", n_boot=300).draws
        np.testing.assert_allclose(draws[["event_mean", "nonevent_mean", "difference", "fund_mix_difference"]],
                                   rebuild_draws(windows, 300))

    def test_fund_mix_draws_are_undefined_more_often_than_pooled_draws(self):
        draws = F.bootstrap_windows(make_uneven_windows(), "outcome_shifted_pct", n_boot=300).draws
        n_undefined = draws.isna().sum()
        self.assertTrue(0 < n_undefined["difference"] < n_undefined["fund_mix_difference"])

    def test_fund_mix_weights_each_funds_nonevent_mean_by_its_share_of_events(self):
        # Events: mean -2. Non-event means: HYG 1, LQD -2. Matched: 2/3 x 1 + 1/3 x -2 = 0.
        windows = make_windows([("HYG", WEEKS[0], True, -1), ("HYG", WEEKS[0], True, -1), ("LQD", WEEKS[0], True, -4),
                                ("HYG", WEEKS[0], False, 1), ("LQD", WEEKS[0], False, -1), ("LQD", WEEKS[0], False, -3)])
        point = F.bootstrap_windows(windows, "outcome_shifted_pct", n_boot=2).point
        self.assertAlmostEqual(point["fund_mix_difference"], -2.0)

    def test_pooled_difference_weights_every_window_equally(self):
        windows = make_windows([("HYG", WEEKS[0], True, -1), ("HYG", WEEKS[1], True, -4),
                                ("HYG", WEEKS[0], False, 1), ("HYG", WEEKS[0], False, 1), ("LQD", WEEKS[1], False, 4)])
        point = F.bootstrap_windows(windows, "outcome_shifted_pct", n_boot=2).point
        self.assertAlmostEqual(point["difference"], -4.5)

    def test_windows_without_an_outcome_are_left_out(self):
        windows = make_windows([("HYG", WEEKS[0], True, -1), ("HYG", WEEKS[1], True, np.nan),
                                ("HYG", WEEKS[0], False, 1)])
        sample = F.bootstrap_windows(windows, "outcome_shifted_pct", n_boot=2)
        self.assertEqual((sample.point["difference"], sample.n_event_windows, sample.n_event_weeks), (-2.0, 1, 1))


class TestVerdict(unittest.TestCase):
    def get_primary(self, *args):
        return get_row(F.summarize(make_verdict_windows(*args), n_removed=0), role="primary")

    def test_held_when_the_interval_lies_below_zero(self):
        self.assertEqual(self.get_primary(-1.0, 12)["verdict"], "held")

    def test_failed_when_the_difference_is_positive(self):
        self.assertEqual(self.get_primary(1.0, 12)["verdict"], "failed")

    def test_failed_when_a_negative_difference_has_an_interval_ending_at_zero(self):
        # One week carries the whole effect; about a third of draws miss it and give exactly zero.
        windows = make_verdict_windows(0.0, 12)
        windows.loc[0, "outcome_shifted_pct"] = -1.0
        primary = get_row(F.summarize(windows, n_removed=0), role="primary")
        self.assertEqual((primary["estimate"] < 0, primary["ci_high"], primary["verdict"]), (True, 0.0, "failed"))

    def test_underpowered_with_nine_event_weeks(self):
        self.assertEqual(self.get_primary(-1.0, 9)["verdict"], "underpowered")

    def test_underpowered_with_nine_nonevent_weeks(self):
        self.assertEqual(self.get_primary(-1.0, 12, 9)["verdict"], "underpowered")


class TestSummarize(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        calm = make_verdict_windows(-1.0, 12)
        stress = make_verdict_windows(-3.0, 4).assign(conditions="rate stress")
        cls.results = F.summarize(pd.concat([calm, stress], ignore_index=True), n_removed=2)

    def test_columns_match_the_shared_layout(self):
        self.assertEqual(list(self.results.columns), [
            "analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value", "n_events",
            "n_weeks", "n_undefined_draws", "verdict", "note"])

    def test_only_the_pooled_shifted_difference_is_primary(self):
        primary = self.results[self.results["role"] == "primary"]
        self.assertEqual(primary[["statistic", "group"]].values.tolist(), [[F.DIFFERENCE, "all"]])

    def test_condition_difference_uses_only_that_conditions_windows(self):
        self.assertAlmostEqual(get_row(self.results, statistic=F.DIFFERENCE, group="rate stress")["estimate"], -3.0)

    def test_condition_with_fewer_than_ten_event_weeks_is_noted(self):
        note = get_row(self.results, statistic=F.DIFFERENCE, group="rate stress")["note"]
        self.assertIn("underpowered: fewer than 10 event weeks", note)

    def test_condition_with_enough_event_weeks_is_not_noted(self):
        self.assertNotIn("underpowered", get_row(self.results, statistic=F.DIFFERENCE, group="calm")["note"])

    def test_removed_events_are_reported(self):
        self.assertEqual(get_row(self.results, statistic="n_events_removed_missing_outcome")["estimate"], 2)

    def test_dropped_windows_are_counted_by_fund(self):
        windows = make_verdict_windows(-1.0, 12)
        windows.loc[0, "outcome_shifted_pct"] = np.nan
        results = F.summarize(windows, n_removed=0)
        counts = [get_row(results, statistic=s, group="HYG")["estimate"]
                  for s in ("n_event_windows_shifted", "n_dropped_event_windows_shifted",
                            "n_dropped_event_windows_unshifted")]
        self.assertEqual(counts, [11, 1, 0])


class TestRun(unittest.TestCase):
    """End to end from files. The event at 30 has shares but no gap at 35, so no 5-day outcome."""

    @classmethod
    def setUpClass(cls):
        panel = make_panel([12, 30], n=60)
        panel.loc[35, "log_gap"] = np.nan
        rows = [(d.strftime("%b %d, %Y"), "80", "--", str(100 + k)) for k, d in enumerate(SESSIONS)]
        with tempfile.TemporaryDirectory() as folder:
            panel.to_csv(Path(folder) / "panel.csv", index=False)
            write_nav_file(folder, "HYG", [*rows[::-1], ("Dec 31, 2014", "80", "--", "1")])
            cls.results, cls.windows = F.run(Path(folder) / "panel.csv", Path(folder))

    def test_event_with_a_missing_outcome_is_not_an_event_window(self):
        self.assertEqual(get_start_positions(self.windows, True), [12])

    def test_event_with_a_missing_outcome_still_blocks_nonevent_windows(self):
        self.assertEqual(get_start_positions(self.windows, False),
                         [*range(0, 7), *range(18, 25), *range(36, 55)])

    def test_event_with_a_missing_outcome_is_counted_as_removed(self):
        self.assertEqual(get_row(self.results, statistic="n_events_removed_missing_outcome")["estimate"], 1)

    def test_conditions_and_week_come_from_the_start_day(self):
        event = self.windows.query("is_event").iloc[0]
        self.assertEqual((event["week"], event["conditions"]),
                         (A.calendar_week([SESSIONS[12]])[0], "calm"))


class TestWriteOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        windows = make_verdict_windows(-1.0, 12)
        results = F.summarize(windows, n_removed=0)
        with tempfile.TemporaryDirectory() as folder:
            out, fig = Path(folder) / "new/out", Path(folder) / "new/fig"
            F.write_outputs(results, windows, out, fig)
            cls.results = pd.read_csv(out / "v2_c_flows.csv")
            cls.windows = pd.read_csv(out / "v2_c_flows_windows.csv")
            cls.png_header = (fig / "v2_c_flows.png").read_bytes()[:8]
        cls.expected_estimate = get_row(results, role="primary")["estimate"]

    def test_results_file_round_trips_the_primary_estimate(self):
        self.assertAlmostEqual(get_row(self.results, role="primary")["estimate"], self.expected_estimate)

    def test_window_file_has_one_row_per_window_with_the_named_columns(self):
        self.assertEqual((len(self.windows), list(self.windows.columns)),
                         (24, ["ticker", "start_date", "week", "conditions", "is_event",
                               "outcome_shifted_pct", "outcome_unshifted_pct"]))

    def test_figure_is_a_png(self):
        self.assertEqual(self.png_header, b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
