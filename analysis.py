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
  - Daily regressions (validation and all-days): Driscoll-Kraay standard errors. Scores are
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


def event_table(rp: pd.DataFrame, flag: str) -> pd.DataFrame:
    """One row per event (rp[flag] True) with predictors and outcomes at every horizon."""
    ev = rp[rp[flag]].copy()
    ev["week"] = calendar_week(ev["date"]).to_numpy()
    ev["size"] = size_bucket(ev["discount"])
    ev["formation"] = formation(ev["dg_back1"], ev["dg_back5"])
    ev["conditions"] = market_conditions(ev["date"])
    ev["conditions_split"] = market_conditions(ev["date"], split=True)
    cols = ["ticker", "category", "date", "week", "discount", "log_gap", "size", "formation",
            "conditions", "conditions_split", "dg_back1", "dg_back5"]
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
                             "median_fraction_closed": float(np.median(x[f"dg_{h}"] / x["log_gap"].abs()))})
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
                         "status": m["status"]})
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
    return tab, fit


def alldays_regressions(rp: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """spec 11C. Per category and horizon: RP(t,h) = a + bP g_t and RN(t,h) = a + bN g_t,
    estimated jointly so the implied share bP/(bP - bN) has a delta-method SE; then the same
    with condition dummies and g_t x condition interactions (H3, H4)."""
    base_rows, inter_rows = [], []
    for cat in CATEGORY_ORDER:
        for h in HORIZONS:
            d = rp[(rp["category"] == cat)].dropna(subset=[f"RP_{h}", f"RN_{h}"])
            if len(d) < 10:
                continue
            g = d["log_gap"].to_numpy()
            Y = d[[f"RP_{h}", f"RN_{h}"]].to_numpy()
            pop = f"every {cat} fund-day 2015-01-02..2026-11-18 with {h} later sessions"
            # ---- base
            X = np.column_stack([np.ones(len(d)), g])
            B, E, XtX_inv = ols(Y, X)
            V = cov_driscoll_kraay(X, E, d["date"], h - 1, XtX_inv)
            theta = np.r_[B[:, 0], B[:, 1]]           # [aP, bP, aN, bN]
            se = np.sqrt(np.diag(V))
            share, share_se = ratio_share(theta, V, np.array([0, 1, 0, 0.]), np.array([0, 0, 0, 1.]))
            base_rows.append({"category": cat, "h": h, "n_obs": len(d), "n_dates": d["date"].nunique(),
                              "funds": ",".join(sorted(d["ticker"].unique())), "lags": h - 1,
                              "bP": theta[1], "bP_se": se[1], "bN": theta[3], "bN_se": se[3],
                              "implied_price_share": share, "share_se": share_se,
                              "share_ci_low": share - 1.96 * share_se, "share_ci_high": share + 1.96 * share_se,
                              "population": pop})
            # ---- interactions
            cond = market_conditions(d["date"])
            Dc, Dr = (cond == "credit stress").astype(float), (cond == "rate stress").astype(float)
            X = np.column_stack([np.ones(len(d)), g, Dc, Dr, g * Dc, g * Dr])
            k = X.shape[1]
            B, E, XtX_inv = ols(Y, X)
            V = cov_driscoll_kraay(X, E, d["date"], h - 1, XtX_inv)
            theta = np.r_[B[:, 0], B[:, 1]]
            se = np.sqrt(np.diag(V))
            names = ["const", "g", "credit", "rate", "g_x_credit", "g_x_rate"]
            for j, nm in enumerate(names):
                for eq, off in (("RP", 0), ("RN", k)):
                    inter_rows.append({"category": cat, "h": h, "kind": "coefficient", "equation": eq,
                                       "term": nm, "estimate": theta[off + j], "se": se[off + j],
                                       "p_value": 2 * stats.norm.sf(abs(theta[off + j] / se[off + j])),
                                       "n_obs": len(d), "n_credit_days": int(Dc.sum()),
                                       "n_rate_days": int(Dr.sum()), "lags": h - 1, "population": pop})
            sel = {"calm": [1], "credit stress": [1, 4], "rate stress": [1, 5]}
            grads, shares = {}, {}
            for c, idx in sel.items():
                wP, wN = np.zeros(2 * k), np.zeros(2 * k)
                wP[idx] = 1; wN[[i + k for i in idx]] = 1
                s, s_se = ratio_share(theta, V, wP, wN)
                bP, bN = wP @ theta, wN @ theta
                grads[c] = (-bN / (bP - bN) ** 2) * wP + (bP / (bP - bN) ** 2) * wN
                shares[c] = s
                inter_rows.append({"category": cat, "h": h, "kind": "implied share", "equation": "",
                                   "term": c, "estimate": s, "se": s_se,
                                   "p_value": np.nan, "n_obs": len(d), "n_credit_days": int(Dc.sum()),
                                   "n_rate_days": int(Dr.sum()), "lags": h - 1, "population": pop})
            for a, b in [("credit stress", "calm"), ("rate stress", "calm"), ("credit stress", "rate stress")]:
                gdiff = grads[a] - grads[b]
                diff, dse = shares[a] - shares[b], float(np.sqrt(gdiff @ V @ gdiff))
                inter_rows.append({"category": cat, "h": h, "kind": "share difference", "equation": "",
                                   "term": f"{a} minus {b}", "estimate": diff, "se": dse,
                                   "p_value": 2 * stats.norm.sf(abs(diff / dse)), "n_obs": len(d),
                                   "n_credit_days": int(Dc.sum()), "n_rate_days": int(Dr.sum()),
                                   "lags": h - 1, "population": pop})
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
    fig.suptitle("Price and NAV after primary large-discount events (discount <= -0.25%); bands: 95% CI, clustered by week",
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
    fig.suptitle("Price share of gap closing at h = 5, narrowed primary events",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.subplots_adjust(wspace=0.55)
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


# =========================================================================== main

def main() -> int:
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
    paths = event_paths(rp, ev)
    paths.to_csv(OUT / "event_paths.csv", index=False)

    checks = [("baseline", ev, PRIMARY_H, "conditions"),
              ("R1 q5 threshold", ev_q5, PRIMARY_H, "conditions"),
              ("R2 h=3", ev, 3, "conditions"),
              ("R3 excluding Mar-Apr 2020", ev[~ev["date"].between(*CREDIT)], PRIMARY_H, "conditions"),
              ("R4 credit stress split at 2020-03-23", ev, PRIMARY_H, "conditions_split")]
    gms, regs, pops = [], [], []
    for name, data, h, cterm in checks:
        gms.append(group_means(data, h, name, cterm))
        tab, fit = event_regression(data, h, name, cterm)
        regs.append(tab)
        grp = data[f"group_{h}"]
        pops.append({"result": f"price-share means and event regression: {name}",
                     "population": ("event_q5 events" if data is ev_q5 else "primary events")
                     + (" excluding 2020-03-01..2020-04-30" if name.startswith("R3") else ""),
                     "h": h, "events": len(data), "weeks": data["week"].nunique(),
                     "excluded_widened": int((grp == "widened").sum()),
                     "excluded_insufficiently_narrowed": int((grp == "insufficiently narrowed").sum()),
                     "used_narrowed": int((grp == "narrowed").sum()),
                     "used_weeks": data.loc[grp == "narrowed", "week"].nunique(),
                     "excluded_by_check": int(len(ev) - len(data)) if name.startswith("R3") else 0,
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
