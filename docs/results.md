# Day 2 results: how large bond ETF discounts close

Committed on `maanya/day2-analysis` (2ac4dca); the corrections of 2026-11-30 are on
`maanya/day2-followup`. Method: `spec.md` sections 7–12. `spec.md` is still an
**unsigned draft**, so these results should not be presented as a frozen, pre-registered analysis
until both authors sign it off. Everything below is a **historical association** in the
2015-01-02 to 2026-11-18 sample. There was no out-of-time evaluation, so nothing here measures
forecasting accuracy on unseen dates. **We have not demonstrated reliable prediction**: the
results describe what happened after past events, and the predictors explain little of it.

Reproduce:
```
python -m unittest -v test_merge_data test_analysis
python merge_data.py --offline
python analysis.py
```
Tables are in `data/clean/analysis/` and figures in `figures/`. The populations and exclusions
behind each result are in `data/clean/analysis/populations.csv`.

## Headline

There were 256 primary events (discount of at least 0.25%). Within five sessions:
- **234 narrowed materially**: the log gap shrank by at least a quarter of its starting size
  (the spec's "narrowed" group). That is not the same as closing. The exploratory dollar
  follow-up counts 168 of 256 discounts that were gone, or had turned into a premium, by
  session 5, and 242 of 256 that got smaller at all.
- **22 did not narrow materially**: 15 widened and 7 narrowed by less than a quarter.

How the narrowing happened depends on which events are counted:

| Population | ETF price, next 5 sessions | NAV, next 5 sessions | Source |
|---|---|---|---|
| All 256 events | +11bp | −42bp | `event_outcomes.csv`, Figure 1 |
| 234 that narrowed materially | +31bp [95% CI −1, +65] | −31bp [−60, −2] | exploratory robustness check |
| 22 that did not | −205bp | −168bp | `event_outcomes.csv` |

Values are mean total log returns with distributions added back; intervals are calendar-week
bootstrap intervals.

- **Across all 256 events**, the NAV falling did more than the price recovering.
- **Among the 234 that narrowed materially**, price and NAV contributed about equally.
- The difference comes from the 22 other events. These were mostly large market declines, which
  pull the all-event price average down.

So "NAV did most of the narrowing" should not be presented without saying which events it
covers. The intervals are wide.

None of the four predictors reliably explains *which* events narrow through price. The one
association that holds in most checks is that **2022 rate-stress events had a lower price share
than calm-period events**.

The exploratory checks (Section 9) add two observations. Both are descriptive, with wide
intervals:
- In calm periods, the price rise did more of the narrowing.
- In 2022 rate stress, price and NAV both fell, and NAV fell further.

Numbers labelled exploratory come from checks added after these results were seen.

## 1. Events

| | Primary (discount ≤ −0.25%) | q5 robustness (fund's bottom 5%) |
|---|---|---|
| Events | **256** in 146 calendar weeks | **766** in 341 weeks |
| By fund | EMB 58, HYG 58, TLT 46, SHYG 35, LQD 26, MUB 18, SUB 6, IGSB 5, IEF 4, SHY 0 | SHY 97, IEF 88, EMB 86, TLT 81, HYG 79, LQD 77, MUB 69, SHYG 69, IGSB 67, SUB 53 |
| Calm / credit stress / rate stress | 178 / 22 / 56 | 640 / 32 / 94 |
| Credit stress, distinct weeks | **7** | 9 |

- 190 primary events formed suddenly and 66 built up slowly.
- Events by year: 2015 had 40, 2020 had 48, 2022 had 56, and every other year had 5–24.
- Both rules count only the first session of an episode, require the previous event at t−6 or
  earlier, and need 5 sessions on each side (`merge_data.py`, `validation_report.txt`).

## 2. Validation against Shim and Todorov (Sep 2017 – Feb 2020)

Same-day regression of NAV return on price return (`validation_regressions.csv`). Standard errors
are clustered by date across funds.

| Category | b (rN on rP) | SE | Shim & Todorov |
|---|---|---|---|
| Treasury | **0.951** | 0.013 | 0.941 |
| Investment grade | 0.887 | 0.023 | n/a |
| High yield | **0.459** | 0.042 | 0.545 |
| Muni | 0.485 | 0.041 | n/a |
| Emerging markets | 0.606 | 0.026 | n/a |

The Treasury coefficient replicates closely. High yield is in the same neighbourhood but lower;
their sample, data vendors and fund list differ.

Event study (`validation_event_study.csv`; every day in a fund's top or bottom 5% within the
window):
- **Premiums** narrowed mainly through NAV catching up, as Shim and Todorov report. Five sessions
  later the NAV had risen more than the price in every category; for high yield, NAV rose +22bp
  while price fell −2bp.
- **Discounts** in this calm window narrowed mainly through **price**. For high yield, price rose
  +33bp while NAV fell −11bp; for EM, +21bp against −22bp.

## 3. Main event analysis (primary events, h = 5)

**Closure groups** (`closure_groups.csv`). "Narrowed" means the log gap shrank by at least 25% of
its starting size (spec section 9), not that it closed fully.
- At h = 5: 234 narrowed, 7 insufficiently narrowed, 15 widened.
- At h = 1: 208 / 14 / 34.
- At h = 3: 218 / 11 / 27.

Widened and insufficiently narrowed events are excluded from price-share means and the
regression, as the spec requires.

**Price share by group** (`group_means.csv`, Figure 2). These are means with 95% CIs clustered by
week, with medians in the last column.

| Group | n (weeks) | Mean price share [95% CI] | Median |
|---|---|---|---|
| All narrowed | 234 (145) | −0.20 [−0.96, 0.55] | 0.80 |
| Treasury | 46 (44) | 0.96 [−0.94, 2.86] | 0.99 |
| Investment grade | 29 (28) | −1.68 [−4.38, 1.02] | 0.39 |
| High yield | 85 (65) | −0.42 [−1.63, 0.79] | 0.80 |
| Muni | 19 (19) | 0.04 [−1.48, 1.56] | 0.88 |
| Emerging markets | 55 (55) | −0.14 [−1.16, 0.88] | 0.94 |
| Sudden | 176 (115) | −0.02 [−0.87, 0.83] | 0.82 |
| Slow buildup | 58 (48) | −0.75 [−2.05, 0.55] | 0.61 |
| Calm | 170 (110) | 0.52 [−0.22, 1.26] | 0.99 |
| Credit stress | 16 (7) | −3.42 [−11.65, 4.82] | 1.17 |
| Rate stress | 48 (28) | **−1.70 [−3.19, −0.21]** | −0.67 |

**Why the means and medians disagree.** The spec's price share is RP/Δg. When price and NAV both
move hundreds of basis points in the same direction and the gap closes only a little, the ratio
becomes very large. For example, LQD on 2020-03-06 had price −873bp, NAV −900bp and gap +27bp,
giving a share of −31.8. This was verified by hand against the raw panel.

Across narrowed events, the 5th to 95th percentiles of the share run from −9.7 to 4.9, and 66 of
234 have |share| > 3. The means and the regression are therefore dominated by market direction
during the window. The figures show the medians next to the means. Shares are not clipped and the
definition is unchanged.

**Regression** `price_share ~ category + size + formation + conditions` (`event_regression.csv`):
- n = 234 events in 145 week clusters.
- Reference levels: investment grade, 25–50bp, slow buildup, calm.
- Only **rate stress** is distinguishable from zero: −1.90 (SE 0.78, p = 0.016).
- Sudden formation: +0.01 (SE 0.80, p = 0.99).
- Credit stress: −4.17 (SE 3.36, p = 0.22).
- No category or size coefficient has p < 0.17.
- `size[<25bp]` is reported as not identified, because primary events cannot have it.

## 4. All-days regressions (every fund-day, Driscoll–Kraay SE with h−1 lags)

These regress `RP(t,h)` and `RN(t,h)` on `g_t`; the implied price share is bP / (bP − bN)
(`alldays_regressions.csv`).

| Category | h = 1 | h = 5 |
|---|---|---|
| Treasury | −0.00 (SE 0.50) | 0.19 (0.99) |
| Investment grade | −0.27 (0.68) | 0.07 (0.77) |
| High yield | **0.15 (0.16)** | **0.20 (0.17)** |
| Muni | 0.14 (0.40) | 0.88 (0.56) |
| Emerging markets | −0.09 (0.29) | −0.09 (0.66) |

Across ordinary days, gap changes come mainly from NAV movement (shares well below 0.5), but only
high yield is estimated precisely.

With the condition interactions (`alldays_interactions.csv`), **munis are the only category whose
share differs by condition**. At h = 5, the muni credit-stress share is 1.40 against calm 0.00
(difference p < 0.001) and rate-stress is −0.97 (p = 0.04 vs calm). Credit versus rate differs
at h = 3 (p = 0.02) and h = 5 (p < 0.001), but not at h = 1. No other category shows a condition
difference with p < 0.4.

## 5. Hypotheses

| | Verdict | Evidence |
|---|---|---|
| **H1** NAV tracks price closely for Treasuries, much less for HY, muni, EM | **Supported** | b = 0.95 Treasury against 0.46 HY, 0.49 muni, 0.61 EM. IG sits in between at 0.89. |
| **H2** Sudden discounts close more through price | **Not supported** | Sudden minus slow is +0.01 (p = 0.99). The sign flips across robustness checks (−0.34 to +1.00), and no check has p < 0.13. Median shares are 0.82 sudden vs 0.61 slow, but that difference is not tested in the spec. Figure 1 paths look alike for both. |
| **H3** In credit stress, more of the gap closes through NAV | **Not supported; underpowered** | The event-level credit coefficient is −4.17 (p = 0.22) from 16 narrowed events in 7 weeks. In the all-days regressions, HY, IG and EM show no credit difference, and munis go the *opposite* way (price share 1.40 vs 0.00). |
| **H4** Credit stress (2020) and rate stress (2022) differ | **Supported for munis only** | All-days muni credit vs rate difference: 2.36 at h = 5 (p < 0.001) and 1.28 at h = 3 (p = 0.02). The event-level credit and rate coefficients are not distinguishable from each other. |
| **H5** Treasuries rarely reach the threshold, and their gaps close quickly | **Partly** | SHY has 0 events and IEF 4, but TLT has 46. Treasury gaps narrowed by at least a quarter by h = 1 in 88% of events, against 80% for the other categories. **All 50 Treasury events predate 2021-01-11**, the unexplained TLT/IEF premium break (see limitations). |

## 6. Robustness (spec section 12; `robustness_group_means.csv`, `robustness_regressions.csv`)

Coefficients are relative to the reference levels.

| Check | Sudden | Credit stress | Rate stress |
|---|---|---|---|
| Baseline (h = 5) | +0.01 (p 0.99) | −4.17 (0.22) | **−1.90 (0.016)** |
| R1 q5 threshold | −0.25 (0.67) | +0.20 (0.84) | −1.94 (0.069) |
| R2 h = 3 | −0.34 (0.46) | +0.14 (0.86) | −0.61 (0.13) |
| R3 excluding Mar–Apr 2020 | +1.00 (0.14) | not identified (no events) | **−1.88 (0.013)** |
| R4 credit split at 2020-03-23 | +0.34 (0.63) | before: −14.6 (0.075; 6 events, 3 weeks) / from: −0.32 (0.74; 10 events, 4 weeks) | **−1.82 (0.020)** |

- **Formation** (H2 is null throughout): nothing changes.
- **Credit stress:** the coefficient is noisy and its sign changes between checks. Before 3/23 it
  is very negative, but that rests on 6 events in 3 weeks.
- **Rate stress:** negative in every check. It is significant at 5% in three of five, weaker under
  q5 (p = 0.07), and smaller and insignificant at h = 3.
- **Overall share:**
  - The overall mean price share is fragile: −0.20 at baseline, 0.48 under q5, 0.40 at h = 3, and
    0.03 excluding March–April 2020.
  - The median is stable at 0.74–0.95.
  - The mean is not a robust summary of this ratio.

## 7. Limitations and open data issues

1. **The price-share ratio is unstable.** It is undefined at Δg = 0 and explodes when the gap
   closes only slightly during a large common move. The spec's averages and OLS are dominated by a
   few such events. A decision for the authors, to be logged in the change log *before* looking
   at new results: keep the spec definition and report medians, or move to a bounded attribution
   (for example, contributions in bp of initial NAV, as in the earlier plan).
2. **RP − RN is not exactly Δg.** 58 primary events have a distribution in t+1..t+5, and the
   largest difference is 0.90bp. Among narrowed events, price share + NAV share differs from 1 by
   up to 0.031. Both are reported (`approx_resid_*`), not hidden.
3. **Credit stress is one episode:** 7 calendar weeks (16 narrowed primary events). The confidence
   intervals reflect clustering by week, but this is still one crisis.
4. **Treasury events and the 2021-01-11 break.** Every Treasury event predates the unexplained
   TLT/IEF premium break. The pre-2021 Treasury discounts may partly be a NAV-timing artefact, and
   H5 conclusions should be read with that in mind. The cause is still undocumented
   (`data/clean/day1_notes.md`).
5. **Timing:** NAV and the closing price are not struck at the same moment. The closing price is
   the last trade (yfinance), not the 4pm bid/ask midpoint.
6. **Data corrections:**
   - Two SUB distributions (2016-03-01, 2016-04-01) were missing from the yfinance cache, the same
     gap as SHYG had. They were verified in three official iShares sources and added to
     `data/corrections/dividend_supplements.csv`; existing rows are unchanged.
   - EMB's extra distribution since 2015 is 2024-12-30, a third December 2024 income distribution
     that appears in iShares' official record. It is not a duplicate.
7. **Carried forward, not investigated here:**
   - The one-day price spikes (MUB 2016-07-07 and 2018-10-23, SHY 2017-10-04) are not confirmed
     against a second source.
   - `SUB.xls` has no entry in `data/raw/nav/SOURCES.md`. Its content checks out: the official
     iShares workbook, holdings dated 2026-11-25, daily NAV 2008-11-05..2026-11-25.
   - The Veterans Day 2017 check on SIFMA's archive is still pending.
   - The fund-history and mandate audit is still pending.
8. **The q5 threshold has look-ahead,** because it uses each fund's whole-sample quantile. Its 766
   events include 574 shallower than −0.25%; SHY's cutoff is −0.01%.
9. **Multiple comparisons.** Many group and interaction tests are reported. The rate-stress and
   muni findings are associations to examine further, not confirmed effects.
10. **Single issuer** (iShares), and munis rest on two funds.

## 8. Outputs

| File | Contents |
|---|---|
| `data/clean/analysis/event_outcomes.csv` | One row per primary event: four predictors, RP/RN/Δg, approximation residual, distributions, price and NAV share, and closure group at h = 1, 3, 5. Values are log units (×10⁴ = bp). |
| `data/clean/analysis/event_outcomes_q5.csv` | Same, for q5 events |
| `data/clean/analysis/event_counts.csv` | Events and distinct weeks, by fund and category × condition, both thresholds |
| `data/clean/analysis/closure_groups.csv` | Narrowed / insufficiently narrowed / widened counts by predictor and h |
| `data/clean/analysis/group_means.csv`, `event_regression.csv` | Baseline price-share means and regression |
| `data/clean/analysis/robustness_group_means.csv`, `robustness_regressions.csv` | All five specifications side by side |
| `data/clean/analysis/alldays_regressions.csv`, `alldays_interactions.csv` | Spec 11C |
| `data/clean/analysis/validation_regressions.csv`, `validation_event_study.csv` | Spec 11A |
| `data/clean/analysis/event_paths.csv` | Figure 1 data |
| `data/clean/analysis/populations.csv` | Population, exclusions and unidentified terms behind each result |
| `figures/fig1_event_paths.png` | Mean price and NAV paths, sudden vs slow |
| `figures/fig2_price_share.png` | Price share by group, with means, 95% CIs and medians |

## 9. Exploratory checks added after the results were seen (2026-11-30)

**Exploratory.** Both checks below were added after the results above had been seen. They are
not part of the pre-specified analysis in `spec.md`. They change no rule, definition or earlier
output, and should be presented as exploratory.

- **Price-share robustness:** [docs/price_share_robustness.md](price_share_robustness.md)
  (`python analysis.py --price-share-robust`).
  - For the 234 materially narrowed events at h = 5, it compares the mean, median and aggregate
    price share, with calendar-week bootstrap intervals.
  - `figures/fig_contributions.png` shows the mean price and NAV contributions.
  - The three summaries often disagree in sign, and group rankings change between them. These
    flags are descriptive, not established differences.
- **Price, NAV and discount changes per $100 of starting NAV:** `exploratory.py`. Outputs are
  `data/clean/analysis/exploratory_*.csv` and `figures/fig3_exploratory_price_nav_change.png`.
  It covers all 256 events, including those that widened, and has no separate write-up.
