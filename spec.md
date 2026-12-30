# Bond ETF Discounts: Research Spec

**Authors:** Om Patel, Maanya Jagannathan
**Project:** NU Disrupt research poster
**Status:** Draft. Becomes frozen once both authors sign off at the bottom.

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
| TLT/IEF premium break on 2021-01-11 | Om | **Done.** Documented 3pm-to-4pm pricing change, confirmed by a data test and a Dec 2023 falsification check. See docs/data_checks.md §1. Treatment in the change log. |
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
