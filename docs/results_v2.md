# Version 2 results: tests A-D

- **Plan:** spec.md section 18, commit `fbd36f20983e182645eea05243c79e6abde62376`, 2026-12-30 19:06:07 −0500,
  pushed to `origin/v2-analysis`.
- **Run:** 2026-12-30, after that commit. No 2012-2014 price was downloaded or opened before it. Section 18.1 of
  the plan lists earlier contact with pre-2015 data.
- **Status:** A-C were specified after the main results were seen. D was specified before its data was examined.
- **Code:** `v2_a_difference.py`, `v2_b_rates.py`, `v2_c_flows.py`, `v2_d_taper.py`, with shared helpers in
  `v2_common.py`. Outputs are in `data/clean/analysis/v2/` and `figures/v2/`.
- No version 1 data, definition, result or output file was changed.

## Verdicts

| Test | Prediction | Primary result | Verdict |
|---|---|---|---|
| A | The NAV contributes more in the 2022 rate stress than in calm | +83.5bp (22.9 to 141.2), p = 0.006 | **Held** |
| B | NAVs fall more after bigger rate jumps (positive slope) | −2.28bp per bp of yield (−8.65 to 4.09), p = 0.480 | **Failed** |
| C | Shares outstanding fall after discounts, relative to other windows | −1.38% of shares (−1.87 to −0.87), p < 0.0002 | **Held** |
| D | In the 2013 taper tantrum, discounts close mainly through the NAV | 13 narrowed events in 7 calendar weeks; at least 10 weeks were required | **Underpowered** |

"Failed" means the prediction was not confirmed, not that the opposite is true. "Underpowered" means that no
conclusion is drawn. Four primary tests were run, with no adjustment for multiple tests. No event lacked an
outcome, so none was removed for that reason, and no bootstrap draw was undefined. Intervals are 95%.

**What this means for the paper's interpretation**
- A supports the paper's main comparison, but it uses the same data and largely confirms a relationship already seen.
- B does not support lagging NAVs as the explanation. Within the 2022 rate stress, the slope is clearly
  negative, the opposite of what was predicted.
- C shows that shares outstanding fall after discounts relative to other windows, which is what redemptions would
  produce. The gap appears in calm markets and in rate stress, so it does not by itself explain why the two differ.
- D neither confirms nor contradicts the pattern outside 2022. The paper still rests on one rate shock.

## A. Is the calm vs 2022 rate-stress difference significant?

**Verdict: held.** Narrowed events: calm 128 in 91 weeks, rate stress 48 in 28 weeks. Rate stress minus calm:

| Statistic | Estimate | 95% interval | p | Events | Weeks |
|---|---|---|---|---|---|
| **Primary: mean NAV contribution** | 83.5bp | 22.9 to 141.2 | 0.006 | 176 | 119 |
| Mean price contribution | −81.1bp | −141.2 to −18.7 | 0.010 | 176 | 119 |
| Median price share | −1.66 | −2.57 to −0.30 | 0.003 | 176 | 119 |
| Aggregate price share | −1.32 | −2.34 to −0.34 | 0.007 | 176 | 119 |

Levels in each group:

| Statistic | Estimate | 95% interval | Events | Weeks |
|---|---|---|---|---|
| Calm: mean NAV contribution | 11.5bp | −8.3 to 32.6 | 128 | 91 |
| Calm: mean price contribution | 49.0bp | 27.0 to 70.2 | 128 | 91 |
| Calm: median price share | 0.99 | 0.71 to 1.37 | 128 | 91 |
| Calm: aggregate price share | 0.81 | 0.46 to 1.14 | 128 | 91 |
| Rate stress: mean NAV contribution | 95.0bp | 38.7 to 149.1 | 48 | 28 |
| Rate stress: mean price contribution | −32.1bp | −88.0 to 27.1 | 48 | 28 |
| Rate stress: median price share | −0.67 | −1.45 to 0.67 | 48 | 28 |
| Rate stress: aggregate price share | −0.51 | −1.48 to 0.41 | 48 | 28 |

- The calm levels equal version 1's. The rate-stress intervals differ slightly from version 1's because one
  random generator serves both groups, as the plan requires.
- `exploratory_dollar_regressions.csv` already showed a related difference (p about 0.004) before this test was written.
- Figure: `figures/v2/v2_a_difference.png`.

## B. Do NAVs fall more after bigger rate jumps?

**Verdict: failed.** The slope is slightly negative and its interval includes zero. All 212 kept events in 127
weeks are used. Slopes are bp of NAV contribution (NAV fall over 5 sessions) per bp rise in the 10-year yield:

| Statistic | Estimate | 95% interval | p | Events | Weeks |
|---|---|---|---|---|---|
| **Primary: all events** | −2.28 | −8.65 to 4.09 | 0.480 | 212 | 127 |
| With asset-class fixed effects | −2.83 | −9.62 to 3.95 | 0.410 | 212 | 127 |
| Events outside rate stress | −2.02 | −9.04 to 4.99 | 0.570 | 156 | 98 |
| Rate-stress events | −10.36 | −14.98 to −5.74 | < 0.0001 | 56 | 29 |
| Rate stress minus other events | −8.34 | −16.74 to 0.06 | 0.052 | 212 | 127 |

- **The rate-stress slope contradicts the prediction.** Among 2022 events, a larger event-day
  yield rise went with a smaller, not larger, NAV fall over the next week. This is a secondary result and does not change the verdict.
- The difference between the two slopes just misses the 5% level (p = 0.052).
- No event was dropped for a missing yield. Ten events have a rate change that spans more than one weekday.
- The yield is observed at about 3:30 PM, per the Treasury's current method (`data/raw/fred/SOURCES.md`).
- The test uses only the event-day change in one yield. It does not rule out lagging NAVs of other kinds.
- Figure: `figures/v2/v2_b_rates.png`.

Other coefficients:

| Statistic | Estimate | 95% interval | p | Events | Weeks |
|---|---|---|---|---|---|
| Primary: constant | 52.6bp | 3.1 to 102.1 | 0.037 | 212 | 127 |
| Fixed effects: constant (Investment grade) | 72.4bp | −6.2 to 151.0 | 0.071 | 212 | 127 |
| Fixed effects: Treasury vs investment grade | −0.9bp | −150.1 to 148.3 | 0.990 | 212 | 127 |
| Fixed effects: High yield vs investment grade | −44.4bp | −123.9 to 35.0 | 0.270 | 212 | 127 |
| Fixed effects: Muni vs investment grade | −0.2bp | −91.0 to 90.6 | 0.996 | 212 | 127 |
| Fixed effects: Emerging markets vs investment grade | 2.1bp | −74.3 to 78.4 | 0.957 | 212 | 127 |
| Interaction: constant (outside rate stress) | 34.5bp | −21.3 to 90.2 | 0.223 | 212 | 127 |
| Interaction: rate-stress indicator | 104.3bp | 26.8 to 181.9 | 0.009 | 212 | 127 |

**Not in the plan, added by the independent check:** the sign of the primary slope depends on March 2020. Without
the single week of 2020-03-09 the slope is +0.17 (−5.38 to 5.72). Without all of March and April 2020 it is
+0.59 (−2.33 to 3.50). The verdict is *failed* in both cases.

## C. Do authorized participants redeem shares after discounts?

**Verdict: held.** Over the 5 sessions after a discount event, shares outstanding fell by 0.90% on average. In other
windows of the same funds they rose by 0.47%. Differences, event minus non-event windows, in % of shares:

| Statistic | Estimate | 95% interval | p | Events | Weeks |
|---|---|---|---|---|---|
| **Primary: all conditions** | −1.38% | −1.87 to −0.87 | < 0.0002 | 212 | 127 |
| Calm | −1.25% | −1.84 to −0.65 | < 0.0002 | 134 | 91 |
| Credit stress (underpowered) | −3.72% | −6.09 to −1.44 | < 0.0002 | 22 | 7 |
| Rate stress | −1.78% | −2.59 to −0.93 | < 0.0002 | 56 | 29 |
| Unshifted alignment, all conditions | −2.07% | −2.57 to −1.55 | < 0.0002 | 212 | 127 |
| Adjusted for fund mix, all conditions | −1.43% | −1.94 to −0.91 | < 0.0002 | 212 | 127 |

- Non-event windows: 24,005 in 619 weeks (calm 22,145 in 560, credit stress 169 in 8, rate stress 1,691 in 52).
- Nine non-event windows, one per fund, were dropped because they need a row after 2026-11-18. No event window was dropped.
- Credit stress has 7 event weeks, so it is underpowered and no conclusion is drawn from it.

Average change in shares:

| Statistic | Estimate | 95% interval | Events | Weeks |
|---|---|---|---|---|
| Event windows, all conditions | −0.90% | −1.40 to −0.40 | 212 | 127 |
| Non-event windows, all conditions | 0.47% | 0.39 to 0.55 | 212 | 127 |
| Event windows, calm | −0.83% | −1.42 to −0.22 | 134 | 91 |
| Non-event windows, calm | 0.42% | 0.34 to 0.50 | 134 | 91 |
| Event windows, credit stress | −1.70% | −3.74 to 0.37 | 22 | 7 |
| Non-event windows, credit stress | 2.02% | 1.39 to 2.96 | 22 | 7 |
| Event windows, rate stress | −0.76% | −1.58 to 0.09 | 56 | 29 |
| Non-event windows, rate stress | 1.01% | 0.68 to 1.37 | 56 | 29 |

- In rate stress, the average change after events is not clearly different from zero on its own (−1.58% to 0.09%). The
  difference there also reflects share growth in the other windows (+1.01%).
- **What it does not show.** Investors selling the ETF could cause both the discount and the redemptions. The test
  does not show that redemptions closed the discounts.
- **Timing of the share count.** The iShares documents we could read do not settle it. A May 2024 supplement to the
  iShares Trust statement of additional information
  (https://www.sec.gov/Archives/edgar/data/1100663/000119312524146248/d836723d497.htm) says new shares are generally
  issued one business day after the trade date for some funds and two for others. That fits a lag in the count, but no document
  says when the reported count changes. The iShares product page refused automated access, and the
  annual report we tried was too large to read. The data file's own disclaimer sheet does not mention it. The primary
  alignment was fixed in the plan either way, and both alignments give the same sign.
- **Not in the plan, added by the independent check:** HYG is an exception. Its average share change after events is
  slightly positive (+0.05%, median −0.82%).
- Figure: `figures/v2/v2_c_flows.png`.

## D. Does the pattern appear in the 2013 taper tantrum?

**Verdict: underpowered.** The window 2013-05-22 to 2013-09-18 has 19 events. Of these, 13 narrowed, in 7
calendar weeks, and the plan required at least 10. The estimates are reported below, but no conclusion is drawn from them.

| Part of the prediction | Result | Met? |
|---|---|---|
| 1. Mean NAV contribution is positive, interval excludes zero | +82.8bp (−14.6 to 182.3), p = 0.120 | No |
| 2. Aggregate price share is below 0.5 (point estimate) | −0.12 (−1.16 to 1.20) | Yes |

Without the 10-week rule the verdict would have been *failed*, because part 1 is not met.

Narrowed events in the window:

| Statistic | Estimate | 95% interval | p | Events | Weeks |
|---|---|---|---|---|---|
| Mean NAV contribution (primary, part 1) | 82.8bp | −14.6 to 182.3 | 0.120 | 13 | 7 |
| Aggregate price share (primary, part 2) | −0.12 | −1.16 to 1.20 | - | 13 | 7 |
| Mean price contribution | −8.8bp | −93.1 to 87.2 | 0.877 | 13 | 7 |
| Median price share | 0.56 | −1.22 to 1.17 | - | 13 | 7 |
| Mean price share | −0.65 | −2.09 to 0.92 | - | 13 | 7 |

The median price share is below 0.99, the 2015-2026 calm median, but its interval includes 0.99.

Narrowed 2012-2014 events outside the window, for description only:

| Statistic | Estimate | 95% interval | p | Events | Weeks |
|---|---|---|---|---|---|
| Mean NAV contribution | 8.6bp | −11.2 to 27.7 | 0.402 | 46 | 35 |
| Aggregate price share | 0.85 | 0.46 to 1.18 | - | 46 | 35 |
| Mean price contribution | 49.3bp | 23.4 to 77.6 | < 0.0002 | 46 | 35 |
| Median price share | 0.87 | 0.68 to 1.18 | - | 46 | 35 |
| Mean price share | 0.65 | 0.22 to 1.08 | - | 46 | 35 |

Events in the window by fund:

| Fund | Events | Narrowed | Insufficiently narrowed | Widened |
|---|---|---|---|---|
| HYG | 5 | 4 | 0 | 1 |
| LQD | 3 | 2 | 0 | 1 |
| IGSB | 0 | 0 | 0 | 0 |
| MUB | 3 | 0 | 0 | 3 |
| SUB | 4 | 3 | 0 | 1 |
| EMB | 4 | 4 | 0 | 0 |
| **All** | 19 | 13 | 0 | 6 |

Events outside the window by fund:

| Fund | Events | Narrowed | Insufficiently narrowed | Widened |
|---|---|---|---|---|
| HYG | 15 | 14 | 0 | 1 |
| LQD | 7 | 7 | 0 | 0 |
| IGSB | 0 | 0 | 0 | 0 |
| MUB | 19 | 16 | 1 | 2 |
| SUB | 4 | 4 | 0 | 0 |
| EMB | 5 | 5 | 0 | 0 |
| **All** | 50 | 46 | 1 | 3 |

Every event in the window:

| Event day | Fund | Discount | Price contribution | NAV contribution | Group |
|---|---|---|---|---|---|
| 2013-05-28 | HYG | −0.43% | −163bp | 143bp | widened |
| 2013-05-28 | MUB | −0.51% | −162bp | 67bp | widened |
| 2013-05-28 | SUB | −0.26% | 7bp | 5bp | narrowed |
| 2013-06-03 | LQD | −0.38% | −81bp | 113bp | narrowed |
| 2013-06-10 | EMB | −0.29% | 80bp | −55bp | narrowed |
| 2013-06-10 | HYG | −0.45% | 70bp | 16bp | narrowed |
| 2013-06-12 | LQD | −0.32% | −77bp | 33bp | widened |
| 2013-06-18 | EMB | −0.65% | −529bp | 584bp | narrowed |
| 2013-06-19 | HYG | −0.91% | −63bp | 261bp | narrowed |
| 2013-06-21 | SUB | −1.43% | 117bp | −1bp | narrowed |
| 2013-06-28 | MUB | −1.02% | −85bp | 54bp | widened |
| 2013-07-05 | EMB | −1.23% | 91bp | −13bp | narrowed |
| 2013-07-05 | HYG | −0.61% | 297bp | −144bp | narrowed |
| 2013-07-15 | MUB | −0.67% | −101bp | 41bp | widened |
| 2013-07-16 | SUB | −0.39% | −1bp | −8bp | widened |
| 2013-07-22 | EMB | −0.33% | −115bp | 141bp | narrowed |
| 2013-07-25 | SUB | −0.38% | 63bp | −4bp | narrowed |
| 2013-08-15 | HYG | −0.32% | 9bp | 69bp | narrowed |
| 2013-08-15 | LQD | −0.32% | −58bp | 106bp | narrowed |

- **Data checks, all passed before any outcome was computed:** SIFMA's archive confirms the holidays; every fund's
  median close ÷ NAV is between 1.0009 and 1.0041; IGSB's Yahoo history has no gap, so CSJ was not needed. Yahoo
  lacks the 2012-11-01 distribution of all six funds, which was added from the iShares files. Details are in
  `data/raw/prices_2012_2014/SOURCES.md` and `data/corrections/dividend_supplements_2012_2014.csv`.
- IGSB has no event in 2012-2014: its discount never reached 0.25%.
- **Not in the plan, added by the independent check:** the estimates lean on one week. Without the week of
  2013-06-17, which includes EMB's 584bp NAV contribution, the mean NAV contribution is 23.3bp and the
  aggregate price share is 0.61, so part 2 would not be met. The NAV contributed more than the price in 6 of the 13 narrowed events.
- Figure: `figures/v2/v2_d_taper.png`.

## Independent verification

For each test, a separate agent recomputed the primary result from the plan and the data, without
reading the project's code or outputs. D was recomputed entirely from raw files, and C's share counts from the raw
NAV files.

| Test | Code | Independent | Agreement |
|---|---|---|---|
| A | 83.5483bp (22.86 to 141.24), p = 0.0060 | 83.5483bp (21.94 to 142.86), p = 0.0064 | Estimate exact; interval differs by bootstrap noise |
| B | −2.2788 (−8.6479 to 4.0903), p = 0.4802 | −2.2788 (−8.6479 to 4.0903), p = 0.4802 | Exact |
| C | −1.37503% (−1.86950 to −0.86846) | −1.37503% (−1.86950 to −0.86846) | Exact |
| D | 82.8359bp (−14.64 to 182.34); share −0.1187 | 82.8359bp (−13.95 to 184.62); share −0.1187 | Estimates exact; interval differs by bootstrap noise |

All verdicts agree. The bootstrap noise comes from listing the weeks in a different order before drawing; other
seeds move the bounds by similar amounts.

## Notes on applying the plan

- **Event rule.** Read alone, section 8 could allow a new event inside a long run of discounts. The change log
  (2026-11-30) settles this, and version 1 and version 2 follow it. Under the other reading, checked for A, B and D,
  no verdict changes. The A difference would be 70.9bp (12.7 to 128.1). One secondary result would: B's difference
  between slopes would become significant (−9.27, p = 0.019).
- **A's bootstrap.** The plan says the existing `week_bootstrap` is not used for the difference, because two calls would
  reuse one random stream. The code does call it twice, but with one shared generator, so the second call continues
  the stream. This is the drawing order the plan specifies, and a test confirms it.
- **C's fund-mix adjustment** recomputes the fund weights in each draw. Fixing them instead gives nearly the same interval.
- **Software.** Run on Python 3.15.0, numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, matplotlib 3.11.2 and yfinance 1.8.0. The
  project pins Python 3.13.5 and numpy 2.5.5; the other listed versions match the pins.
