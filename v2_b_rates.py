"""
v2_b_rates.py  -  test B: do NAVs fall more after bigger rate jumps? (spec.md section 18.4)

Regresses the 5-session NAV contribution (-RN, bp) of the kept events, narrowed or not, on the event-day
change in the 10-year Treasury yield (bp). Standard errors are clustered by calendar week (CR1, t with
G-1 degrees of freedom).

Outputs
  data/clean/analysis/v2/v2_b_rates.csv         one row per statistic
  data/clean/analysis/v2/v2_b_rates_events.csv  the event-level regression data
  figures/v2/v2_b_rates.png                     scatter with the primary fitted line

Usage
  python v2_b_rates.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import analysis as A
import v2_common as C

YIELDS = A.ROOT / "data/raw/fred/DGS10.csv"
SLOPE = "slope_nav_contribution_bp_per_bp_yield"
SLOPE_DIFFERENCE = "slope_difference_nav_contribution_bp_per_bp_yield"
INTERCEPT = "intercept_nav_contribution_bp"
INDICATOR = "rate_stress_indicator_nav_contribution_bp"
CLASS_EFFECT = "asset_class_effect_nav_contribution_bp"
ALL_EVENTS = "all events"
RESULT_COLUMNS = ["analysis", "role", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value",
                  "n_events", "n_weeks", "n_undefined_draws", "verdict", "note"]
EVENT_COLUMNS = ["ticker", "date", "week", "conditions", "category", "rate_change_bp", "nav_contribution_bp"]


def main() -> None:
    data, counts = load_regression_data()
    results = run_regressions(data, counts)
    write_outputs(data, results, C.OUT, C.FIG)
    shown = ["analysis", "statistic", "group", "estimate", "ci_low", "ci_high", "p_value", "n_events", "n_weeks",
             "verdict"]
    print(results[shown].to_string(index=False, float_format="{:.4f}".format, na_rep=""))


def load_regression_data(panel_path=A.PANEL, yields_path=YIELDS) -> tuple[pd.DataFrame, dict[str, int]]:
    """The events used in the regressions, and how many were kept, removed and dropped on the way."""
    events, n_missing = C.load_kept_events(panel_path)
    yields = pd.read_csv(yields_path, parse_dates=["observation_date"])
    data, n_dropped = build_regression_data(events, yields)
    return data, {"events_kept": len(events),
                  "events_removed_missing_outcome": n_missing,
                  "events_dropped_no_yield": n_dropped,
                  "events_used": len(data),
                  "rate_changes_spanning_multiple_weekdays": int((data["n_weekdays_spanned"] > 1).sum())}


def build_regression_data(events: pd.DataFrame, yields: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Events joined to their event-day rate change, and how many had no yield on their own day."""
    data = events.merge(calculate_rate_changes(yields), on="date", how="inner", validate="many_to_one")
    data["nav_contribution_bp"] = -data[f"RN_{C.H}"] * 1e4
    return data, len(events) - len(data)


def calculate_rate_changes(yields: pd.DataFrame) -> pd.DataFrame:
    """Change from the latest earlier day that has a value, for every day that has one itself."""
    observed = yields.dropna(subset=["DGS10"]).sort_values("observation_date")
    days = observed["observation_date"].to_numpy().astype("datetime64[D]")
    return pd.DataFrame({"date": observed["observation_date"].to_numpy()[1:],
                         "rate_change_bp": 100 * np.diff(observed["DGS10"].to_numpy()),
                         "n_weekdays_spanned": np.busday_count(days[:-1], days[1:])})


def run_regressions(data: pd.DataFrame, counts: dict[str, int]) -> pd.DataFrame:
    """The primary regression, both secondary regressions and the counts, one row per statistic."""
    rows = [*report_primary(data), *report_class_effects(data), *report_rate_stress(data)]
    rows += [{"analysis": "counts", "role": "secondary", "statistic": name, "group": ALL_EVENTS, "estimate": count,
              "verdict": "", "note": ""} for name, count in counts.items()]
    return pd.DataFrame(rows, columns=RESULT_COLUMNS).astype({"n_events": "Int64", "n_weeks": "Int64"})


def fit_primary(data: pd.DataFrame) -> A.Fit:
    X = np.column_stack([np.ones(len(data)), data["rate_change_bp"]])
    return A.fit_clustered(data["nav_contribution_bp"], X, [INTERCEPT, SLOPE], data["week"])


def report_primary(data: pd.DataFrame) -> list[dict]:
    fit = fit_primary(data)
    slope = describe_combination(fit, [0, 1], data, analysis="primary", role="primary", statistic=SLOPE)
    is_held = slope["estimate"] > 0 and slope["ci_low"] > 0
    slope["verdict"] = C.verdict(is_held, [slope["n_weeks"]])
    return [slope, describe_combination(fit, [1, 0], data, analysis="primary", statistic=INTERCEPT)]


def report_class_effects(data: pd.DataFrame) -> list[dict]:
    effects, names, dropped = A.dummies(data, ["category"])
    X = np.column_stack([data["rate_change_bp"], effects])
    fit = A.fit_clustered(data["nav_contribution_bp"], X, [SLOPE, *names], data["week"], dropped)
    labels = [(SLOPE, ALL_EVENTS), (INTERCEPT, A.REFERENCE["category"]),
              *((CLASS_EFFECT, name.removeprefix("category[").removesuffix("]")) for name in names[1:])]
    return [describe_combination(fit, weights, data, analysis="asset-class fixed effects", statistic=statistic,
                                 group=group)
            for weights, (statistic, group) in zip(np.eye(len(labels)), labels)]


def report_rate_stress(data: pd.DataFrame) -> list[dict]:
    is_stress = data["conditions"] == "rate stress"
    change = data["rate_change_bp"]
    X = np.column_stack([np.ones(len(data)), change, is_stress, change * is_stress])
    fit = A.fit_clustered(data["nav_contribution_bp"], X, [INTERCEPT, SLOPE, INDICATOR, SLOPE_DIFFERENCE],
                          data["week"])
    analysis = "rate-stress interaction"
    rows = [describe_combination(fit, [0, 1, 0, 0], data[~is_stress], analysis=analysis, statistic=SLOPE,
                                 group="outside rate stress"),
            describe_combination(fit, [0, 1, 0, 1], data[is_stress], analysis=analysis, statistic=SLOPE,
                                 group="rate stress")]
    for row in rows:
        if row["n_weeks"] < C.MIN_WEEKS:
            row["note"] += f"; fewer than {C.MIN_WEEKS} weeks"
    return rows + [
        describe_combination(fit, [0, 0, 0, 1], data, analysis=analysis, statistic=SLOPE_DIFFERENCE),
        describe_combination(fit, [1, 0, 0, 0], data, analysis=analysis, statistic=INTERCEPT,
                             group="outside rate stress"),
        describe_combination(fit, [0, 0, 1, 0], data, analysis=analysis, statistic=INDICATOR)]


def describe_combination(fit: A.Fit, weights, sample: pd.DataFrame, *, analysis: str, statistic: str,
                         group: str = ALL_EVENTS, role: str = "secondary") -> dict:
    """Result row for a linear combination of coefficients; `sample` supplies the event and week counts."""
    weights = np.asarray(weights, float)
    estimate, se = weights @ fit.beta, np.sqrt(weights @ fit.cov @ weights)
    dropped = [f"{term}: {reason}" for term, reason in fit.dropped.items()]
    return {"analysis": analysis, "role": role, "statistic": statistic, "group": group, "estimate": estimate,
            "ci_low": estimate - fit.crit * se, "ci_high": estimate + fit.crit * se,
            "p_value": 2 * stats.t.sf(abs(estimate) / se, fit.df), "n_events": len(sample),
            "n_weeks": sample["week"].nunique(), "verdict": "",
            "note": "; ".join([f"SE {se:.4f}", *fit.notes, *dropped])}


def write_outputs(data: pd.DataFrame, results: pd.DataFrame, out_dir: Path, fig_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(out_dir / "v2_b_rates.csv", index=False)
    data[EVENT_COLUMNS].to_csv(out_dir / "v2_b_rates_events.csv", index=False)
    plot_scatter(data, fig_dir / "v2_b_rates.png")


def plot_scatter(data: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fit = fit_primary(data)
    slope = describe_combination(fit, [0, 1], data, analysis="primary", statistic=SLOPE)
    changes = np.linspace(data["rate_change_bp"].min(), data["rate_change_bp"].max(), 200)
    line, low, high = predict_line(fit, changes)
    is_stress = data["conditions"] == "rate stress"

    fig, ax = plt.subplots(figsize=(8, 5), facecolor=A.SURFACE)
    A._style(ax)
    for is_shown, color, marker, label in ((~is_stress, A.INK2, "o", "other events"),
                                           (is_stress, A.C_NAV, "^", "2022 rate-stress events")):
        shown = data[is_shown]
        ax.scatter(shown["rate_change_bp"], shown["nav_contribution_bp"], s=26, color=color, marker=marker,
                   alpha=0.7, lw=0, zorder=3, label=f"{label} (n = {len(shown)})")
    ax.fill_between(changes, low, high, color=A.C_PRICE, alpha=0.18, lw=0, zorder=2, label="95% band for the line")
    ax.plot(changes, line, color=A.C_PRICE, lw=2, zorder=4, label="fitted line, all events")
    ax.axhline(0, color=A.INK2, lw=0.6)
    ax.axvline(0, color=A.INK2, lw=0.6, ls=":")
    ax.set_xlabel("event-day change in the 10-year Treasury yield (bp)", color=A.INK2, fontsize=8)
    ax.set_ylabel("NAV contribution over the next 5 sessions (bp)", color=A.INK2, fontsize=8)
    ax.set_title("NAV contribution and the event-day rate change\n"
                 f"slope {slope['estimate']:.2f}bp per bp of yield, 95% CI {slope['ci_low']:.2f} to "
                 f"{slope['ci_high']:.2f}; {slope['n_events']} events, {slope['n_weeks']} weeks, clustered by week",
                 color=A.INK, fontsize=10, loc="left")
    ax.legend(loc="best", fontsize=8, frameon=False, labelcolor=A.INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=A.SURFACE)
    plt.close(fig)


def predict_line(fit: A.Fit, changes: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The primary fitted line at each rate change, with its pointwise 95% band."""
    X = np.column_stack([np.ones(len(changes)), changes])
    line, half = X @ fit.beta, fit.crit * np.sqrt(np.einsum("ij,jk,ik->i", X, fit.cov, X))
    return line, line - half, line + half


if __name__ == "__main__":
    main()
