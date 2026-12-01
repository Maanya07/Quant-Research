"""
exploratory.py  -  EXPLORATORY follow-up: price, NAV and discount changes per $100 of NAV.

Status: EXPLORATORY. This was added on 2026-11-30, after the spec.md results
(analysis.py, docs/results.md) had been seen. It is not part of the pre-specified analysis
and does not replace it. It reuses spec.md's event rule (primary events, discount <= -0.25%),
predictors, horizon (h = 5) and hypotheses unchanged, and asks three simpler questions:

  1. How much did the ETF price rise or fall over the next five sessions?
  2. How much did NAV rise or fall?
  3. Did the discount become smaller or larger?

All three are in dollars per $100 of the fund's NAV on the event day (N0). D is the cash
distributed per share with ex-dates in sessions t+1..t+5 (the panel's `div` column, already
moved off dropped bond-holiday dates). D is added back to BOTH price and NAV, so a payout is
not counted as a loss:

  price_change     = 100 * (P5 - P0 + D) / N0
  nav_change       = 100 * (N5 - N0 + D) / N0
  start_discount   = 100 * (N0 - P0) / N0          (positive = the ETF trades below NAV)
  end_discount     = 100 * (N5 - P5) / N0          (same $100-of-starting-NAV basis)
  discount_change  = end_discount - start_discount  = nav_change - price_change  (exactly)

A negative discount_change means the discount got smaller. D cancels from the discount
change, so a distribution alone never moves it. Every primary event is included, also those
whose discount widened, except the Treasury timing-affected events (spec.md change log
2026-11-30), which are excluded from the summaries and regressions and reported in their own
row. Uncertainty uses the project's existing approach: means with 95%
intervals clustered by calendar week (t with G-1 df), and OLS on the four predictors with
week-clustered standard errors (analysis.py).

Usage
  python exploratory.py      (after merge_data.py --offline; reads data/clean/panel.csv)
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import analysis as A

H = 5
OUTCOMES = {"price_change": "ETF price change", "nav_change": "NAV change",
            "discount_change": "Change in discount"}
TERMS = ["category", "size", "formation", "conditions"]
LABEL = "EXPLORATORY (added after the spec results were seen)"


def dollar_outcomes(rp: pd.DataFrame, h: int = H) -> pd.DataFrame:
    """Per fund-day outcomes over sessions t+1..t+h, per $100 of NAV at t. Forward values are
    taken within each fund only. Rows without h later sessions are NaN."""
    out = rp[["ticker", "date", "close", "nav", "discount"]].copy()
    grp = rp.groupby("ticker", sort=False)
    P0, N0 = rp["close"], rp["nav"]
    Ph, Nh = grp["close"].shift(-h), grp["nav"].shift(-h)
    D = rp[f"div_{h}"] if f"div_{h}" in rp else grp["div"].transform(
        lambda s: s.cumsum().shift(-h) - s.cumsum())
    out["dist_cash"] = D
    out["start_discount"] = 100 * (N0 - P0) / N0
    out["price_change"] = 100 * (Ph - P0 + D) / N0
    out["nav_change"] = 100 * (Nh - N0 + D) / N0
    out["end_discount"] = 100 * (Nh - Ph) / N0
    out["discount_change"] = out["end_discount"] - out["start_discount"]
    out["direction"] = np.select([out["discount_change"] < 0, out["discount_change"] > 0],
                                 ["smaller", "larger"], "unchanged").astype(object)
    out.loc[out["discount_change"].isna(), "direction"] = None
    out["fully_closed"] = out["end_discount"] <= 0          # discount gone (or now a premium)
    out["end_discount_pct_of_end_nav"] = 100 * (Nh - Ph) / Nh
    return out.drop(columns=["close", "nav"])


def event_dollar_table(rp: pd.DataFrame, h: int = H) -> pd.DataFrame:
    """Primary events with the spec's predictors (from analysis.event_table) and dollar outcomes."""
    ev = A.event_table(rp, "event")[["ticker", "category", "date", "week", "discount", "size",
                                     "formation", "conditions", "treasury_timing_affected", f"group_{h}"]]
    d = dollar_outcomes(rp, h).drop(columns=["discount"])
    ev = ev.merge(d, on=["ticker", "date"], how="left", validate="one_to_one")
    if ev[list(OUTCOMES)].isna().any().any():
        raise ValueError("an event lacks five later sessions; the event rule should prevent this")
    return ev.rename(columns={f"group_{h}": "spec_closure_group"})


def group_table(ev: pd.DataFrame) -> pd.DataFrame:
    """Group summaries over events outside the Treasury timing flag (spec change log
    2026-11-30); the flagged events get their own row."""
    kept = A.price_share_population(ev)
    groups = [(term, lev, kept if term == "all" else kept[kept[term] == lev])
              for term in ["all"] + TERMS
              for lev in (["all events"] if term == "all" else A.LEVELS[term])]
    groups.append(("treasury_timing_affected", A.TIMING_FLAG_LEVEL, ev[ev["treasury_timing_affected"]]))
    rows = []
    for term, lev, x in groups:
        if x.empty:
            continue
        row = {"status": LABEL, "predictor": term, "level": lev, "n_events": len(x),
               "n_weeks": x["week"].nunique(),
               "mean_start_discount": x["start_discount"].mean(),
               "n_smaller": int((x["direction"] == "smaller").sum()),
               "n_larger": int((x["direction"] == "larger").sum()),
               "n_unchanged": int((x["direction"] == "unchanged").sum()),
               "n_fully_closed": int(x["fully_closed"].sum())}
        for col in OUTCOMES:
            m = A.clustered_mean(x[col], x["week"])
            row.update({f"{col}_mean": m["mean"], f"{col}_ci_low": m["ci_low"],
                        f"{col}_ci_high": m["ci_high"], f"{col}_median": m["median"]})
            if m["status"] != "estimated":
                row["note"] = m["status"]
        rows.append(row)
    return pd.DataFrame(rows)


def regressions(ev: pd.DataFrame) -> pd.DataFrame:
    ev = A.price_share_population(ev).reset_index(drop=True)      # Treasury timing flag excluded
    X, names, dropped = A.dummies(ev, TERMS)
    tabs = []
    for col in OUTCOMES:
        fit = A.fit_clustered(ev[col].to_numpy(float), X, names, ev["week"], dropped)
        t = fit.table()
        t.insert(0, "outcome", col)
        t.insert(0, "status_label", LABEL)
        t["n"], t["n_clusters"] = fit.n, fit.n_clusters
        t["se_method"], t["notes"] = fit.method, "; ".join(fit.notes)
        tabs.append(t)
    return pd.concat(tabs, ignore_index=True)


# --------------------------------------------------------------------------- figure

C_SERIES = {"price_change": "#257de0", "nav_change": "#f47230", "discount_change": "#00b894"}
MARK = {"price_change": "o", "nav_change": "s", "discount_change": "D"}


def plot(gt: pd.DataFrame, path, lim: float = 2.5) -> None:
    """One row per group, three markers (price, NAV, discount change) with 95% CIs. All panels
    share a fixed +/- `lim` range; an interval running past it ends in an arrow labelled with
    its true endpoint."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    panels = [("category", "Fund type"), ("size", "Discount size"), ("formation", "How the discount formed"),
              ("conditions", "Market conditions")]
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.9), facecolor=A.SURFACE)
    offsets = dict(zip(OUTCOMES, (0.24, 0.0, -0.24)))
    for ax, (term, title) in zip(axes, panels):
        A._style(ax)
        sub = gt[gt["predictor"] == term].reset_index(drop=True)
        y = np.arange(len(sub))[::-1]
        for yi, (_, r) in zip(y, sub.iterrows()):
            for col in OUTCOMES:
                yy, c = yi + offsets[col], C_SERIES[col]
                lo, hi, m = r[f"{col}_ci_low"], r[f"{col}_ci_high"], r[f"{col}_mean"]
                if np.isfinite(lo):
                    ax.plot([max(lo, -lim), min(hi, lim)], [yy, yy], color=c, lw=2, solid_capstyle="round")
                    for end, edge, sign, ha in ((lo, -lim, -1, "left"), (hi, lim, 1, "right")):
                        if (end - edge) * sign > 0:
                            ax.annotate("", (edge, yy), xytext=(edge - sign * 0.35, yy),
                                        arrowprops=dict(arrowstyle="->", color=c, lw=1.5))
                            ax.annotate(f"{end:+.1f}", (edge, yy), xytext=(0, 4), textcoords="offset points",
                                        ha=ha, fontsize=6.5, color=A.INK2)
                ax.plot(np.clip(m, -lim, lim), yy, MARK[col], color=c, ms=7, mec=A.SURFACE, mew=1.5, zorder=3)
        ax.set_yticks(y, [f"{r['level']}\nn={r['n_events']}, {r['n_weeks']} wk" for _, r in sub.iterrows()],
                      color=A.INK, fontsize=8)
        ax.set_ylim(-0.6, len(sub) - 0.4)
        ax.axvline(0, color=A.INK2, lw=0.8)
        ax.set_xlim(-lim - 0.15, lim + 0.15)
        ax.set_title(title, color=A.INK, fontsize=10, loc="left")
        ax.set_xlabel(r"\$ per \$100 of NAV on the event day", color=A.INK2, fontsize=8)
    handles = [Line2D([], [], color=C_SERIES[c], marker=MARK[c], lw=2, mec=A.SURFACE, label=lab)
               for c, lab in (("price_change", "ETF price change (cash paid out added back)"),
                              ("nav_change", "NAV change (cash paid out added back)"),
                              ("discount_change", "Change in discount (negative = smaller)"))]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False, labelcolor=A.INK)
    n_all = int(gt.loc[gt["predictor"] == "all", "n_events"].iloc[0])
    fig.suptitle(f"EXPLORATORY: five sessions after a discount of 0.25% or more, {n_all} events "
                 "(Treasury timing-affected events excluded). Mean with 95% CI clustered by calendar week",
                 color=A.INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.subplots_adjust(wspace=0.6)
    fig.savefig(path, dpi=150, facecolor=A.SURFACE)
    plt.close(fig)


def main() -> int:
    if not A.PANEL.exists():
        print(f"{A.PANEL} not found. Run merge_data.py --offline first.")
        return 1
    A.OUT.mkdir(parents=True, exist_ok=True)
    rp = A.add_returns(pd.read_csv(A.PANEL, parse_dates=["date"]))
    ev = event_dollar_table(rp)
    ev.insert(0, "status", LABEL)
    gt = group_table(ev)
    reg = regressions(ev)
    ev.to_csv(A.OUT / "exploratory_event_dollar_outcomes.csv", index=False)
    gt.to_csv(A.OUT / "exploratory_group_dollar_outcomes.csv", index=False)
    reg.to_csv(A.OUT / "exploratory_dollar_regressions.csv", index=False)
    plot(gt, A.FIG / "fig3_exploratory_price_nav_change.png")
    a = gt[gt["predictor"] == "all"].iloc[0]
    print(f"{LABEL}: {a.n_events} events ({int(ev['treasury_timing_affected'].sum())} Treasury timing-affected "
          f"excluded) | price {a.price_change_mean:+.2f}, NAV {a.nav_change_mean:+.2f}, "
          f"discount {a.discount_change_mean:+.2f} per $100 | smaller {a.n_smaller}, larger {a.n_larger}, "
          f"fully closed {a.n_fully_closed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
