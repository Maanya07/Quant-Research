#!/usr/bin/env python3
"""Draw the deck's new charts from repo data at the final-results tag.

Reads presentation/build/numbers.json (written by presentation/build/collect_numbers.py) and,
for the Treasury chart, data/clean/panel.csv via `git show final-results:...`.
Writes PNGs into presentation/figures/ only. Every figure is drawn at the size it has on the
slide (build_deck.js places each PNG at its native size, 220 pixels per inch), so a 24pt
label here is 24pt on the projector. No chart text is smaller than 24pt.

    python3 presentation/build/collect_numbers.py
    python3 presentation/figures/make_figures.py
"""
import io
import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = Path(__file__).resolve().parent
PRES = HERE.parent
REPO = PRES.parent
NUM = json.loads((PRES / "build" / "numbers.json").read_text(encoding="utf-8"))
V = NUM["values"]

# Same colors as the repo's figures (analysis.py: C_PRICE, C_NAV, INK, INK2, GRID)
PRICE, NAV = "#257DE0", "#F47230"
PRICE_PALE, NAV_PALE = "#C3DBF6", "#FCD3BE"
INK, INK2, GRID, MUTED = "#191919", "#666666", "#E6E6E6", "#8C8C8C"
DPI = 220
FS = 24          # smallest text anywhere on a chart (pt, at slide size): readable from the back of a room
FS_L = 26        # panel titles and the key labels

plt.rcParams.update({
    "font.family": "Arial", "font.size": FS, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": FS, "ytick.labelsize": FS,
    "axes.titlesize": FS_L, "axes.titleweight": "bold", "axes.titlecolor": INK,
    "savefig.facecolor": "white", "figure.facecolor": "white",
})


def raw(key):
    return V[key]["raw"]


def disp(key):
    return V[key]["display"]


def minus(s):
    return str(s).replace("-", "−")


def clean(ax, left=False, bottom=True):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)
    ax.tick_params(length=0)


def margins(fig, w, h, left, right, top, bottom, **kw):
    """Subplot margins in inches, so layouts do not depend on the figure size."""
    fig.subplots_adjust(left=left / w, right=1 - right / w, top=1 - top / h, bottom=bottom / h, **kw)


def save(fig, name):
    out = HERE / name
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    print("wrote", out.relative_to(REPO))


# -------------------------------------------------------------------------------------
# Methods slide: the ways a $1 discount can close (Maanya's $99 / $100 example)
# -------------------------------------------------------------------------------------
def fig_two_paths():
    p0, n0, both = raw("ex_price"), raw("ex_nav"), raw("ex_both")
    cases = [
        ("Price rises", (p0, n0), (n0, n0), "Price share = 1"),
        ("NAV falls", (p0, n0), (p0, p0), "Price share = 0"),
        ("Both move", (p0, n0), (both, both), "Price share = 0.5"),
    ]
    w, h = 11.93, 2.95
    fig, axes = plt.subplots(1, 3, figsize=(w, h), sharey=True)
    margins(fig, w, h, left=0.05, right=0.05, top=0.55, bottom=0.95, wspace=0.08)
    for i, (ax, (title, start, end, share)) in enumerate(zip(axes, cases)):
        clean(ax)
        D5 = 1.25  # x position of day 5
        ax.set_ylim(98.42, 100.58)
        ax.set_xlim(-0.92, 3.42)
        ax.set_yticks([])
        ax.set_xticks([0, D5], ["Day 0", "Day 5"])
        ax.tick_params(axis="x", pad=6)
        ax.set_title(title, loc="left", pad=10)
        ax.plot([0, D5], [start[1], end[1]], color=NAV, lw=5, marker="o", ms=13, zorder=3, solid_capstyle="round")
        ax.plot([0, D5], [start[0], end[0]], color=PRICE, lw=5, marker="o", ms=13, zorder=4, solid_capstyle="round")
        # the starting gap
        ax.annotate("", xy=(-0.12, start[0]), xytext=(-0.12, start[1]),
                    arrowprops=dict(arrowstyle="<->", color=INK2, lw=2, shrinkA=0, shrinkB=0))
        ax.text(-0.22, (start[0] + start[1]) / 2, "$1\ngap", ha="right", va="center", fontsize=FS, color=INK2,
                linespacing=1.0)
        # end values
        if abs(end[0] - end[1]) < 1e-9:
            ax.text(D5 + 0.1, end[0], f"both ${end[0]:.2f}".replace(".00", ""), ha="left", va="center", fontsize=FS, color=INK)
        if i == 0:  # name the two lines once
            ax.text(0.3, start[1] + 0.1, "NAV $100", ha="center", va="bottom", fontsize=FS, color=INK)
            ax.text(0.0, start[0] - 0.1, "ETF price $99", ha="left", va="top", fontsize=FS, color=INK)
        ax.text(0.0, -0.36, share, transform=ax.transAxes, ha="left", va="top", fontsize=FS_L,
                fontweight="bold", color=INK)
    save(fig, "fig_two_paths.png")


# -------------------------------------------------------------------------------------
# Results slide: price and NAV contributions, calm vs 2022 rate stress, with 95% intervals
# -------------------------------------------------------------------------------------
def fig_contributions():
    groups = [
        ("calm", f"Calm markets\n{disp('calm_n')} events, {disp('calm_weeks')} weeks",
         [("price", "price rose"), ("nav", "\nNAV barely moved")]),
        ("rate", f"2022 rate shock\n{disp('rate_n')} events, {disp('rate_weeks')} weeks",
         [("price", "price also fell"), ("nav", "NAV fell")]),
    ]
    w, h = 11.93, 4.05
    fig, ax = plt.subplots(figsize=(w, h))
    margins(fig, w, h, left=0.95, right=0.05, top=0.55, bottom=0.88)
    clean(ax, left=False, bottom=False)
    ax.axhline(0, color=INK2, lw=1.6, zorder=2)
    ax.grid(axis="y", color=GRID, lw=1.2)
    ax.set_axisbelow(True)
    width, off = 0.34, 0.29
    for gi, (g, glabel, bars) in enumerate(groups):
        for bi, (side, words) in enumerate(bars):
            x = gi + (-off if bi == 0 else off)
            val = raw(f"{g}_{side}_bp")
            lo, hi = raw(f"{g}_{side}_ci")
            sig = lo > 0 or hi < 0
            hue = PRICE if side == "price" else NAV
            pale = PRICE_PALE if side == "price" else NAV_PALE
            ax.bar(x, val, width=width, color=hue if sig else pale, edgecolor=hue, lw=3, zorder=3)
            ax.plot([x, x], [lo, hi], color=INK, lw=2.4, zorder=4)
            for yy in (lo, hi):
                ax.plot([x - 0.055, x + 0.055], [yy, yy], color=INK, lw=2.4, zorder=4)
            label = f"{disp(f'{g}_{side}_bp')} {words}".replace(" \n", "\n")
            if val >= 0:
                ax.text(x, hi + 8, label, ha="center", va="bottom", fontsize=FS, color=INK, linespacing=1.05)
            else:  # beside the whisker's lower end, clear of the legend
                ax.text(x + 0.07, lo - 4, label, ha="left", va="top", fontsize=FS, color=INK)
        ax.text(gi, -0.05, glabel, transform=ax.get_xaxis_transform(), ha="center", va="top",
                fontsize=FS, color=INK, linespacing=1.1)
    ax.set_xlim(-0.62, 1.62)
    ax.set_ylim(-150, 205)
    ax.set_xticks([])
    ticks = [-100, -50, 0, 50, 100, 150]
    ax.set_yticks(ticks, [minus(t) for t in ticks])
    fig.text(0.0, 1 - 0.06 / h, "Contribution to closing the gap, basis points (1 bp = 0.01%)",
             ha="left", va="top", fontsize=FS, color=INK2)
    handles = [Patch(facecolor=PRICE, edgecolor=PRICE, lw=3), Patch(facecolor=PRICE_PALE, edgecolor=PRICE, lw=3)]
    ax.legend(handles, ["Solid: 95% interval excludes zero", "Pale: 95% interval includes zero"], loc="lower left",
              bbox_to_anchor=(-0.005, 0.0), ncol=1, frameon=False, fontsize=FS, handlelength=1.1,
              labelcolor=INK, borderaxespad=0.1, labelspacing=0.3)
    save(fig, "fig_calm_vs_rate_contributions.png")


# -------------------------------------------------------------------------------------
# Results slide 2: price share under three summaries, calm vs 2022 rate stress (dot plot)
# -------------------------------------------------------------------------------------
def fig_three_summaries():
    rows = [("median", "Median"), ("agg", "Aggregate"), ("mean", "Mean\n(secondary)")]
    w, h = 7.3, 3.55
    fig, ax = plt.subplots(figsize=(w, h))
    margins(fig, w, h, left=2.05, right=0.04, top=0.92, bottom=0.9)
    clean(ax, left=False, bottom=True)
    ax.spines["bottom"].set_color(GRID)
    for xv in (0, 1):
        ax.axvline(xv, color=MUTED, lw=1.4, ls=(0, (2, 3)), zorder=1)
    # calm labels sit right of the interval, 2022 labels left of it, so they never collide
    series = [("calm", INK, "o", 0.19, "right"), ("rate", MUTED, "D", -0.19, "left")]
    for ri, (key, label) in enumerate(rows):
        y = len(rows) - 1 - ri
        for g, color, marker, dy, side in series:
            est = raw(f"{g}_{key}")
            lo, hi = raw(f"{g}_{key}_ci")
            ax.plot([lo, hi], [y + dy, y + dy], color=color, lw=4, solid_capstyle="round", zorder=2)
            ax.plot(est, y + dy, marker=marker, color=color, ms=15, mec="white", mew=2.2, zorder=3)
            if side == "right":
                ax.text(hi + 0.1, y + dy, disp(f"{g}_{key}"), ha="left", va="center", fontsize=FS, color=INK, zorder=5)
            else:
                ax.text(lo - 0.1, y + dy, disp(f"{g}_{key}"), ha="right", va="center", fontsize=FS, color=INK, zorder=5)
    ax.set_yticks([2, 1, 0], [r[1] for r in rows], fontsize=FS, color=INK, linespacing=1.0)
    ax.set_ylim(-0.42, 2.42)
    ax.set_xlim(-4.6, 2.5)
    ticks = [-3, -2, -1, 0, 1, 2]
    ax.set_xticks(ticks, [minus(t) for t in ticks])
    # chart title, top left (same style as the other charts); the scale is explained under the axis
    fig.text(0.0, 1 - 0.04 / h, "Price share, with 95% intervals", ha="left", va="top", fontsize=FS, color=INK2)
    ax.set_xlabel("1 = all price, 0 = all NAV", fontsize=FS, color=INK2, labelpad=6)
    # direct series labels above the top row
    ax.text(0.25, 2.5, "2022 rate shock", ha="right", va="bottom", fontsize=FS, color=MUTED, fontweight="bold")
    ax.text(0.72, 2.5, "Calm", ha="left", va="bottom", fontsize=FS, color=INK, fontweight="bold")
    save(fig, "fig_three_summaries.png")


# -------------------------------------------------------------------------------------
# Data-quality slide: TLT vs LQD weekly premium volatility, Nov 2020 to Mar 2021
# -------------------------------------------------------------------------------------
def weekly_volatility():
    panel = pd.read_csv(io.BytesIO(subprocess.run(
        ["git", "-C", str(REPO), "show", "final-results:data/clean/panel.csv"],
        check=True, capture_output=True).stdout), parse_dates=["date"])
    out = {}
    for t in ("TLT", "LQD"):
        s = panel[panel.ticker == t].sort_values("date").set_index("date")["discount"] * 100
        roll = s.rolling(10).std()              # 10-session SD of the daily premium, in %
        out[t] = roll.resample("W-SUN").last()  # last reading of each week (week ending Sunday)
    df = pd.DataFrame(out).loc["2020-11-01":"2021-03-28"]
    return df


def fig_tlt_lqd():
    df = weekly_volatility()
    # Cross-check against docs/data_checks.md section 1, Evidence 2 (weeks named by week end)
    checks = {("TLT", "2021-01-17"): 0.133, ("TLT", "2021-01-24"): 0.054, ("TLT", "2021-01-31"): 0.035,
              ("LQD", "2021-03-07"): 0.202}
    for (t, d), v in checks.items():
        got = round(float(df.loc[d, t]), 3)
        assert got == v, (t, d, got, v)
    df.round(4).to_csv(HERE / "fig_tlt_lqd_volatility_data.csv", index_label="week_ending")
    w, h = 7.4, 3.5
    fig, ax = plt.subplots(figsize=(w, h))
    margins(fig, w, h, left=0.62, right=1.78, top=0.55, bottom=0.48)
    clean(ax, left=False, bottom=True)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=1.2)
    ax.set_axisbelow(True)
    brk = pd.Timestamp("2021-01-11")
    ax.axvline(brk, color=INK2, lw=2, ls=(0, (3, 3)), zorder=1)
    ax.text(brk + pd.Timedelta(days=2), 0.345, "11 Jan 2021", ha="left", va="top", fontsize=FS, color=INK2)
    ax.plot(df.index, df["LQD"], color=MUTED, lw=4, ls=(0, (4, 2.5)), zorder=2)
    ax.plot(df.index, df["TLT"], color=INK, lw=4.5, marker="o", ms=7.5, zorder=3)
    last = df.index[-1]
    ax.text(last + pd.Timedelta(days=6), 0.165, "LQD\ncorporate", ha="left", va="center",
            fontsize=FS, color=MUTED, fontweight="bold", linespacing=1.0)
    ax.text(last + pd.Timedelta(days=6), 0.045, "TLT\nTreasury", ha="left", va="center",
            fontsize=FS, color=INK, fontweight="bold", linespacing=1.0)
    ax.set_ylim(0, 0.35)
    ax.set_yticks([0.1, 0.2, 0.3], ["0.1", "0.2", "0.3"])
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlim(pd.Timestamp("2020-10-27"), pd.Timestamp("2021-03-31"))
    fig.text(0.0, 1 - 0.05 / h, "Day-to-day swing in the gap, % (10-day SD)", ha="left", va="top",
             fontsize=FS, color=INK2)
    save(fig, "fig_tlt_lqd_volatility.png")
    return df


# -------------------------------------------------------------------------------------
# Backup: price and NAV paths around events, sudden vs slow buildup (event_paths.csv)
# -------------------------------------------------------------------------------------
def fig_formation_paths():
    ep = pd.read_csv(io.BytesIO(subprocess.run(
        ["git", "-C", str(REPO), "show", "final-results:data/clean/analysis/event_paths.csv"],
        check=True, capture_output=True).stdout))
    w, h = 11.93, 4.3
    fig, axes = plt.subplots(1, 2, figsize=(w, h), sharey=True)
    margins(fig, w, h, left=0.95, right=1.75, top=1.45, bottom=0.82, wspace=0.5)
    for ax, (form, key, title) in zip(axes, [("sudden", "sudden", "Sudden"), ("slow buildup", "slow", "Slow buildup")]):
        clean(ax, left=False, bottom=True)
        ax.spines["bottom"].set_color(GRID)
        ax.grid(axis="y", color=GRID, lw=1.2)
        ax.set_axisbelow(True)
        ax.axhline(0, color=INK2, lw=1.4)
        ax.axvline(0, color=MUTED, lw=1.4, ls=(0, (2, 3)))
        for series, color, name in (("nav", NAV, "NAV"), ("price", PRICE, "Price")):
            s = ep[(ep.formation == form) & (ep.series == series)].sort_values("k")
            ax.fill_between(s.k, s.ci_low_bp, s.ci_high_bp, color=color, alpha=0.15, lw=0)
            ax.plot(s.k, s.mean_bp, color=color, lw=4, marker="o", ms=7)
            ax.text(5.45, s.mean_bp.iloc[-1], f"{name} {disp(f'path_{key}_{series}_k5')}", ha="left",
                    va="center", fontsize=FS, color=INK)
        ax.set_title(f"{title}\n{disp(f'path_{key}_n')} events, {disp(f'path_{key}_weeks')} weeks", loc="left", pad=10,
                     fontsize=FS, linespacing=1.1)
        ax.set_xticks([-5, 0, 5], ["−5", "0", "+5"])
        ax.set_xlabel("Trading days from the event", fontsize=FS, color=INK2)
        ax.set_xlim(-5.4, 5.3)
    axes[0].set_ylim(-110, 170)
    axes[0].set_yticks([-100, 0, 100], ["−100", "0", "100"])
    fig.text(0.0, 1 - 0.05 / h, "Cumulative return from day 0, bp (bands: 95% intervals)", ha="left", va="top",
             fontsize=FS, color=INK2)
    save(fig, "fig_formation_paths.png")


if __name__ == "__main__":
    fig_two_paths()
    fig_contributions()
    fig_three_summaries()
    fig_tlt_lqd()
    fig_formation_paths()
