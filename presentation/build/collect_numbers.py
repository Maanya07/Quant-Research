#!/usr/bin/env python3
"""Collect every number shown in the deck from repo files at fixed git tags.

Each value is read with `git show <tag>:<path>`, so the deck cites the tagged analysis,
not whatever is in the working tree:
  final-results       the analysis with the Treasury treatment (all results in the deck)
  baseline-pre-rerun  the analysis before the rerun (only the before-vs-after comparison)

Writes presentation/build/numbers.json: {"values": {key: {display, raw, file, tag, ref}},
"tables": {...}}. Nothing outside presentation/ is written.

Run from anywhere:  python3 presentation/build/collect_numbers.py
"""
import io
import json
import math
import re
import subprocess
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PRES = HERE.parent
REPO = PRES.parent
FINAL, BASE = "final-results", "baseline-pre-rerun"
MINUS = "−"
A = "data/clean/analysis/"
MAANYA_DECK = "presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx"


def git_show(tag, path):
    return subprocess.run(["git", "-C", str(REPO), "show", f"{tag}:{path}"],
                          check=True, capture_output=True).stdout


def read_csv(tag, path):
    return pd.read_csv(io.BytesIO(git_show(tag, path)))


def read_text(tag, path):
    return git_show(tag, path).decode("utf-8")


VALUES = {}
TABLES = {}


_LAST_ROW = {"ref": ""}


def put(key, display, raw, file, ref, tag=FINAL):
    if key in VALUES:
        raise KeyError(f"duplicate key {key}")
    if ref.startswith("same row") and _LAST_ROW["ref"]:
        ref = _LAST_ROW["ref"] + ref[len("same row"):]   # spell out the row, so each entry stands alone
    elif ";" in ref:
        _LAST_ROW["ref"] = ref.split(";")[0]
    if isinstance(raw, float) and not math.isfinite(raw):
        raw = None
    VALUES[key] = {"display": display, "raw": raw, "file": file, "tag": tag, "ref": ref}
    return display


# ---------- formatting (the only place numbers are rounded) ----------
def neg(s):
    return s.replace("-", MINUS)


def f2(x):
    return neg(f"{x:.2f}")


def f1(x):
    return neg(f"{x:.1f}")


def s1(x):
    return ("+" if x > 0 else "") + f1(x)


def s2(x):
    return ("+" if x > 0 else "") + f2(x)


def pv(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def ci1(lo, hi):
    return f"[{f1(lo)}, {f1(hi)}]"


def ci2(lo, hi):
    return f"[{f2(lo)}, {f2(hi)}]"


def row(df, **kw):
    sel = df
    for k, v in kw.items():
        sel = sel[sel[k] == v]
    if len(sel) != 1:
        raise ValueError(f"expected one row for {kw}, got {len(sel)}")
    return sel.iloc[0]


def md_table(md, header_start):
    """Rows of the markdown table whose header line starts with header_start."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(header_start):
            out = []
            for l2 in lines[i + 2:]:
                if not l2.strip().startswith("|"):
                    break
                out.append([c.strip() for c in l2.strip().strip("|").split("|")])
            return out
    raise ValueError(f"table not found: {header_start}")


def require(text, snippet, where):
    if snippet not in text:
        raise ValueError(f"expected text not found in {where}: {snippet!r}")


# =====================================================================================
# Primary price-share summaries (final): price_share_robust.csv
# =====================================================================================
PSR_F = A + "price_share_robust.csv"
psr = read_csv(FINAL, PSR_F)
psr_b = read_csv(BASE, PSR_F)


def psr_values(prefix, predictor, level, df=psr, tag=FINAL):
    r = row(df, predictor=predictor, level=level)
    ref = f"row predictor={predictor}, level={level}"
    put(f"{prefix}_n", str(int(r.n_events)), int(r.n_events), PSR_F, ref + "; n_events", tag)
    put(f"{prefix}_weeks", str(int(r.n_weeks)), int(r.n_weeks), PSR_F, ref + "; n_weeks", tag)
    put(f"{prefix}_median", f2(r.median_share), float(r.median_share), PSR_F, ref + "; median_share", tag)
    put(f"{prefix}_median_ci", ci2(r.median_share_ci_low, r.median_share_ci_high),
        [float(r.median_share_ci_low), float(r.median_share_ci_high)], PSR_F,
        ref + "; median_share_ci_low, median_share_ci_high", tag)
    put(f"{prefix}_agg", f2(r.agg_share), float(r.agg_share), PSR_F, ref + "; agg_share", tag)
    put(f"{prefix}_agg_ci", ci2(r.agg_share_ci_low, r.agg_share_ci_high),
        [float(r.agg_share_ci_low), float(r.agg_share_ci_high)], PSR_F,
        ref + "; agg_share_ci_low, agg_share_ci_high", tag)
    put(f"{prefix}_mean", f2(r.mean_share), float(r.mean_share), PSR_F, ref + "; mean_share", tag)
    put(f"{prefix}_mean_ci", ci2(r.mean_share_ci_low, r.mean_share_ci_high),
        [float(r.mean_share_ci_low), float(r.mean_share_ci_high)], PSR_F,
        ref + "; mean_share_ci_low, mean_share_ci_high (bootstrap)", tag)
    put(f"{prefix}_price_bp", s1(r.mean_RP_bp), float(r.mean_RP_bp), PSR_F, ref + "; mean_RP_bp", tag)
    put(f"{prefix}_price_bp_abs", f1(abs(r.mean_RP_bp)), float(r.mean_RP_bp), PSR_F,
        ref + "; mean_RP_bp (absolute value)", tag)
    put(f"{prefix}_price_ci", ci1(r.mean_RP_bp_ci_low, r.mean_RP_bp_ci_high),
        [float(r.mean_RP_bp_ci_low), float(r.mean_RP_bp_ci_high)], PSR_F,
        ref + "; mean_RP_bp_ci_low, mean_RP_bp_ci_high", tag)
    put(f"{prefix}_nav_bp", s1(r.mean_negRN_bp), float(r.mean_negRN_bp), PSR_F, ref + "; mean_negRN_bp", tag)
    put(f"{prefix}_nav_bp_abs", f1(abs(r.mean_negRN_bp)), float(r.mean_negRN_bp), PSR_F,
        ref + "; mean_negRN_bp (absolute value)", tag)
    put(f"{prefix}_nav_ci", ci1(r.mean_negRN_bp_ci_low, r.mean_negRN_bp_ci_high),
        [float(r.mean_negRN_bp_ci_low), float(r.mean_negRN_bp_ci_high)], PSR_F,
        ref + "; mean_negRN_bp_ci_low, mean_negRN_bp_ci_high", tag)
    put(f"{prefix}_dg_bp", f1(r.mean_dg_bp), float(r.mean_dg_bp), PSR_F, ref + "; mean_dg_bp", tag)


psr_values("all", "all", "all narrowed events")
psr_values("calm", "conditions", "calm")
psr_values("rate", "conditions", "rate stress")
psr_values("credit", "conditions", "credit stress")
psr_values("sudden", "formation", "sudden")
psr_values("slow", "formation", "slow buildup")
psr_values("flagged", "treasury_timing_affected", "flagged, excluded from price-share summaries")
psr_values("b_all", "all", "all narrowed events", psr_b, BASE)
psr_values("b_calm", "conditions", "calm", psr_b, BASE)
psr_values("b_rate", "conditions", "rate stress", psr_b, BASE)

# Full primary-summary tables for the backup slides (final)
GROUP_LABEL = {
    ("all", "all narrowed events"): "All narrowed",
    ("category", "Treasury"): "Treasury",
    ("category", "Investment grade"): "Investment grade",
    ("category", "High yield"): "High yield",
    ("category", "Muni"): "Muni",
    ("category", "Emerging markets"): "Emerging markets",
    ("size", "25-50bp"): "25–50 bp",
    ("size", "50-100bp"): "50–100 bp",
    ("size", ">100bp"): "Over 100 bp",
    ("formation", "sudden"): "Sudden",
    ("formation", "slow buildup"): "Slow buildup",
    ("conditions", "calm"): "Calm",
    ("conditions", "credit stress"): "2020 credit stress",
    ("conditions", "rate stress"): "2022 rate stress",
    ("treasury_timing_affected", "flagged, excluded from price-share summaries"): "Flagged Treasury",
}


def summary_rows(keys):
    out = []
    for pred, lev in keys:
        r = row(psr, predictor=pred, level=lev)
        limited = "limited information" in str(r.flag)
        out.append([
            GROUP_LABEL[(pred, lev)] + (" *" if limited else ""),
            f"{int(r.n_events)} ({int(r.n_weeks)})",
            f"{f2(r.median_share)} {ci2(r.median_share_ci_low, r.median_share_ci_high)}",
            f"{f2(r.agg_share)} {ci2(r.agg_share_ci_low, r.agg_share_ci_high)}",
            f2(r.mean_share),
            s1(r.mean_RP_bp),
            s1(r.mean_negRN_bp),
        ])
    return out


SUMMARY_HEAD = ["Group", "Events (weeks)", "Median share [95% CI]", "Aggregate share [95% CI]",
                "Mean", "Price, bp", "NAV, bp"]
TABLES["summary_cat_size"] = {
    "head": SUMMARY_HEAD,
    "rows": summary_rows([("all", "all narrowed events"), ("category", "Treasury"),
                          ("category", "Investment grade"), ("category", "High yield"),
                          ("category", "Muni"), ("category", "Emerging markets"),
                          ("size", "25-50bp"), ("size", "50-100bp"), ("size", ">100bp")]),
    "source": f"{PSR_F} @ {FINAL}: n_events, n_weeks, median_share(+ci), agg_share(+ci), "
              "mean_share, mean_RP_bp, mean_negRN_bp; * = flag 'limited information: fewer than 10 weeks'",
}
TABLES["summary_form_cond"] = {
    "head": SUMMARY_HEAD,
    "rows": summary_rows([("formation", "sudden"), ("formation", "slow buildup"),
                          ("conditions", "calm"), ("conditions", "credit stress"),
                          ("conditions", "rate stress"),
                          ("treasury_timing_affected", "flagged, excluded from price-share summaries")]),
    "source": TABLES["summary_cat_size"]["source"],
}

# =====================================================================================
# Treasury treatment: treasury_flagged_summary.csv, populations.csv, event_counts.csv
# =====================================================================================
TFS_F = A + "treasury_flagged_summary.csv"
tfs = row(read_csv(FINAL, TFS_F), threshold="primary -0.25%")
put("flagged_events", str(int(tfs.n_flagged)), int(tfs.n_flagged), TFS_F, "row threshold=primary -0.25%; n_flagged")
fund_counts = dict(re.findall(r"([A-Z]+) (\d+)", str(tfs.n_flagged_by_fund)))
put("flagged_tlt", fund_counts["TLT"], int(fund_counts["TLT"]), TFS_F, "row primary; n_flagged_by_fund (TLT)")
put("flagged_ief", fund_counts["IEF"], int(fund_counts["IEF"]), TFS_F, "row primary; n_flagged_by_fund (IEF)")
put("treasury_kept_credit", str(int(tfs.n_treasury_kept_credit_stress)), int(tfs.n_treasury_kept_credit_stress),
    TFS_F, "row primary; n_treasury_kept_credit_stress")
put("flagged_narrowed", str(int(tfs.n_flagged_narrowed)), int(tfs.n_flagged_narrowed), TFS_F,
    "row primary; n_flagged_narrowed")
put("flagged_first_date", str(tfs.first_date), str(tfs.first_date), TFS_F, "row primary; first_date")
put("flagged_last_date", str(tfs.last_date), str(tfs.last_date), TFS_F, "row primary; last_date")

POP_F = A + "populations.csv"
pop = read_csv(FINAL, POP_F)
pb = row(pop, result="price-share means and event regression: baseline")
put("kept_events", str(int(pb.events)), int(pb.events), POP_F, "row 'price-share means and event regression: baseline'; events")
put("kept_weeks", str(int(pb.weeks)), int(pb.weeks), POP_F, "same row; weeks")
put("kept_narrowed", str(int(pb.used_narrowed)), int(pb.used_narrowed), POP_F, "same row; used_narrowed")
put("kept_widened", str(int(pb.excluded_widened)), int(pb.excluded_widened), POP_F, "same row; excluded_widened")
put("kept_insuff", str(int(pb.excluded_insufficiently_narrowed)), int(pb.excluded_insufficiently_narrowed),
    POP_F, "same row; excluded_insufficiently_narrowed")
put("kept_not_narrowed", str(int(pb.excluded_widened + pb.excluded_insufficiently_narrowed)), int(pb.excluded_widened + pb.excluded_insufficiently_narrowed),
    POP_F, "same row; excluded_widened + excluded_insufficiently_narrowed")
pop_b = read_csv(BASE, POP_F)
pbb = row(pop_b, result="price-share means and event regression: baseline")
put("b_events", str(int(pbb.events)), int(pbb.events), POP_F, "row baseline; events", BASE)
put("b_narrowed", str(int(pbb.used_narrowed)), int(pbb.used_narrowed), POP_F, "row baseline; used_narrowed", BASE)

EC_F = A + "event_counts.csv"
ec = read_csv(FINAL, EC_F)
ec_all = row(ec, threshold="primary -0.25%", by="ticker", group="ALL")
put("events_all", str(int(ec_all.events)), int(ec_all.events), EC_F, "row primary, ticker, ALL; events")
put("events_all_weeks", str(int(ec_all.weeks)), int(ec_all.weeks), EC_F, "row primary, ticker, ALL; weeks")
for cond, kk in (("credit stress", "credit"), ("rate stress", "rate")):
    put(f"ec_{kk}_events", str(int(ec_all[f"events_{cond}"])), int(ec_all[f"events_{cond}"]), EC_F, f"row primary, ticker, ALL; events_{cond}")
    put(f"ec_{kk}_weeks", str(int(ec_all[f"weeks_{cond}"])), int(ec_all[f"weeks_{cond}"]), EC_F, f"row primary, ticker, ALL; weeks_{cond}")
for t in ("TLT", "IEF"):
    r = row(ec, threshold="primary -0.25%", by="ticker", group=t)
    v = int(r["after_treatment_events_credit stress"])
    put(f"kept_credit_{t.lower()}", str(v), v, EC_F, f"row primary, ticker, {t}; after_treatment_events_credit stress")

# SHY has no primary events, so event_counts.csv omits it; the merge report states 0.
VR_F = "data/clean/validation_report.txt"
vr = read_text(FINAL, VR_F)
m_shy = re.search(r"SHY \(Treasury\): .*?, (\d+) days, (\d+) events, (\d+) event_q5", vr)
put("shy_events", m_shy.group(2), int(m_shy.group(2)), VR_F, "line 'SHY (Treasury): ... 0 events'")
m_days = re.findall(r"\(([A-Za-z ]+)\): 2015-01-02 to 2026-11-18, (\d+) days", vr)
assert len(m_days) == 10 and all(d == "2966" for _, d in m_days)
put("fund_days", f"{10 * 2966:,}", 10 * 2966, VR_F, "10 funds x '2966 days' each (also docs/status_2026-11-30.md, total 29,660)")

ec_rows = []
order = ["SHY", "IEF", "TLT", "IGSB", "LQD", "SHYG", "HYG", "SUB", "MUB", "EMB"]
cat = {"SHY": "Treasury", "IEF": "Treasury", "TLT": "Treasury", "IGSB": "Investment grade",
       "LQD": "Investment grade", "SHYG": "High yield", "HYG": "High yield", "SUB": "Muni",
       "MUB": "Muni", "EMB": "Emerging markets"}
for t in order:
    if t == "SHY":
        ec_rows.append(["SHY", cat[t], "0", "0 / 0 / 0", "0", "0"])
        continue
    r = row(ec, threshold="primary -0.25%", by="ticker", group=t)
    after = int(r.after_treatment_events_calm) + int(r["after_treatment_events_credit stress"]) + int(r["after_treatment_events_rate stress"])
    ec_rows.append([t, cat[t], str(int(r.events)),
                    f"{int(r.events_calm)} / {int(r['events_credit stress'])} / {int(r['events_rate stress'])}",
                    str(int(r.treasury_timing_affected)), str(after)])
after_all = int(ec_all.after_treatment_events_calm) + int(ec_all["after_treatment_events_credit stress"]) + int(ec_all["after_treatment_events_rate stress"])
assert after_all == int(pb.events), (after_all, pb.events)
ec_rows.append(["All", "", str(int(ec_all.events)),
                f"{int(ec_all.events_calm)} / {int(ec_all['events_credit stress'])} / {int(ec_all['events_rate stress'])}",
                str(int(ec_all.treasury_timing_affected)), str(after_all)])
TABLES["event_counts"] = {
    "head": ["Fund", "Category", "Events", "Calm / credit / rate", "Flagged", "Kept"],
    "rows": ec_rows,
    "source": f"{EC_F} @ {FINAL} (threshold 'primary -0.25%', by ticker): events, events_calm, "
              "events_credit stress, events_rate stress, treasury_timing_affected; Kept = sum of "
              "after_treatment_events_* columns. SHY row: data/clean/validation_report.txt ('0 events').",
}

# =====================================================================================
# Event regression and robustness checks: robustness_regressions.csv (final)
# =====================================================================================
RR_F = A + "robustness_regressions.csv"
rr = read_csv(FINAL, RR_F)


def coef(check, term):
    r = row(rr, check=check, term=term)
    return float(r.estimate), float(r.se), float(r.p_value), int(r.n), int(r.n_clusters)


est, se, p, n, ncl = coef("baseline", "conditions[rate stress]")
put("reg_rate", s2(est), est, RR_F, "check=baseline, term=conditions[rate stress]; estimate")
put("reg_rate_se", f2(se), se, RR_F, "same row; se")
put("reg_rate_p", pv(p), p, RR_F, "same row; p_value")
put("reg_n", str(n), n, RR_F, "check=baseline; n")
put("reg_clusters", str(ncl), ncl, RR_F, "check=baseline; n_clusters")
est, se, p, *_ = coef("R3 excluding Mar-Apr 2020", "formation[sudden]")
put("r3_sudden", s2(est), est, RR_F, "check=R3 excluding Mar-Apr 2020, term=formation[sudden]; estimate")
put("r3_sudden_p", pv(p), p, RR_F, "same row; p_value")
sudden_p = [coef(c, "formation[sudden]")[2] for c in
            ["baseline", "R1 q5 threshold", "R2 h=3", "R3 excluding Mar-Apr 2020", "R4 credit stress split at 2020-03-23"]]
rate_p = [coef(c, t)[2] for c, t in
          [("baseline", "conditions[rate stress]"), ("R1 q5 threshold", "conditions[rate stress]"),
           ("R2 h=3", "conditions[rate stress]"), ("R3 excluding Mar-Apr 2020", "conditions[rate stress]"),
           ("R4 credit stress split at 2020-03-23", "conditions_split[rate stress]")]]
rate_est = [coef(c, t)[0] for c, t in
            [("baseline", "conditions[rate stress]"), ("R1 q5 threshold", "conditions[rate stress]"),
             ("R2 h=3", "conditions[rate stress]"), ("R3 excluding Mar-Apr 2020", "conditions[rate stress]"),
             ("R4 credit stress split at 2020-03-23", "conditions_split[rate stress]")]]
put("checks_total", "5", 5, RR_F, "checks: baseline, R1 q5, R2 h=3, R3 excl. Mar-Apr 2020, R4 split (spec.md section 12 plus baseline)")
put("sudden_sig_checks", str(sum(x < 0.05 for x in sudden_p)), sum(x < 0.05 for x in sudden_p), RR_F,
    "count of the 5 checks with formation[sudden] p_value < 0.05")
put("rate_neg_checks", str(sum(x < 0 for x in rate_est)), sum(x < 0 for x in rate_est), RR_F,
    "count of the 5 checks with a negative rate-stress estimate")
put("rate_sig_checks", str(sum(x < 0.05 for x in rate_p)), sum(x < 0.05 for x in rate_p), RR_F,
    "count of the 5 checks with rate-stress p_value < 0.05")

RG_F = A + "robustness_group_means.csv"
rg = read_csv(FINAL, RG_F)
checks = [("baseline", "Baseline (5 days)", "conditions[rate stress]", "conditions[credit stress]"),
          ("R1 q5 threshold", "R1: bottom-5% cutoff", "conditions[rate stress]", "conditions[credit stress]"),
          ("R2 h=3", "R2: 3 days", "conditions[rate stress]", "conditions[credit stress]"),
          ("R3 excluding Mar-Apr 2020", "R3: no Mar–Apr 2020", "conditions[rate stress]", None),
          ("R4 credit stress split at 2020-03-23", "R4: split at 3/23", "conditions_split[rate stress]", "split")]
rob_rows = []
for c, label, rate_term, credit_term in checks:
    se_, _, sp, *_ = coef(c, "formation[sudden]")
    re_, _, rp, *_ = coef(c, rate_term)
    if credit_term is None:
        credit = "not identified"
    elif credit_term == "split":
        b1, _, bp1, *_ = coef(c, "conditions_split[credit stress, before 3/23]")
        b2, _, bp2, *_ = coef(c, "conditions_split[credit stress, from 3/23]")
        credit = f"before {s2(b1)} ({pv(bp1)}); from {s2(b2)} ({pv(bp2)})"
    else:
        ce, _, cp, *_ = coef(c, credit_term)
        credit = f"{s2(ce)} ({pv(cp)})"
    g = row(rg, check=c, predictor="all", level="all narrowed events")
    rob_rows.append([label, f"{s2(se_)} ({pv(sp)})", credit, f"{s2(re_)} ({pv(rp)})",
                     f"{f2(g.mean_price_share)} / {f2(g.median_price_share)}"])
TABLES["robustness"] = {
    "head": ["Check", "Sudden (p)", "Credit stress (p)", "Rate stress (p)", "Mean / median share"],
    "rows": rob_rows,
    "source": f"{RR_F} @ {FINAL}: estimate and p_value for formation[sudden], conditions[credit stress] "
              "(R4: conditions_split[...before/from 3/23]), conditions[rate stress] (R4: conditions_split[rate stress]); "
              f"{RG_F}: mean_price_share, median_price_share for predictor=all.",
}

# =====================================================================================
# Validation against Shim & Todorov: validation_regressions.csv, validation_event_study.csv
# =====================================================================================
VAL_F = A + "validation_regressions.csv"
val = read_csv(FINAL, VAL_F)
val_rows = []
for c in ["Treasury", "Investment grade", "High yield", "Muni", "Emerging markets"]:
    r = row(val, level="category", group=c)
    st = "" if pd.isna(r.shim_todorov_b) else f"{r.shim_todorov_b:.3f}"
    val_rows.append([c, r.funds.replace(",", ", "), f"{r.b_rN_on_rP:.3f}", f"{r.se:.3f}",
                     f"[{r.ci_low:.3f}, {r.ci_high:.3f}]", st or "not reported"])
    key = {"Treasury": "val_tsy", "High yield": "val_hy", "Investment grade": "val_ig",
           "Muni": "val_muni", "Emerging markets": "val_em"}[c]
    put(key, f"{r.b_rN_on_rP:.3f}", float(r.b_rN_on_rP), VAL_F, f"row level=category, group={c}; b_rN_on_rP")
    put(key + "_short", f"{r.b_rN_on_rP:.2f}", float(r.b_rN_on_rP), VAL_F,
        f"row level=category, group={c}; b_rN_on_rP (2 decimals)")
    if st:
        put(key + "_st", st, float(r.shim_todorov_b), VAL_F, f"row level=category, group={c}; shim_todorov_b")
TABLES["validation"] = {
    "head": ["Category", "Funds", "Our slope", "SE", "95% CI", "Shim & Todorov"],
    "rows": val_rows,
    "source": f"{VAL_F} @ {FINAL} (level=category): funds, b_rN_on_rP, se, ci_low, ci_high, shim_todorov_b. "
              "Same-day NAV return on price return, 2017-09-01 to 2020-02-29, Driscoll-Kraay SE, 0 lags.",
}
VES_F = A + "validation_event_study.csv"
ves = read_csv(FINAL, VES_F)
hy_d = row(ves, category="High yield", side="bottom 5% (discount)", k=5)
hy_p = row(ves, category="High yield", side="top 5% (premium)", k=5)
put("ves_hy_disc_price", s1(hy_d.mean_cum_price_bp), float(hy_d.mean_cum_price_bp), VES_F,
    "category=High yield, side=bottom 5% (discount), k=5; mean_cum_price_bp")
put("ves_hy_disc_nav", s1(hy_d.mean_cum_nav_bp), float(hy_d.mean_cum_nav_bp), VES_F, "same row; mean_cum_nav_bp")
put("ves_hy_prem_price", s1(hy_p.mean_cum_price_bp), float(hy_p.mean_cum_price_bp), VES_F,
    "category=High yield, side=top 5% (premium), k=5; mean_cum_price_bp")
put("ves_hy_prem_nav", s1(hy_p.mean_cum_nav_bp), float(hy_p.mean_cum_nav_bp), VES_F, "same row; mean_cum_nav_bp")

# =====================================================================================
# All-days regressions with Driscoll-Kraay and Newey-West: alldays_regressions.csv
# =====================================================================================
AD_F = A + "alldays_regressions.csv"
ad = read_csv(FINAL, AD_F)
ad_rows = []
for c, period, label in [("Treasury", "before 2021-01-11", "Treasury, before 2021-01-11"),
                         ("Treasury", "from 2021-01-11", "Treasury, from 2021-01-11"),
                         ("Investment grade", "full sample", "Investment grade"),
                         ("High yield", "full sample", "High yield"),
                         ("Muni", "full sample", "Muni"),
                         ("Emerging markets", "full sample", "Emerging markets")]:
    cells = [label]
    for h in (1, 5):
        r = row(ad, category=c, period=period, h=h)
        cells.append(f"{f2(r.implied_price_share)} ({r.share_se:.2f} / {r.share_se_nw:.2f})")
    ad_rows.append(cells)
TABLES["alldays"] = {
    "head": ["Category (period)", "1 day: share (DK / NW SE)", "5 days: share (DK / NW SE)"],
    "rows": ad_rows,
    "source": f"{AD_F} @ {FINAL}: implied_price_share, share_se (Driscoll-Kraay), share_se_nw (Newey-West), h = 1 and 5.",
}
ts_rows = []
for period in ("before 2021-01-11", "from 2021-01-11"):
    for h in (1, 5):
        r = row(ad, category="Treasury", period=period, h=h)
        ts_rows.append([period.capitalize(), f"{h}", f"{f2(r.bP)} ({r.bP_se:.2f} / {r.bP_se_nw:.2f})",
                        f"{f2(r.bN)} ({r.bN_se:.2f} / {r.bN_se_nw:.2f})",
                        f"{f2(r.implied_price_share)} ({r.share_se:.2f} / {r.share_se_nw:.2f})"])
TABLES["treasury_split"] = {
    "head": ["Treasury period", "Days ahead", "Price slope (DK / NW SE)", "NAV slope (DK / NW SE)", "Price share (DK / NW SE)"],
    "rows": ts_rows,
    "source": f"{AD_F} @ {FINAL}, category=Treasury, period before/from 2021-01-11, h=1 and 5: bP, bP_se, bP_se_nw, "
              "bN, bN_se, bN_se_nw, implied_price_share, share_se, share_se_nw.",
}
r = row(ad, category="Treasury", period="before 2021-01-11", h=1)
put("tsy_before_bN_h1", f2(r.bN), float(r.bN), AD_F, "Treasury, before 2021-01-11, h=1; bN")
put("tsy_before_bP_h1", f2(r.bP), float(r.bP), AD_F, "Treasury, before 2021-01-11, h=1; bP")
r = row(ad, category="Treasury", period="from 2021-01-11", h=1)
put("tsy_after_bP_h1", f2(r.bP), float(r.bP), AD_F, "Treasury, from 2021-01-11, h=1; bP")

# Muni credit vs rate (H4 evidence)
AI_F = A + "alldays_interactions.csv"
ai = read_csv(FINAL, AI_F)
mu_rows = []
for h in (3, 5):
    for term, label in [("credit stress minus calm", "Credit stress minus calm"),
                        ("rate stress minus calm", "Rate stress minus calm"),
                        ("credit stress minus rate stress", "Credit minus rate stress")]:
        r = row(ai, category="Muni", h=h, kind="share difference", term=term)
        mu_rows.append([f"{h} days", label, s2(r.estimate), pv(r.p_value), pv(r.p_value_nw)])
TABLES["muni"] = {
    "head": ["Horizon", "Difference in implied price share", "Estimate", "p (DK)", "p (NW)"],
    "rows": mu_rows,
    "source": f"{AI_F} @ {FINAL}: category=Muni, kind=share difference, h=3 and 5: estimate, p_value (DK), p_value_nw.",
}
for cond in ("calm", "credit stress", "rate stress"):
    r = row(ai, category="Muni", h=5, kind="implied share", term=cond)
    put(f"muni_share_{cond.split()[0]}", f2(r.estimate), float(r.estimate), AI_F,
        f"category=Muni, h=5, kind=implied share, term={cond}; estimate")
r = row(ai, category="Muni", h=5, kind="share difference", term="credit stress minus rate stress")
put("muni_cr_diff", f2(r.estimate), float(r.estimate), AI_F, "Muni, h=5, credit stress minus rate stress; estimate")
put("muni_cr_p_dk", pv(r.p_value), float(r.p_value), AI_F, "Muni, h=5, credit stress minus rate stress; p_value (Driscoll-Kraay)")
put("muni_cr_p_nw", pv(r.p_value_nw), float(r.p_value_nw), AI_F, "Muni, h=5, credit stress minus rate stress; p_value_nw (Newey-West)")

# =====================================================================================
# Formation paths: event_paths.csv (values at session +5 are quoted in notes)
# =====================================================================================
EP_F = A + "event_paths.csv"
ep = read_csv(FINAL, EP_F)
for form, key in (("sudden", "sudden"), ("slow buildup", "slow")):
    for series in ("price", "nav"):
        r = row(ep, formation=form, k=5, series=series)
        put(f"path_{key}_{series}_k5", s1(r.mean_bp), float(r.mean_bp), EP_F,
            f"formation={form}, k=5, series={series}; mean_bp")
    r = row(ep, formation=form, k=0, series="price")
    put(f"path_{key}_n", str(int(r.n_events)), int(r.n_events), EP_F, f"formation={form}; n_events")
    put(f"path_{key}_weeks", str(int(r.n_weeks)), int(r.n_weeks), EP_F, f"formation={form}; n_weeks")

# =====================================================================================
# Exploratory dollar outcomes: exploratory_group_dollar_outcomes.csv
# =====================================================================================
EX_F = A + "exploratory_group_dollar_outcomes.csv"
ex = read_csv(FINAL, EX_F)


def usd(x):
    return ("+" if x > 0 else MINUS) + f"${abs(x):.2f}"


ex_rows = []
for pred, lev, label in [("all", "all events", "All kept events"), ("conditions", "calm", "Calm"),
                         ("conditions", "credit stress", "2020 credit stress"),
                         ("conditions", "rate stress", "2022 rate stress")]:
    r = row(ex, predictor=pred, level=lev)
    ex_rows.append([label, str(int(r.n_events)), usd(r.price_change_mean), usd(r.nav_change_mean),
                    usd(r.discount_change_mean), f"{int(r.n_smaller)} / {int(r.n_fully_closed)}"])
TABLES["dollar"] = {
    "head": ["Group", "Events", "Price", "NAV", "Discount change", "Smaller / fully gone"],
    "rows": ex_rows,
    "source": f"{EX_F} @ {FINAL}: n_events, price_change_mean, nav_change_mean, discount_change_mean, "
              "n_smaller, n_fully_closed (per $100 of starting NAV, 5 sessions, all closure groups).",
}

# =====================================================================================
# Worked example in the notes: HYG 2016-11-10 (event_outcomes.csv)
# =====================================================================================
EO_F = A + "event_outcomes.csv"
eo = read_csv(FINAL, EO_F)
h = row(eo, ticker="HYG", date="2016-11-10")
assert h.group_5 == "narrowed" and not bool(h.treasury_timing_affected) and float(h.div_5) == 0.0
put("hyg_discount_pct", f"{abs(h.discount) * 100:.2f}%", float(h.discount), EO_F, "ticker=HYG, date=2016-11-10; discount (x100, absolute)")
put("hyg_price_pct", f"{h.RP_5 * 100:.2f}%", float(h.RP_5), EO_F, "same row; RP_5 (x100)")
put("hyg_nav_pct", f"{abs(h.RN_5) * 100:.2f}%", float(h.RN_5), EO_F, "same row; RN_5 (x100, absolute: NAV fell)")
put("hyg_dg_pct", f"{h.dg_5 * 100:.2f}%", float(h.dg_5), EO_F, "same row; dg_5 (x100)")
put("hyg_share", f2(h.price_share_5), float(h.price_share_5), EO_F, "same row; price_share_5")
put("hyg_date", "2016-11-10", "2016-11-10", EO_F, "row ticker=HYG, date=2016-11-10; date")

# =====================================================================================
# Numbers stated in markdown docs (checked against the tagged file text)
# =====================================================================================
DC_F = "docs/data_checks.md"
dc = read_text(FINAL, DC_F)
sd = md_table(dc, "| Fund | Category | Mean before")
sd_rows, sd_map = [], {}
for cells in sd:
    fund, catg, mb, sb, ma, sa, ratio = cells
    ratio = ratio.replace("**", "")
    sd_rows.append([fund, catg, sb, sa, ratio])
    sd_map[fund] = (sb, sa, ratio)
TABLES["sd_break"] = {
    "head": ["Fund", "Category", "SD before", "SD after", "After ÷ before"],
    "rows": sd_rows,
    "source": f"{DC_F} @ {FINAL}, section 1, Evidence 1 table (2020-07-01..2021-01-08 vs 2021-01-11..2021-06-30): "
              "SD before, SD after, SD after / before.",
}
put("tlt_sd_before", sd_map["TLT"][0], sd_map["TLT"][0], DC_F, "section 1, Evidence 1 table, TLT; SD before")
put("tlt_sd_after", sd_map["TLT"][1], sd_map["TLT"][1], DC_F, "section 1, Evidence 1 table, TLT; SD after")
put("lqd_sd_ratio", sd_map["LQD"][2], sd_map["LQD"][2], DC_F, "section 1, Evidence 1 table, LQD; SD after / before")
require(dc, "IEF and TLT spreads fell by about 70% and 80%", DC_F)
put("tlt_drop_pct", "80%", 80, DC_F, "section 1, Evidence 1 bullet: 'IEF and TLT spreads fell by about 70% and 80%'")

slopes = md_table(dc, "| Fund | NAV slope before")
TABLES["nav_catchup"] = {
    "head": ["Fund", "NAV slope before", "NAV slope after", "Correlation before", "Correlation after"],
    "rows": [[c.replace("−", MINUS) for c in r_] for r_ in slopes],
    "source": f"{DC_F} @ {FINAL}, section 1, Evidence 3 table (next-day NAV return on today's log gap, "
              "2018-2019 vs 2021-02 to 2023, all days).",
}
fals = md_table(dc, "| Fund | SD before | SD after |")
TABLES["falsification"] = {
    "head": ["Fund", "Jun–Nov 2023", "Dec 2023–May 2024"],
    "rows": fals,
    "source": f"{DC_F} @ {FINAL}, section 1, Falsification check table (2023-06..2023-11 vs 2023-12..2024-05).",
}
checks_tbl = md_table(dc, "| # | Check | Result | Action |")
TABLES["data_checks"] = {
    "head": ["#", "Check", "Result", "Action"],
    "rows": checks_tbl,
    "source": f"{DC_F} @ {FINAL}, Summary table.",
}
require(dc, "On Om's machine (Python 3.15.0, pandas 3.1.1), all 47 tests pass", DC_F)
put("om_python", "3.15.0", "3.15.0", DC_F, "section 7: 'On Om's machine (Python 3.15.0, pandas 3.1.1)'")

RM_F = "README.md"
rm = read_text(FINAL, RM_F)
require(rm, "Outputs were produced with **Python 3.13.5**", RM_F)
put("final_python", "3.13.5", "3.13.5", RM_F, "Setup: 'Outputs were produced with Python 3.13.5'")

RS_F = "docs/results.md"
rs = read_text(FINAL, RS_F)
require(rs, "LQD on 2020-03-06: price −873bp, NAV −900bp, gap\n+27bp, share −31.8", RS_F)
put("lqd_ex_price", f"{MINUS}873", -873, RS_F, "section 3: 'LQD on 2020-03-06: price -873bp'")
put("lqd_ex_nav", f"{MINUS}900", -900, RS_F, "section 3: 'NAV -900bp'")
put("lqd_ex_gap", "+27", 27, RS_F, "section 3: 'gap +27bp'")
put("lqd_ex_share", f"{MINUS}31.8", -31.8, RS_F, "section 3: 'share -31.8'")
require(rs, "**The median** stays between 0.76 and 0.87, while the mean ranges from −0.48 to 0.43.", RS_F)
put("median_range", "0.76 to 0.87", [0.76, 0.87], RS_F, "section 7: 'The median stays between 0.76 and 0.87'")
require(rs, "before: \u221215.6 (0.041; 6 events, 3 weeks)", RS_F)
put("r4_before_events", "6", 6, RS_F, "section 7, R4 row: 'before: -15.6 (0.041; 6 events, 3 weeks)'")
put("r4_before_weeks", "3", 3, RS_F, "section 7, R4 row: 'before: -15.6 (0.041; 6 events, 3 weeks)'")
put("mean_range", f"{MINUS}0.48 to 0.43", [-0.48, 0.43], RS_F, "section 7: 'the mean ranges from -0.48 to 0.43'")

PSRMD_F = "docs/price_share_robustness.md"
psrmd = read_text(FINAL, PSRMD_F)
disc = psrmd.split("\n\n")[1]
DISCLOSURE = " ".join(disc.split())
require(DISCLOSURE, "The original plan used the mean price share.", PSRMD_F)
cut = DISCLOSURE.index(" Generated by")
put("disclosure_text", DISCLOSURE[:cut], DISCLOSURE[:cut], PSRMD_F,
    "first paragraph, verbatim (the closing 'Generated by ...' command sentence omitted)")
put("orig_mean", f"{MINUS}0.20", -0.20, PSRMD_F, "first paragraph: 'mean -0.20 vs median 0.80 in the original results'")
put("orig_median", "0.80", 0.80, PSRMD_F, "first paragraph: 'median 0.80'")

SPEC_F = "spec.md"
spec = read_text(FINAL, SPEC_F)
require(spec, "1. `d_t ≤ −0.25%` (a fixed 25 basis points, the same for every fund)", SPEC_F)
put("threshold", "0.25%", 0.25, SPEC_F, "section 8, rule 1: d_t <= -0.25%")
require(spec, "- **Primary horizon:** h = 5 sessions.", SPEC_F)
put("horizon", "5", 5, SPEC_F, "section 9: primary horizon h = 5 sessions")
require(spec, "- Sample: 2015-01-02 to 2026-11-18", SPEC_F)
put("sample", "2015-2026", "2015-01-02 to 2026-11-18", SPEC_F, "section 5: 'Sample: 2015-01-02 to 2026-11-18'")
tickers = re.findall(r"^\| (SHY|IEF|TLT|IGSB|LQD|SHYG|HYG|SUB|MUB|EMB) \|", spec, flags=re.M)
assert len(tickers) == 10
put("funds", "10", 10, SPEC_F, "section 4 universe table: 10 tickers")
require(spec, "## 10. Predictors (exactly four)", SPEC_F)
put("predictors", "four", 4, SPEC_F, "section 10: 'Predictors (exactly four)'")
require(spec, "**Credit stress:** 2020-03-01 to 2020-04-30. **Rate stress:** 2022-01-01 to 2022-12-31.", SPEC_F)
require(spec, "BIS Working Paper 975", SPEC_F)
put("bis_wp", "975", 975, SPEC_F, "section 2: 'Shim and Todorov (2021), ... BIS Working Paper 975'")

# Counts written as words on the main slides (restructured deck)
put("sample_span", "2015 to 2026", "2015-01-02 to 2026-11-18", SPEC_F, "section 5: 'Sample: 2015-01-02 to 2026-11-18'")
CATS = ["Treasury", "investment grade", "high yield", "muni", "emerging markets"]
require(spec, "| **Category** | " + ", ".join(CATS[:-1]) + ", " + CATS[-1] + " |", SPEC_F)
put("n_categories", "five", len(CATS), SPEC_F, "section 10, Category: 'Treasury, investment grade, high yield, muni, emerging markets'")
universe = re.findall(r"^\| (SHY|IEF|TLT|IGSB|LQD|SHYG|HYG|SUB|MUB|EMB) \| ([A-Za-z ]+) \|", spec, flags=re.M)
by_cat = {}
for tk, cat in universe:
    by_cat.setdefault(cat.strip(), []).append(tk)
assert len(by_cat) == len(CATS) and sum(map(len, by_cat.values())) == 10, by_cat
TABLES["universe"] = {
    "head": ["Category", "Funds"],
    "rows": [[c, ", ".join(t)] for c, t in by_cat.items()],
    "source": f"{SPEC_F} @ {FINAL}, section 4 universe table (ticker and category).",
}
require(dc, "No data errors were found. The only check that changes the analysis is #1.", DC_F)
assert len(checks_tbl) == 7, checks_tbl
put("n_checks", "Seven", len(checks_tbl), DC_F, "Summary table: 7 checks; 'No data errors were found. The only check that changes the analysis is #1.'")
require(rs, "**Calm vs rate stress holds under all three summaries.**", RS_F)
put("n_summaries", "Three", 3, RS_F, "section 2: 'Calm vs rate stress holds under all three summaries' (median, aggregate, mean)")

# Maanya's $99 / $100 example (presentation/assets deck, slide 2), committed in 73b3a6e
zdeck = zipfile.ZipFile(io.BytesIO(git_show("HEAD", MAANYA_DECK)))
s2xml = zdeck.read("ppt/slides/slide2.xml").decode("utf-8")
s2txt = " ".join(re.findall(r"<a:t\b[^>]*>(.*?)</a:t>", s2xml, flags=re.S))
for snippet in ("ETF price: $99", "Reported NAV: $100", "Starting gap: $1, or 1% of NAV", "$99.50"):
    require(s2txt, snippet, MAANYA_DECK)
put("ex_price", "$99", 99, MAANYA_DECK, "slide 2: 'ETF price: $99'", "HEAD (commit 73b3a6e)")
put("ex_nav", "$100", 100, MAANYA_DECK, "slide 2: 'Reported NAV: $100'", "HEAD (commit 73b3a6e)")
put("ex_gap", "$1", 1, MAANYA_DECK, "slide 2: 'Starting gap: $1, or 1% of NAV'", "HEAD (commit 73b3a6e)")
put("ex_gap_pct", "1%", 1, MAANYA_DECK, "slide 2: 'Starting gap: $1, or 1% of NAV'", "HEAD (commit 73b3a6e)")
put("ex_both", "$99.50", 99.5, MAANYA_DECK, "slide 2: 'Both move: $99.50 / $99.50'", "HEAD (commit 73b3a6e)")

# ---------- extra values for backup slides ----------
for fund in ("SUB", "MUB"):
    rf = row(val, level="fund", group=fund)
    put(f"val_fund_{fund.lower()}", f"{rf.b_rN_on_rP:.2f}", float(rf.b_rN_on_rP), VAL_F, f"row level=fund, group={fund}; b_rN_on_rP")
require(dc, "SUB switched benchmarks on 2021-09-15", DC_F)
put("sub_benchmark_switch", "2021-09-15", "2021-09-15", DC_F, "Limitations: 'SUB switched benchmarks on 2021-09-15'")
ec_tsy = row(ec, threshold="primary -0.25%", by="category", group="Treasury")
put("treasury_events", str(int(ec_tsy.events)), int(ec_tsy.events), EC_F, "row primary, category, Treasury; events")
require(rs, "With 4pm pricing (from 2021-01-11), Treasuries produce zero primary events.", RS_F)
put("tsy_after_zero", "zero", 0, RS_F, "section 6, H5: 'With 4pm pricing (from 2021-01-11), Treasuries produce zero primary events'")
require(rs, "Treasury summaries rest on 4–6 events.", RS_F)
put("tsy_small", "4–6", [4, 6], RS_F, "section 9, item 1: 'Treasury summaries rest on 4-6 events'")
pa = row(pop, result="approximation check")
put("approx_events", str(int(pa.events)), int(pa.events), POP_F, "row 'approximation check'; events")
m_ax = re.search(r"= ([0-9.]+) bp", str(pa.notes))
put("approx_max", f"{float(m_ax.group(1)):.2f}", float(m_ax.group(1)), POP_F, "row 'approximation check'; notes 'max |(RP-RN)-dg| = 0.903 bp'")
val_hy = row(val, level="category", group="High yield")
put("val_hy_ci", f"[{val_hy.ci_low:.3f}, {val_hy.ci_high:.3f}]", [float(val_hy.ci_low), float(val_hy.ci_high)], VAL_F,
    "row level=category, group=High yield; ci_low, ci_high")
put("ief_sd_after", sd_map["IEF"][1], sd_map["IEF"][1], DC_F, "section 1, Evidence 1 table, IEF; SD after")
for snippet, key, disp_ in [
        ("Index data prior to March 1, 2021 is for the Index's standard pricing time of 3pm.", "doc_3pm_end", "March 1, 2021"),
        ("Index data from March 1, 2021 through November 30, 2023 is for a custom 4pm pricing", "doc_4pm_custom_end", "November 30, 2023"),
        ("IEF's report adds that from December 1, 2023 the index's new standard pricing time is 4pm", "doc_4pm_standard", "December 1, 2023"),
        ("TLT moved from NYSE Arca to Nasdaq on 2016-02-02", "tlt_listing", "2016-02-02"),
        ("IEF and SHY moved from NYSE Arca to Nasdaq around 2017-08-01", "ief_listing", "2017-08-01"),
        ("annual shareholder reports (2026-02-28)", "ishares_report_date", "2026-02-28"),
        ("Every Columbus Day and\nVeterans Day closure for 2015–2025 matches", "holidays_range", "2015–2025")]:
    require(dc, snippet, DC_F)
    put(key, disp_, disp_, DC_F, f"text: '{snippet[:70]}...'")
require(spec, "| 2026-11-30 | Clarified section 8, rule 2:", SPEC_F)
require(spec, "This removes 77 of 336 qualifying episodes.", SPEC_F)
put("episodes_blocked", "77", 77, SPEC_F, "change log 2026-11-30: 'removes 77 of 336 qualifying episodes'")
put("episodes_total", "336", 336, SPEC_F, "change log 2026-11-30: 'removes 77 of 336 qualifying episodes'")
require(spec, "Their main sample runs from September 2017 to February 2020", SPEC_F)
put("st_sample", "September 2017 to February 2020", "2017-09..2020-02", SPEC_F, "section 2: 'Their main sample runs from September 2017 to February 2020'")
require(spec, "We extend the sample through November 2026, which covers the 2022 rate shock.", SPEC_F)
put("sample_end_month", "November 2026", "2026-11", SPEC_F, "section 2, item 2")
put("sample_full", "2015-01-02 to 2026-11-18", "2015-01-02..2026-11-18", SPEC_F, "section 5: 'Sample: 2015-01-02 to 2026-11-18'")
require(spec, "- Prices pulled on 2026-11-19.", SPEC_F)
put("prices_pulled", "2026-11-19", "2026-11-19", SPEC_F, "section 5: 'Prices pulled on 2026-11-19'")
SRC_F = "data/raw/nav/SOURCES.md"
srcs = read_text(FINAL, SRC_F)
require(srcs, "Retrieved: 2026-11-19 by Maanya", SRC_F)
put("nav_retrieved", "2026-11-19", "2026-11-19", SRC_F, "'Retrieved: 2026-11-19 by Maanya' (nine original files)")
require(srcs, "First committed: afb299c, 2026-11-26", SRC_F)
put("sub_committed", "2026-11-26", "2026-11-26", SRC_F, "SUB section: 'First committed: afb299c, 2026-11-26'")
require(rm, "pulled 2026-11-19 (SUB 2026-11-26)", RM_F)
put("sub_prices_pulled", "2026-11-26", "2026-11-26", RM_F, "Data: 'cached yfinance closes and dividends, pulled 2026-11-19 (SUB 2026-11-26)'")
for t in ("SHYG", "SUB"):
    m_d = re.search(rf"{t}: (\d+) distribution\(s\) added per dividend_supplements.csv", vr)
    put(f"div_supp_{t.lower()}", m_d.group(1), int(m_d.group(1)), VR_F, f"'{t}: {m_d.group(1)} distribution(s) added per dividend_supplements.csv'")
require(psrmd, "Intervals: 10,000 bootstrap resamples, seed 42.", PSRMD_F)
put("boot_n", "10,000", 10000, PSRMD_F, "'Intervals: 10,000 bootstrap resamples, seed 42'")
put("boot_seed", "42", 42, PSRMD_F, "'Intervals: 10,000 bootstrap resamples, seed 42'")
msg = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%h %s", BASE], capture_output=True, text=True).stdout.strip()
require(msg, "regenerate baseline on Om's machine (floating-point differences only)", f"git log {BASE}")
put("baseline_commit", msg.split()[0], msg.split()[0], f"git log -1 {BASE}", f"commit message: '{msg}'", BASE)
require(spec, "## 3. Hypotheses (set before any results)", SPEC_F)
require(spec, "> **When a bond ETF trades at a large discount, which features of that discount predict whether the gap closes through the ETF price recovering or through the NAV falling?**", SPEC_F)
put("research_question", "When a bond ETF trades at a large discount, which features of that discount predict whether the gap closes through the ETF price recovering or through the NAV falling?", None, SPEC_F, "section 1 (verbatim)")
require(rs, "No other category shows a condition difference with p < 0.4 under either SE type.", RS_F)
put("other_cat_p", "0.4", 0.4, RS_F, "section 5: 'No other category shows a condition difference with p < 0.4 under either SE type'")

# Change log rows (spec.md), summarized on a backup slide
log = spec.split("## Change log", 1)[1]
log_rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in log.splitlines()
            if l.startswith("| 2026")]
TABLES["changelog_raw"] = {"rows": log_rows, "source": f"{SPEC_F} @ {FINAL}, Change log table."}

out = {"tags": {"final-results": subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "final-results^{commit}"],
                                                  capture_output=True, text=True).stdout.strip(),
                "baseline-pre-rerun": subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "baseline-pre-rerun^{commit}"],
                                                       capture_output=True, text=True).stdout.strip()},
       "values": VALUES, "tables": TABLES}
(HERE / "numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {len(VALUES)} values and {len(TABLES)} tables to {HERE / 'numbers.json'}")
