"""Builds the paper's five figures from the repo's committed files.

Reads data/clean/panel.csv, and price_share_robust.csv and event_outcomes.csv in
data/clean/analysis/ and v2/v2_b_rates_events.csv below it; writes only to paper/figures/. The
event-path figure imports its path and interval functions from analysis.py, and the rate-test
figure its regression from v2_b_rates.py. Figure numbers below follow the file names; the paper
prints fig2, fig3, fig4, fig5 and fig1 as Figures 1 to 5. Run from anywhere: python3 paper/make_figures.py
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PAPER = Path(__file__).resolve().parent
sys.path.insert(0, str(PAPER.parent))
from analysis import add_returns, clustered_mean, cumulative_paths, price_share_population
from v2_b_rates import fit_primary, predict_line

PANEL = PAPER.parent / "data/clean/panel.csv"
PRICE_SHARE = PAPER.parent / "data/clean/analysis/price_share_robust.csv"
EVENTS = PAPER.parent / "data/clean/analysis/event_outcomes.csv"
RATE_EVENTS = PAPER.parent / "data/clean/analysis/v2/v2_b_rates_events.csv"
FIGURES = PAPER / "figures"

plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Nimbus Roman", "TeX Gyre Termes", "Times New Roman", "STIXGeneral", "DejaVu Serif"],
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "pdf.fonttype": 42, "ps.fonttype": 42})
PRICE, NAV = "#1f5fa8", "#d9772b"
BREAK = pd.Timestamp("2021-01-11")


def plot_gap_closing():
    """Figure 1: three ways a gap closes (conceptual, no data)."""
    fig, axes = plt.subplots(1, 3, figsize=(6.4, 1.9), sharey=True)
    cases = [("Price rises", (99, 100), (100, 100), "price share = 1"),
             ("NAV falls", (99, 99), (100, 99), "price share = 0"),
             ("Both move", (99, 99.5), (100, 99.5), "price share = 0.5")]
    for ax, (title, p, n, lab) in zip(axes, cases):
        ax.plot([0, 5], p, "-o", color=PRICE, lw=1.6, ms=4, label="ETF price")
        ax.plot([0, 5], n, "-o", color=NAV, lw=1.6, ms=4, label="NAV")
        ax.set_title(title, fontsize=9.5)
        ax.set_xticks([0, 5])
        ax.set_xticklabels(["Day 0", "Day 5"])
        ax.set_xlim(-0.8, 5.8)
        ax.set_ylim(98.7, 100.3)
        ax.text(2.5, 98.8, lab, ha="center", fontsize=8.5)
    axes[0].set_ylabel("Value ($)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=8, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIGURES / "fig1_gap_closing.pdf")


def get_weekly_premium_sd():
    """Last value per week of the 10-day rolling SD of the daily premium, in percent."""
    panel = pd.read_csv(PANEL, parse_dates=["date"])
    premium = panel[panel["ticker"].isin(["TLT", "LQD"])].pivot(index="date", columns="ticker", values="discount") * 100
    rolling = premium.sort_index().rolling(10).std().loc["2020-11-01":"2021-04-04"]
    return rolling.groupby(rolling.index.to_period("W-SUN")).tail(1)


def plot_treasury_break():
    """Figure 2: weekly 10-day rolling SD of the daily premium, TLT vs LQD."""
    weekly = get_weekly_premium_sd()
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    ax.plot(weekly.index, weekly["TLT"], "-o", color="black", lw=1.5, ms=3, label="TLT (20+ year Treasury)")
    ax.plot(weekly.index, weekly["LQD"], "--s", color="#8a8a8a", lw=1.3, ms=3, label="LQD (investment-grade corporate)")
    ax.axvline(BREAK, color="black", lw=0.8, ls=":")
    ax.text(BREAK + pd.Timedelta(days=1), 0.33, "11 Jan 2021", fontsize=8)
    ax.set_ylabel("10-day SD of daily premium (%)")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_ylim(0, 0.35)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIGURES / "fig2_treasury_break.pdf")
    return weekly


def plot_contributions():
    """Figure 3: price and NAV contributions, calm vs 2022 rate stress, 95% bootstrap intervals."""
    table = pd.read_csv(PRICE_SHARE)
    table = table[table["predictor"] == "conditions"].set_index("level")
    groups = [("calm", "Calm markets"), ("rate stress", "2022 rate shock")]
    bars = [("mean_RP_bp", PRICE, "Price contribution"), ("mean_negRN_bp", NAV, "NAV contribution")]
    width = 0.34
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    for i, (level, _) in enumerate(groups):
        row = table.loc[level]
        for offset, (col, color, label) in zip((-width / 2, width / 2), bars):
            value, low, high = row[col], row[f"{col}_ci_low"], row[f"{col}_ci_high"]
            ax.bar(i + offset, value, width, color=color, label=label if i == 0 else None)
            ax.errorbar(i + offset, value, yerr=[[value - low], [high - value]], color="black", capsize=3, lw=0.8)
            ax.text(i + offset, high + 6, f"{value:+.1f}".replace("-", "\u2212"), ha="center", fontsize=8)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([f"{name}\n({table.loc[level, 'n_events']} events, {table.loc[level, 'n_weeks']} weeks)"
                        for level, name in groups])
    ax.set_ylabel("Basis points over 5 trading days")
    ax.set_ylim(-100, 175)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIGURES / "fig3_contributions.pdf")


def get_condition_paths():
    """Mean paths and week-clustered 95% intervals by market condition.

    Same method as data/clean/analysis/event_paths.csv, which groups by formation instead.
    """
    returns = add_returns(pd.read_csv(PANEL, parse_dates=["date"]))
    events = price_share_population(pd.read_csv(EVENTS, parse_dates=["date"]))
    paths = cumulative_paths(returns, events[["ticker", "date", "week", "conditions"]])
    rows = []
    for (condition, k), group in paths.groupby(["conditions", "k"]):
        for series in ("price", "nav"):
            stats = clustered_mean(group[series] * 1e4, group["week"])
            rows.append({"conditions": condition, "series": series, "k": k, "n_events": stats["n"],
                         "n_weeks": stats["n_weeks"], "mean_bp": stats["mean"],
                         "ci_low_bp": stats["ci_low"], "ci_high_bp": stats["ci_high"]})
    return pd.DataFrame(rows)


def plot_event_paths():
    """Figure 4: cumulative price and NAV paths around events, calm vs 2022 rate stress."""
    table = get_condition_paths()
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.8), sharey=True)
    for ax, (level, name) in zip(axes, [("calm", "Calm markets"), ("rate stress", "2022 rate shock")]):
        for series, color, style, label in (("price", PRICE, "-o", "ETF price"), ("nav", NAV, "--s", "NAV")):
            path = table[(table["conditions"] == level) & (table["series"] == series)].sort_values("k")
            ax.fill_between(path["k"], path["ci_low_bp"], path["ci_high_bp"], color=color, alpha=0.18, lw=0)
            ax.plot(path["k"], path["mean_bp"], style, color=color, lw=1.5, ms=3, label=label)
        ax.axhline(0, color="black", lw=0.6)
        ax.axvline(0, color="black", lw=0.8, ls=":")
        ax.set_title(f"{name} ({path['n_events'].iloc[0]} events, {path['n_weeks'].iloc[0]} weeks)", fontsize=9.5)
        ax.set_xticks(range(-5, 6))
        ax.set_xlabel("Trading days from event")
    axes[0].set_ylabel("Cumulative return from day 0 (bp)")
    axes[1].legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIGURES / "fig4_event_paths.pdf")
    return table


def plot_rate_test():
    """Figure 5: NAV contribution against the event-day yield change, with the primary fitted line."""
    events = pd.read_csv(RATE_EVENTS)
    is_shock = events["conditions"] == "rate stress"
    changes = np.linspace(events["rate_change_bp"].min(), events["rate_change_bp"].max(), 200)
    line, low, high = predict_line(fit_primary(events), changes)
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    for is_shown, color, marker, label in ((~is_shock, "#8a8a8a", "o", "Other events"),
                                           (is_shock, NAV, "^", "2022 rate shock")):
        shown = events[is_shown]
        ax.scatter(shown["rate_change_bp"], shown["nav_contribution_bp"], s=11, color=color, marker=marker, lw=0,
                   alpha=0.8, label=f"{label} ({len(shown)})")
    ax.fill_between(changes, low, high, color=PRICE, alpha=0.18, lw=0)
    ax.plot(changes, line, color=PRICE, lw=1.5, label="Fitted line, all events")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xlabel("Event-day change in the 10-year Treasury yield (bp)")
    ax.set_ylabel("NAV contribution over 5 trading days (bp)")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIGURES / "fig5_rate_test.pdf")


if __name__ == "__main__":
    plot_gap_closing()
    print(plot_treasury_break().round(3).to_string())
    plot_contributions()
    print(plot_event_paths().round(1).to_string(index=False))
    plot_rate_test()
    print(f"Wrote five figures to {FIGURES}")
