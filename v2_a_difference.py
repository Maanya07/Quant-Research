"""
v2_a_difference.py  -  version 2 test A (spec.md section 18.3).

Tests whether the mean NAV contribution of narrowed events is larger in the 2022 rate stress than
in calm markets, resampling calendar weeks within each group. Secondary: the same difference for
the price contribution, the median price share and the aggregate price share, and each group's level.

Writes data/clean/analysis/v2/v2_a_difference.csv and figures/v2/v2_a_difference.png.

Usage
  python v2_a_difference.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A
import v2_common as C

NAME = "v2_a_difference"
CALM, STRESS = "calm", "rate stress"
DIFFERENCE = f"{STRESS} minus {CALM}"
PRIMARY = "mean_nav_contribution_bp"
STATISTICS = {PRIMARY: "mean_negRN_bp",        # name here: name in analysis.week_bootstrap
              "mean_price_contribution_bp": "mean_RP_bp",
              "median_price_share": "median_share",
              "aggregate_price_share": "agg_share"}
COLUMNS = ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value",
           "n_events", "n_weeks", "n_undefined_draws", "verdict", "note"]


def run(events: pd.DataFrame, n_missing: int) -> pd.DataFrame:
    """Results table for kept events, after `n_missing` events without an outcome were removed."""
    groups = bootstrap_groups(C.narrowed(events))
    calm, stress = groups[CALM], groups[STRESS]
    counts = "; ".join(f"{name}: {g['n_events']} events, {g['n_weeks']} weeks" for name, g in groups.items())
    rows = []
    for statistic, key in STATISTICS.items():
        summary = summarize_draws(get_draws(stress, key) - get_draws(calm, key))
        is_primary = statistic == PRIMARY
        rows.append({"role": "primary" if is_primary else "secondary", "statistic": statistic,
                     "group": DIFFERENCE, "estimate": stress[key] - calm[key], **summary,
                     "n_events": calm["n_events"] + stress["n_events"],
                     "n_weeks": calm["n_weeks"] + stress["n_weeks"],
                     "verdict": (C.verdict(summary["ci_low"] > 0, [calm["n_weeks"], stress["n_weeks"]])
                                 if is_primary else ""),
                     "note": counts + (f"; {C.format_p(0)}" if summary["p_value"] == 0 else "")})
    for name, group in groups.items():
        for statistic, key in STATISTICS.items():
            rows.append({"role": "secondary", "statistic": statistic, "group": name, "estimate": group[key],
                         **summarize_draws(get_draws(group, key)), "p_value": np.nan,
                         "n_events": group["n_events"], "n_weeks": group["n_weeks"], "verdict": "",
                         "note": "level; no p-value"})
    rows.append({"role": "secondary", "statistic": "n_events_missing_outcome_removed",
                 "group": "all kept events", "estimate": n_missing, "verdict": "", "note": "count"})
    return pd.DataFrame(rows).assign(analysis="A")[COLUMNS]


def bootstrap_groups(narrowed: pd.DataFrame) -> dict[str, dict]:
    """NOTE: one generator serves both groups, calm first. An integer seed would restart the stream
    and give both groups the same draws, which section 18.3 rules out."""
    rng = np.random.default_rng(C.SEED)
    groups = {}
    for name in (CALM, STRESS):
        x = narrowed[narrowed["conditions"] == name]
        groups[name] = A.week_bootstrap(x[f"RP_{C.H}"], x[f"RN_{C.H}"], x[f"dg_{C.H}"],
                                        x[f"price_share_{C.H}"], x["week"], n_boot=C.N_BOOT, seed=rng)
    return groups


def get_draws(group: dict, key: str) -> np.ndarray:
    # week_bootstrap makes no draws for fewer than 2 weeks, so every draw is undefined.
    return np.full(C.N_BOOT, np.nan) if group["draws"] is None else group["draws"][key]


def summarize_draws(draws: np.ndarray) -> dict:
    is_defined = np.isfinite(draws)
    if is_defined.any():
        (low, high), p = C.percentile_ci(draws), C.bootstrap_p(draws)
    else:
        low = high = p = np.nan
    return {"ci_low": low, "ci_high": high, "p_value": p, "n_undefined_draws": int((~is_defined).sum())}


def write_outputs(results: pd.DataFrame, out_dir: Path, fig_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(out_dir / f"{NAME}.csv", index=False)
    plot_difference(results, fig_dir / f"{NAME}.png")


def plot_difference(results: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = results[results["statistic"] == PRIMARY].set_index("group").loc[[CALM, STRESS, DIFFERENCE]]
    colors = [A.C_NAV, A.C_NAV, A.INK]
    y = [2, 1, 0]
    fig, ax = plt.subplots(figsize=(8, 3.2), facecolor=A.SURFACE)
    A._style(ax)
    for yi, color, (_, r) in zip(y, colors, rows.iterrows()):
        ax.plot([r["ci_low"], r["ci_high"]], [yi, yi], color=color, lw=2, solid_capstyle="round")
        ax.plot(r["estimate"], yi, "o", color=color, ms=8, mec=A.SURFACE, mew=2, zorder=3)
        ax.annotate(f"{r['estimate']:.0f}bp [{r['ci_low']:.0f}, {r['ci_high']:.0f}]", (r["estimate"], yi),
                    xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8, color=A.INK)
    labels = [f"{name.capitalize()}\nn={r['n_events']:.0f}, {r['n_weeks']:.0f} wk" for name, r in rows.iterrows()]
    ax.set_yticks(y, labels, color=A.INK, fontsize=8)
    ax.set_ylim(-0.5, 2.6)
    ax.axvline(0, color=A.INK2, lw=0.8)
    ax.axhline(0.5, color=A.INK2, lw=0.6, ls=":")
    ax.set_xlabel("mean NAV contribution to gap narrowing over 5 sessions (log-return bp)", color=A.INK2, fontsize=8)
    fig.suptitle("NAV contribution, narrowed events: calm markets, 2022 rate stress and their difference\n"
                 "Bars: 95% percentile intervals, calendar weeks resampled within each group",
                 color=A.INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=A.SURFACE)
    plt.close(fig)


def main() -> None:
    results = run(*C.load_kept_events())
    write_outputs(results, C.OUT, C.FIG)
    print(results.drop(columns=["analysis", "note"]).to_string(index=False, float_format="{:.4f}".format))
    print(results["note"].iat[0])


if __name__ == "__main__":
    main()
