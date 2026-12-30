# Sources: every number in the deck

Every number on a slide or in its speaker notes is read from a repo file by
`presentation/build/collect_numbers.py`, using `git show <tag>:<path>` so the citation is to a fixed
version of the analysis:

- **`final-results` (481d7ed)**: every result in the deck.
- **`baseline-pre-rerun` (781a117)**: only the "before" column of the before-vs-after
  comparison (slides 7, 19 and 32).
- **`HEAD`**: only the $99 / $100 teaching example, from Maanya's deck in `presentation/assets/`
  (committed in 73b3a6e, after the tag).

The data, docs, spec and README at HEAD are identical to `final-results` (`git diff final-results HEAD` on those paths is empty).

`presentation/build/check_numbers.py` checks the built .pptx: each numeric token on each slide, and
in its notes, must match a value recorded for that slide below, or one of the definitions at the
end. The last run found 0 untraced tokens.

## Rounding and units

- Shares and slopes: 2 decimals (validation slopes 3 decimals, as in the source table). Contributions:
  1 decimal, in log-return basis points (1 bp = 0.01%). p-values: 3 decimals, or `< 0.001`.
- Rounding is applied once, to the raw value in the file. Negative values use the minus sign (−).
- **Price contribution** = `mean_RP_bp`. **NAV contribution** = `mean_negRN_bp`, the mean of −RN, so a
  positive NAV contribution means NAV fell.
- The HYG example in the slide 5 notes converts log returns to percent (x 100).
- results.md writes the muni validation slope as 0.49 (0.4848 rounded to 0.485, then to 0.49). The
  deck shows 0.485, from `validation_regressions.csv`, to avoid rounding twice.

## Slide 1. Price Recovery or NAV Adjustment? How Bond ETF Discounts Close

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 2015-2026 | 2015-01-02 to 2026-11-18 | `spec.md` | final-results | section 5: 'Sample: 2015-01-02 to 2026-11-18' |

Image `assets/neudisrupt_logo.jpeg`: the NU Disrupt logo (no numbers).

## Slide 2. A bond ETF discount can signal a bargain, or a stale price tag

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| $1 | 1 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'Starting gap: $1, or 1% of NAV' |
| 1% | 1 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'Starting gap: $1, or 1% of NAV' |
| $100 | 100 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'Reported NAV: $100' |
| $99 | 99 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'ETF price: $99' |
| 975 | 975 | `spec.md` | final-results | section 2: 'Shim and Todorov (2021), ... BIS Working Paper 975' |
| four | 4 | `spec.md` | final-results | section 10: 'Predictors (exactly four)' |

## Slide 3. We used free public data on 10 iShares bond ETFs, 2015 to 2026

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 2 | 2 | `data/clean/validation_report.txt` | final-results | 'SHYG: 2 distribution(s) added per dividend_supplements.csv' |
| 2 | 2 | `data/clean/validation_report.txt` | final-results | 'SUB: 2 distribution(s) added per dividend_supplements.csv' |
| 29,660 | 29660 | `data/clean/validation_report.txt` | final-results | 10 funds x '2966 days' each (also docs/status_2026-11-30.md, total 29,660) |
| 10 | 10 | `spec.md` | final-results | section 4 universe table: 10 tickers |
| five | 5 | `spec.md` | final-results | section 10, Category: 'Treasury, investment grade, high yield, muni, emerging markets' |
| 2015 to 2026 | 2015-01-02 to 2026-11-18 | `spec.md` | final-results | section 5: 'Sample: 2015-01-02 to 2026-11-18' |

**Table `universe`**: spec.md @ final-results, section 4 universe table (ticker and category).

## Slide 4. Seven checks found no data errors; one found fake Treasury discounts, which we removed

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 44 | 44 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row threshold=primary -0.25%; n_flagged |
| 2 | 2 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row primary; n_flagged_by_fund (IEF) |
| 42 | 42 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row primary; n_flagged_by_fund (TLT) |
| 6 | 6 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row primary; n_treasury_kept_credit_stress |
| Seven | 7 | `docs/data_checks.md` | final-results | Summary table: 7 checks; 'No data errors were found. The only check that changes the analysis is #1.' |
| 80% | 80 | `docs/data_checks.md` | final-results | section 1, Evidence 1 bullet: 'IEF and TLT spreads fell by about 70% and 80%' |
| 0.038% | 0.038% | `docs/data_checks.md` | final-results | section 1, Evidence 1 table, TLT; SD after |
| 0.183% | 0.183% | `docs/data_checks.md` | final-results | section 1, Evidence 1 table, TLT; SD before |

Chart `figures/fig_tlt_lqd_volatility.png` (drawn by `figures/make_figures.py` from the values above; weekly series from `data/clean/panel.csv` @ final-results, written to `figures/fig_tlt_lqd_volatility_data.csv`)

## Slide 5. A discount closes when the price rises, NAV falls, or both

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 2016-11-10 | 2016-11-10 | `data/clean/analysis/event_outcomes.csv` | final-results | row ticker=HYG, date=2016-11-10; date |
| 0.79% | 0.00793062 | `data/clean/analysis/event_outcomes.csv` | final-results | ticker=HYG, date=2016-11-10; dg_5 (x100) |
| 0.83% | -0.00829016 | `data/clean/analysis/event_outcomes.csv` | final-results | ticker=HYG, date=2016-11-10; discount (x100, absolute) |
| 0.35% | -0.00354912 | `data/clean/analysis/event_outcomes.csv` | final-results | ticker=HYG, date=2016-11-10; RN_5 (x100, absolute: NAV fell) |
| 0.44% | 0.0043815 | `data/clean/analysis/event_outcomes.csv` | final-results | ticker=HYG, date=2016-11-10; RP_5 (x100) |
| 0.55 | 0.552479 | `data/clean/analysis/event_outcomes.csv` | final-results | ticker=HYG, date=2016-11-10; price_share_5 |
| 0.951 | 0.950531 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=Treasury; b_rN_on_rP |
| 0.941 | 0.941 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=Treasury; shim_todorov_b |
| Three | 3 | `docs/results.md` | final-results | section 2: 'Calm vs rate stress holds under all three summaries' (median, aggregate, mean) |
| $99.50 | 99.5 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'Both move: $99.50 / $99.50' |
| $1 | 1 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'Starting gap: $1, or 1% of NAV' |
| $100 | 100 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'Reported NAV: $100' |
| $99 | 99 | `presentation/assets/How Bond ETF Discounts Narrow — Maanya Jagannathan and Om Patel.pptx` | HEAD (commit 73b3a6e) | slide 2: 'ETF price: $99' |
| 5 | 5 | `spec.md` | final-results | section 9: primary horizon h = 5 sessions |
| 0.25% | 0.25 | `spec.md` | final-results | section 8, rule 1: d_t <= -0.25% |

Chart `figures/fig_two_paths.png` (drawn by `figures/make_figures.py` from the values above)

## Slide 6. In calm markets the price rose; in the 2022 rate shock, NAV fell

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 212 | 212 | `data/clean/analysis/populations.csv` | final-results | row 'price-share means and event regression: baseline'; events |
| 128 | 128 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; n_events |
| +11.5 | 11.4777 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_negRN_bp |
| [−8.3, 32.6] | [-8.34355, 32.5783] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_negRN_bp_ci_low, mean_negRN_bp_ci_high |
| +49.0 | 49.0015 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_RP_bp |
| [27.0, 70.2] | [27.0153, 70.151] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_RP_bp_ci_low, mean_RP_bp_ci_high |
| 91 | 91 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; n_weeks |
| 48 | 48 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; n_events |
| +95.0 | 95.0259 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_negRN_bp |
| [38.7, 150.8] | [38.6649, 150.841] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_negRN_bp_ci_low, mean_negRN_bp_ci_high |
| −32.1 | -32.134 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_RP_bp |
| 32.1 | -32.134 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_RP_bp (absolute value) |
| [−88.9, 27.6] | [-88.9053, 27.5764] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_RP_bp_ci_low, mean_RP_bp_ci_high |
| 28 | 28 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; n_weeks |
| 44 | 44 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row threshold=primary -0.25%; n_flagged |

Chart `figures/fig_calm_vs_rate_contributions.png` (drawn by `figures/make_figures.py` from the values above)

## Slide 7. The calm vs rate-stress difference holds however we average it

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 0.81 | 0.805755 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; agg_share |
| 0.99 | 0.993621 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; median_share |
| 0.81 | 0.810062 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; agg_share |
| [0.46, 1.14] | [0.455568, 1.1366] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; agg_share_ci_low, agg_share_ci_high |
| 0.34 | 0.341912 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_share |
| [−0.34, 0.91] | [-0.335071, 0.914097] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_share_ci_low, mean_share_ci_high (bootstrap) |
| 0.99 | 0.993621 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; median_share |
| [0.71, 1.37] | [0.707518, 1.37089] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; median_share_ci_low, median_share_ci_high |
| 16 | 16 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; n_events |
| 7 | 7 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; n_weeks |
| −0.51 | -0.510622 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; agg_share |
| [−1.49, 0.42] | [-1.49454, 0.424294] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; agg_share_ci_low, agg_share_ci_high |
| −1.70 | -1.69526 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_share |
| [−3.08, −0.31] | [-3.07656, -0.309696] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_share_ci_low, mean_share_ci_high (bootstrap) |
| −0.67 | -0.66989 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; median_share |
| [−1.45, 0.67] | [-1.45175, 0.665886] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; median_share_ci_low, median_share_ci_high |
| 0.55 | 0.545097 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=formation, level=slow buildup; median_share |
| 0.82 | 0.818581 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=formation, level=sudden; median_share |
| 5 | 5 | `data/clean/analysis/robustness_regressions.csv` | final-results | checks: baseline, R1 q5, R2 h=3, R3 excl. Mar-Apr 2020, R4 split (spec.md section 12 plus baseline) |
| +1.50 | 1.50198 | `data/clean/analysis/robustness_regressions.csv` | final-results | check=R3 excluding Mar-Apr 2020, term=formation[sudden]; estimate |
| 0.030 | 0.0297528 | `data/clean/analysis/robustness_regressions.csv` | final-results | check=R3 excluding Mar-Apr 2020, term=formation[sudden]; p_value |
| 1 | 1 | `data/clean/analysis/robustness_regressions.csv` | final-results | count of the 5 checks with formation[sudden] p_value < 0.05 |
| 44 | 44 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row threshold=primary -0.25%; n_flagged |
| −31.8 | -31.8 | `docs/results.md` | final-results | section 3: 'share -31.8' |

Chart `figures/fig_three_summaries.png` (drawn by `figures/make_figures.py` from the values above)

## Slide 8. Of four features we tested, only market conditions lined up with how discounts closed

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| four | 4 | `spec.md` | final-results | section 10: 'Predictors (exactly four)' |

## Slide 9. Questions?

Presenter or answerer: Maanya (both on stage).

Image `assets/neudisrupt_logo.jpeg`: the NU Disrupt logo (no numbers).

No results numbers on this slide.

## Slide 10. Backup slides for questions

Presenter or answerer: Either.

No results numbers on this slide.

## Slide 11. Of our five hypotheses, only the replication check is fully supported

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 2.36 | 2.36469 | `data/clean/analysis/alldays_interactions.csv` | final-results | Muni, h=5, credit stress minus rate stress; estimate |
| < 0.001 | 1.26228e-05 | `data/clean/analysis/alldays_interactions.csv` | final-results | Muni, h=5, credit stress minus rate stress; p_value (Driscoll-Kraay) |
| < 0.001 | 6.06095e-07 | `data/clean/analysis/alldays_interactions.csv` | final-results | Muni, h=5, credit stress minus rate stress; p_value_nw (Newey-West) |
| 50 | 50 | `data/clean/analysis/event_counts.csv` | final-results | row primary, category, Treasury; events |
| [−9.48, 2.95] | [-9.48242, 2.95293] | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; median_share_ci_low, median_share_ci_high |
| 16 | 16 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; n_events |
| 7 | 7 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; n_weeks |
| 5 | 5 | `data/clean/analysis/robustness_regressions.csv` | final-results | checks: baseline, R1 q5, R2 h=3, R3 excl. Mar-Apr 2020, R4 split (spec.md section 12 plus baseline) |
| 1 | 1 | `data/clean/analysis/robustness_regressions.csv` | final-results | count of the 5 checks with formation[sudden] p_value < 0.05 |
| 44 | 44 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row threshold=primary -0.25%; n_flagged |
| 0.606 | 0.605874 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=Emerging markets; b_rN_on_rP |
| 0.459 | 0.458716 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=High yield; b_rN_on_rP |
| 0.485 | 0.484846 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=Muni; b_rN_on_rP |
| 0.951 | 0.950531 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=Treasury; b_rN_on_rP |
| zero | 0 | `docs/results.md` | final-results | section 6, H5: 'With 4pm pricing (from 2021-01-11), Treasuries produce zero primary events' |
| When a bond ETF trades at a large discount, which features of that discount predict whether the gap closes through the ETF price recovering or through the NAV falling? |  | `spec.md` | final-results | section 1 (verbatim) |

## Slide 12. We extend Shim & Todorov to munis, the 2022 rate shock and free data

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 975 | 975 | `spec.md` | final-results | section 2: 'Shim and Todorov (2021), ... BIS Working Paper 975' |
| November 2026 | 2026-11 | `spec.md` | final-results | section 2, item 2 |
| September 2017 to February 2020 | 2017-09..2020-02 | `spec.md` | final-results | section 2: 'Their main sample runs from September 2017 to February 2020' |

## Slide 13. Ten iShares bond ETFs, 29,660 daily observations, all free data

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 2026-11-26 | 2026-11-26 | `README.md` | final-results | Data: 'cached yfinance closes and dividends, pulled 2026-11-19 (SUB 2026-11-26)' |
| 2 | 2 | `data/clean/validation_report.txt` | final-results | 'SHYG: 2 distribution(s) added per dividend_supplements.csv' |
| 2 | 2 | `data/clean/validation_report.txt` | final-results | 'SUB: 2 distribution(s) added per dividend_supplements.csv' |
| 29,660 | 29660 | `data/clean/validation_report.txt` | final-results | 10 funds x '2966 days' each (also docs/status_2026-11-30.md, total 29,660) |
| 2026-11-19 | 2026-11-19 | `data/raw/nav/SOURCES.md` | final-results | 'Retrieved: 2026-11-19 by Maanya' (nine original files) |
| 2026-11-26 | 2026-11-26 | `data/raw/nav/SOURCES.md` | final-results | SUB section: 'First committed: afb299c, 2026-11-26' |
| 10 | 10 | `spec.md` | final-results | section 4 universe table: 10 tickers |
| 2026-11-19 | 2026-11-19 | `spec.md` | final-results | section 5: 'Prices pulled on 2026-11-19' |
| 2015-01-02 to 2026-11-18 | 2015-01-02..2026-11-18 | `spec.md` | final-results | section 5: 'Sample: 2015-01-02 to 2026-11-18' |

**Table `universe`**: spec.md @ final-results, section 4 universe table (ticker and category).

## Slide 14. Seven data checks found no errors; only one changed the analysis

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 2015–2025 | 2015–2025 | `docs/data_checks.md` | final-results | text: 'Every Columbus Day and Veterans Day closure for 2015–2025 matches...' |
| Seven | 7 | `docs/data_checks.md` | final-results | Summary table: 7 checks; 'No data errors were found. The only check that changes the analysis is #1.' |

**Table `data_checks`**: docs/data_checks.md @ final-results, Summary table.

## Slide 15. On 2021-01-11, only the longer Treasury funds’ gap swings collapsed

Presenter or answerer: Om.

**Table `sd_break`**: docs/data_checks.md @ final-results, section 1, Evidence 1 table (2020-07-01..2021-01-08 vs 2021-01-11..2021-06-30): SD before, SD after, SD after / before.

## Slide 16. Before 2021, next-day NAV closed the whole Treasury gap; after, none of TLT’s

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 0.017% | 0.017% | `docs/data_checks.md` | final-results | section 1, Evidence 1 table, IEF; SD after |

**Table `nav_catchup`**: docs/data_checks.md @ final-results, section 1, Evidence 3 table (next-day NAV return on today's log gap, 2018-2019 vs 2021-02 to 2023, all days).

## Slide 17. iShares documents and a 2023 check both back the timing story

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| March 1, 2021 | March 1, 2021 | `docs/data_checks.md` | final-results | text: 'Index data prior to March 1, 2021 is for the Index's standard pricing ...' |
| November 30, 2023 | November 30, 2023 | `docs/data_checks.md` | final-results | text: 'Index data from March 1, 2021 through November 30, 2023 is for a custo...' |
| December 1, 2023 | December 1, 2023 | `docs/data_checks.md` | final-results | text: 'IEF's report adds that from December 1, 2023 the index's new standard ...' |
| 2017-08-01 | 2017-08-01 | `docs/data_checks.md` | final-results | text: 'IEF and SHY moved from NYSE Arca to Nasdaq around 2017-08-01...' |
| 2026-02-28 | 2026-02-28 | `docs/data_checks.md` | final-results | text: 'annual shareholder reports (2026-02-28)...' |
| 2016-02-02 | 2016-02-02 | `docs/data_checks.md` | final-results | text: 'TLT moved from NYSE Arca to Nasdaq on 2016-02-02...' |

**Table `falsification`**: docs/data_checks.md @ final-results, section 1, Falsification check table (2023-06..2023-11 vs 2023-12..2024-05).

## Slide 18. Split at 2021-01-11, Treasury gaps switch from NAV catch-up to price moves

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| −0.93 | -0.934441 | `data/clean/analysis/alldays_regressions.csv` | final-results | Treasury, from 2021-01-11, h=1; bP |
| 0.64 | 0.637906 | `data/clean/analysis/alldays_regressions.csv` | final-results | Treasury, before 2021-01-11, h=1; bN |
| 0.05 | 0.0474741 | `data/clean/analysis/alldays_regressions.csv` | final-results | Treasury, before 2021-01-11, h=1; bP |

**Table `treasury_split`**: data/clean/analysis/alldays_regressions.csv @ final-results, category=Treasury, period before/from 2021-01-11, h=1 and 5: bP, bP_se, bP_se_nw, bN, bN_se, bN_se_nw, implied_price_share, share_se, share_se_nw.

## Slide 19. Removing 44 timing-affected Treasury events left the calm result unchanged

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 256 | 256 | `data/clean/analysis/populations.csv` | baseline-pre-rerun | row baseline; events |
| 234 | 234 | `data/clean/analysis/populations.csv` | baseline-pre-rerun | row baseline; used_narrowed |
| 212 | 212 | `data/clean/analysis/populations.csv` | final-results | row 'price-share means and event regression: baseline'; events |
| 192 | 192 | `data/clean/analysis/populations.csv` | final-results | row 'price-share means and event regression: baseline'; used_narrowed |
| 0.47 | 0.469213 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=all, level=all narrowed events; agg_share |
| 0.79 | 0.792627 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=all, level=all narrowed events; median_share |
| 0.51 | 0.506295 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=all, level=all narrowed events; agg_share |
| 0.80 | 0.801479 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=all, level=all narrowed events; median_share |
| 0.81 | 0.805755 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; agg_share |
| 0.52 | 0.521082 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; mean_share |
| 0.99 | 0.993621 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; median_share |
| 170 | 170 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; n_events |
| +10.8 | 10.7765 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; mean_negRN_bp |
| +44.7 | 44.74 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=calm; mean_RP_bp |
| −0.51 | -0.510622 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=rate stress; agg_share |
| −0.67 | -0.66989 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=rate stress; median_share |
| 48 | 48 | `data/clean/analysis/price_share_robust.csv` | baseline-pre-rerun | row predictor=conditions, level=rate stress; n_events |
| 0.81 | 0.810062 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; agg_share |
| 0.34 | 0.341912 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_share |
| 0.99 | 0.993621 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; median_share |
| 128 | 128 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; n_events |
| +11.5 | 11.4777 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_negRN_bp |
| +49.0 | 49.0015 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_RP_bp |
| −0.51 | -0.510622 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; agg_share |
| −0.67 | -0.66989 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; median_share |
| 48 | 48 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; n_events |
| 44 | 44 | `data/clean/analysis/treasury_flagged_summary.csv` | final-results | row threshold=primary -0.25%; n_flagged |

## Slide 20. Price share is the price’s part of how much the gap closed in 5 days

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 5 | 5 | `spec.md` | final-results | section 9: primary horizon h = 5 sessions |
| 0.25% | 0.25 | `spec.md` | final-results | section 8, rule 1: d_t <= -0.25% |

## Slide 21. 256 events in 146 weeks; 212 remain after the Treasury fix

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 22 | 22 | `data/clean/analysis/event_counts.csv` | final-results | row primary, ticker, ALL; events_credit stress |
| 7 | 7 | `data/clean/analysis/event_counts.csv` | final-results | row primary, ticker, ALL; weeks_credit stress |
| 56 | 56 | `data/clean/analysis/event_counts.csv` | final-results | row primary, ticker, ALL; events_rate stress |
| 29 | 29 | `data/clean/analysis/event_counts.csv` | final-results | row primary, ticker, ALL; weeks_rate stress |
| 256 | 256 | `data/clean/analysis/event_counts.csv` | final-results | row primary, ticker, ALL; events |
| 146 | 146 | `data/clean/analysis/event_counts.csv` | final-results | row primary, ticker, ALL; weeks |
| 212 | 212 | `data/clean/analysis/populations.csv` | final-results | row 'price-share means and event regression: baseline'; events |

**Table `event_counts`**: data/clean/analysis/event_counts.csv @ final-results (threshold 'primary -0.25%', by ticker): events, events_calm, events_credit stress, events_rate stress, treasury_timing_affected; Kept = sum of after_treatment_events_* columns. SHY row: data/clean/validation_report.txt ('0 events').

## Slide 22. We made the median primary because a few extreme events swing the mean

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| −0.48 | -0.480521 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=all, level=all narrowed events; mean_share |
| 0.79 | 0.792627 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=all, level=all narrowed events; median_share |
| 192 | 192 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=all, level=all narrowed events; n_events |
| 0.34 | 0.341912 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=calm; mean_share |
| −1.70 | -1.69526 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=rate stress; mean_share |
| The original plan used the mean price share. The mean proved unreliable because price share is a ratio that becomes unstable when the gap change is small (mean -0.20 vs median 0.80 in the original results). The switch to the median and aggregate share was logged in `spec.md` at 19:56 on 2026-11-30, after the original mean results were seen and before the robust results existed (committed 20:04). The median share, the aggregate share and the price and NAV contributions in basis points are now the primary summaries; the mean share and the price_share regression are secondary. | The original plan used the mean price share. The mean proved unreliable because price share is a ratio that becomes unstable when the gap change is small (mean -0.20 vs median 0.80 in the original results). The switch to the median and aggregate share was logged in `spec.md` at 19:56 on 2026-11-30, after the original mean results were seen and before the robust results existed (committed 20:04). The median share, the aggregate share and the price and NAV contributions in basis points are now the primary summaries; the mean share and the price_share regression are secondary. | `docs/price_share_robustness.md` | final-results | first paragraph, verbatim (the closing 'Generated by ...' command sentence omitted) |
| −0.20 | -0.2 | `docs/price_share_robustness.md` | final-results | first paragraph: 'mean -0.20 vs median 0.80 in the original results' |
| 0.80 | 0.8 | `docs/price_share_robustness.md` | final-results | first paragraph: 'median 0.80' |
| +27 | 27 | `docs/results.md` | final-results | section 3: 'gap +27bp' |
| −900 | -900 | `docs/results.md` | final-results | section 3: 'NAV -900bp' |
| −873 | -873 | `docs/results.md` | final-results | section 3: 'LQD on 2020-03-06: price -873bp' |
| −31.8 | -31.8 | `docs/results.md` | final-results | section 3: 'share -31.8' |
| −0.48 to 0.43 | [-0.48, 0.43] | `docs/results.md` | final-results | section 7: 'the mean ranges from -0.48 to 0.43' |
| 0.76 to 0.87 | [0.76, 0.87] | `docs/results.md` | final-results | section 7: 'The median stays between 0.76 and 0.87' |

## Slide 23. Our same-day NAV slopes replicate Shim & Todorov for Treasuries

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| −10.5 | -10.4736 | `data/clean/analysis/validation_event_study.csv` | final-results | category=High yield, side=bottom 5% (discount), k=5; mean_cum_nav_bp |
| +32.7 | 32.6759 | `data/clean/analysis/validation_event_study.csv` | final-results | category=High yield, side=bottom 5% (discount), k=5; mean_cum_price_bp |
| 0.459 | 0.458716 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=High yield; b_rN_on_rP |
| [0.377, 0.541] | [0.376593, 0.540838] | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=High yield; ci_low, ci_high |
| 0.545 | 0.545 | `data/clean/analysis/validation_regressions.csv` | final-results | row level=category, group=High yield; shim_todorov_b |
| September 2017 to February 2020 | 2017-09..2020-02 | `spec.md` | final-results | section 2: 'Their main sample runs from September 2017 to February 2020' |

**Table `validation`**: data/clean/analysis/validation_regressions.csv @ final-results (level=category): funds, b_rN_on_rP, se, ci_low, ci_high, shim_todorov_b. Same-day NAV return on price return, 2017-09-01 to 2020-02-29, Driscoll-Kraay SE, 0 lags.

## Slide 24. No fund type or discount size reliably changes how the gap closes

Presenter or answerer: Maanya.

**Table `summary_cat_size`**: data/clean/analysis/price_share_robust.csv @ final-results: n_events, n_weeks, median_share(+ci), agg_share(+ci), mean_share, mean_RP_bp, mean_negRN_bp; * = flag 'limited information: fewer than 10 weeks'

## Slide 25. By formation and conditions, only calm vs 2022 stands out

Presenter or answerer: Maanya.

**Table `summary_form_cond`**: data/clean/analysis/price_share_robust.csv @ final-results: n_events, n_weeks, median_share(+ci), agg_share(+ci), mean_share, mean_RP_bp, mean_negRN_bp; * = flag 'limited information: fewer than 10 weeks'

## Slide 26. Rate stress is negative in all five checks; formation and credit stress flip

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 5 | 5 | `data/clean/analysis/robustness_regressions.csv` | final-results | count of the 5 checks with a negative rate-stress estimate |
| 3 | 3 | `data/clean/analysis/robustness_regressions.csv` | final-results | count of the 5 checks with rate-stress p_value < 0.05 |
| 126 | 126 | `data/clean/analysis/robustness_regressions.csv` | final-results | check=baseline; n_clusters |
| 192 | 192 | `data/clean/analysis/robustness_regressions.csv` | final-results | check=baseline; n |
| 6 | 6 | `docs/results.md` | final-results | section 7, R4 row: 'before: -15.6 (0.041; 6 events, 3 weeks)' |
| 3 | 3 | `docs/results.md` | final-results | section 7, R4 row: 'before: -15.6 (0.041; 6 events, 3 weeks)' |

**Table `robustness`**: data/clean/analysis/robustness_regressions.csv @ final-results: estimate and p_value for formation[sudden], conditions[credit stress] (R4: conditions_split[...before/from 3/23]), conditions[rate stress] (R4: conditions_split[rate stress]); data/clean/analysis/robustness_group_means.csv: mean_price_share, median_price_share for predictor=all.

## Slide 27. Sudden and slow discounts follow similar price and NAV paths

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 60 | 60 | `data/clean/analysis/event_paths.csv` | final-results | formation=slow buildup; n_events |
| −50.5 | -50.5395 | `data/clean/analysis/event_paths.csv` | final-results | formation=slow buildup, k=5, series=nav; mean_bp |
| +4.5 | 4.50249 | `data/clean/analysis/event_paths.csv` | final-results | formation=slow buildup, k=5, series=price; mean_bp |
| 47 | 47 | `data/clean/analysis/event_paths.csv` | final-results | formation=slow buildup; n_weeks |
| 152 | 152 | `data/clean/analysis/event_paths.csv` | final-results | formation=sudden; n_events |
| −48.4 | -48.4389 | `data/clean/analysis/event_paths.csv` | final-results | formation=sudden, k=5, series=nav; mean_bp |
| +8.7 | 8.68655 | `data/clean/analysis/event_paths.csv` | final-results | formation=sudden, k=5, series=price; mean_bp |
| 99 | 99 | `data/clean/analysis/event_paths.csv` | final-results | formation=sudden; n_weeks |
| 212 | 212 | `data/clean/analysis/populations.csv` | final-results | row 'price-share means and event regression: baseline'; events |
| 20 | 20 | `data/clean/analysis/populations.csv` | final-results | row 'price-share means and event regression: baseline'; excluded_widened + excluded_insufficiently_narrowed |

Chart `figures/fig_formation_paths.png` (drawn by `figures/make_figures.py` from the values above; paths from `data/clean/analysis/event_paths.csv` @ final-results)

## Slide 28. On ordinary days NAV does most of the closing; only high yield is precise

Presenter or answerer: Maanya.

**Table `alldays`**: data/clean/analysis/alldays_regressions.csv @ final-results: implied_price_share, share_se (Driscoll-Kraay), share_se_nw (Newey-West), h = 1 and 5.

## Slide 29. Munis are the only category whose split differs between 2020 and 2022

Presenter or answerer: Maanya.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 0.00 | 0.000971724 | `data/clean/analysis/alldays_interactions.csv` | final-results | category=Muni, h=5, kind=implied share, term=calm; estimate |
| 1.40 | 1.39604 | `data/clean/analysis/alldays_interactions.csv` | final-results | category=Muni, h=5, kind=implied share, term=credit stress; estimate |
| −0.97 | -0.968653 | `data/clean/analysis/alldays_interactions.csv` | final-results | category=Muni, h=5, kind=implied share, term=rate stress; estimate |
| 0.4 | 0.4 | `docs/results.md` | final-results | section 5: 'No other category shows a condition difference with p < 0.4 under either SE type' |

**Table `muni`**: data/clean/analysis/alldays_interactions.csv @ final-results: category=Muni, kind=share difference, h=3 and 5: estimate, p_value (DK), p_value_nw.

## Slide 30. Exploratory: the discount shrank by similar dollar amounts in every condition

Presenter or answerer: Maanya.

**Table `dollar`**: data/clean/analysis/exploratory_group_dollar_outcomes.csv @ final-results: n_events, price_change_mean, nav_change_mean, discount_change_mean, n_smaller, n_fully_closed (per $100 of starting NAV, 5 sessions, all closure groups).

## Slide 31. Every change is logged, including those made after seeing results

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 77 | 77 | `spec.md` | final-results | change log 2026-11-30: 'removes 77 of 336 qualifying episodes' |
| 336 | 336 | `spec.md` | final-results | change log 2026-11-30: 'removes 77 of 336 qualifying episodes' |

## Slide 32. Anyone can rerun the pipeline from the frozen snapshot and pinned packages

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 3.13.5 | 3.13.5 | `README.md` | final-results | Setup: 'Outputs were produced with Python 3.13.5' |
| 3.15.0 | 3.15.0 | `docs/data_checks.md` | final-results | section 7: 'On Om's machine (Python 3.15.0, pandas 3.1.1)' |
| 10,000 | 10000 | `docs/price_share_robustness.md` | final-results | 'Intervals: 10,000 bootstrap resamples, seed 42' |
| 42 | 42 | `docs/price_share_robustness.md` | final-results | 'Intervals: 10,000 bootstrap resamples, seed 42' |
| 781a117 | 781a117 | `git log -1 baseline-pre-rerun` | baseline-pre-rerun | commit message: '781a117 Sign spec; regenerate baseline on Om's machine (floating-point differences only)' |

## Slide 33. Small stress samples, an unstable ratio and one issuer limit what we can claim

Presenter or answerer: Om.

| Shown | Raw value | File | Tag | Where in the file |
|---|---|---|---|---|
| 58 | 58 | `data/clean/analysis/populations.csv` | final-results | row 'approximation check'; events |
| 0.90 | 0.903 | `data/clean/analysis/populations.csv` | final-results | row 'approximation check'; notes 'max /(RP-RN)-dg/ = 0.903 bp' |
| 16 | 16 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; n_events |
| 7 | 7 | `data/clean/analysis/price_share_robust.csv` | final-results | row predictor=conditions, level=credit stress; n_weeks |
| 4–6 | [4, 6] | `docs/results.md` | final-results | section 9, item 1: 'Treasury summaries rest on 4-6 events' |

## Chart construction details

- `fig_tlt_lqd_volatility.png`: for TLT and LQD, the daily `discount` column of `data/clean/panel.csv`
  (x 100, in %), its 10-session rolling standard deviation, and the last reading of each week ending
  Sunday, 2020-11-01 to 2021-03-28. The script asserts four values against docs/data_checks.md section
  1, Evidence 2: TLT 0.133 (week ending 2021-01-17), 0.054 (2021-01-24), 0.035 (2021-01-31); LQD 0.202
  (2021-03-07). The series is saved next to the chart as `fig_tlt_lqd_volatility_data.csv`.
- `fig_calm_vs_rate_contributions.png`: bars are `mean_RP_bp` and `mean_negRN_bp`, whiskers their
  bootstrap intervals (`*_ci_low`, `*_ci_high`); a bar is solid when its interval excludes zero.
- `fig_three_summaries.png`: `median_share`, `agg_share`, `mean_share` and their bootstrap intervals.
- `fig_two_paths.png`: the $99 / $100 / $99.50 example from Maanya's deck (slide 2). Its price shares
  (1, 0 and 0.5) follow from the example: the price closes all, none or $0.50 of the $1 gap.
- `fig_formation_paths.png`: `event_paths.csv` columns `mean_bp`, `ci_low_bp`, `ci_high_bp`.

## Definitions and labels that are not results

| Token | What it is and where it comes from |
|---|---|
| 1 | price share of 1 (diagram); 1 bp; H1/R1 labels; 1 day horizon (spec.md sections 9, 11C) |
| 0 | price share of 0 (diagram); 'Day 0' |
| 0.5 | price share of one half in the $99.50 example (Maanya deck slide 2: $0.50 of the $1 gap) |
| 5 | 5 trading days (spec.md section 9); 'Day 5'; H5 label |
| 2 | H2 / R2 labels |
| 3 | H3 / R3 labels; 3 days (spec.md section 9 secondary horizon) |
| 4 | H4 / R4 labels |
| 0.01% | definition of a basis point |
| 95% | 95% intervals (spec.md section 11B; docs/price_share_robustness.md) |
| 10 | 'fewer than 10 weeks' flag (docs/price_share_robustness.md) |
| 2015 | sample start year (spec.md section 5) |
| 2020 | credit-stress window year (spec.md section 10) |
| 2021 | Shim & Todorov publication year (spec.md section 2); 2021-01-11 break year (docs/data_checks.md) |
| 2022 | rate-stress window year (spec.md section 10) |
| 2023 | December 2023 falsification check (docs/data_checks.md section 1) |
| 2024 | end of the falsification window, May 2024 (docs/data_checks.md section 1) |
| 2026 | sample end year (spec.md section 5) |
| 2018 | NAV catch-up test window 2018-2019 (docs/data_checks.md section 1, Evidence 3) |
| 2019 | NAV catch-up test window 2018-2019 (docs/data_checks.md section 1, Evidence 3) |
| 2021-01-11 | date of the Treasury break (docs/data_checks.md section 1; spec.md change log) |
| 2021-01-08 | end of the 'before' window (docs/data_checks.md section 1, Evidence 1) |
| 2021-06-30 | end of the 'after' window (docs/data_checks.md section 1, Evidence 1) |
| 2020-07-01 | start of the 'before' window (docs/data_checks.md section 1, Evidence 1) |
| 2020-03-01 | credit-stress window start (spec.md section 10) |
| 2020-04-30 | credit-stress window end (spec.md section 10) |
| 2023-12-01 | index switch to 4pm (docs/data_checks.md section 1) |
| 2021-02 | NAV catch-up 'after' window start, 2021-02 (docs/data_checks.md section 1, Evidence 3) |
| 11 | '11 Jan 2021' chart label (docs/data_checks.md section 1) |
| 6 | '6 March 2020' (docs/results.md section 3, LQD example date); t-6 spacing rule (spec.md section 8) |
| 3/23 | credit-stress split date, 2020-03-23 (spec.md section 12, check 4) |
| 25 | size bucket edge 25 bp (spec.md section 10) |
| 50 | size bucket edge 50 bp (spec.md section 10) |
| 100 | size bucket edge 100 bp (spec.md section 10); $100 NAV in the example |
| 2026-11-26 | change-log row date (spec.md change log) |
| 2026-11-28 | change-log row date (spec.md change log) |
| 2026-11-30 | change-log row date (spec.md change log) |
| 5% | bottom-5% threshold (spec.md section 8 robustness) and the 5% significance level |
| $100 | dollar outcomes per $100 of starting NAV (docs/results.md section 8) |
| 2016 | year of the HYG example event, 2016-11-10 (event_outcomes.csv) |
| 8 | spec.md section numbers cited in notes |
| 9 | spec.md section numbers cited in notes |

Slide numbers in cross-references ("slide 4", "slides 15 to 17") and document section numbers
("spec.md sections 7 to 10") are navigation and citations, not data.
