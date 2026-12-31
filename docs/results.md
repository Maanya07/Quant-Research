# Results: how large bond ETF discounts close

Method: `spec.md` (signed 2026-11-30), sections 7–13, with the changes logged in its change log
on 2026-11-30:
- the Treasury timing treatment;
- median, aggregate share and basis-point contributions as the primary price-share summaries;
- Newey-West standard errors next to Driscoll-Kraay.

Everything below is a **historical association** in the 2015-01-02 to 2026-11-18 sample. There
was no out-of-time evaluation, so nothing here measures forecasting accuracy on unseen dates.
**We have not demonstrated reliable prediction.**

Reproduce (see `README.md`):
```
python merge_data.py
python analysis.py
python analysis.py --price-share-robust
python exploratory.py
python -m unittest discover -p "test_*.py"
```
Tables are in `data/clean/analysis/`; `populations.csv` lists the population and exclusions behind
each result.

## Headline

**After a discount of at least 0.25%, price and NAV each did about half of the narrowing over
the next five sessions. The split differed by market conditions:**
- **in calm periods the ETF price rising did most of it;**
- **in the 2022 rate selloff the NAV falling did most of it, while the price also fell.**

Basis: 192 events (126 calendar weeks) whose gap narrowed by at least a quarter. Treasury
timing-affected events are excluded.
- **Overall:** median price share 0.79 [95% CI 0.43, 1.07], aggregate share 0.47 [−0.07, 0.92].
- **Calm:** median 0.99, aggregate 0.81 [0.46, 1.14]. Price +49bp, NAV −11bp.
- **Rate stress:** median −0.67, aggregate −0.51. Price −32bp, NAV −95bp.

None of the other predictors (fund type, discount size, how the discount formed) separates the
groups reliably; most intervals overlap. The 2020 credit-stress estimates rest on 7 calendar
weeks.

## 1. Events and the Treasury treatment

256 primary events (discount ≤ −0.25%) in 146 calendar weeks; 766 q5-robustness events in 341
weeks. Event counts include every event. The treatment changes which events enter
price-share summaries.

**Treasury treatment** (spec change log, 2026-11-30; evidence in `docs/data_checks.md` §1):
- **What is flagged:** Treasury events dated before 2021-01-11 and outside the credit-stress
  window (2020-03-01 to 2020-04-30, spec §10) are `treasury_timing_affected`. The
  evidence strongly suggests that before that date Treasury NAVs were struck at 3pm, an hour
  before the 4pm close, so many of their gaps are likely timing artifacts.
- **Primary events:** 44 flagged (TLT 42, IEF 2; 2015–2020). The 6 Treasury events inside the
  credit-stress window are kept (IEF 2, TLT 4).
- **q5 events:** 238 flagged (IEF 82, SHY 79, TLT 77); 14 kept in credit stress.
- **What the flag excludes:** flagged events leave every price-share summary, the price_share
  regression, the §12 robustness checks, the primary summaries and Figure 1.
- **Where they are reported:** separately in `treasury_flagged_summary.csv`, and as their own
  row in `price_share_robust.csv`.

Primary events by category and condition, before and after the treatment:

| Category | All events: calm / credit / rate | After treatment: calm / credit / rate |
|---|---|---|
| Treasury | 44 / 6 / 0 (50) | 0 / 6 / 0 (6) |
| Investment grade | 19 / 3 / 9 (31) | 19 / 3 / 9 (31) |
| High yield | 58 / 7 / 28 (93) | 58 / 7 / 28 (93) |
| Muni | 16 / 4 / 4 (24) | 16 / 4 / 4 (24) |
| Emerging markets | 41 / 2 / 15 (58) | 41 / 2 / 15 (58) |
| **Total** | **178 / 22 / 56 (256)** | **134 / 22 / 56 (212)** |

- **Closure groups at h = 5 for the 212 kept events:** 192 narrowed by at least a quarter, 6
  narrowed by less, and 14 widened.
- **Across all 256 events:** 234, 7 and 15. "Narrowed" is the spec §9 test, a narrowing of at
  least a quarter; it does not mean the gap closed fully.

## 2. Primary summaries: median, aggregate share and contributions (h = 5)

Population: the 192 kept events that narrowed by at least a quarter. Intervals are 95%
calendar-week bootstrap intervals (10,000 resamples, seed 42). Contributions are mean log
returns in basis points, with distributions added to both price and NAV. Full table and flags:
`docs/price_share_robustness.md`.

| Group | Events (weeks) | Median share | Aggregate share | Price RP, bp | NAV (−RN), bp |
|---|---|---|---|---|---|
| All | 192 (126) | 0.79 [0.43, 1.07] | 0.47 [−0.07, 0.92] | +31 [−4, +67] | +35 [+5, +67] |
| Treasury (credit stress only) | 4 (4) | 1.57 [−7.49, 3.68] | 0.10 [−4.87, 3.61] | +5 | +41 |
| Investment grade | 29 (28) | 0.39 [−3.14, 1.65] | −0.39 [−3.05, 1.39] | −16 | +58 |
| High yield | 85 (65) | 0.80 [0.31, 1.19] | 0.67 [−0.16, 1.28] | +50 | +25 |
| Muni | 19 (19) | 0.88 [0.13, 1.50] | 0.33 [−1.05, 1.33] | +13 | +27 |
| Emerging markets | 55 (55) | 0.94 [0.12, 1.20] | 0.46 [0.01, 0.87] | +36 | +42 |
| 25–50bp | 154 (116) | 0.81 [0.43, 1.12] | 0.48 [−0.02, 0.91] | +26 | +29 |
| 50–100bp | 34 (27) | 0.63 [0.12, 1.07] | 0.26 [−0.79, 0.93] | +26 | +75 |
| >100bp | 4 (3) | 1.08 [−9.48, 2.62] | 1.21 [−9.48, 2.64] | +261 | −45 |
| Slow buildup | 52 (43) | 0.55 [−1.34, 1.26] | 0.26 [−0.93, 1.02] | +18 | +49 |
| Sudden | 140 (97) | 0.82 [0.43, 1.11] | 0.55 [−0.04, 1.04] | +36 | +30 |
| Calm | 128 (91) | **0.99 [0.71, 1.37]** | **0.81 [0.46, 1.14]** | **+49 [+27, +70]** | +11 [−8, +33] |
| Credit stress | 16 (7) | 1.17 [−9.48, 2.95] | 0.63 [−8.29, 2.08] | +80 | +48 |
| Rate stress | 48 (28) | **−0.67 [−1.45, 0.67]** | **−0.51 [−1.49, 0.42]** | −32 [−89, +28] | **+95 [+39, +151]** |
| *Flagged Treasury (excluded)* | 42 (40) | 0.99 [−0.79, 3.38] | 0.79 [−0.72, 2.21] | +32 | +9 |

How to read it:
- **NAV (−RN):** positive means the NAV fell.
- **Share near 1:** the price did the work. **Near 0:** the NAV did. **Negative:** the price
  fell while the gap still narrowed, because the NAV fell more.
- **Limited information:** groups with fewer than 10 weeks (Treasury, >100bp, credit stress).
- **Summaries disagree:** the median, aggregate and mean shares disagree in sign for 11 of the
  14 non-empty groups.
- **Orderings change:** group orderings change between summaries for fund type, size and
  conditions. Formation keeps the same order under all three: sudden above slow. These flags
  are descriptive, not established rankings.

**Calm vs rate stress holds under all three summaries.** The ordering is calm above rate stress
on every one:
- **median** 0.99 vs −0.67;
- **aggregate** 0.81 vs −0.51;
- **mean** (secondary) 0.34 vs −1.70.

The rate-stress median and aggregate intervals do include zero.

**Figure 1** (`fig1_event_paths.png`, 212 kept events, all closure groups) shows, five sessions
after the event:
- **sudden:** price +9bp, NAV −48bp (152 events, 99 weeks);
- **slow buildup:** price +5bp, NAV −51bp (60 events, 47 weeks).

Both intervals are wide. For sudden discounts, the NAV-led average comes from the events that
did not narrow (12 of the 20); across all 20, price fell 221bp and NAV 180bp. Slow buildups
lean on the NAV even among narrowed events.

## 3. Secondary summaries: mean share and the price_share regression

Kept as specified in §11B, now secondary (change log 2026-11-30). The mean is dominated by a few
events with very large ratios. For example, LQD on 2020-03-06: price −873bp, NAV −900bp, gap
+27bp, share −31.8.

- **Mean share:** −0.48 [−1.24, 0.28] across 192 narrowed events, against a median of 0.79.
- **Regression** `price_share ~ category + size + formation + conditions` (192 events, 126 week
  clusters; reference levels investment grade, 25–50bp, slow buildup, calm):
  - **rate stress:** −1.93 (SE 0.76, p = 0.013);
  - **sudden:** +0.43 (p = 0.61);
  - **credit stress:** −5.20 (p = 0.32);
  - **category and size:** no coefficient has p < 0.19;
  - **Treasury coefficient (+6.27, SE 7.31):** rests on 4 events.

## 4. Validation against Shim and Todorov (Sep 2017 – Feb 2020)

Unchanged by the rerun. Same-day regression of NAV return on price return, with SEs clustered by
date:

| Category | Ours | Shim & Todorov |
|---|---|---|
| Treasury | 0.951 (0.013) | 0.941 |
| Investment grade | 0.887 | n/a |
| High yield | 0.459 | 0.545 |
| Muni | 0.485 | n/a |
| Emerging markets | 0.606 | n/a |

In this calm window, the extreme-premium event study shows:
- **Premiums** narrowed mainly through NAV catching up.
- **Discounts** narrowed mainly through price.

## 5. All-days regressions (every fund-day; spec §11C)

`RP(t,h)` and `RN(t,h)` are regressed on `g_t`, and the implied price share is bP / (bP − bN).
Every table reports two standard errors, both with h − 1 lags:
- **Driscoll-Kraay (DK):** scores summed across funds by date.
- **Newey-West (NW):** computed within each fund, with no cross-fund correlation, as §11C
  specifies.

NW is smaller where a category pools several funds, because it ignores their shared-date
correlation. The two are identical for single-fund EM. Treasury is split at 2021-01-11.

| Category (period) | h = 1 share (DK / NW SE) | h = 5 share (DK / NW SE) |
|---|---|---|
| Treasury, before 2021-01-11 | −0.08 (0.52 / 0.48) | 0.09 (1.00 / 0.95) |
| Treasury, from 2021-01-11 | 1.61 (0.78 / 0.72) | 1.90 (2.26 / 2.10) |
| Investment grade | −0.27 (0.68 / 0.54) | 0.07 (0.77 / 0.57) |
| High yield | 0.15 (0.16 / 0.12) | 0.20 (0.17 / 0.13) |
| Muni | 0.14 (0.40 / 0.31) | 0.88 (0.56 / 0.41) |
| Emerging markets | −0.09 (0.29 / 0.29) | −0.09 (0.66 / 0.66) |

- **Treasury before the break:**
  - next-day NAV did the closing: NAV slope bN = 0.64 at h = 1 (DK SE 0.27, NW 0.25);
  - the price slope was about zero: 0.05 (0.30 / 0.28);
  - this matches the 3pm-pricing explanation.
- **Treasury after the break:**
  - price slopes are negative, so the price moves to close gaps: bP −0.93 at h = 1 (0.46 / 0.42);
  - gaps are tiny and every share is imprecise.
- **Across ordinary days:** for IG, HY and EM, gap changes come mainly from NAV (shares well
  below 0.5). Munis are the exception: their share is 0.14 at h = 1 but 0.88 at h = 5. Only high
  yield is estimated precisely.
- **Condition interactions:** munis are the only category whose share differs by condition. At
  h = 5:
  - credit stress 1.40 against calm 0.00, difference p < 0.001 (DK and NW);
  - rate stress −0.97, p = 0.040 DK / 0.026 NW;
  - credit vs rate p < 0.001 at h = 5;
  - at h = 3, credit vs rate p = 0.016 DK / 0.004 NW.

  No other category shows a condition difference with p < 0.4 under either SE type. Each
  Treasury period has only one stress condition, so the other is not identified.

## 6. Hypotheses

| | Verdict | Evidence |
|---|---|---|
| **H1** NAV tracks price closely for Treasuries, much less for HY, muni, EM | **Supported** | Same-day slope 0.95 for Treasuries against 0.46 HY, 0.49 muni and 0.61 EM; IG is in between at 0.89. |
| **H2** Sudden discounts close more through price | **Inconclusive** | Sudden discounts rank above slow ones under all three summaries (median 0.82 vs 0.55, aggregate 0.55 vs 0.26, mean −0.23 vs −1.17), but the intervals overlap widely and the differences are not statistically clear. Only one of five regression checks is significant (R3, excluding March–April 2020: +1.50, p = 0.030, on the secondary mean measure), which does not by itself support H2. |
| **H3** In credit stress, more of the gap closes through NAV | **Not supported; underpowered** | Credit-stress median 1.17 and aggregate 0.63, intervals spanning about −9 to +3, from 7 weeks. All-days: no credit difference for IG, HY or EM, and munis go the opposite way (1.40 vs 0.00). |
| **H4** Credit stress (2020) and rate stress (2022) differ | **Supported for munis only** | All-days muni credit vs rate difference 2.36 at h = 5 (p < 0.001, DK and NW). At the event level, rate stress stands out from calm under every summary, but credit stress is too imprecise to compare with it. |
| **H5** Treasuries rarely reach the threshold, and their gaps close quickly | **Partly supported** | All 50 Treasury primary events predate 2021-01-11, and 44 are flagged as timing-affected. From 2021-01-11, when the evidence strongly suggests 4pm pricing was in place, Treasuries produce zero primary events. Of the 6 kept credit-stress events, 5 narrowed by at least a quarter within one session, but only 4 still had by session 5. |

## 7. Robustness (spec §12; secondary mean regression, `robustness_regressions.csv`)

All checks exclude the Treasury timing-affected events.

| Check | Sudden | Credit stress | Rate stress | Mean / median share |
|---|---|---|---|---|
| Baseline (h = 5) | +0.43 (0.61) | −5.20 (0.32) | **−1.93 (0.013)** | −0.48 / 0.79 |
| R1 q5 threshold | −0.30 (0.59) | −0.03 (0.98) | −2.00 (0.063) | 0.13 / 0.87 |
| R2 h = 3 | −0.26 (0.49) | +0.21 (0.83) | −0.60 (0.13) | 0.43 / 0.80 |
| R3 excluding Mar–Apr 2020 | **+1.50 (0.030)** | not identified | **−1.81 (0.016)** | −0.21 / 0.76 |
| R4 credit split at 2020-03-23 | +0.80 (0.26) | before: −15.6 (0.041; 6 events, 3 weeks) / from: −1.26 (0.63) | **−1.83 (0.017)** | −0.48 / 0.79 |

- **Rate stress:** negative in every check, with p < 0.05 in three of five.
- **Formation:** the sign changes between checks; only R3 is below 0.05.
- **Credit stress:** unstable. Its one significant estimate rests on 6 events in 3 weeks.
- **The median** stays between 0.76 and 0.87, while the mean ranges from −0.48 to 0.43.

## 8. Exploratory: dollar outcomes per $100 of NAV

Exploratory (added after the original results were seen; `exploratory.py`). These are changes
over five sessions per $100 of starting NAV, with distributions added back, for the 212 kept
events, including those that widened:

| Group | Price | NAV | Discount change | Smaller / fully gone |
|---|---|---|---|---|
| All 212 | +$0.10 | −$0.47 | −$0.57 | 199 / 140 |
| Calm (134) | +$0.43 | −$0.15 | −$0.58 | 131 / 94 |
| Credit stress (22) | −$0.66 | −$1.32 | −$0.66 | 17 / 9 |
| Rate stress (56) | −$0.38 | −$0.91 | −$0.53 | 51 / 37 |

The discount shrank by about the same amount in every condition. What differed was whether
price and NAV both fell. The 44 flagged events are reported in their own row of
`exploratory_group_dollar_outcomes.csv`.

## 9. Limitations

1. **Small stress samples.** Credit stress is one episode: 7 calendar weeks, 16 narrowed events.
   Treasury summaries rest on 4–6 events.
2. **The ratio is unstable.** The price share is unbounded, which is why the median and
   aggregate share are now primary (change log 2026-11-30). The change was made after both
   the mean results and the medians by condition had been seen.
3. **RP − RN is only approximately Δg.** 58 primary events have a distribution in the window,
   and the largest difference is 0.90bp. It is reported as `approx_resid_*`.
4. **Timing.** NAV and the close are not struck at the same moment. For Treasuries before
   2021-01-11 the evidence strongly suggests this was a full hour; those events are flagged and
   excluded. The exact date the
   funds' own NAV pricing changed is undocumented (`docs/data_checks.md` §1).
5. **The q5 threshold has look-ahead,** because it uses each fund's whole-sample quantile.
6. **Multiple comparisons.** The rate-stress and muni findings are associations to examine
   further, not confirmed effects.
7. **Single issuer** (iShares); munis rest on two funds.
8. **Previously carried forward,** now resolved in `docs/data_checks.md`:
   - **one-day price spikes:** confirmed real closes, §5;
   - **SUB provenance:** §2 and `data/raw/nav/SOURCES.md`;
   - **SUB dividends:** §3;
   - **EMB's extra distribution:** §4;
   - **Veterans Day 2017 and every 2015–2025 holiday:** §6.

   Fund-history and mandate audit: Not audited in full; listed as a limitation in docs/data_checks.md.

## 10. Outputs

| File | Contents |
|---|---|
| `price_share_robust.csv`, `docs/price_share_robustness.md`, `figures/fig_contributions.png` | Primary summaries |
| `treasury_flagged_summary.csv` | The flagged Treasury events, reported separately |
| `event_outcomes.csv`, `event_outcomes_q5.csv` | One row per event, with `treasury_timing_affected` |
| `event_counts.csv`, `closure_groups.csv` | Counts, all events, with flagged counts |
| `group_means.csv`, `event_regression.csv`, `figures/fig2_price_share.png` | Secondary summaries |
| `robustness_group_means.csv`, `robustness_regressions.csv` | §12 checks |
| `alldays_regressions.csv`, `alldays_interactions.csv` | §11C, DK and NW SEs, Treasury split |
| `validation_regressions.csv`, `validation_event_study.csv` | §11A |
| `event_paths.csv`, `figures/fig1_event_paths.png` | Figure 1 |
| `exploratory_*.csv`, `figures/fig3_exploratory_price_nav_change.png` | Exploratory dollar outcomes |
| `populations.csv` | Population and exclusions behind each result |
