"""
v2_c_flows.py  -  version 2 test C: do authorized participants redeem shares after discounts?

Compares the 5-session change in shares outstanding after the kept discount events with the change
in the same funds' windows that touch no primary event (spec.md section 18.5).

Outputs: data/clean/analysis/v2/v2_c_flows.csv, v2_c_flows_windows.csv and figures/v2/v2_c_flows.png
Usage:   python v2_c_flows.py
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A
import merge_data as M
import v2_common as C

NAV_DIR = A.ROOT / "data/raw/nav"
SHIFTED, UNSHIFTED = "outcome_shifted_pct", "outcome_unshifted_pct"
DIFFERENCE = "diff_mean_shares_change_pct"
FUND_MIX_DIFFERENCE = "diff_mean_shares_change_fund_mix_pct"
UNSHIFTED_DIFFERENCE = "diff_mean_shares_change_unshifted_pct"
EVENT_LEVEL = "mean_shares_change_event_pct"
NONEVENT_LEVEL = "mean_shares_change_nonevent_pct"
RESULT_COLUMNS = ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value", "n_events",
                  "n_weeks", "n_undefined_draws", "verdict", "note"]
WINDOW_COLUMNS = ["ticker", "start_date", "week", "conditions", "is_event", SHIFTED, UNSHIFTED]


@dataclass
class WindowSample:
    """Estimates, bootstrap draws and sizes for one set of windows that all have an outcome."""
    point: pd.Series
    draws: pd.DataFrame
    n_event_windows: int
    n_event_weeks: int
    n_nonevent_windows: int
    n_nonevent_weeks: int


def run(panel_path: Path, nav_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The results table and the window-level data."""
    events, n_removed = C.load_kept_events(panel_path)
    panel = pd.read_csv(panel_path, parse_dates=["date"])
    shares = {t: load_shares(M.find_nav_file(nav_dir, t)) for t in events["ticker"].unique()}
    windows = build_windows(panel, events, shares)
    return summarize(windows, n_removed), windows


def load_shares(nav_path: Path) -> pd.DataFrame:
    """Every NAV-file row from 2015 to the frozen end, oldest first; shares are NaN where none is reported."""
    sheet = M._read_spreadsheetml_sheet(Path(nav_path).read_bytes(), "Historical")
    dates = pd.to_datetime(sheet["As Of"], errors="coerce", format="mixed")
    sheet, dates = sheet[M.in_window(dates)], dates[M.in_window(dates)]
    values = pd.to_numeric(sheet["Shares Outstanding"].astype(str).str.replace(",", "").str.strip(), errors="coerce")
    return pd.DataFrame({"date": dates, "shares": values}).sort_values("date").reset_index(drop=True)


def align_shares(sessions, shares: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Shares at the end of each session: from the next row reporting a value (shifted), and from the same day's row."""
    sessions = pd.DatetimeIndex(sessions)
    reported = shares.dropna()
    later = np.append(reported["shares"].to_numpy(float), np.nan)
    shifted = later[np.searchsorted(reported["date"].to_numpy(), sessions.to_numpy(), side="right")]
    unshifted = shares.set_index("date")["shares"].reindex(sessions).to_numpy(float)
    return shifted, unshifted


def build_windows(panel: pd.DataFrame, events: pd.DataFrame, shares: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One row per event or non-event window; an outcome that cannot be computed is NaN.

    `panel["event"]` holds all primary events, so windows near an event missing from `events`
    (excluded Treasury events) are in neither group.
    """
    out = []
    for ticker, kept in events.groupby("ticker"):
        fund = panel[panel["ticker"] == ticker].sort_values("date")
        dates = pd.DatetimeIndex(fund["date"])
        positions = np.arange(len(dates))
        distance = np.abs(positions[:, None] - np.flatnonzero(fund["event"])).min(axis=1)
        nonevent_starts = positions[(distance > C.H) & (positions + C.H < len(dates))]
        event_starts = dates.get_indexer(kept["date"])
        starts = np.concatenate([event_starts, nonevent_starts])
        shifted, unshifted = align_shares(dates, shares[ticker])
        out.append(pd.DataFrame({
            "ticker": ticker, "start_date": dates[starts],
            "is_event": np.arange(len(starts)) < len(event_starts),
            SHIFTED: 100 * (shifted[starts + C.H] / shifted[starts] - 1),
            UNSHIFTED: 100 * (unshifted[starts + C.H] / unshifted[starts] - 1)}))
    windows = pd.concat(out, ignore_index=True).sort_values(["ticker", "start_date"], ignore_index=True)
    windows["week"] = A.calendar_week(windows["start_date"])
    windows["conditions"] = A.market_conditions(windows["start_date"])
    return windows[WINDOW_COLUMNS]


def bootstrap_windows(windows: pd.DataFrame, outcome: str, n_boot: int = C.N_BOOT) -> WindowSample:
    """Resample calendar weeks jointly: each draw keeps every event and non-event window of the drawn weeks."""
    used = windows.dropna(subset=[outcome])
    week, weeks = pd.factorize(used["week"], sort=True)
    fund, funds = pd.factorize(used["ticker"], sort=True)
    is_event = used["is_event"].to_numpy(bool)
    counts, sums = np.zeros((2, 2, len(weeks), len(funds)))
    np.add.at(counts, (is_event.astype(int), week, fund), 1)
    np.add.at(sums, (is_event.astype(int), week, fund), used[outcome].to_numpy(float))

    G = len(weeks)
    picks = np.random.default_rng(C.SEED).integers(0, G, size=(n_boot, G))
    multiplicity = np.bincount((picks + G * np.arange(n_boot)[:, None]).ravel(),
                               minlength=n_boot * G).reshape(n_boot, G).astype(float)
    return WindowSample(
        point=compute_statistics(np.ones((1, G)), counts, sums).iloc[0],
        draws=compute_statistics(multiplicity, counts, sums),
        n_event_windows=int(is_event.sum()), n_event_weeks=used.loc[is_event, "week"].nunique(),
        n_nonevent_windows=int((~is_event).sum()), n_nonevent_weeks=used.loc[~is_event, "week"].nunique())


def compute_statistics(multiplicity: np.ndarray, counts: np.ndarray, sums: np.ndarray) -> pd.DataFrame:
    """One row per row of `multiplicity` (times each week is used); NaN where a needed group is empty."""
    n_nonevent, n_event = multiplicity @ counts[0], multiplicity @ counts[1]
    sum_nonevent, sum_event = multiplicity @ sums[0], multiplicity @ sums[1]
    with np.errstate(divide="ignore", invalid="ignore"):
        event_mean = sum_event.sum(axis=1) / n_event.sum(axis=1)
        nonevent_mean = sum_nonevent.sum(axis=1) / n_nonevent.sum(axis=1)
        # A fund without events has zero weight, so its non-event mean must not make the draw undefined.
        weighted = np.where(n_event > 0, n_event * sum_nonevent / n_nonevent, 0.0)
        matched_mean = weighted.sum(axis=1) / n_event.sum(axis=1)
    return pd.DataFrame({"event_mean": event_mean, "nonevent_mean": nonevent_mean,
                         "difference": event_mean - nonevent_mean,
                         "fund_mix_difference": event_mean - matched_mean})


def summarize(windows: pd.DataFrame, n_removed: int) -> pd.DataFrame:
    pooled = bootstrap_windows(windows, SHIFTED)
    primary = make_estimate_row(pooled, "difference", DIFFERENCE, "all", role="primary")
    is_condition_met = primary["estimate"] < 0 and primary["ci_high"] < 0
    primary["verdict"] = C.verdict(is_condition_met, [pooled.n_event_weeks, pooled.n_nonevent_weeks])
    rows = [primary,
            make_estimate_row(pooled, "event_mean", EVENT_LEVEL, "all"),
            make_estimate_row(pooled, "nonevent_mean", NONEVENT_LEVEL, "all")]
    for condition in A.COND_ORDER:
        subset = windows[windows["conditions"] == condition]
        if subset.empty:
            continue
        sample = bootstrap_windows(subset, SHIFTED)
        rows += [make_estimate_row(sample, "difference", DIFFERENCE, condition),
                 make_estimate_row(sample, "event_mean", EVENT_LEVEL, condition),
                 make_estimate_row(sample, "nonevent_mean", NONEVENT_LEVEL, condition)]
    rows += [make_estimate_row(bootstrap_windows(windows, UNSHIFTED), "difference", UNSHIFTED_DIFFERENCE, "all"),
             make_estimate_row(pooled, "fund_mix_difference", FUND_MIX_DIFFERENCE, "all"),
             make_count_row("n_events_removed_missing_outcome", "all", n_removed)]
    results = pd.DataFrame(rows + make_window_count_rows(windows), columns=RESULT_COLUMNS)
    return results.astype({"n_events": "Int64", "n_weeks": "Int64", "n_undefined_draws": "Int64"})


def make_estimate_row(sample: WindowSample, key: str, statistic: str, group: str, role: str = "secondary") -> dict:
    draws = sample.draws[key]
    has_draws = draws.notna().any()
    low, high = C.percentile_ci(draws) if has_draws else (np.nan, np.nan)
    is_difference = key in ("difference", "fund_mix_difference")
    note = f"non-event windows: {sample.n_nonevent_windows} in {sample.n_nonevent_weeks} weeks"
    if sample.n_event_weeks < C.MIN_WEEKS:
        note += f"; underpowered: fewer than {C.MIN_WEEKS} event weeks"
    return {"analysis": "C", "role": role, "statistic": statistic, "group": group, "estimate": sample.point[key],
            "ci_low": low, "ci_high": high,
            "p_value": C.bootstrap_p(draws) if is_difference and has_draws else np.nan,
            "n_events": sample.n_event_windows, "n_weeks": sample.n_event_weeks,
            "n_undefined_draws": int(draws.isna().sum()), "note": note}


def make_window_count_rows(windows: pd.DataFrame) -> list[dict]:
    rows = []
    for outcome, alignment in ((SHIFTED, "shifted"), (UNSHIFTED, "unshifted")):
        for is_event, kind in ((True, "event"), (False, "nonevent")):
            is_missing = windows.loc[windows["is_event"] == is_event, outcome].isna()
            by_fund = is_missing.groupby(windows["ticker"])
            used = (by_fund.size() - by_fund.sum()).reindex(windows["ticker"].unique(), fill_value=0)
            dropped = by_fund.sum().reindex(used.index, fill_value=0)
            for statistic, counts in ((f"n_{kind}_windows_{alignment}", used),
                                      (f"n_dropped_{kind}_windows_{alignment}", dropped)):
                rows.append(make_count_row(statistic, "all", counts.sum()))
                rows += [make_count_row(statistic, ticker, n) for ticker, n in counts.items()]
    return rows


def make_count_row(statistic: str, group: str, count: int) -> dict:
    return {"analysis": "C", "role": "secondary", "statistic": statistic, "group": group, "estimate": int(count)}


def write_outputs(results: pd.DataFrame, windows: pd.DataFrame, out_dir: Path, fig_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(out_dir / "v2_c_flows.csv", index=False)
    windows[WINDOW_COLUMNS].to_csv(out_dir / "v2_c_flows_windows.csv", index=False)
    plot_differences(results, fig_dir / "v2_c_flows.png")


def plot_differences(results: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = results[results["statistic"] == DIFFERENCE].reset_index(drop=True)
    y = np.arange(len(rows))[::-1]
    fig, ax = plt.subplots(figsize=(8, 3.6), facecolor=A.SURFACE)
    A._style(ax)
    ax.axvline(0, color=A.INK2, lw=0.8)
    ax.hlines(y, rows["ci_low"], rows["ci_high"], color=A.C_PRICE, lw=2)
    ax.plot(rows["estimate"], y, "o", color=A.C_PRICE, ms=8, mec=A.SURFACE, mew=2, zorder=3)
    names = rows["group"].replace("all", "all conditions")
    ax.set_yticks(y, [f"{name}\n{n} events, {w} wk" for name, n, w in zip(names, rows["n_events"], rows["n_weeks"])],
                  color=A.INK, fontsize=8)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(f"event minus non-event change in shares outstanding over {C.H} sessions (% of shares)",
                  color=A.INK2, fontsize=8)
    ax.set_title("Change in ETF shares after discount events vs windows without one\n"
                 "dot: difference in means; bar: 95% interval, calendar weeks resampled",
                 color=A.INK, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=A.SURFACE)
    plt.close(fig)


def main() -> None:
    results, windows = run(A.PANEL, NAV_DIR)
    write_outputs(results, windows, C.OUT, C.FIG)
    estimates = results[results["ci_low"].notna()]
    print(estimates[["statistic", "group", "estimate", "ci_low", "ci_high", "p_value", "n_events", "n_weeks",
                     "verdict", "note"]].to_string(index=False, na_rep=""))


if __name__ == "__main__":
    main()
