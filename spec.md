# Bond ETF Discounts: Research Spec

**Authors:** Om Patel, Maanya Jagannathan
**Project:** NU Disrupt research poster
**Status:** Signed by both authors on 2026-11-30 and frozen. The first results already existed at sign-off (see the change log).

> Rule: once frozen, nothing in this file changes because of what the results look like.
> Any change goes in the change log at the bottom, with the date and reason, **before** anyone looks at the affected results.

---

## 1. Research question

> **When a bond ETF trades at a large discount, which features of that discount predict whether the gap closes through the ETF price recovering or through the NAV falling?**

## 2. Prior work and what we add

- **Shim and Todorov (2021), "ETFs, Illiquid Assets, and Fire Sales," BIS Working Paper 975.** They show that large bond ETF premiums close almost entirely through NAV catching up, while large discounts close through a mix of slow NAV adjustment and an initial ETF price overreaction that reverses. Their main sample runs from September 2017 to February 2020, with COVID in an appendix. They use paid data (ETF Global, Bloomberg, Datastream) and do not cover munis.
- **Engle and Sarkar, "Premiums-Discounts and Exchange Traded Funds" (NYU Stern working paper S-DRP-02-11).** They model ETF price and NAV as a cointegrated system, with the premium acting as the error-correction term.

**What we add:**
1. We ask *which* discounts close through price and which through NAV, rather than describing the average.
2. We extend the sample through November 2026, which covers the 2022 rate shock.
3. We compare credit stress (2020) with rate stress (2022).
4. We include municipal bond ETFs.
5. We use only free, public data, with a fully reproducible pipeline.

## 3. Hypotheses (set before any results)

- **H1, replication:** NAV returns track ETF returns closely for Treasury funds and much less for high-yield, muni and EM funds.
- **H2, formation:** discounts that open suddenly, from a one-day ETF price drop, close more through the ETF price recovering than discounts that build up slowly.
- **H3, credit stress:** in credit stress, a larger share of the gap closes through NAV falling, especially for high yield, investment grade and munis.
- **H4, stress type:** the split differs between credit stress (2020) and rate stress (2022).
- **H5, Treasuries:** Treasury funds rarely reach the event threshold, and their gaps close quickly.

## 4. Universe

All funds are iShares, so every NAV file has the same format.

| Ticker | Category | Role |
|---|---|---|
| SHY | Treasury | Control, short duration |
| IEF | Treasury | Control, intermediate duration |
| TLT | Treasury | Control, long duration |
| IGSB | Investment grade | Short duration |
| LQD | Investment grade | Longer duration |
| SHYG | High yield | Short duration |
| HYG | High yield | Broad |
| SUB | Muni | Short duration (NAV file pending) |
| MUB | Muni | Broad |
| EMB | Emerging markets | USD sovereign |

If the SUB file cannot be obtained or does not load, we run the 9 others and note that munis rest on a single fund.

## 5. Data

| Item | Source | Notes |
|---|---|---|
| NAV per share | iShares fund page data download, "Historical" sheet | Raw files in `data/raw/nav/`, provenance in `SOURCES.md` |
| Closing price | yfinance, `auto_adjust=False`, raw `Close` | Never adjusted close |
| Dividends | yfinance `.dividends` (ex-date and amount) | Supplements in `data/corrections/dividend_supplements.csv` |
| Bond-market holidays | SIFMA US holiday archive | Columbus Day and Veterans Day |

**Snapshot (frozen):**
- Sample: 2015-01-02 to 2026-11-18
- Prices pulled on 2026-11-19. That day's partial close is excluded through `price_exclusions.csv`.
- NAV files run through 2026-11-18
- We do not refresh the data after freezing.

## 6. Cleaning rules

1. Inner-join price and NAV on date, per fund.
2. Drop days when the bond market was closed but stocks traded: Columbus Day, and Veterans Day as SIFMA observed it.
3. A dividend whose ex-date was dropped moves to the next remaining trading day, so it is counted exactly once.
4. Nothing in `data/raw/` is ever edited. Every fix lives in `data/corrections/`, with a written reason for each row.
5. Panel columns: `ticker, category, date, close, nav, div, discount, log_gap, event`. Before freezing the data, confirm there were no share splits in the sample. If any exist, add a `split_flag` column.

## 7. Definitions

- **Discount:** `d_t = close_t / nav_t − 1`. Negative means a discount.
- **Log gap:** `g_t = ln(close_t / nav_t)`
- **Daily total log returns,** with the same dividend added to both:
  - price: `rP_s = ln((close_s + div_s) / close_{s−1})`
  - NAV: `rN_s = ln((nav_s + div_s) / nav_{s−1})`
- **h-day returns:** `RP(t,h) = sum of rP over sessions t+1 … t+h`, and the same for `RN(t,h)`
- **Gap change:** `Δg(t,h) = g_{t+h} − g_t ≈ RP(t,h) − RN(t,h)`

## 8. Event definition (primary)

A session `t` is a **large-discount event** if all of these hold:

1. `d_t ≤ −0.25%` (a fixed 25 basis points, the same for every fund)
2. It is the first qualifying session of its episode: the previous event for that fund was at session `t−6` or earlier, so 5-day outcome windows never share a session
3. At least 5 sessions of data precede it, so formation can be measured
4. At least 5 sessions of data follow it, so the outcome can be measured

**Robustness threshold:** the bottom 5% of each fund's full-sample discounts, with the same rules 2 to 4. This threshold uses the whole sample, so it has look-ahead and is only a secondary check.

## 9. Outcome

- **Primary horizon:** h = 5 sessions. Secondary horizons: h = 1 and h = 3.
- **Price share:** `price_share = RP(t,h) / Δg(t,h)`. Near 1 means the ETF price did the work; near 0 means NAV did.
- **Did not close:** if the gap closed by less than 25% of its starting size, meaning `Δg(t,h) < 0.25 × |g_t|`, the event goes in a separate "did not close" group. Those events are excluded from price-share averages and regressions, and their count is reported by group.
- **Widened:** if `Δg(t,h) < 0`, the gap got worse. These are counted and reported as their own subgroup of "did not close."

Summary measures and Treasury treatment updated; see change log, 2026-11-30.

## 10. Predictors (exactly four)

| Predictor | Definition |
|---|---|
| **Category** | Treasury, investment grade, high yield, muni, emerging markets |
| **Size** | `|d_t|` in buckets: 25–50bp, 50–100bp, more than 100bp |
| **Formation** | **Sudden** if at least half of the gap's widening over the prior 5 sessions happened on day t, meaning `(g_t − g_{t−1}) ≤ 0.5 × (g_t − g_{t−5})`. Otherwise **slow buildup**. If the gap did not widen over the prior 5 sessions at all (`g_t − g_{t−5} ≥ 0`), it counts as slow buildup. |
| **Market conditions** | **Credit stress:** 2020-03-01 to 2020-04-30. **Rate stress:** 2022-01-01 to 2022-12-31. **Calm:** all other dates. |

No other predictors are added after results are seen.

## 11. Analysis plan

**A. Validation by replicating Shim and Todorov** (September 2017 to February 2020)
- Regress daily `rN` on same-day `rP`, by category. They report coefficients of 0.941 for Treasury funds and 0.545 for high yield. Ours should be in the same neighborhood.
- Run their event study: days in the bottom 5% and top 5% of the premium, with average price and NAV paths from 5 sessions before to 5 sessions after.

**B. Main analysis** (full sample, primary events)
- Group means of price share, with 95% confidence intervals, for each predictor
- One regression: `price_share ~ category + size + formation + conditions`, with standard errors clustered by event calendar week

**C. All-days regressions** (every fund-day, including Treasuries)
- `RP(t,h) = a + bP × g_t` and `RN(t,h) = a + bN × g_t`, by category, with Newey-West standard errors (h−1 lags)
- Implied price share: `bP / (bP − bN)`
- Add `g_t × conditions` interactions to test H3 and H4

**D. Honesty checks, always reported**
- Number of distinct episodes (calendar weeks) behind each group
- Event counts by fund and by market condition

Summary measures and Treasury treatment updated; see change log, 2026-11-30.

## 12. Robustness (fixed list, nothing added later)

1. Bottom-5% quantile threshold instead of −25bp
2. h = 3 instead of h = 5
3. Excluding March and April 2020
4. Credit stress split at 2020-03-23: before and after the Fed's corporate bond backstop

## 13. Sanity checks

- LQD on 2020-03-19 shows about −5.08% (already confirmed)
- Treasury funds show small gaps and few events (SHY's worst discount in the sample is −0.11%, so it has zero primary events)
- `events.csv` matches the panel's `event == True` rows exactly

## 14. Known issues and limitations

- **Timing:** NAV and the closing price are not stamped at exactly the same moment.
- **Concentration:** much of the stress sample comes from one episode, March 2020.
- **Single issuer:** all funds are iShares.
- **Correlation, not causation:** the predictors are associations.
- **Under investigation** (see section 15): one-day price spikes, the TLT and IEF premium break on 2021-01-11, and EMB's extra dividend.

## 15. Open items before Day 2

| Item | Owner | Status |
|---|---|---|
| Price spikes (MUB 2016-07-07, 2018-10-23; SHY 2017-10-04) | Om | **Done.** All three confirmed as real official closes by WSJ; no exclusions. See docs/data_checks.md §5. |
| TLT/IEF premium break on 2021-01-11 | Om | **Done.** Likely a 3pm-to-4pm pricing change: a data test, the benchmarks' documented pricing times and a Dec 2023 falsification check all point to it, but the date the funds' own NAV pricing changed is not documented. See docs/data_checks.md §1. Treatment in the change log. |
| EMB extra dividend | Maanya | **Done.** A real third December 2024 distribution, not a duplicate. See docs/results.md and docs/data_checks.md §4. |
| SUB NAV download and SOURCES.md entry | Om | **Done.** |
| SUB missing dividends (March/April 2016) | Maanya, Om | **Done.** Added to dividend_supplements.csv; independently confirmed. See docs/data_checks.md §3. |
| Veterans Day 2017 | Om | **Done.** SIFMA lists "None"; every 2015–2025 date verified. See docs/data_checks.md §6. |
| Section 8 event rule, `category` column, SUB in TICKERS | Maanya | **Done** (PR #2). |
| `.gitignore`, untrack junk files | Om | **Done.** |
| Move day1_notes.md to docs/ | Om | **Done.** File is in docs/. |
| Pin package versions in requirements.txt | Maanya | **Done.** Exact versions pinned; Python 3.13.5 recorded in README.md; checked by test_environment.py. |
| Apply Treasury treatment (change log, 2026-11-30) and rerun | Maanya | **Done.** 44 primary events flagged `treasury_timing_affected`, excluded from price-share summaries and reported separately; Treasury all-days regressions split at 2021-01-11. |
| Robust price-share check: contributions in bp, aggregate share, median | Maanya | **Done.** Regenerated with the Treasury treatment and labelled as the primary summaries; see docs/price_share_robustness.md. |
| Report Newey-West alongside Driscoll-Kraay | Maanya | **Done.** Within-fund Newey-West SEs (h−1 lags) added next to Driscoll-Kraay in both all-days tables. |
| Make merge_data.py offline by default, with a --refresh flag | Maanya | **Done.** Downloads only with --refresh; a test confirms a default run never touches yfinance. |
| Update results.md "carried forward" items to point to docs/data_checks.md | Maanya | **Done.** Resolved items now point to docs/data_checks.md; the fund-history audit is listed as a limitation in docs/data_checks.md. |



## 16. Repo layout

```
Quant-Research/
├── merge_data.py, test_merge_data.py, analysis.py
├── requirements.txt (pinned), README.md, .gitignore
├── docs/          spec.md (this file), status reports, notes
├── data/raw/      nav/, prices/   (never edited)
├── data/corrections/              (every fix, with reasons)
├── data/clean/                    (script outputs only)
├── figures/
└── poster/
```

## 17. Deliverables

- **Analysis:** validation results (section 11A), event table, Figure 1 (price and NAV
  paths after discounts, sudden vs slow), contributions chart (price vs NAV by group),
  regression table, and a one-sentence headline result
- **Presentation:** slide deck with speaker notes, backup slides for questions
  (robustness checks, standard errors, change log), and two full rehearsals

## 18. Version 2 analyses (A-C specified after the main results were seen; D specified before its data was examined)

Version 1 of the paper is tagged `paper-v1`. It finds that bond ETF discounts close mainly
through the price in calm markets and mainly through the NAV in the 2022 rate shock. Each test
below addresses one weakness of that version. Any of them may fail or be underpowered; every
result is reported either way.

| Test | Weakness in version 1 | Question |
|---|---|---|
| A | Two intervals are compared side by side; the difference is never tested | Is the calm vs rate-stress difference statistically significant? |
| B | "Consistent with" stale NAVs, but the mechanism is never tested | Do NAVs fall more after bigger rate jumps? |
| C | The arbitrage that should close discounts is never measured | Do authorized participants redeem shares after discounts? |
| D | One rate shock (2022); associations, not predictions | Does the pattern appear in the 2013 taper tantrum? |

### 18.1 What was already known when this was written

- **A-C** were designed after the main results were seen. They are not pre-registered.
- **A** mostly confirms a relationship already glimpsed; it does not test a new one.
  `data/clean/analysis/exploratory_dollar_regressions.csv` already compares rate stress with
  calm across the 212 kept events, with controls: price change −$0.86 per $100 (p = 0.004) and
  NAV change −$0.81 per $100 (p = 0.004). The separate 95% intervals for the NAV contribution
  in docs/results.md (calm −8 to 33bp, rate stress 39 to 151bp) also do not overlap.
- **B**: no interest-rate data has been in this project. The relationship has not been computed.
- **C**: while preparing this plan we described the Shares Outstanding column using 2015+ rows
  only (completeness, rounding, large jumps, behavior on bond holidays). No relation between
  shares and discounts or events was computed.
- **D**: the authors knew of published evidence on the 2013 taper tantrum before writing the
  prediction (Dannhauser and Hoseinzade, 2022, cited in the paper). They find that redemptions
  from the largest and most liquid corporate bond ETFs led to higher yield spreads for about
  four months, before reverting.

**Contact with pre-2015 data before this plan.** No 2012-2014 ETF price, premium or discount was
examined or computed. Every committed version of `panel.csv` starts on 2015-01-02, and so does
every cached closing-price file. The contacts were:
1. The NAV files hold each fund's full history. `merge_data.py` has always parsed them whole and
   then dropped rows before 2015. On 2026-12-30 a separate 2015+ extract did the same. Neither
   stored nor printed an earlier row.
2. `docs/report_11-26-26.md` lists each fund's first three NAVs. For all funds but SHYG these
   predate 2012. SHYG's date from October 2013, after the test window, and SHYG is not in test D.
   Two automated document readers saw all or part of this table on 2026-12-30.
3. `data/raw/prices/*_dividends.csv` hold pre-2015 distributions. `merge_data.py` reads and skips
   them. On 2026-12-30 one inventory script loaded these files whole before filtering, and printed
   only that earlier rows exist.
4. `data/raw/nav/SOURCES.md` lists first NAV dates and a few weekend row dates, three of them in
   2013. These are dates, not values.

### 18.2 Rules for all four tests

- **Exception to sections 5, 10 and 12.** Those sections say the data is not refreshed, no
  predictor is added after results are seen, and the robustness list is fixed. They still govern
  the version 1 analysis. Version 2 is a separate, labelled addition and changes no version 1
  data, definition, result or output file.
- **Definitions** of returns, gap, event, outcome, formation and conditions are those of sections
  7-10. "Kept" events are the 212 primary events left after the Treasury exclusion (change log,
  2026-11-30). "Narrowed" events are kept events with `Δg(t,5) ≥ 0.25 × |g_t|` (192). The NAV
  contribution is `−RN(t,5)` and the price contribution is `RP(t,5)`, both in bp. The horizon is
  5 sessions.
- **Calendar week** is the Monday-dated week of the event day, as in `analysis.py`.
- **Bootstrap:** 10,000 draws, seed 42, 95% percentile intervals (2.5 and 97.5). Undefined draws
  are dropped and counted.
- **Bootstrap p-value (two-sided):** `min(1, 2 × min(share of draws ≤ 0, share of draws ≥ 0))`.
  A value of 0 is reported as p < 0.0002.
- **Missing outcomes.** `analysis.closure_group` labels a missing `Δg` as "narrowed". No version 1
  result is affected, but every version 2 script must remove events with a missing outcome before
  grouping, report how many were removed, and have a test showing that a missing outcome is never
  counted as narrowed.
- **Verdicts.** Each test has one primary test, which alone decides its verdict:
  - *held*: the primary test meets its stated condition;
  - *underpowered*: fewer than 10 calendar weeks of events in a group being compared, whatever
    the estimates say. Estimates are still reported, and no conclusion is drawn;
  - *failed*: anything else. This means the prediction was not confirmed, not that the opposite
    is true.
- Secondary results are reported in full and never change a verdict. No adjustment is made for
  running four primary tests; this is stated wherever they are reported.
- **Outputs:** `data/clean/analysis/v2/`, `figures/v2/` and `docs/results_v2.md`. New raw data goes
  in new folders, each with a SOURCES.md giving the download date, URL and SHA-256.

### 18.3 Test A: is the calm vs 2022 rate-stress difference significant?

- **Sample:** narrowed events in calm markets and in the 2022 rate stress.
- **Primary statistic:** mean NAV contribution in rate stress minus mean NAV contribution in calm.
- **Inference:** calendar weeks are resampled with replacement within each group, independently.
  One generator (seed 42) draws all calm weeks first, then all rate-stress weeks. Calling the
  existing `week_bootstrap` twice would reuse one random stream for both groups, so it is not used
  for the difference.
- **Prediction:** the difference is positive. **Held** if the 95% interval lies above zero.
- **Secondary:** the same difference, interval and p-value for the price contribution, the median
  price share and the aggregate price share.

### 18.4 Test B: do NAVs fall more after bigger rate jumps?

- **Data:** the 10-year Treasury constant-maturity yield, FRED series DGS10, in percent. Saved once
  as `data/raw/fred/DGS10.csv`, from 2014-12-01 to 2026-11-18, and never refreshed. Its SOURCES.md
  must quote the source's own statement of the time of day at which the yield is observed.
- **Rate change:** DGS10 on the event day minus DGS10 on the prior day that has a value, in bp.
- **Missing days:** nothing is filled. An event whose own day has no value is dropped and counted.
  The number of changes that span more than one weekday is reported.
- **Primary test:** across the 212 kept events, narrowed or not, regress the NAV contribution on
  the event-day rate change and a constant. Standard errors are clustered by calendar week (CR1,
  t with G−1 degrees of freedom), as in the existing event regression.
- **Prediction:** a positive coefficient. **Held** if it is positive and its 95% interval excludes
  zero.
- **Secondary:** (1) the same with asset-class fixed effects; (2) the same with a rate-stress
  indicator and its interaction with the rate change, reporting the slope in and outside rate
  stress.
- **What it cannot show:** NAVs also fall if yields keep rising after the event. A positive
  coefficient is therefore consistent with lagging NAVs but does not prove them.

### 18.5 Test C: do authorized participants redeem shares after discounts?

- **Data:** the Shares Outstanding column of the frozen NAV files, 2015+ rows only.
- **Timing.** On bond-market holidays, shares differ from the prior row on 71% of fund-days. On the
  next session they do so on only 9%, against 69% on ordinary days. This suggests that a row
  reports shares after the prior session's orders. What iShares documents say about the
  convention is recorded in docs/results_v2.md, whichever way it points, and does not change the
  choice below.
  - **Primary alignment (shifted):** shares at the end of session t are the value on the next row
    of the fund's NAV file that reports one. Bond-holiday rows count as rows for this purpose.
  - **Secondary alignment (unshifted):** shares at the end of session t are the value on row t.
- **Outcome:** `100 × (shares at the end of t+5 ÷ shares at the end of t − 1)`, in percent. No value
  is trimmed. Windows that need a row after 2026-11-18 are dropped and counted.
- **Event windows:** the 212 kept events.
- **Non-event windows:** every 5-session window, starting at any session s of the same funds and
  dates, whose sessions s to s+5 share no session with the sessions t to t+5 of any primary event
  of that fund. All 256 primary events count here, so windows around the 44 excluded Treasury
  events are in neither group. "Same funds" means funds with at least one kept event, which leaves
  out SHY.
- **Primary test:** pooled over all conditions, the mean outcome of event windows minus the mean
  outcome of non-event windows. Calendar weeks (of t or s) are resampled jointly: each draw takes,
  with replacement, as many weeks as the sample has, and keeps every event and non-event window
  that starts in them. This preserves dependence between funds in the same week.
- **Prediction:** the difference is negative. **Held** if the 95% interval lies below zero.
- **Secondary:** (1) the same by market condition of the start day (calm, credit stress, rate
  stress), resampling only that condition's weeks, with fewer than 10 event weeks marked
  underpowered; (2) the unshifted alignment;
  (3) the pooled difference with each fund's non-event mean weighted by its share of kept events,
  because the funds with many events are not the funds with many non-event windows.
- **Limits:** non-event windows overlap one another, and a window can span two weeks, so the
  interval may be somewhat too narrow. Shares are reported in steps of 50,000 or 100,000.

### 18.6 Test D: does the pattern appear in the 2013 taper tantrum?

- **Sample:** a separate panel from 2012-01-02 to 2014-12-31. It never joins the 2015-2026 panel and
  changes no 2015-2026 event.
- **Funds:** HYG, LQD, IGSB, MUB, SUB and EMB. SHY, IEF and TLT are left out because every Treasury
  event before 2021-01-11 outside the credit-stress window is excluded. SHYG is left out because
  its NAV history starts on 2013-10-15, after the window.
- **Data:** NAVs from the existing frozen files. Raw closes and distributions from Yahoo Finance,
  saved in `data/raw/prices_2012_2014/` and cut to 2012-01-02 to 2014-12-31.
- **Checks made before any outcome is computed.** None may use price shares, contributions or the
  number of events.
  1. *Holidays:* Columbus Day and Veterans Day for 2012-2014 are checked against SIFMA's archive.
     Any other day on which SIFMA shows the bond market fully closed while stocks traded is dropped.
  2. *Units:* each fund's median close ÷ NAV must lie between 0.98 and 1.02. If it does not, a
     documented share split is applied; without one, the fund is excluded.
  3. *Distributions:* Yahoo's are compared with the Ex-Dividends column of the NAV file. Missing
     ones are added in a new corrections file with a reason, as in version 1.
  4. *IGSB:* the fund traded as CSJ until its rename. Its history counts as continuous if Yahoo's
     IGSB series has a close on every date on which HYG and LQD both do, and passes check 2. If it
     does not, Yahoo's CSJ series is used if it passes the same test. Otherwise IGSB is excluded
     and docs/results_v2.md says so.
- **Window:** event days from 2013-05-22 (Bernanke's testimony) to 2013-09-18 (the FOMC's no-taper
  decision), inclusive. This spans 18 calendar weeks. The events are labelled "taper tantrum";
  the existing condition labels would call 2013 calm. As in version 1, an event belongs to the
  period of its event day, even if its 5-day outcome runs past the end.
- **Method:** the same event rule, outcome, narrowed definition, summaries and week bootstrap
  (the existing `week_bootstrap`) as version 1.
- **Prediction, stated before any 2012-2014 price, premium or discount was examined:** taper-tantrum
  discounts close mainly through the NAV, meaning that among narrowed events
  1. the mean NAV contribution is positive, with a 95% interval that excludes zero; and
  2. the aggregate price share is below 0.5, meaning the NAV contributed more of the narrowing
     than the price (equivalently, the mean NAV contribution exceeds the mean price contribution).
     This part is judged on the point estimate; its 95% interval is reported beside it. The
     equivalence holds up to a small distribution term, because `Δg ≈ RP − RN` (section 7): at most
     0.1bp in the version 1 group means. If the two ever disagree, the aggregate price share
     decides.
- **Verdict:** *held* only if both parts hold; otherwise *failed*. Both parts are reported
  separately. If narrowed events fall in fewer than 10 calendar weeks, the test is *underpowered*
  and no conclusion is drawn.
- **Note:** *held* now means that the NAV did most of the closing, so the verdict and the paper's
  wording ("mainly through the NAV") are aligned. No separate wording limit is needed.
- **Secondary, with no verdict:** whether the median price share is below 0.99, the 2015-2026 calm
  median; the median share, mean share and price contribution with intervals; counts of kept,
  narrowed and other events by fund; and the same summaries for 2012-2014 events outside the
  window, as description only.

---

## Sign-off

- [ x ] Om Patel, date: 2026-11-30
- [ x ] Maanya Jagannathan, date: 2026-11-30



## Change log
| Date | Change | Reason | Made before seeing affected results? |
|---|---|---|---|
| 2026-11-30 | Spec to be signed after Day 2 results existed (PR #2, merged 2026-11-28). All 34 deviations and judgment calls are listed in docs/status_2026-11-30.md, section 2; the material ones are logged below. | Results were produced before sign-off. | No |

| 2026-11-26 | Added SUB (short-term muni). Downloaded about a week after the other funds; capped at the same 2026-11-18 end date. | A second muni fund, so muni results don't rest on MUB alone. | Yes |

| 2026-11-28 | SUB distributions for 2016-03-01 and 2016-04-01 added to dividend_supplements.csv. | Missing from Yahoo; present in iShares' official records. | Unclear (same day as PR #2) |

| 2026-11-30 | Treasury events before 2021-01-11 are flagged as measurement-affected and excluded from price-share comparisons, except events inside the credit-stress window. Treasury all-days regressions are split at 2021-01-11. | Data checks found a sharp, Treasury-only, duration-scaled drop in premium dispersion on 2021-01-11. iShares documents show TLT's and IEF's benchmarks priced bonds at 3pm before March 2021, then moved to 4pm. A data test shows next-day NAV made up about the whole Treasury gap before the break and none of TLT's after. See docs/data_checks.md §1. | No. Decided from data-quality evidence, not from its effect on results. |

| 2026-11-30 | Price share is summarized primarily by the median and the aggregate share per group (sum of RP ÷ sum of Δg), plus price and NAV contributions in basis points. The price_share regression is secondary. | The ratio is unbounded: a mean of −0.20 against a median of 0.80 shows a few events dominate. The spec didn't guard against this. | No |

| 2026-11-30 | All-days regressions report both Newey-West (as specified) and Driscoll-Kraay standard errors. | Driscoll-Kraay was implemented because funds in a category share dates. Both are reported for transparency. | No |

| 2026-11-30 | Clarified section 8, rule 2: an episode whose first qualifying session falls within 5 sessions of a prior event is a continuation and never generates its own event. This removes 77 of 336 qualifying episodes. | Treats a gap that reopens quickly as one disturbance. Documents existing behavior. | No (clarification of existing code) |

| 2026-11-30 | Deliverable changed from poster to presentation (section 17). | Club format change. Not a method change. | n/a |

| 2026-12-30 | Disclosure correction for the 2026-11-30 median/aggregate-share row: that switch was made after the medians by condition were visible in docs/results.md on 2026-11-28 (calm 0.99, credit stress 1.17, rate stress −0.67). The row's "No" stands, but it did not say this. The text generated by analysis.py (docs/price_share_robustness.md) said the switch came before the robust results existed. | Found while checking the paper against the repository. The calm-above-rate-stress ordering also holds under the originally planned mean (0.34 vs −1.70). | No |

| 2026-12-30 | Late entry: H2 was regraded from "Not supported" to "Inconclusive" in docs/results.md on 2026-11-30, after the primary summaries changed. | The regrade was not logged at the time. | No |

| 2026-12-30 | Corrected the disclosure text in analysis.py and regenerated docs/price_share_robustness.md: the switch was made after the first results were seen, including the medians by condition. | The earlier text was inaccurate. No calculation or result changed. | n/a (text only) |

| 2026-12-30 | Version 2 added as section 18: four tests (A-D), separate from the version 1 analysis. This is an exception to "we do not refresh the data" (section 5), "no other predictors are added" (section 10) and the fixed robustness list (section 12), which still govern version 1. | Each test addresses a weakness of the paper tagged paper-v1. No version 1 data, definition or result changes. | See the rows for A-D |

| 2026-12-30 | Test A specified: difference in mean NAV contribution, 2022 rate stress minus calm, narrowed events, week bootstrap (section 18.3). | Version 1 compares two intervals but never tests the difference. | No. Specified after the main results were seen. exploratory_dollar_regressions.csv already showed a related difference (p about 0.004), so A largely confirms it. |

| 2026-12-30 | Test B specified: NAV contribution regressed on the event-day change in the 10-year Treasury yield, 212 kept events (section 18.4). | Version 1 calls the rate-shock pattern consistent with lagging NAVs but does not test it. | No. Specified after the main results were seen, before any yield data was obtained. |

| 2026-12-30 | Test C specified: change in shares outstanding after events vs non-event windows, with a one-row shift as the primary alignment (section 18.5). | Version 1 does not measure creations and redemptions. | No. Specified after the main results were seen. The column's own behavior had been described (2015+ rows), but no relation to discounts or events had been computed. |

| 2026-12-30 | Test D specified: out-of-sample test on the 2013 taper tantrum, 2013-05-22 to 2013-09-18, with a two-part prediction (section 18.6): the mean NAV contribution is positive, and the aggregate price share is below 0.5. The second part replaces a first draft, "median price share below 0.99", which is now a secondary result with no verdict. | Version 1 rests on a single rate shock and does not test a prediction. The drafted second part could have held even if the price did most of the closing. | Yes. Specified, and the second part changed, before any 2012-2014 ETF price, premium or discount was examined. Section 18.1 lists all prior contact with pre-2015 data and the published evidence the authors knew of. |

| 2026-12-30 | Text correction, section 15: the 2021-01-11 premium break is now described as likely a pricing-time change, not a "documented" and "confirmed" one. | The funds' own change date is undocumented. docs/data_checks.md and the paper already say "likely". | n/a (text only) |

| 2026-12-30 | Text correction, header: status changed from Draft to signed on 2026-11-30. | Both authors signed on 2026-11-30, but the header was not updated. | n/a (text only) |

| 2026-12-30 | Text correction, docs/results.md: the all-days price share for munis is below 0.5 at one day (0.14) but not at five days (0.88). | The text said it was well below 0.5 without giving a horizon. The table and the paper were already right. | n/a (text only) |
