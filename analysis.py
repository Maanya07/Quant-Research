"""
analysis.py  -  Day 2 analysis for the bond ETF discount project (spec.md sections 7-12).

Reads data/clean/panel.csv (written by merge_data.py) and writes
  data/clean/analysis/*.csv   tables (see TABLES at the bottom of this docstring)
  figures/fig1_event_paths.png, figures/fig2_price_share.png

Definitions (spec.md section 7), all computed within each fund in session order:
  rP_s = ln((close_s + div_s) / close_{s-1})        rN_s = ln((nav_s + div_s) / nav_{s-1})
  RP(t,h) = sum of rP over sessions t+1..t+h        RN(t,h) likewise
  dg(t,h) = g_{t+h} - g_t, the RAW log-gap change, g = ln(close / nav)
RP - RN equals dg only when no distribution falls in t+1..t+h; the difference is reported
as `approx_resid_h` = (RP - RN) - dg. Price share follows the spec literally:
price_share = RP / dg, nav_share = -RN / dg. Shares are never clipped.

Closure groups at horizon h: widened if dg < 0; insufficiently narrowed if
0 <= dg < 0.25 * |g_t|; narrowed otherwise. Only narrowed events enter price-share means and
the event regression; the other two groups are counted.

Uncertainty
  - Event-level means and the event regression: OLS with standard errors clustered by the
    event's calendar week (Monday-Sunday), CR1 small-sample factor, t critical values with
    G - 1 degrees of freedom.
  - Daily regressions (validation and all-days): Driscoll-Kraay standard errors. The all-days
    tables also report Newey-West standard errors (`*_nw`, h - 1 lags, autocovariances within
    each fund only, no cross-fund correlation), as spec 11C specifies (change log 2026-11-30). Scores are
    summed across funds on each calendar date, then Newey-West (Bartlett) weights with L lags
    are applied over the date series. This allows correlation across funds on the same date
    and serial correlation up to L sessions, and never treats one fund's history as the
    continuation of another's. L = h - 1 for the all-days regressions (spec 11C) and L = 0
    for the same-day validation regressions.

Usage
  python analysis.py
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent
PANEL = ROOT / "data/clean/panel.csv"
OUT = ROOT / "data/clean/analysis"
FIG = ROOT / "figures"

HORIZONS = (1, 3, 5)
PRIMARY_H = 5
CLOSE_FRAC = 0.25
WINDOW = 5                                     # sessions before/after for paths
VALID_START, VALID_END = "2017-09-01", "2020-02-29"
CREDIT = ("2020-03-01", "2020-04-30")
RATE = ("2022-01-01", "2022-12-31")
CREDIT_SPLIT = "2020-03-23"                     # Fed corporate bond backstop announcement
TREASURY_BREAK = "2021-01-11"                   # Treasury NAV timing change (spec change log 2026-11-30)
TIMING_FLAG_LEVEL = "flagged, excluded from price-share summaries"

CATEGORY_ORDER = ["Treasury", "Investment grade", "High yield", "Muni", "Emerging markets"]
SIZE_ORDER = ["<25bp", "25-50bp", "50-100bp", ">100bp"]
FORMATION_ORDER = ["slow buildup", "sudden"]
COND_ORDER = ["calm", "credit stress", "rate stress"]
COND_SPLIT_ORDER = ["calm", "credit stress, before 3/23", "credit stress, from 3/23", "rate stress"]
GROUP_ORDER = ["narrowed", "insufficiently narrowed", "widened"]
REFERENCE = {"category": "Investment grade", "size": "25-50bp", "formation": "slow buildup",
             "conditions": "calm", "conditions_split": "calm"}
LEVELS = {"category": CATEGORY_ORDER, "size": SIZE_ORDER, "formation": FORMATION_ORDER,
          "conditions": COND_ORDER, "conditions_split": COND_SPLIT_ORDER}
SHIM_TODOROV = {"Treasury": 0.941, "High yield": 0.545}   # spec 11A reference coefficients


# =========================================================================== definitions

def add_returns(panel: pd.DataFrame, horizons=HORIZONS) -> pd.DataFrame:
    """Daily total log returns, forward h-session sums, gap changes and lags, per fund."""
    out = []
    for _, g in panel.sort_values(["ticker", "date"]).groupby("ticker", sort=False):
        g = g.reset_index(drop=True).copy()
        g["pos"] = np.arange(len(g))
        g["rP"] = np.log((g["close"] + g["div"]) / g["close"].shift(1))
        g["rN"] = np.log((g["nav"] + g["div"]) / g["nav"].shift(1))
        cP, cN = g["rP"].fillna(0.0).cumsum(), g["rN"].fillna(0.0).cumsum()
        cD = g["div"].cumsum()
        for h in horizons:
            g[f"RP_{h}"] = cP.shift(-h) - cP
            g[f"RN_{h}"] = cN.shift(-h) - cN
            g[f"dg_{h}"] = g["log_gap"].shift(-h) - g["log_gap"]
            g[f"div_{h}"] = cD.shift(-h) - cD            # cash distributions in t+1..t+h
        g["dg_back1"] = g["log_gap"] - g["log_gap"].shift(1)
        g["dg_back5"] = g["log_gap"] - g["log_gap"].shift(5)
        out.append(g)
    return pd.concat(out, ignore_index=True)


def formation(dg_back1, dg_back5) -> np.ndarray:
    """spec 10: sudden if the gap widened over the prior 5 sessions (dg_back5 < 0) and at
    least half of that widening happened on day t (dg_back1 <= 0.5 * dg_back5)."""
    d1, d5 = np.asarray(dg_back1, float), np.asarray(dg_back5, float)
    out = np.where((d5 < 0) & (d1 <= 0.5 * d5), "sudden", "slow buildup").astype(object)
    out[np.isnan(d1) | np.isnan(d5)] = None
    return out


def size_bucket(discount) -> np.ndarray:
    """|d_t| buckets: [25, 50) bp, [50, 100] bp, > 100 bp. '<25bp' only occurs for event_q5."""
    a = np.round(np.abs(np.asarray(discount, float)) * 1e4, 9)   # bp; rounding avoids float noise at edges
    return np.select([a < 25, a < 50, a <= 100], SIZE_ORDER[:3], SIZE_ORDER[3]).astype(object)


def market_conditions(dates, split: bool = False) -> np.ndarray:
    d = pd.DatetimeIndex(pd.to_datetime(dates))
    credit = (d >= CREDIT[0]) & (d <= CREDIT[1])
    rate = (d >= RATE[0]) & (d <= RATE[1])
    if not split:
        return np.select([credit, rate], ["credit stress", "rate stress"], "calm").astype(object)
    pre = credit & (d < CREDIT_SPLIT)
    return np.select([pre, credit, rate], COND_SPLIT_ORDER[1:], "calm").astype(object)


def closure_group(dg, g0, frac: float = CLOSE_FRAC) -> np.ndarray:
    dg, g0 = np.asarray(dg, float), np.asarray(g0, float)
    return np.where(dg < 0, "widened",
                    np.where(dg < frac * np.abs(g0), "insufficiently narrowed", "narrowed")).astype(object)


def calendar_week(dates) -> pd.Series:
    d = pd.to_datetime(pd.Series(dates))
    return (d - pd.to_timedelta(d.dt.day_of_week, unit="D")).dt.strftime("%Y-%m-%d")


def treasury_timing_affected(category, dates) -> np.ndarray:
    """spec.md change log 2026-11-30: Treasury events dated before 2021-01-11 are measurement-
    affected (NAV struck at 3pm, before the 4pm close), except events inside the credit-stress
    window of spec.md section 10, which are kept."""
    d = pd.DatetimeIndex(pd.to_datetime(dates))
    credit = (d >= CREDIT[0]) & (d <= CREDIT[1])
    return np.asarray((pd.Series(category).to_numpy() == "Treasury") & (d < TREASURY_BREAK) & ~credit)


def price_share_population(ev: pd.DataFrame) -> pd.DataFrame:
    """Events eligible for price-share summaries: everything except timing-affected Treasury events."""
    return ev[~ev["treasury_timing_affected"]]


def event_table(rp: pd.DataFrame, flag: str) -> pd.DataFrame:
    """One row per event (rp[flag] True) with predictors and outcomes at every horizon."""
    ev = rp[rp[flag]].copy()
    ev["week"] = calendar_week(ev["date"]).to_numpy()
    ev["size"] = size_bucket(ev["discount"])
    ev["formation"] = formation(ev["dg_back1"], ev["dg_back5"])
    ev["conditions"] = market_conditions(ev["date"])
    ev["conditions_split"] = market_conditions(ev["date"], split=True)
    ev["treasury_timing_affected"] = treasury_timing_affected(ev["category"], ev["date"])
    cols = ["ticker", "category", "date", "week", "discount", "log_gap", "size", "formation",
            "conditions", "conditions_split", "treasury_timing_affected", "dg_back1", "dg_back5"]
    for h in HORIZONS:
        RP, RN, dg = ev[f"RP_{h}"], ev[f"RN_{h}"], ev[f"dg_{h}"]
        with np.errstate(divide="ignore", invalid="ignore"):
            ev[f"price_share_{h}"] = np.where(dg != 0, RP / dg, np.nan)
            ev[f"nav_share_{h}"] = np.where(dg != 0, -RN / dg, np.nan)
        ev[f"approx_resid_{h}"] = (RP - RN) - dg
        ev[f"group_{h}"] = closure_group(dg, ev["log_gap"])
        cols += [f"RP_{h}", f"RN_{h}", f"dg_{h}", f"approx_resid_{h}", f"div_{h}",
                 f"price_share_{h}", f"nav_share_{h}", f"group_{h}"]
    return ev[cols].reset_index(drop=True)


# =========================================================================== estimation

@dataclass
class Fit:
    names: list[str]
    beta: np.ndarray
    cov: np.ndarray | None
    n: int
    n_clusters: int | None = None
    method: str = ""
    crit: float = np.nan                    # critical value for 95% intervals
    df: float | None = None                 # degrees of freedom for p-values (None = normal)
    dropped: dict = field(default_factory=dict)   # name -> reason
    notes: list[str] = field(default_factory=list)

    @property
    def se(self):
        return np.sqrt(np.diag(self.cov)) if self.cov is not None else np.full(len(self.beta), np.nan)

    def table(self) -> pd.DataFrame:
        se = self.se
        with np.errstate(divide="ignore", invalid="ignore"):
            tstat = self.beta / se
        p = (2 * stats.t.sf(np.abs(tstat), self.df) if self.df else 2 * stats.norm.sf(np.abs(tstat)))
        rows = pd.DataFrame({"term": self.names, "estimate": self.beta, "se": se,
                             "ci_low": self.beta - self.crit * se, "ci_high": self.beta + self.crit * se,
                             "p_value": p, "status": "estimated"})
        for name, why in self.dropped.items():
            rows.loc[len(rows)] = [name, np.nan, np.nan, np.nan, np.nan, np.nan, why]
        return rows


def ols(y: np.ndarray, X: np.ndarray):
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    return beta, y - X @ beta, XtX_inv


def cov_cluster(X: np.ndarray, resid: np.ndarray, groups, XtX_inv: np.ndarray) -> np.ndarray:
    """CR1 cluster-robust covariance."""
    n, k = X.shape
    g = pd.factorize(pd.Series(groups))[0]
    G = g.max() + 1
    scores = np.zeros((G, k))
    np.add.at(scores, g, X * resid[:, None])
    c = G / (G - 1) * (n - 1) / (n - k)
    return c * XtX_inv @ (scores.T @ scores) @ XtX_inv


def cov_driscoll_kraay(X: np.ndarray, E: np.ndarray, dates, lags: int, XtX_inv: np.ndarray) -> np.ndarray:
    """Driscoll-Kraay covariance for one or more equations sharing the regressors X.

    E is n x m (one residual column per equation); the result covers the stacked
    coefficient vector [beta_eq1, beta_eq2, ...]. Scores are summed by calendar date and
    Bartlett weights are applied over the sorted date series, so lags never run across the
    boundary between two funds' histories.
    """
    E = E.reshape(len(X), -1)
    U = np.hstack([X * E[:, [j]] for j in range(E.shape[1])])
    codes, uniq = pd.factorize(pd.Series(pd.to_datetime(dates)), sort=True)
    S_t = np.zeros((len(uniq), U.shape[1]))
    np.add.at(S_t, codes, U)
    S = S_t.T @ S_t
    for l in range(1, lags + 1):
        w = 1.0 - l / (lags + 1.0)
        G = S_t[l:].T @ S_t[:-l]
        S += w * (G + G.T)
    B = np.kron(np.eye(E.shape[1]), XtX_inv)
    return B @ S @ B


def cov_newey_west_panel(X: np.ndarray, E: np.ndarray, funds, dates, lags: int, XtX_inv: np.ndarray) -> np.ndarray:
    """Newey-West (Bartlett, `lags` lags) covariance for one or more equations sharing X, with
    autocovariances computed within each fund only (rows ordered by date inside each fund) and
    no correlation across funds. For a single fund it equals Driscoll-Kraay."""
    E = E.reshape(len(X), -1)
    U = np.hstack([X * E[:, [j]] for j in range(E.shape[1])])
    funds = pd.Series(funds).to_numpy()
    dates = pd.to_datetime(pd.Series(dates)).to_numpy()
    S = np.zeros((U.shape[1], U.shape[1]))
    for f in pd.unique(funds):
        idx = np.flatnonzero(funds == f)
        Uf = U[idx[np.argsort(dates[idx], kind="stable")]]
        S += Uf.T @ Uf
        for l in range(1, min(lags, len(Uf) - 1) + 1):
            w = 1.0 - l / (lags + 1.0)
            G = Uf[l:].T @ Uf[:-l]
            S += w * (G + G.T)
    B = np.kron(np.eye(E.shape[1]), XtX_inv)
    return B @ S @ B


def dummies(df: pd.DataFrame, terms: list[str]) -> tuple[np.ndarray, list[str], dict]:
    """Intercept plus treatment dummies (reference levels in REFERENCE). Dummies with no
    observations, and dummies that are collinear with earlier columns, are dropped and
    reported as not identified."""
    cols, names, dropped = [np.ones(len(df))], ["Intercept"], {}
    for t in terms:
        ref = REFERENCE[t]
        if not (df[t] == ref).any():
            dropped[f"{t}: reference '{ref}'"] = "reference level has no observations; contrasts are relative to an absent group"
        for lev in LEVELS[t]:
            if lev == ref:
                continue
            x = (df[t] == lev).to_numpy(float)
            if x.sum() == 0:
                dropped[f"{t}[{lev}]"] = "not identified: no observations"
                continue
            cols.append(x)
            names.append(f"{t}[{lev}]")
    X = np.column_stack(cols)
    keep, Xk = [], np.empty((len(df), 0))
    for j in range(X.shape[1]):
        trial = np.column_stack([Xk, X[:, j]])
        if np.linalg.matrix_rank(trial) > Xk.shape[1]:
            keep.append(j)
            Xk = trial
        else:
            dropped[names[j]] = "not identified: collinear with other terms"
    return X[:, keep], [names[j] for j in keep], dropped


def fit_clustered(y, X, names, clusters, dropped=None) -> Fit:
    n, k = X.shape
    G = pd.Series(clusters).nunique()
    fit = Fit(names, np.full(k, np.nan), None, n, G, "OLS, SE clustered by calendar week (CR1)",
              dropped=dict(dropped or {}))
    if n <= k or G < 2:
        fit.notes.append(f"not estimable: n={n}, parameters={k}, clusters={G}")
        return fit
    beta, resid, XtX_inv = ols(np.asarray(y, float), X)
    fit.beta, fit.cov = beta, cov_cluster(X, resid, clusters, XtX_inv)
    fit.df, fit.crit = G - 1, stats.t.ppf(0.975, G - 1)
    if G - 1 < k:
        fit.notes.append(f"only {G} clusters for {k} parameters: cluster-robust SEs are unreliable")
    return fit


def clustered_mean(y, clusters) -> dict:
    y = np.asarray(y, float)
    G = pd.Series(clusters).nunique()
    res = {"n": len(y), "n_weeks": G, "mean": y.mean() if len(y) else np.nan,
           "median": np.median(y) if len(y) else np.nan, "se": np.nan, "ci_low": np.nan,
           "ci_high": np.nan, "status": "estimated"}
    if len(y) < 2 or G < 2:
        res["status"] = "insufficient observations for an interval (need >= 2 events in >= 2 weeks)"
        return res
    f = fit_clustered(y, np.ones((len(y), 1)), ["mean"], clusters)
    res.update(se=f.se[0], ci_low=f.beta[0] - f.crit * f.se[0], ci_high=f.beta[0] + f.crit * f.se[0])
    return res


def ratio_share(theta: np.ndarray, cov: np.ndarray, wP: np.ndarray, wN: np.ndarray) -> tuple[float, float]:
    """Implied price share bP / (bP - bN) with bP = wP'theta, bN = wN'theta; delta-method SE."""
    bP, bN = wP @ theta, wN @ theta
    den = bP - bN
    share = bP / den
    grad = (-bN / den**2) * wP + (bP / den**2) * wN
    return share, float(np.sqrt(grad @ cov @ grad))


# =========================================================================== analyses

def validation_regressions(rp: pd.DataFrame) -> pd.DataFrame:
    """spec 11A: rN_s = a + b rP_s, Sep 2017 - Feb 2020, by category and by fund."""
    w = rp[(rp["date"] >= VALID_START) & (rp["date"] <= VALID_END)].dropna(subset=["rP", "rN"])
    rows = []
    for level, col, order in [("category", "category", CATEGORY_ORDER),
                              ("fund", "ticker", sorted(w["ticker"].unique()))]:
        for name in order:
            d = w[w[col] == name]
            if len(d) < 3:
                continue
            X = np.column_stack([np.ones(len(d)), d["rP"]])
            beta, resid, XtX_inv = ols(d["rN"].to_numpy(), X)
            V = cov_driscoll_kraay(X, resid, d["date"], 0, XtX_inv)
            se = np.sqrt(V[1, 1])
            r2 = 1 - (resid @ resid) / np.sum((d["rN"] - d["rN"].mean()) ** 2)
            rows.append({"level": level, "group": name,
                         "funds": ",".join(sorted(d["ticker"].unique())),
                         "n_obs": len(d), "n_dates": d["date"].nunique(),
                         "b_rN_on_rP": beta[1], "se": se, "ci_low": beta[1] - 1.96 * se,
                         "ci_high": beta[1] + 1.96 * se, "r2": r2, "intercept_bp": beta[0] * 1e4,
                         "shim_todorov_b": SHIM_TODOROV.get(name, np.nan) if level == "category" else np.nan,
                         "se_method": "Driscoll-Kraay, 0 lags (clustered by date across funds)",
                         "population": f"all fund-days {VALID_START} to {VALID_END} with both returns"})
    return pd.DataFrame(rows)


def validation_event_study(rp: pd.DataFrame) -> pd.DataFrame:
    """spec 11A: days in each fund's bottom / top 5% of the premium (quantiles computed within
    the validation window), average cumulative price, NAV and gap paths from -5 to +5
    sessions. Every qualifying day counts, so windows of neighbouring days overlap."""
    keys = []
    for t, g in rp.groupby("ticker"):
        inwin = (g["date"] >= VALID_START) & (g["date"] <= VALID_END)
        lo, hi = g.loc[inwin, "discount"].quantile([0.05, 0.95])
        ok = inwin & (g["pos"] >= WINDOW) & (g["pos"] <= g["pos"].max() - WINDOW)
        for side, mask in (("bottom 5% (discount)", g["discount"] <= lo), ("top 5% (premium)", g["discount"] >= hi)):
            x = g.loc[ok & mask, ["ticker", "category", "date"]].copy()
            x["side"] = side
            keys.append(x)
    keys = pd.concat(keys, ignore_index=True)
    keys["week"] = calendar_week(keys["date"]).to_numpy()
    d = cumulative_paths(rp, keys)
    out = []
    for (cat, side, k), x in d.groupby(["category", "side", "k"]):
        out.append({"category": cat, "side": side, "k": k, "n_days": len(x),
                    "n_weeks": x["week"].nunique(), "funds": ",".join(sorted(x["ticker"].unique())),
                    "mean_cum_price_bp": x["price"].mean() * 1e4, "mean_cum_nav_bp": x["nav"].mean() * 1e4,
                    "mean_gap_change_bp": x["gap"].mean() * 1e4})
    out = pd.DataFrame(out)
    out["category"] = pd.Categorical(out["category"], CATEGORY_ORDER, ordered=True)
    return out.sort_values(["category", "side", "k"]).reset_index(drop=True)


def cumulative_paths(rp: pd.DataFrame, keys: pd.DataFrame, window: int = WINDOW) -> pd.DataFrame:
    """For each (ticker, date) in `keys`, cumulative price and NAV total log returns and the
    raw gap change from session t to t+k, k = -window..window (value 0 at k = 0; for k < 0 it
    is minus the return earned from t+k to t). Requires `window` sessions on both sides."""
    rows = []
    for t, g in rp.groupby("ticker"):
        sel = keys[keys["ticker"] == t]
        if sel.empty:
            continue
        g = g.sort_values("pos")
        cP = g["rP"].fillna(0).cumsum().to_numpy()
        cN = g["rN"].fillna(0).cumsum().to_numpy()
        gap = g["log_gap"].to_numpy()
        pos = pd.Series(g["pos"].to_numpy(), index=g["date"])
        for _, e in sel.iterrows():
            i = int(pos[e["date"]])
            if i < window or i > len(g) - 1 - window:
                raise ValueError(f"{t} {e['date'].date()}: fewer than {window} sessions on a side")
            for k in range(-window, window + 1):
                rows.append({**e.to_dict(), "k": k, "price": cP[i + k] - cP[i],
                             "nav": cN[i + k] - cN[i], "gap": gap[i + k] - gap[i]})
    return pd.DataFrame(rows)


def event_paths(rp: pd.DataFrame, ev: pd.DataFrame) -> pd.DataFrame:
    """Mean cumulative price and NAV paths from -5 to +5 sessions around events, by
    formation, with week-clustered 95% intervals."""
    d = cumulative_paths(rp, ev[["ticker", "date", "week", "formation"]])
    out = []
    for (form, k), x in d.groupby(["formation", "k"]):
        for series in ("price", "nav", "gap"):
            if k == 0:
                m = {"n": len(x), "n_weeks": x["week"].nunique(), "mean": 0.0, "ci_low": 0.0, "ci_high": 0.0}
            else:
                m = clustered_mean(x[series] * 1e4, x["week"])
            out.append({"formation": form, "k": k, "series": series, "n_events": m["n"],
                        "n_weeks": m["n_weeks"], "mean_bp": m["mean"], "ci_low_bp": m["ci_low"],
                        "ci_high_bp": m["ci_high"]})
    return pd.DataFrame(out).sort_values(["formation", "series", "k"]).reset_index(drop=True)


def closure_counts(ev: pd.DataFrame, threshold: str, terms=("category", "size", "formation", "conditions")) -> pd.DataFrame:
    rows = []
    for h in HORIZONS:
        for term in ("all",) + tuple(terms):
            levels = ["all events"] if term == "all" else LEVELS[term]
            for lev in levels:
                x = ev if term == "all" else ev[ev[term] == lev]
                if len(x) == 0:
                    continue
                grp = x[f"group_{h}"]
                rows.append({"threshold": threshold, "h": h, "predictor": term, "level": lev,
                             "n_events": len(x), "n_weeks": x["week"].nunique(),
                             "narrowed": int((grp == "narrowed").sum()),
                             "insufficiently_narrowed": int((grp == "insufficiently narrowed").sum()),
                             "widened": int((grp == "widened").sum()),
                             "narrowed_weeks": x.loc[grp == "narrowed", "week"].nunique(),
                             "median_fraction_closed": float(np.median(x[f"dg_{h}"] / x["log_gap"].abs())),
                             "n_treasury_timing_affected": int(x["treasury_timing_affected"].sum())})
    return pd.DataFrame(rows)


def group_means(ev: pd.DataFrame, h: int, check: str, cond_term: str = "conditions") -> pd.DataFrame:
    nar = ev[ev[f"group_{h}"] == "narrowed"]
    rows = []
    for term in ("all", "category", "size", "formation", cond_term):
        levels = ["all narrowed events"] if term == "all" else LEVELS[term]
        for lev in levels:
            x = nar if term == "all" else nar[nar[term] == lev]
            n_all = len(ev) if term == "all" else int((ev[term] == lev).sum())
            if n_all == 0:
                continue
            m = clustered_mean(x[f"price_share_{h}"], x["week"]) if len(x) else \
                {"n": 0, "n_weeks": 0, "mean": np.nan, "median": np.nan, "se": np.nan,
                 "ci_low": np.nan, "ci_high": np.nan, "status": "no narrowed events"}
            rows.append({"check": check, "h": h, "predictor": term, "level": lev, "n_events_all": n_all,
                         "n_narrowed": m["n"], "n_weeks": m["n_weeks"], "mean_price_share": m["mean"],
                         "ci_low": m["ci_low"], "ci_high": m["ci_high"], "median_price_share": m["median"],
                         "mean_nav_share": x[f"nav_share_{h}"].mean() if len(x) else np.nan,
                         "status": m["status"], "summary_role": SECONDARY_ROLE})
    return pd.DataFrame(rows)


def event_regression(ev: pd.DataFrame, h: int, check: str, cond_term: str = "conditions"):
    nar = ev[ev[f"group_{h}"] == "narrowed"].reset_index(drop=True)
    terms = ["category", "size", "formation", cond_term]
    X, names, dropped = dummies(nar, terms)
    fit = fit_clustered(nar[f"price_share_{h}"].to_numpy(), X, names, nar["week"], dropped)
    tab = fit.table()
    tab.insert(0, "check", check)
    tab.insert(1, "h", h)
    tab["n"] = fit.n
    tab["n_clusters"] = fit.n_clusters
    tab["se_method"] = fit.method
    tab["notes"] = "; ".join(fit.notes)
    tab["summary_role"] = SECONDARY_ROLE
    return tab, fit


def alldays_periods(cat: str) -> list[tuple[str, str | None, str | None]]:
    """(label, first date, last date). Treasury is split at 2021-01-11 (spec change log
    2026-11-30); a fund-day belongs to the period of its own date t."""
    if cat == "Treasury":
        return [(f"before {TREASURY_BREAK}", None, TREASURY_BREAK), (f"from {TREASURY_BREAK}", TREASURY_BREAK, None)]
    return [("full sample", None, None)]


def alldays_regressions(rp: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """spec 11C. Per category, period and horizon: RP(t,h) = a + bP g_t and RN(t,h) = a + bN g_t,
    estimated jointly so the implied share bP/(bP - bN) has a delta-method SE; then the same
    with condition dummies and g_t x condition interactions (H3, H4). A condition with no days
    in a period is not identified and is reported as such."""
    base_rows, inter_rows = [], []
    for cat in CATEGORY_ORDER:
        for period, lo, hi in alldays_periods(cat):
            for h in HORIZONS:
                d = rp[(rp["category"] == cat)].dropna(subset=[f"RP_{h}", f"RN_{h}"])
                if lo is not None:
                    d = d[d["date"] >= lo]
                if hi is not None:
                    d = d[d["date"] < hi]
                if len(d) < 10:
                    continue
                g = d["log_gap"].to_numpy()
                Y = d[[f"RP_{h}", f"RN_{h}"]].to_numpy()
                pop = (f"every {cat} fund-day {d['date'].min().date()}..{d['date'].max().date()} "
                       f"({period}) with {h} later sessions")
                common = {"category": cat, "period": period, "h": h}
                # ---- base
                X = np.column_stack([np.ones(len(d)), g])
                B, E, XtX_inv = ols(Y, X)
                V = cov_driscoll_kraay(X, E, d["date"], h - 1, XtX_inv)
                Vnw = cov_newey_west_panel(X, E, d["ticker"], d["date"], h - 1, XtX_inv)
                theta = np.r_[B[:, 0], B[:, 1]]           # [aP, bP, aN, bN]
                se, se_nw = np.sqrt(np.diag(V)), np.sqrt(np.diag(Vnw))
                wP, wN = np.array([0, 1, 0, 0.]), np.array([0, 0, 0, 1.])
                share, share_se = ratio_share(theta, V, wP, wN)
                _, share_se_nw = ratio_share(theta, Vnw, wP, wN)
                base_rows.append({**common, "n_obs": len(d), "n_dates": d["date"].nunique(),
                                  "funds": ",".join(sorted(d["ticker"].unique())), "lags": h - 1,
                                  "bP": theta[1], "bP_se": se[1], "bN": theta[3], "bN_se": se[3],
                                  "implied_price_share": share, "share_se": share_se,
                                  "share_ci_low": share - 1.96 * share_se, "share_ci_high": share + 1.96 * share_se,
                                  "bP_se_nw": se_nw[1], "bN_se_nw": se_nw[3], "share_se_nw": share_se_nw,
                                  "share_ci_low_nw": share - 1.96 * share_se_nw,
                                  "share_ci_high_nw": share + 1.96 * share_se_nw,
                                  "se_methods": "*_se: Driscoll-Kraay (h-1 lags, scores summed by date); "
                                                "*_nw: Newey-West (h-1 lags, within fund)",
                                  "population": pop})
                # ---- interactions (only conditions with days in this period)
                cond = market_conditions(d["date"])
                Dc, Dr = (cond == "credit stress").astype(float), (cond == "rate stress").astype(float)
                present = {"credit": Dc.sum() > 0, "rate": Dr.sum() > 0}
                cols = [("const", np.ones(len(d))), ("g", g)]
                cols += [(c, D) for c, D in (("credit", Dc), ("rate", Dr)) if present[c]]
                cols += [(f"g_x_{c}", g * D) for c, D in (("credit", Dc), ("rate", Dr)) if present[c]]
                names = [c for c, _ in cols]
                X = np.column_stack([v for _, v in cols])
                k = X.shape[1]
                B, E, XtX_inv = ols(Y, X)
                V = cov_driscoll_kraay(X, E, d["date"], h - 1, XtX_inv)
                Vnw = cov_newey_west_panel(X, E, d["ticker"], d["date"], h - 1, XtX_inv)
                theta = np.r_[B[:, 0], B[:, 1]]
                se, se_nw = np.sqrt(np.diag(V)), np.sqrt(np.diag(Vnw))
                info = {"n_obs": len(d), "n_credit_days": int(Dc.sum()), "n_rate_days": int(Dr.sum()),
                        "lags": h - 1, "population": pop}
                for nm in ["const", "g", "credit", "rate", "g_x_credit", "g_x_rate"]:
                    for eq, off in (("RP", 0), ("RN", k)):
                        if nm in names:
                            j = names.index(nm)
                            inter_rows.append({**common, "kind": "coefficient", "equation": eq, "term": nm,
                                               "estimate": theta[off + j], "se": se[off + j],
                                               "p_value": 2 * stats.norm.sf(abs(theta[off + j] / se[off + j])),
                                               "se_nw": se_nw[off + j],
                                               "p_value_nw": 2 * stats.norm.sf(abs(theta[off + j] / se_nw[off + j])),
                                               "status": "estimated", **info})
                        else:
                            inter_rows.append({**common, "kind": "coefficient", "equation": eq, "term": nm,
                                               "estimate": np.nan, "se": np.nan, "p_value": np.nan,
                                               "se_nw": np.nan, "p_value_nw": np.nan,
                                               "status": f"not identified: no {nm.split('_')[-1]}-stress days in this period",
                                               **info})
                sel = {"calm": ["g"], "credit stress": ["g", "g_x_credit"], "rate stress": ["g", "g_x_rate"]}
                grads, shares = {}, {}
                for c, terms in sel.items():
                    if not all(t in names for t in terms):
                        shares[c] = None
                        inter_rows.append({**common, "kind": "implied share", "equation": "", "term": c,
                                           "estimate": np.nan, "se": np.nan, "p_value": np.nan,
                                           "se_nw": np.nan, "p_value_nw": np.nan,
                                           "status": f"not identified: no {c} days in this period", **info})
                        continue
                    idx = [names.index(t) for t in terms]
                    wP, wN = np.zeros(2 * k), np.zeros(2 * k)
                    wP[idx] = 1; wN[[i + k for i in idx]] = 1
                    sh, sh_se = ratio_share(theta, V, wP, wN)
                    _, sh_se_nw = ratio_share(theta, Vnw, wP, wN)
                    bP, bN = wP @ theta, wN @ theta
                    grads[c] = (-bN / (bP - bN) ** 2) * wP + (bP / (bP - bN) ** 2) * wN
                    shares[c] = sh
                    inter_rows.append({**common, "kind": "implied share", "equation": "", "term": c,
                                       "estimate": sh, "se": sh_se, "p_value": np.nan,
                                       "se_nw": sh_se_nw, "p_value_nw": np.nan, "status": "estimated", **info})
                for a_, b_ in [("credit stress", "calm"), ("rate stress", "calm"), ("credit stress", "rate stress")]:
                    term = f"{a_} minus {b_}"
                    if shares.get(a_) is None or shares.get(b_) is None:
                        inter_rows.append({**common, "kind": "share difference", "equation": "", "term": term,
                                           "estimate": np.nan, "se": np.nan, "p_value": np.nan,
                                           "se_nw": np.nan, "p_value_nw": np.nan,
                                           "status": "not identified: a condition has no days in this period", **info})
                        continue
                    gdiff = grads[a_] - grads[b_]
                    diff, dse = shares[a_] - shares[b_], float(np.sqrt(gdiff @ V @ gdiff))
                    dse_nw = float(np.sqrt(gdiff @ Vnw @ gdiff))
                    inter_rows.append({**common, "kind": "share difference", "equation": "", "term": term,
                                       "estimate": diff, "se": dse, "p_value": 2 * stats.norm.sf(abs(diff / dse)),
                                       "se_nw": dse_nw, "p_value_nw": 2 * stats.norm.sf(abs(diff / dse_nw)),
                                       "status": "estimated", **info})
    return pd.DataFrame(base_rows), pd.DataFrame(inter_rows)


def event_counts(ev_primary: pd.DataFrame, ev_q5: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for thr, ev in (("primary -0.25%", ev_primary), ("q5 robustness", ev_q5)):
        for by in ("ticker", "category"):
            keys = sorted(ev[by].unique()) if by == "ticker" else [c for c in CATEGORY_ORDER if c in set(ev[by])]
            for key in keys + ["ALL"]:
                x = ev if key == "ALL" else ev[ev[by] == key]
                if by == "category" and key == "ALL":
                    continue
                row = {"threshold": thr, "by": by, "group": key, "events": len(x), "weeks": x["week"].nunique()}
                for c in COND_ORDER:
                    xc = x[x["conditions"] == c]
                    row[f"events_{c}"], row[f"weeks_{c}"] = len(xc), xc["week"].nunique()
                fl = x[x["treasury_timing_affected"]]
                row["treasury_timing_affected"] = len(fl)
                for c in COND_ORDER:
                    row[f"after_treatment_events_{c}"] = int(((x["conditions"] == c) & ~x["treasury_timing_affected"]).sum())
                rows.append(row)
    return pd.DataFrame(rows)


# =========================================================================== figures

INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
C_PRICE, C_NAV = "#257de0", "#f47230"      # categorical slots 1 and 2 (dataviz reference palette)


def _style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def plot_event_paths(paths: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True, facecolor=SURFACE)
    for ax, form in zip(axes, ["sudden", "slow buildup"]):
        _style(ax)
        sub = paths[paths["formation"] == form]
        if sub.empty:
            ax.set_title(f"{form}: no events", color=INK, fontsize=10, loc="left")
            continue
        n, w = sub["n_events"].max(), sub["n_weeks"].max()
        for series, color, label in (("price", C_PRICE, "ETF price"), ("nav", C_NAV, "NAV")):
            s = sub[sub["series"] == series].sort_values("k")
            ax.fill_between(s["k"], s["ci_low_bp"], s["ci_high_bp"], color=color, alpha=0.15, lw=0)
            ax.plot(s["k"], s["mean_bp"], color=color, lw=2, marker="o", ms=3, label=label)
            ax.annotate(label, (s["k"].iat[-1], s["mean_bp"].iat[-1]), xytext=(4, 0),
                        textcoords="offset points", va="center", fontsize=8, color=INK)
        ax.axhline(0, color=INK2, lw=0.6)
        ax.axvline(0, color=INK2, lw=0.6, ls=":")
        ax.set_title(f"{form.capitalize()} formation  (n = {n} events, {w} weeks)", color=INK,
                     fontsize=10, loc="left")
        ax.set_xlabel("sessions relative to event day (0)", color=INK2, fontsize=8)
        ax.set_xlim(-5.3, 6.3)
    axes[0].set_ylabel("mean cumulative total log return from day 0 (bp)", color=INK2, fontsize=8)
    axes[0].legend(loc="lower left", fontsize=8, frameon=False, labelcolor=INK)
    fig.suptitle("Price and NAV after primary large-discount events (discount <= -0.25%), excluding Treasury "
                 "timing-affected events; bands: 95% CI, clustered by week",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def plot_price_share(gm: pd.DataFrame, path: Path, xlim=(-6.0, 6.0)) -> None:
    """Mean price share (filled dot, 95% CI bar) and median (hollow diamond) by group.
    All panels share one x range; an interval running past it ends in an arrow labelled
    with its true endpoint."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    panels = [("category", "Category"), ("size", "Size of discount"), ("formation", "Formation"),
              ("conditions", "Market conditions")]
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.9), facecolor=SURFACE)
    x0, x1 = xlim
    for ax, (term, title) in zip(axes, panels):
        _style(ax)
        sub = gm[gm["predictor"] == term].reset_index(drop=True)
        y = np.arange(len(sub))[::-1]
        labels = []
        for yi, (_, r) in zip(y, sub.iterrows()):
            lo, hi, m = r["ci_low"], r["ci_high"], r["mean_price_share"]
            if np.isfinite(lo):
                ax.plot([max(lo, x0), min(hi, x1)], [yi, yi], color=C_PRICE, lw=2, solid_capstyle="round")
                for end, edge, sign, ha in ((lo, x0, -1, "left"), (hi, x1, 1, "right")):
                    if (end - edge) * sign > 0:
                        ax.annotate("", (edge, yi), xytext=(edge - sign * 0.6, yi),
                                    arrowprops=dict(arrowstyle="->", color=C_PRICE, lw=1.5))
                        ax.annotate(f"{end:.1f}", (edge, yi), xytext=(0, 7), textcoords="offset points",
                                    ha=ha, fontsize=7, color=INK2)
            if np.isfinite(m):
                ax.plot(np.clip(m, x0, x1), yi, "o", color=C_PRICE, ms=8, mec=SURFACE, mew=2, zorder=3)
            if np.isfinite(r["median_price_share"]):
                ax.plot(np.clip(r["median_price_share"], x0, x1), yi, "D", mfc=SURFACE, mec=INK, ms=6,
                        mew=1.2, zorder=4)
            n = int(r["n_narrowed"])
            labels.append(f"{r['level']}\nn={n}, {int(r['n_weeks'])} wk" + ("" if np.isfinite(lo) or n == 0 else ", no CI"))
        ax.set_yticks(y, labels, color=INK, fontsize=8)
        ax.set_ylim(-0.6, len(sub) - 0.4)
        ax.axvline(0, color=INK2, lw=0.6)
        ax.axvline(1, color=INK2, lw=0.6, ls=":")
        ax.set_xlim(x0 - 0.3, x1 + 0.3)
        ax.set_title(title, color=INK, fontsize=10, loc="left")
        ax.set_xlabel("price share (0 = NAV did the work, 1 = price)", color=INK2, fontsize=8)
    handles = [Line2D([], [], color=C_PRICE, marker="o", lw=2, mec=SURFACE, label="mean with 95% CI (clustered by week)"),
               Line2D([], [], ls="", marker="D", mfc=SURFACE, mec=INK, label="median")]
    fig.legend(handles=handles, loc="upper right", ncol=2, fontsize=8, frameon=False, labelcolor=INK)
    fig.suptitle("Secondary summary (mean share; see spec change log 2026-11-30): price share at h = 5, "
                 "narrowed primary events, Treasury timing-affected events excluded",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.subplots_adjust(wspace=0.55)
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


# =========================================================================== primary price-share summaries
# Median, aggregate share and bp contributions: the PRIMARY price-share summaries per the spec.md
# change log (2026-11-30); the mean share and the price_share regression are secondary. First
# written as an exploratory check after the first results were seen, including the medians by
# condition reported in docs/results.md on 2026-11-28. Runs with
# `python analysis.py --price-share-robust`. It uses the existing
# primary events, h = 5, the existing group_5 == "narrowed" filter and the existing RP_5, RN_5,
# dg_5 and price_share_5 (same dividend handling), and summarises them three ways.

ROBUST_STATUS = ("PRIMARY price-share summaries: median, aggregate share, bp contributions "
                 "(spec.md change log 2026-11-30); mean share secondary")
SECONDARY_ROLE = "secondary summary (spec.md change log 2026-11-30); primary: median, aggregate share, bp contributions"
ROBUST_H = 5
ROBUST_BOOT = 10_000
ROBUST_SEED = 42
ROBUST_LIMITED_WEEKS = 10
ROBUST_TERMS = ["category", "size", "formation", "conditions"]
ROBUST_STATS = ["mean_RP_bp", "mean_negRN_bp", "mean_share", "median_share", "agg_share"]


def _point_stats(RP_bp, nRN_bp, dg, share) -> dict:
    with np.errstate(divide="ignore", invalid="ignore"):
        agg = RP_bp.sum() / (dg.sum() * 1e4)
    return {"mean_RP_bp": RP_bp.mean(), "mean_negRN_bp": nRN_bp.mean(), "mean_share": share.mean(),
            "median_share": np.median(share), "agg_share": agg}


def week_bootstrap(RP, RN, dg, share, weeks, n_boot: int = ROBUST_BOOT, seed: int = ROBUST_SEED) -> dict:
    """Point estimates and calendar-week bootstrap draws for one group of events.

    Each resample draws the group's G weeks with replacement (G draws) and keeps every event in
    each drawn week, once per time the week is drawn. All statistics are computed on those pooled
    event rows (never by averaging weekly averages). A fresh generator seeded with `seed` is used
    for every group, so a group's result does not depend on which other groups were run.
    RP, RN and dg are log returns; RP and -RN are reported in bp, shares are unitless.
    """
    RP, RN, dg, share = (np.asarray(v, float) for v in (RP, RN, dg, share))
    n = len(RP)
    codes, uniq = pd.factorize(pd.Series(weeks).astype(str))
    G = len(uniq)
    res = {"n_events": n, "n_weeks": G, "draws": None, "n_invalid": {}}
    if n == 0:
        res.update({k: np.nan for k in ROBUST_STATS})
        res["status"] = "no eligible events"
        return res
    res.update(_point_stats(RP * 1e4, -RN * 1e4, dg, share))
    if G < 2:
        res["status"] = "fewer than 2 weeks: estimate only, no interval"
        return res
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, G, size=(n_boot, G))
    counts = np.bincount((pick + G * np.arange(n_boot)[:, None]).ravel(),
                         minlength=n_boot * G).reshape(n_boot, G).astype(float)
    w = counts[:, codes]                                   # weight of each event in each resample
    N = w.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        draws = {"mean_RP_bp": w @ (RP * 1e4) / N, "mean_negRN_bp": w @ (-RN * 1e4) / N,
                 "mean_share": w @ share / N, "agg_share": (w @ RP) / (w @ dg)}
    order = np.argsort(share, kind="stable")               # weighted median == median of pooled rows
    cum = np.cumsum(w[:, order], axis=1)
    lo_k, hi_k = (N - 1) // 2, N // 2
    j_lo = (cum <= lo_k[:, None]).sum(axis=1)
    j_hi = (cum <= hi_k[:, None]).sum(axis=1)
    draws["median_share"] = (share[order][j_lo] + share[order][j_hi]) / 2
    res["draws"] = draws
    for k, d in draws.items():
        ok = np.isfinite(d)
        res["n_invalid"][k] = int((~ok).sum())
        res[f"{k}_ci_low"], res[f"{k}_ci_high"] = (np.percentile(d[ok], [2.5, 97.5]) if ok.any()
                                                   else (np.nan, np.nan))
    res["status"] = ("limited information: fewer than 10 weeks" if G < ROBUST_LIMITED_WEEKS else "ok")
    return res


def _sign(x) -> int:
    return 0 if not np.isfinite(x) or x == 0 else int(np.sign(x))


def price_share_robust_table(ev: pd.DataFrame, n_boot: int = ROBUST_BOOT, seed: int = ROBUST_SEED) -> pd.DataFrame:
    h = ROBUST_H
    nar_all = ev[ev[f"group_{h}"] == "narrowed"]
    nar = price_share_population(nar_all)
    groups = [(term, lev, nar if term == "all" else nar[nar[term] == lev])
              for term in ["all"] + ROBUST_TERMS
              for lev in (["all narrowed events"] if term == "all" else LEVELS[term])]
    groups.append(("treasury_timing_affected", TIMING_FLAG_LEVEL, nar_all[nar_all["treasury_timing_affected"]]))
    rows = []
    for term, lev, x in groups:
        r = week_bootstrap(x[f"RP_{h}"], x[f"RN_{h}"], x[f"dg_{h}"], x[f"price_share_{h}"], x["week"],
                           n_boot, seed)
        cm = clustered_mean(x[f"price_share_{h}"], x["week"]) if len(x) else {}
        row = {"status": ROBUST_STATUS, "h": h, "predictor": term, "level": lev,
               "n_events": r["n_events"], "n_weeks": r["n_weeks"], "flag": r["status"],
               "mean_dg_bp": x[f"dg_{h}"].mean() * 1e4 if len(x) else np.nan,
               "mean_approx_resid_bp": ((x[f"RP_{h}"] - x[f"RN_{h}"] - x[f"dg_{h}"]).mean() * 1e4
                                        if len(x) else np.nan)}
        for k in ROBUST_STATS:
            row[k] = r[k]
            row[f"{k}_ci_low"] = r.get(f"{k}_ci_low", np.nan)
            row[f"{k}_ci_high"] = r.get(f"{k}_ci_high", np.nan)
        row["mean_share_ci_low_cluster_t"] = cm.get("ci_low", np.nan)
        row["mean_share_ci_high_cluster_t"] = cm.get("ci_high", np.nan)
        row["invalid_bootstrap_draws"] = sum(r["n_invalid"].values())
        signs = {_sign(r[k]) for k in ("mean_share", "median_share", "agg_share")} if len(x) else set()
        row["share_sign_disagreement"] = len(signs) > 1
        rows.append(row)
    out = pd.DataFrame(rows)
    for k in ("mean_share", "median_share", "agg_share"):           # 1 = highest share in predictor
        out[f"rank_{k}"] = np.nan
        for term in ROBUST_TERMS:
            m = (out["predictor"] == term) & (out["n_events"] > 0)
            out.loc[m, f"rank_{k}"] = out.loc[m, k].rank(ascending=False, method="min")
    ranks = out[[f"rank_{k}" for k in ("mean_share", "median_share", "agg_share")]]
    out["rank_differs_across_measures"] = ranks.nunique(axis=1).gt(1) & out["predictor"].ne("all")
    out["bootstrap"] = f"{n_boot} calendar-week resamples within group, seed {seed}, 2.5/97.5 percentiles"
    return out


def treasury_flagged_summary(ev: pd.DataFrame, ev_q5: pd.DataFrame, n_boot: int = ROBUST_BOOT,
                             seed: int = ROBUST_SEED) -> pd.DataFrame:
    """The timing-affected Treasury events, reported separately (spec change log 2026-11-30):
    counts, median share, aggregate share and bp contributions over their narrowed events at h=5."""
    h, rows = ROBUST_H, []
    for thr, e in (("primary -0.25%", ev), ("q5 robustness", ev_q5)):
        fl = e[e["treasury_timing_affected"]] if len(e) else e
        nar = fl[fl[f"group_{h}"] == "narrowed"] if len(fl) else fl
        r = week_bootstrap(nar[f"RP_{h}"] if len(nar) else [], nar[f"RN_{h}"] if len(nar) else [],
                           nar[f"dg_{h}"] if len(nar) else [], nar[f"price_share_{h}"] if len(nar) else [],
                           nar["week"] if len(nar) else [], n_boot, seed)
        row = {"threshold": thr, "h": h, "n_flagged": len(fl),
               "n_flagged_by_fund": "; ".join(f"{k} {v}" for k, v in fl["ticker"].value_counts().sort_index().items())
               if len(fl) else "",
               "first_date": fl["date"].min() if len(fl) else None, "last_date": fl["date"].max() if len(fl) else None,
               "n_flagged_narrowed": len(nar), "n_weeks_narrowed": r["n_weeks"],
               "n_treasury_kept_credit_stress": int(((e["category"] == "Treasury") & (e["date"] < TREASURY_BREAK)
                                                     & ~e["treasury_timing_affected"]).sum()) if len(e) else 0,
               "mean_dg_bp": nar[f"dg_{h}"].mean() * 1e4 if len(nar) else np.nan, "flag": r["status"]}
        for k in ROBUST_STATS:
            row[k] = r[k]
            row[f"{k}_ci_low"] = r.get(f"{k}_ci_low", np.nan)
            row[f"{k}_ci_high"] = r.get(f"{k}_ci_high", np.nan)
        rows.append(row)
    return pd.DataFrame(rows)


def plot_contributions(tab: pd.DataFrame, path: Path) -> None:
    """Signed, diverging stacked bars of mean RP and mean (-RN) per group (log-return bp)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    panels = [("all", "All narrowed events"), ("category", "Category"), ("size", "Discount size"),
              ("formation", "Formation"), ("conditions", "Market conditions")]
    fig, axes = plt.subplots(1, 5, figsize=(16, 4.4), facecolor=SURFACE,
                             gridspec_kw={"width_ratios": [1, 1.2, 1.2, 1, 1.2]})
    vals = tab[["mean_RP_bp", "mean_negRN_bp"]].to_numpy(float)
    pos = np.nansum(np.clip(vals, 0, None), axis=1)
    neg = np.nansum(np.clip(vals, None, 0), axis=1)
    lim = np.nanmax([np.nanmax(pos), -np.nanmin(neg)]) * 1.1
    for ax, (term, title) in zip(axes, panels):
        _style(ax)
        sub = tab[tab["predictor"] == term].reset_index(drop=True)
        y = np.arange(len(sub))[::-1]
        labels = []
        for yi, (_, r) in zip(y, sub.iterrows()):
            labels.append(f"{r['level']}\nn={r['n_events']}, {r['n_weeks']} wk")
            if r["n_events"] == 0:
                ax.text(0, yi, "no events", ha="center", va="center", fontsize=7, color=INK2)
                continue
            left_pos, left_neg = 0.0, 0.0
            for col, color in (("mean_RP_bp", C_PRICE), ("mean_negRN_bp", C_NAV)):
                v = r[col]
                start = left_pos if v >= 0 else left_neg
                ax.barh(yi, v, left=start, height=0.55, color=color, edgecolor=SURFACE, linewidth=1.5)
                if v >= 0:
                    left_pos += v
                else:
                    left_neg += v
            ax.plot(r["mean_dg_bp"], yi, marker="|", color=INK, ms=16, mew=2, zorder=4)
        ax.set_yticks(y, labels, color=INK, fontsize=8)
        ax.set_ylim(-0.6, len(sub) - 0.4)
        ax.axvline(0, color=INK2, lw=0.8)
        ax.set_xlim(-lim, lim)
        ax.set_title(title, color=INK, fontsize=10, loc="left")
        ax.set_xlabel("mean, log-return basis points", color=INK2, fontsize=8)
    handles = [Patch(color=C_PRICE, label="mean RP: ETF price total return"),
               Patch(color=C_NAV, label="mean (-RN): NAV total return, sign flipped"),
               Line2D([], [], ls="", marker="|", color=INK, ms=12, mew=2,
                      label="mean log-gap change dg (= RP - RN only when no distribution occurs)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False, labelcolor=INK)
    fig.suptitle("Primary summary: contributions to gap narrowing at h = 5, narrowed primary events "
                 "(Treasury timing-affected events excluded)",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.subplots_adjust(wspace=0.75)
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def _fmt(est, lo, hi, digits=2) -> str:
    if not np.isfinite(est):
        return "n/a"
    ci = f" [{lo:.{digits}f}, {hi:.{digits}f}]" if np.isfinite(lo) else " [no interval]"
    return f"{est:.{digits}f}{ci}"


def price_share_robust_doc(tab: pd.DataFrame) -> str:
    L = ["# Price-share summaries: median, aggregate share and contributions",
         "",
         "The original plan used the mean price share. The mean proved unreliable because price",
         "share is a ratio that becomes unstable when the gap change is small (mean -0.20 vs median",
         "0.80 in the original results). The switch to the median and aggregate share was logged in",
         "`spec.md` at 19:56 on 2026-11-30 (the new summaries were committed 20:04). It was made after",
         "the first results were seen, including the medians by condition reported in",
         "`docs/results.md` on 2026-11-28. The median share, the aggregate share and the price and NAV",
         "contributions in basis points are now the primary summaries; the mean share and the",
         "price_share regression are secondary. Generated by",
         "`python analysis.py --price-share-robust`.",
         "",
         "## What it does",
         "",
         "- Population: primary events (discount <= -0.25%), h = 5, existing filter",
         "  `group_5 == \"narrowed\"` (log gap narrowed by at least 25% of its starting size), excluding",
         "  the Treasury timing-affected events (Treasury events before 2021-01-11 outside the",
         "  credit-stress window; spec.md change log 2026-11-30). Those are reported in their own row",
         "  and in `data/clean/analysis/treasury_flagged_summary.csv`. Same definitions as the main",
         "  analysis: `RP_5`, `RN_5`, `dg_5`, `price_share_5 = RP_5 / dg_5`, with distributions added",
         "  to both price and NAV returns.",
         "- Summaries of the price share for each group:",
         "  - **median share** (primary): the middle individual-event share;",
         "  - **aggregate share** (primary) = sum(RP) / sum(dg) over the group's events;",
         "  - **contributions** (primary): mean RP and mean (-RN) in log-return basis points;",
         "  - **mean share** (secondary): the average of individual-event shares.",
         "- The aggregate share gives more weight to events with larger gap changes, because each",
         "  event enters in proportion to its dg. It is a different summary, not automatically a",
         "  better estimate: it answers \"what fraction of all the gap narrowing in this group came",
         "  from price\", not \"what is a typical event's share\".",
         f"- Intervals: {ROBUST_BOOT:,} bootstrap resamples, seed {ROBUST_SEED}. Within each group, calendar weeks",
         "  are resampled with replacement (as many draws as the group has weeks); every event in a",
         "  drawn week is kept, once per draw; statistics are computed on the pooled event rows.",
         "  95% intervals are the 2.5th and 97.5th percentiles. The interval for the mean share",
         "  is the bootstrap one; the original week-clustered t interval is kept in the CSV.",
         f"- Groups with fewer than {ROBUST_LIMITED_WEEKS} weeks are flagged as limited information; groups with fewer",
         "  than 2 weeks get an estimate but no interval. Shares are not clipped and no events are",
         "  removed beyond the Treasury timing flag.",
         "- Units in the chart are log-return basis points. Mean RP and mean (-RN) add up to the",
         "  mean of (RP - RN), which equals the mean log-gap change dg only when no distribution",
         "  falls in the window; the difference is reported as `mean_approx_resid_bp` in the CSV.",
         "",
         "## Comparison table (h = 5, narrowed primary events)",
         "",
         "```",
         "Group | Events | Weeks | Median share | Aggregate share | Mean share (secondary) | Flags"]
    for _, r in tab.iterrows():
        name = "All narrowed events" if r["predictor"] == "all" else f"{r['predictor']}: {r['level']}"
        flags = []
        if r["n_events"] == 0:
            flags.append("no eligible events")
        elif r["n_weeks"] < 2:
            flags.append("<2 weeks, no interval")
        elif r["n_weeks"] < ROBUST_LIMITED_WEEKS:
            flags.append("limited information (<10 weeks)")
        if r["share_sign_disagreement"]:
            flags.append("sign disagreement")
        if r["rank_differs_across_measures"]:
            flags.append("rank differs")
        L.append(" | ".join([name, str(r["n_events"]), str(r["n_weeks"]),
                             _fmt(r["median_share"], r["median_share_ci_low"], r["median_share_ci_high"]),
                             _fmt(r["agg_share"], r["agg_share_ci_low"], r["agg_share_ci_high"]),
                             _fmt(r["mean_share"], r["mean_share_ci_low"], r["mean_share_ci_high"]),
                             ", ".join(flags) or "-"]))
    L += ["```", "", "## Contributions (log-return bp, bootstrap 95% intervals)", "", "```",
          "Group | Mean RP | Mean (-RN) | Mean dg"]
    for _, r in tab.iterrows():
        name = "All narrowed events" if r["predictor"] == "all" else f"{r['predictor']}: {r['level']}"
        L.append(" | ".join([name, _fmt(r["mean_RP_bp"], r["mean_RP_bp_ci_low"], r["mean_RP_bp_ci_high"], 1),
                             _fmt(r["mean_negRN_bp"], r["mean_negRN_bp_ci_low"], r["mean_negRN_bp_ci_high"], 1),
                             f"{r['mean_dg_bp']:.1f}" if np.isfinite(r["mean_dg_bp"]) else "n/a"]))
    L += ["```", "", "## Descriptive flags", ""]
    dis = tab[tab["share_sign_disagreement"]]
    L.append("**Sign disagreement** (mean, median and aggregate shares do not all have the same sign): "
             + (", ".join(f"{r.predictor}: {r.level}" if r.predictor != "all" else "all narrowed events"
                          for r in dis.itertuples()) or "none") + ".")
    L.append("")
    L.append("**Rankings within each predictor** (1 = highest share; groups with events only):")
    L.append("")
    for term in ROBUST_TERMS:
        sub = tab[(tab["predictor"] == term) & (tab["n_events"] > 0)]
        orders = {k: " > ".join(sub.sort_values(k, ascending=False)["level"])
                  for k in ("mean_share", "median_share", "agg_share")}
        same = len(set(orders.values())) == 1
        L.append(f"- {term}: " + ("same order under all three summaries: " + orders["mean_share"] if same else
                                  "order changes. Mean: " + orders["mean_share"] + "; median: "
                                  + orders["median_share"] + "; aggregate: " + orders["agg_share"]) + ".")
    L += ["", "These flags are descriptive. A change in order between summaries is not a statistically",
          "established ranking difference; most group intervals overlap. No summary is preferred",
          "because it fits a hypothesis.", "",
          "Outputs: `data/clean/analysis/price_share_robust.csv`, `figures/fig_contributions.png`."]
    return "\n".join(L) + "\n"


def run_price_share_robust(n_boot: int = ROBUST_BOOT, seed: int = ROBUST_SEED) -> int:
    """Writes only price_share_robust.csv, fig_contributions.png and docs/price_share_robustness.md."""
    if not PANEL.exists():
        print(f"{PANEL} not found. Run merge_data.py --offline first.")
        return 1
    rp = add_returns(pd.read_csv(PANEL, parse_dates=["date"]))
    ev = event_table(rp, "event")
    tab = price_share_robust_table(ev, n_boot, seed)
    OUT.mkdir(parents=True, exist_ok=True)
    tab.to_csv(OUT / "price_share_robust.csv", index=False)
    plot_contributions(tab, FIG / "fig_contributions.png")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/price_share_robustness.md").write_text(price_share_robust_doc(tab))
    a = tab[tab["predictor"] == "all"].iloc[0]
    print(f"{ROBUST_STATUS}: {a.n_events} narrowed events, {a.n_weeks} weeks | mean share {a.mean_share:.2f}, "
          f"median {a.median_share:.2f}, aggregate {a.agg_share:.2f}")
    return 0


# =========================================================================== main

def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Day 2 analysis (spec.md sections 7-12).")
    ap.add_argument("--price-share-robust", action="store_true",
                    help="primary price-share summaries (median, aggregate share, bp contributions) only: "
                         "writes price_share_robust.csv, "
                         "fig_contributions.png and docs/price_share_robustness.md, nothing else")
    args = ap.parse_args(argv)
    if args.price_share_robust:
        return run_price_share_robust()
    if not PANEL.exists():
        print(f"{PANEL} not found. Run merge_data.py --offline first.")
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(PANEL, parse_dates=["date"])
    rp = add_returns(panel)

    ev = event_table(rp, "event")
    ev_q5 = event_table(rp, "event_q5")
    ev.to_csv(OUT / "event_outcomes.csv", index=False)
    ev_q5.to_csv(OUT / "event_outcomes_q5.csv", index=False)

    # A. validation
    val = validation_regressions(rp)
    val.to_csv(OUT / "validation_regressions.csv", index=False)
    validation_event_study(rp).to_csv(OUT / "validation_event_study.csv", index=False)

    # B. main analysis + D. honesty checks
    counts = event_counts(ev, ev_q5)
    counts.to_csv(OUT / "event_counts.csv", index=False)
    closure = pd.concat([closure_counts(ev, "primary -0.25%"), closure_counts(ev_q5, "q5 robustness")])
    closure.to_csv(OUT / "closure_groups.csv", index=False)
    # Treasury treatment (spec change log 2026-11-30): timing-affected events leave Figure 1's
    # paths and every price-share summary; they are reported separately.
    ev_ps, ev_q5_ps = price_share_population(ev), price_share_population(ev_q5)
    treasury_flagged_summary(ev, ev_q5).to_csv(OUT / "treasury_flagged_summary.csv", index=False)
    paths = event_paths(rp, ev_ps)
    paths.to_csv(OUT / "event_paths.csv", index=False)

    checks = [("baseline", ev_ps, PRIMARY_H, "conditions"),
              ("R1 q5 threshold", ev_q5_ps, PRIMARY_H, "conditions"),
              ("R2 h=3", ev_ps, 3, "conditions"),
              ("R3 excluding Mar-Apr 2020", ev_ps[~ev_ps["date"].between(*CREDIT)], PRIMARY_H, "conditions"),
              ("R4 credit stress split at 2020-03-23", ev_ps, PRIMARY_H, "conditions_split")]
    gms, regs, pops = [], [], []
    for name, data, h, cterm in checks:
        gms.append(group_means(data, h, name, cterm))
        tab, fit = event_regression(data, h, name, cterm)
        regs.append(tab)
        grp = data[f"group_{h}"]
        pops.append({"result": f"price-share means and event regression: {name}",
                     "population": ("event_q5 events" if data is ev_q5_ps else "primary events")
                     + " excluding Treasury timing-affected events"
                     + (" and 2020-03-01..2020-04-30" if name.startswith("R3") else ""),
                     "h": h, "events": len(data), "weeks": data["week"].nunique(),
                     "excluded_widened": int((grp == "widened").sum()),
                     "excluded_insufficiently_narrowed": int((grp == "insufficiently narrowed").sum()),
                     "used_narrowed": int((grp == "narrowed").sum()),
                     "used_weeks": data.loc[grp == "narrowed", "week"].nunique(),
                     "excluded_treasury_timing_affected": int((ev_q5 if data is ev_q5_ps else ev)["treasury_timing_affected"].sum()),
                     "excluded_by_check": int(len(ev_ps) - len(data)) if name.startswith("R3") else 0,
                     "regression_terms_not_identified": "; ".join(fit.dropped) or "none",
                     "notes": "; ".join(fit.notes)})
    gm_all, reg_all = pd.concat(gms, ignore_index=True), pd.concat(regs, ignore_index=True)
    gm_all[gm_all["check"] == "baseline"].to_csv(OUT / "group_means.csv", index=False)
    reg_all[reg_all["check"] == "baseline"].to_csv(OUT / "event_regression.csv", index=False)
    gm_all.to_csv(OUT / "robustness_group_means.csv", index=False)
    reg_all.to_csv(OUT / "robustness_regressions.csv", index=False)

    # C. all-days regressions
    base, inter = alldays_regressions(rp)
    base.to_csv(OUT / "alldays_regressions.csv", index=False)
    inter.to_csv(OUT / "alldays_interactions.csv", index=False)

    n_days = {h: int(rp[f"RP_{h}"].notna().sum()) for h in HORIZONS}
    pops += [
        {"result": "validation regressions and event study (11A)",
         "population": f"fund-days {VALID_START}..{VALID_END}; event study: each fund's bottom/top 5% of "
                       f"the premium within that window, needing 5 sessions on each side",
         "h": 0, "events": int(val[val.level == 'category']['n_obs'].sum())},
        *[{"result": f"all-days regressions h={h} (11C)", "population": "every fund-day with h later sessions",
           "h": h, "events": n_days[h]} for h in HORIZONS],
        {"result": "approximation check",
         "population": "primary events, h=5: events with a distribution in t+1..t+5",
         "h": 5, "events": int((ev["div_5"] > 0).sum()),
         "notes": f"max |(RP-RN)-dg| = {ev['approx_resid_5'].abs().max() * 1e4:.3f} bp"}]
    pd.DataFrame(pops).to_csv(OUT / "populations.csv", index=False)

    plot_event_paths(paths, FIG / "fig1_event_paths.png")
    plot_price_share(gm_all[gm_all["check"] == "baseline"], FIG / "fig2_price_share.png")

    print(f"primary events: {len(ev)} in {ev['week'].nunique()} weeks | event_q5: {len(ev_q5)} "
          f"in {ev_q5['week'].nunique()} weeks")
    print(f"Wrote tables to {OUT.relative_to(ROOT)}/ and figures to {FIG.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
