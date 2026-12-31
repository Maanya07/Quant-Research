"""
v2_d_taper.py  -  version 2, test D (spec.md section 18.6): in the 2013 taper tantrum, did bond
ETF discounts close mainly through the NAV?

Builds a separate 2012-2014 panel for six funds with the version 1 rules, labels each event as
inside or outside the window 2013-05-22 to 2013-09-18, and summarizes narrowed events by period.
Writes v2_d_taper.csv, v2_d_taper_panel.csv and v2_d_taper_events.csv to data/clean/analysis/v2/
and v2_d_taper.png to figures/v2/.

Usage
  python v2_d_taper.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A
import merge_data as M
import v2_common as C

FUNDS = ["HYG", "LQD", "IGSB", "MUB", "SUB", "EMB"]
PANEL_DATES = ("2012-01-02", "2014-12-31")
TAPER_DATES = ("2013-05-22", "2013-09-18")     # Bernanke's testimony to the no-taper decision
TAPER, OUTSIDE = "taper tantrum", "outside window"
UNIT_RANGE = (0.98, 1.02)
CALM_MEDIAN_SHARE = 0.99                       # 2015-2026 calm median, docs/results.md

NAV_DIR = A.ROOT / "data/raw/nav"
PRICE_DIR = A.ROOT / "data/raw/prices_2012_2014"
SUPPLEMENTS = A.ROOT / "data/corrections/dividend_supplements_2012_2014.csv"

STATISTICS = {                                 # name in the results file -> key in A.week_bootstrap
    "mean_nav_contribution_bp": "mean_negRN_bp",
    "agg_price_share": "agg_share",
    "mean_price_contribution_bp": "mean_RP_bp",
    "median_price_share": "median_share",
    "mean_price_share": "mean_share",
}
COLUMNS = ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value",
           "n_events", "n_weeks", "n_undefined_draws", "verdict", "note"]


def load_inputs(nav_dir: Path, price_dir: Path, supplements_path: Path) -> dict[str, tuple]:
    """Each fund's (closes, NAVs, distributions), cut to the panel dates and supplemented."""
    supplements = M.load_corrections(supplements_path, "ex_date")
    inputs = {}
    for fund in FUNDS:
        nav = M.load_ishares_nav(M.find_nav_file(nav_dir, fund))
        close = _read_series(price_dir / f"{fund}_close.csv", "close")
        divs = _read_series(price_dir / f"{fund}_dividends.csv", "div")
        inputs[fund] = (close[M.in_window(close.index, *PANEL_DATES)],
                        nav[M.in_window(nav["date"], *PANEL_DATES)],
                        M.apply_dividend_supplements(divs, fund, supplements))
    return inputs


def build_panel(inputs: dict[str, tuple]) -> pd.DataFrame:
    """The merged panel with event flags. Raises if a data check of section 18.6 fails."""
    check_igsb_is_continuous(inputs)
    holidays = M.bond_market_holidays(2012, 2014)
    frames = []
    for fund, (close, nav, divs) in inputs.items():
        frame = M.merge_fund(fund, close, nav, divs, holidays)
        check_units(fund, frame)
        frame.insert(1, "category", M.category_for(fund))
        frames.append(frame)
    return M.flag_events(pd.concat(frames, ignore_index=True))


def check_igsb_is_continuous(inputs: dict[str, tuple]) -> None:
    hyg, lqd, igsb = (inputs[fund][0].dropna().index for fund in ("HYG", "LQD", "IGSB"))
    missing = hyg.intersection(lqd).difference(igsb)
    if len(missing):
        raise ValueError(f"IGSB has no close on {len(missing)} date(s) on which HYG and LQD do, "
                         f"first {missing[0].date()}")


def check_units(fund: str, frame: pd.DataFrame) -> None:
    ratio = (frame["close"] / frame["nav"]).median()
    if not UNIT_RANGE[0] <= ratio <= UNIT_RANGE[1]:
        raise ValueError(f"{fund}: median close / NAV is {ratio:.4f}, outside {UNIT_RANGE}")


def find_events(panel: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Events with a complete outcome, labelled by period, and how many lacked an outcome."""
    events, n_removed = C.drop_missing_outcomes(A.event_table(A.add_returns(panel), "event"))
    # Version 1's condition labels would call 2013 calm, so they are not carried along.
    events = events.drop(columns=["conditions", "conditions_split"])
    events["period"] = label_period(events["date"])
    return events, n_removed


def label_period(dates) -> np.ndarray:
    return np.where(M.in_window(dates, *TAPER_DATES), TAPER, OUTSIDE)


def summarize(events: pd.DataFrame, n_removed: int) -> pd.DataFrame:
    narrowed = C.narrowed(events)
    rows = (_summarize_taper(narrowed[narrowed["period"] == TAPER])
            + _summarize_period(narrowed[narrowed["period"] == OUTSIDE], OUTSIDE, "description only")
            + _count_events(events))
    rows.append({"statistic": "n_removed_missing_outcome", "group": "all events", "estimate": n_removed})
    results = pd.DataFrame(rows, columns=COLUMNS)
    results["analysis"] = "D"
    results = results.astype({"n_events": "Int64", "n_weeks": "Int64", "n_undefined_draws": "Int64"})
    return results.fillna({"role": "secondary", "verdict": "", "note": ""})


def write_outputs(panel: pd.DataFrame, events: pd.DataFrame, results: pd.DataFrame,
                  out_dir: Path, fig_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(out_dir / "v2_d_taper_panel.csv", index=False)
    events.to_csv(out_dir / "v2_d_taper_events.csv", index=False)
    results.to_csv(out_dir / "v2_d_taper.csv", index=False)
    plot_contributions(results, fig_dir / "v2_d_taper.png")


def plot_contributions(results: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.5, 4), facecolor=A.SURFACE)
    A._style(ax)
    series = [("mean_price_contribution_bp", A.C_PRICE, "ETF price", -0.12),
              ("mean_nav_contribution_bp", A.C_NAV, "NAV (sign flipped)", 0.12)]
    labels = []
    for x, period in enumerate([TAPER, OUTSIDE]):
        rows = results[results["group"] == period].set_index("statistic")
        for statistic, color, label, offset in series:
            row = rows.loc[statistic]
            ax.plot([x + offset] * 2, [row["ci_low"], row["ci_high"]], color=color, lw=2)
            ax.plot(x + offset, row["estimate"], color=color, ls="", marker="o", ms=7,
                    label=label if x == 0 else None)
            if np.isfinite(row["estimate"]):
                ax.annotate(f"{row['estimate']:.1f}", (x + offset, row["estimate"]), xytext=(7, 0),
                            textcoords="offset points", va="center", fontsize=8, color=A.INK)
        labels.append(f"{period}\n{row['n_events']} events, {row['n_weeks']} weeks")
    ax.axhline(0, color=A.INK2, lw=0.8)
    ax.set_xticks([0, 1], labels, color=A.INK, fontsize=9)
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylabel("mean contribution to narrowing over 5 sessions (bp)", color=A.INK2, fontsize=8)
    ax.legend(loc="best", fontsize=8, frameon=False, labelcolor=A.INK)
    ax.set_title("Narrowed discounts, 2012-2014 (window: 2013-05-22 to 2013-09-18)\n"
                 "lines: 95% intervals, calendar-week bootstrap", color=A.INK, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=A.SURFACE)
    plt.close(fig)


def main() -> None:
    panel = build_panel(load_inputs(NAV_DIR, PRICE_DIR, SUPPLEMENTS))
    events, n_removed = find_events(panel)
    results = summarize(events, n_removed)
    write_outputs(panel, events, results, C.OUT, C.FIG)
    print(results.drop(columns=["analysis", "n_undefined_draws"]).to_string(index=False))


def _read_series(path: Path, column: str) -> pd.Series:
    return pd.read_csv(path, parse_dates=["date"]).set_index("date")[column]


def _summarize_taper(narrowed: pd.DataFrame) -> list[dict]:
    rows = _summarize_period(narrowed, TAPER)
    nav, share, _, median, _ = rows
    # A positive mean with an interval that excludes zero has its lower end above zero.
    is_nav_positive = bool(nav["estimate"] > 0 and nav["ci_low"] > 0)
    is_nav_larger = bool(share["estimate"] < 0.5)
    verdict = C.verdict(is_nav_positive and is_nav_larger, [nav["n_weeks"]])
    nav.update(role="primary", verdict=verdict, note=_describe_part(1, is_nav_positive, nav))
    share.update(role="primary", verdict=verdict, note=_describe_part(2, is_nav_larger, share))
    if narrowed.empty:
        median["note"] = "no events"
    else:
        relation = "below" if median["estimate"] < CALM_MEDIAN_SHARE else "not below"
        median["note"] = f"{relation} {CALM_MEDIAN_SHARE}, the 2015-2026 calm median"
    return rows


def _describe_part(part: int, is_met: bool, row: dict) -> str:
    if row["n_events"] == 0:
        return f"part {part} not judged: no events"
    if part == 1 and np.isnan(row["ci_low"]):
        return "part 1 not judged: no interval"
    return f"part {part} holds" if is_met else f"part {part} does not hold"


def _summarize_period(narrowed: pd.DataFrame, period: str, note: str = "") -> list[dict]:
    """One row per entry of STATISTICS, in that order."""
    boot = A.week_bootstrap(narrowed[f"RP_{C.H}"], narrowed[f"RN_{C.H}"], narrowed[f"dg_{C.H}"],
                            narrowed[f"price_share_{C.H}"], narrowed["week"], n_boot=C.N_BOOT, seed=C.SEED)
    rows = []
    for statistic, key in STATISTICS.items():
        row = {"statistic": statistic, "group": period, "estimate": boot[key], "ci_low": np.nan,
               "ci_high": np.nan, "n_events": boot["n_events"], "n_weeks": boot["n_weeks"], "note": note}
        if boot["draws"] is not None:          # none with 0 events or 1 week
            draws = boot["draws"][key]
            row["ci_low"], row["ci_high"] = C.percentile_ci(draws)
            row["n_undefined_draws"] = boot["n_invalid"][key]
            if statistic.endswith("_bp"):
                row["p_value"] = C.bootstrap_p(draws)
        rows.append(row)
    return rows


def _count_events(events: pd.DataFrame) -> list[dict]:
    rows = []
    for period in (TAPER, OUTSIDE):
        in_period = events[events["period"] == period]
        groups = {period: in_period} | {f"{period}, {fund}": in_period[in_period["ticker"] == fund]
                                        for fund in FUNDS}
        for group, members in groups.items():
            closure = members[f"group_{C.H}"]
            subsets = {"n_events": members} | {f"n_{name.replace(' ', '_')}": members[closure == name]
                                               for name in A.GROUP_ORDER}
            rows += [{"statistic": statistic, "group": group, "estimate": len(subset),
                      "n_events": len(subset), "n_weeks": subset["week"].nunique()}
                     for statistic, subset in subsets.items()]
    return rows


if __name__ == "__main__":
    main()
