# Sources for every number in main.tex

Main analysis: checked against the repo at the `final-results` tag, plus the documentation corrections of 2026-12-30. Tests A to D: checked against `data/clean/analysis/v2/`, produced on 2026-12-30 under the plan committed as `fbd36f2`. CSV files are in `data/clean/analysis/` unless a path is given;
`panel.csv` is `data/clean/panel.csv`. Line numbers refer to `paper/main.tex`.

- **Raw** is the unrounded value. Every printed value equals it after rounding.
- Values marked `panel.csv` or `event_outcomes.csv` are computed from that file's rows as described. The others are read directly from the named column.
- Two numbers in the text come from unplanned checks and are recomputed from the event files: test B without the week of 2020-03-09 (`v2/v2_b_rates_events.csv`) and test D without the week of 2013-06-17 (`v2/v2_d_taper_events.csv`). HYG's average share change is the mean of its event rows in `v2/v2_c_flows_windows.csv`.
- "Kept" events are the 212 with `treasury_timing_affected` = False. "Narrowed" events are the 192 kept events with `dg_5` >= 0.25 x |`log_gap`|.

## Mismatches found and corrected

Table numbers are those of the current paper.

| Where | Paper had | File value | Now | File |
|---|---|---|---|---|
| Table 3, SHY after/before | 0.85 | 0.7962 | 0.80 | panel.csv |
| Table 3, HYG after/before | 0.52 | 0.5137 | 0.51 | panel.csv |
| Table 4 note, IEF post-break SD | 0.017% | 0.0249% over the table's own window (Feb 2021 to Dec 2023); 0.017% is Jan 11 to Jun 30, 2021 | 0.025% | panel.csv |
| Table 5, investment grade, Shim-Todorov | n/r (not reported) | 0.897 (over 5 years) and 0.783 (1-5 years) | 0.897 / 0.783 | Shim and Todorov (2021), Table 3(a) |

## Not supported by a repo file

| Line | Item | Status |
|---|---|---|
| 323 | 0.897 and 0.783 come from Shim and Todorov (2021), Table 3(a). 0.941 and 0.545 are in spec.md and were also confirmed there | not in repo |
| 685 | $1, $99 and $100 are illustrative values | not in repo |

Statements about what other cited papers find are also outside the repo. The statements about Shim and Todorov (2021) were checked against the paper; those about Karmaziene and Terrada (2026), Kuong et al. (2024), Koont et al. (2025) and Dannhauser and Hoseinzade (2022) were checked against their abstracts. The Appendix F reproduction is recorded in `docs/data_checks.md` section 7 as reported by Om; it was not re-run for this file. The test counts for the additional tests (272 run, 270 passed) come from a run of the full suite on 2026-12-30. The independent recomputation of tests A to D by separate AI agents was done on 2026-12-30; its code is not in the repo.

## Tables

### Table 1

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 109 | SHY | Events | 0 | 0 | event_counts.csv | row by=ticker, group=SHY (no row: zero events); events |
| 109 | SHY | Calm / credit / rate | 0 / 0 / 0 | 0, 0, 0 | event_counts.csv | row by=ticker, group=SHY (no row: zero events); events_calm, events_credit stress, events_rate stress |
| 109 | SHY | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=SHY (no row: zero events); treasury_timing_affected |
| 109 | SHY | Asset class | Treasury |  | panel.csv | ticker=SHY; category |
| 110 | IEF | Events | 4 | 4 | event_counts.csv | row by=ticker, group=IEF; events |
| 110 | IEF | Calm / credit / rate | 2 / 2 / 0 | 2, 2, 0 | event_counts.csv | row by=ticker, group=IEF; events_calm, events_credit stress, events_rate stress |
| 110 | IEF | Excluded | 2 | 2 | event_counts.csv | row by=ticker, group=IEF; treasury_timing_affected |
| 110 | IEF | Asset class | Treasury |  | panel.csv | ticker=IEF; category |
| 111 | TLT | Events | 46 | 46 | event_counts.csv | row by=ticker, group=TLT; events |
| 111 | TLT | Calm / credit / rate | 42 / 4 / 0 | 42, 4, 0 | event_counts.csv | row by=ticker, group=TLT; events_calm, events_credit stress, events_rate stress |
| 111 | TLT | Excluded | 42 | 42 | event_counts.csv | row by=ticker, group=TLT; treasury_timing_affected |
| 111 | TLT | Asset class | Treasury |  | panel.csv | ticker=TLT; category |
| 112 | IGSB | Events | 5 | 5 | event_counts.csv | row by=ticker, group=IGSB; events |
| 112 | IGSB | Calm / credit / rate | 3 / 1 / 1 | 3, 1, 1 | event_counts.csv | row by=ticker, group=IGSB; events_calm, events_credit stress, events_rate stress |
| 112 | IGSB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=IGSB; treasury_timing_affected |
| 112 | IGSB | Asset class | Investment grade |  | panel.csv | ticker=IGSB; category |
| 113 | LQD | Events | 26 | 26 | event_counts.csv | row by=ticker, group=LQD; events |
| 113 | LQD | Calm / credit / rate | 16 / 2 / 8 | 16, 2, 8 | event_counts.csv | row by=ticker, group=LQD; events_calm, events_credit stress, events_rate stress |
| 113 | LQD | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=LQD; treasury_timing_affected |
| 113 | LQD | Asset class | Investment grade |  | panel.csv | ticker=LQD; category |
| 114 | SHYG | Events | 35 | 35 | event_counts.csv | row by=ticker, group=SHYG; events |
| 114 | SHYG | Calm / credit / rate | 19 / 3 / 13 | 19, 3, 13 | event_counts.csv | row by=ticker, group=SHYG; events_calm, events_credit stress, events_rate stress |
| 114 | SHYG | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=SHYG; treasury_timing_affected |
| 114 | SHYG | Asset class | High yield |  | panel.csv | ticker=SHYG; category |
| 115 | HYG | Events | 58 | 58 | event_counts.csv | row by=ticker, group=HYG; events |
| 115 | HYG | Calm / credit / rate | 39 / 4 / 15 | 39, 4, 15 | event_counts.csv | row by=ticker, group=HYG; events_calm, events_credit stress, events_rate stress |
| 115 | HYG | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=HYG; treasury_timing_affected |
| 115 | HYG | Asset class | High yield |  | panel.csv | ticker=HYG; category |
| 116 | SUB | Events | 6 | 6 | event_counts.csv | row by=ticker, group=SUB; events |
| 116 | SUB | Calm / credit / rate | 4 / 1 / 1 | 4, 1, 1 | event_counts.csv | row by=ticker, group=SUB; events_calm, events_credit stress, events_rate stress |
| 116 | SUB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=SUB; treasury_timing_affected |
| 116 | SUB | Asset class | Muni |  | panel.csv | ticker=SUB; category |
| 117 | MUB | Events | 18 | 18 | event_counts.csv | row by=ticker, group=MUB; events |
| 117 | MUB | Calm / credit / rate | 12 / 3 / 3 | 12, 3, 3 | event_counts.csv | row by=ticker, group=MUB; events_calm, events_credit stress, events_rate stress |
| 117 | MUB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=MUB; treasury_timing_affected |
| 117 | MUB | Asset class | Muni |  | panel.csv | ticker=MUB; category |
| 118 | EMB | Events | 58 | 58 | event_counts.csv | row by=ticker, group=EMB; events |
| 118 | EMB | Calm / credit / rate | 41 / 2 / 15 | 41, 2, 15 | event_counts.csv | row by=ticker, group=EMB; events_calm, events_credit stress, events_rate stress |
| 118 | EMB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=EMB; treasury_timing_affected |
| 118 | EMB | Asset class | Emerging markets |  | panel.csv | ticker=EMB; category |
| 120 | All | Events | 256 | 256 | event_counts.csv | row by=ticker, group=ALL; events |
| 120 | All | Calm / credit / rate | 178 / 22 / 56 | 178, 22, 56 | event_counts.csv | row by=ticker, group=ALL; events_calm, events_credit stress, events_rate stress |
| 120 | All | Excluded | 44 | 44 | event_counts.csv | row by=ticker, group=ALL; treasury_timing_affected |

### Table 2

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 139 | SHY | Mean | 0.022 | 0.0219845 | panel.csv | ticker=SHY; mean of discount x 100, all rows |
| 139 | SHY | Median | 0.021 | 0.0212649 | panel.csv | ticker=SHY; median of discount x 100, all rows |
| 139 | SHY | SD | 0.022 | 0.0217236 | panel.csv | ticker=SHY; SD of discount x 100, all rows |
| 139 | SHY | Minimum | -0.11 | -0.114968 | panel.csv | ticker=SHY; minimum of discount x 100, all rows |
| 139 | SHY | Date of minimum | 2025-04-04 |  | panel.csv | ticker=SHY; date of the lowest discount |
| 139 | SHY | Days at a discount | 12.0 | 12.0027 | panel.csv | ticker=SHY; share of rows with discount < 0, x 100 |
| 139 | SHY | Primary events | 0 | 0 | panel.csv; event_counts.csv | ticker=SHY; event = True |
| 140 | IEF | Mean | 0.025 | 0.0253293 | panel.csv | ticker=IEF; mean of discount x 100, all rows |
| 140 | IEF | Median | 0.029 | 0.0287586 | panel.csv | ticker=IEF; median of discount x 100, all rows |
| 140 | IEF | SD | 0.066 | 0.065623 | panel.csv | ticker=IEF; SD of discount x 100, all rows |
| 140 | IEF | Minimum | -1.08 | -1.08159 | panel.csv | ticker=IEF; minimum of discount x 100, all rows |
| 140 | IEF | Date of minimum | 2020-03-11 |  | panel.csv | ticker=IEF; date of the lowest discount |
| 140 | IEF | Days at a discount | 19.6 | 19.5887 | panel.csv | ticker=IEF; share of rows with discount < 0, x 100 |
| 140 | IEF | Primary events | 4 | 4 | panel.csv; event_counts.csv | ticker=IEF; event = True |
| 141 | TLT | Mean | 0.036 | 0.0361408 | panel.csv | ticker=TLT; mean of discount x 100, all rows |
| 141 | TLT | Median | 0.047 | 0.0470419 | panel.csv | ticker=TLT; median of discount x 100, all rows |
| 141 | TLT | SD | 0.206 | 0.205633 | panel.csv | ticker=TLT; SD of discount x 100, all rows |
| 141 | TLT | Minimum | -4.98 | -4.97652 | panel.csv | ticker=TLT; minimum of discount x 100, all rows |
| 141 | TLT | Date of minimum | 2020-03-11 |  | panel.csv | ticker=TLT; date of the lowest discount |
| 141 | TLT | Days at a discount | 24.7 | 24.7471 | panel.csv | ticker=TLT; share of rows with discount < 0, x 100 |
| 141 | TLT | Primary events | 46 | 46 | panel.csv; event_counts.csv | ticker=TLT; event = True |
| 142 | IGSB | Mean | 0.055 | 0.0551418 | panel.csv | ticker=IGSB; mean of discount x 100, all rows |
| 142 | IGSB | Median | 0.054 | 0.0538434 | panel.csv | ticker=IGSB; median of discount x 100, all rows |
| 142 | IGSB | SD | 0.229 | 0.228906 | panel.csv | ticker=IGSB; SD of discount x 100, all rows |
| 142 | IGSB | Minimum | -6.93 | -6.93323 | panel.csv | ticker=IGSB; minimum of discount x 100, all rows |
| 142 | IGSB | Date of minimum | 2020-03-19 |  | panel.csv | ticker=IGSB; date of the lowest discount |
| 142 | IGSB | Days at a discount | 15.2 | 15.2394 | panel.csv | ticker=IGSB; share of rows with discount < 0, x 100 |
| 142 | IGSB | Primary events | 5 | 5 | panel.csv; event_counts.csv | ticker=IGSB; event = True |
| 143 | LQD | Mean | 0.108 | 0.107643 | panel.csv | ticker=LQD; mean of discount x 100, all rows |
| 143 | LQD | Median | 0.088 | 0.0882999 | panel.csv | ticker=LQD; median of discount x 100, all rows |
| 143 | LQD | SD | 0.285 | 0.28496 | panel.csv | ticker=LQD; SD of discount x 100, all rows |
| 143 | LQD | Minimum | -5.08 | -5.08037 | panel.csv | ticker=LQD; minimum of discount x 100, all rows |
| 143 | LQD | Date of minimum | 2020-03-19 |  | panel.csv | ticker=LQD; date of the lowest discount |
| 143 | LQD | Days at a discount | 21.5 | 21.5105 | panel.csv | ticker=LQD; share of rows with discount < 0, x 100 |
| 143 | LQD | Primary events | 26 | 26 | panel.csv; event_counts.csv | ticker=LQD; event = True |
| 144 | SHYG | Mean | 0.239 | 0.239349 | panel.csv | ticker=SHYG; mean of discount x 100, all rows |
| 144 | SHYG | Median | 0.231 | 0.230722 | panel.csv | ticker=SHYG; median of discount x 100, all rows |
| 144 | SHYG | SD | 0.262 | 0.262369 | panel.csv | ticker=SHYG; SD of discount x 100, all rows |
| 144 | SHYG | Minimum | -1.59 | -1.59125 | panel.csv | ticker=SHYG; minimum of discount x 100, all rows |
| 144 | SHYG | Date of minimum | 2020-03-20 |  | panel.csv | ticker=SHYG; date of the lowest discount |
| 144 | SHYG | Days at a discount | 10.7 | 10.6541 | panel.csv | ticker=SHYG; share of rows with discount < 0, x 100 |
| 144 | SHYG | Primary events | 35 | 35 | panel.csv; event_counts.csv | ticker=SHYG; event = True |
| 145 | HYG | Mean | 0.208 | 0.207527 | panel.csv | ticker=HYG; mean of discount x 100, all rows |
| 145 | HYG | Median | 0.188 | 0.188154 | panel.csv | ticker=HYG; median of discount x 100, all rows |
| 145 | HYG | SD | 0.303 | 0.302788 | panel.csv | ticker=HYG; SD of discount x 100, all rows |
| 145 | HYG | Minimum | -1.28 | -1.27995 | panel.csv | ticker=HYG; minimum of discount x 100, all rows |
| 145 | HYG | Date of minimum | 2020-03-20 |  | panel.csv | ticker=HYG; date of the lowest discount |
| 145 | HYG | Days at a discount | 16.7 | 16.6554 | panel.csv | ticker=HYG; share of rows with discount < 0, x 100 |
| 145 | HYG | Primary events | 58 | 58 | panel.csv; event_counts.csv | ticker=HYG; event = True |
| 146 | SUB | Mean | 0.105 | 0.10471 | panel.csv | ticker=SUB; mean of discount x 100, all rows |
| 146 | SUB | Median | 0.100 | 0.100359 | panel.csv | ticker=SUB; median of discount x 100, all rows |
| 146 | SUB | SD | 0.204 | 0.204443 | panel.csv | ticker=SUB; SD of discount x 100, all rows |
| 146 | SUB | Minimum | -5.90 | -5.9043 | panel.csv | ticker=SUB; minimum of discount x 100, all rows |
| 146 | SUB | Date of minimum | 2020-03-19 |  | panel.csv | ticker=SUB; date of the lowest discount |
| 146 | SUB | Days at a discount | 19.0 | 18.9818 | panel.csv | ticker=SUB; share of rows with discount < 0, x 100 |
| 146 | SUB | Primary events | 6 | 6 | panel.csv; event_counts.csv | ticker=SUB; event = True |
| 147 | MUB | Mean | 0.089 | 0.088977 | panel.csv | ticker=MUB; mean of discount x 100, all rows |
| 147 | MUB | Median | 0.090 | 0.0901119 | panel.csv | ticker=MUB; median of discount x 100, all rows |
| 147 | MUB | SD | 0.228 | 0.227792 | panel.csv | ticker=MUB; SD of discount x 100, all rows |
| 147 | MUB | Minimum | -5.77 | -5.76713 | panel.csv | ticker=MUB; minimum of discount x 100, all rows |
| 147 | MUB | Date of minimum | 2020-03-18 |  | panel.csv | ticker=MUB; date of the lowest discount |
| 147 | MUB | Days at a discount | 24.3 | 24.3425 | panel.csv | ticker=MUB; share of rows with discount < 0, x 100 |
| 147 | MUB | Primary events | 18 | 18 | panel.csv; event_counts.csv | ticker=MUB; event = True |
| 148 | EMB | Mean | 0.284 | 0.283893 | panel.csv | ticker=EMB; mean of discount x 100, all rows |
| 148 | EMB | Median | 0.274 | 0.274204 | panel.csv | ticker=EMB; median of discount x 100, all rows |
| 148 | EMB | SD | 0.417 | 0.417311 | panel.csv | ticker=EMB; SD of discount x 100, all rows |
| 148 | EMB | Minimum | -7.72 | -7.72017 | panel.csv | ticker=EMB; minimum of discount x 100, all rows |
| 148 | EMB | Date of minimum | 2020-03-18 |  | panel.csv | ticker=EMB; date of the lowest discount |
| 148 | EMB | Days at a discount | 11.5 | 11.5307 | panel.csv | ticker=EMB; share of rows with discount < 0, x 100 |
| 148 | EMB | Primary events | 58 | 58 | panel.csv; event_counts.csv | ticker=EMB; event = True |

### Table 3

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 174 | SHY | SD before | 0.013 | 0.013426 | panel.csv | SD of discount x 100, ticker=SHY, 2020-07-01 to 2021-01-08 |
| 174 | SHY | SD after | 0.011 | 0.0106898 | panel.csv | SD of discount x 100, ticker=SHY, 2021-01-11 to 2021-06-30 |
| 174 | SHY | After / before | 0.80 | 0.7962 | panel.csv | ratio of the two unrounded SDs, ticker=SHY |
| 175 | IEF | SD before | 0.055 | 0.0550782 | panel.csv | SD of discount x 100, ticker=IEF, 2020-07-01 to 2021-01-08 |
| 175 | IEF | SD after | 0.017 | 0.016906 | panel.csv | SD of discount x 100, ticker=IEF, 2021-01-11 to 2021-06-30 |
| 175 | IEF | After / before | 0.31 | 0.306945 | panel.csv | ratio of the two unrounded SDs, ticker=IEF |
| 176 | TLT | SD before | 0.183 | 0.182707 | panel.csv | SD of discount x 100, ticker=TLT, 2020-07-01 to 2021-01-08 |
| 176 | TLT | SD after | 0.038 | 0.0380629 | panel.csv | SD of discount x 100, ticker=TLT, 2021-01-11 to 2021-06-30 |
| 176 | TLT | After / before | 0.21 | 0.208327 | panel.csv | ratio of the two unrounded SDs, ticker=TLT |
| 177 | LQD | SD before | 0.191 | 0.190569 | panel.csv | SD of discount x 100, ticker=LQD, 2020-07-01 to 2021-01-08 |
| 177 | LQD | SD after | 0.118 | 0.118275 | panel.csv | SD of discount x 100, ticker=LQD, 2021-01-11 to 2021-06-30 |
| 177 | LQD | After / before | 0.62 | 0.620639 | panel.csv | ratio of the two unrounded SDs, ticker=LQD |
| 178 | IGSB | SD before | 0.054 | 0.0539199 | panel.csv | SD of discount x 100, ticker=IGSB, 2020-07-01 to 2021-01-08 |
| 178 | IGSB | SD after | 0.037 | 0.0370586 | panel.csv | SD of discount x 100, ticker=IGSB, 2021-01-11 to 2021-06-30 |
| 178 | IGSB | After / before | 0.69 | 0.687289 | panel.csv | ratio of the two unrounded SDs, ticker=IGSB |
| 179 | HYG | SD before | 0.291 | 0.291421 | panel.csv | SD of discount x 100, ticker=HYG, 2020-07-01 to 2021-01-08 |
| 179 | HYG | SD after | 0.150 | 0.14971 | panel.csv | SD of discount x 100, ticker=HYG, 2021-01-11 to 2021-06-30 |
| 179 | HYG | After / before | 0.51 | 0.513725 | panel.csv | ratio of the two unrounded SDs, ticker=HYG |
| 180 | SHYG | SD before | 0.232 | 0.231743 | panel.csv | SD of discount x 100, ticker=SHYG, 2020-07-01 to 2021-01-08 |
| 180 | SHYG | SD after | 0.116 | 0.116106 | panel.csv | SD of discount x 100, ticker=SHYG, 2021-01-11 to 2021-06-30 |
| 180 | SHYG | After / before | 0.50 | 0.501011 | panel.csv | ratio of the two unrounded SDs, ticker=SHYG |
| 181 | MUB | SD before | 0.111 | 0.111238 | panel.csv | SD of discount x 100, ticker=MUB, 2020-07-01 to 2021-01-08 |
| 181 | MUB | SD after | 0.090 | 0.0904035 | panel.csv | SD of discount x 100, ticker=MUB, 2021-01-11 to 2021-06-30 |
| 181 | MUB | After / before | 0.81 | 0.812707 | panel.csv | ratio of the two unrounded SDs, ticker=MUB |
| 182 | SUB | SD before | 0.073 | 0.0727757 | panel.csv | SD of discount x 100, ticker=SUB, 2020-07-01 to 2021-01-08 |
| 182 | SUB | SD after | 0.055 | 0.0545511 | panel.csv | SD of discount x 100, ticker=SUB, 2021-01-11 to 2021-06-30 |
| 182 | SUB | After / before | 0.75 | 0.749578 | panel.csv | ratio of the two unrounded SDs, ticker=SUB |
| 183 | EMB | SD before | 0.249 | 0.249458 | panel.csv | SD of discount x 100, ticker=EMB, 2020-07-01 to 2021-01-08 |
| 183 | EMB | SD after | 0.280 | 0.279886 | panel.csv | SD of discount x 100, ticker=EMB, 2021-01-11 to 2021-06-30 |
| 183 | EMB | After / before | 1.12 | 1.12198 | panel.csv | ratio of the two unrounded SDs, ticker=EMB |

### Table 4

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 215 | TLT | NAV slope before | 0.95 | 0.947402 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=TLT, 2018-01-01 to 2019-12-31 |
| 215 | TLT | NAV slope after | -0.32 | -0.323595 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=TLT, 2021-02-01 to 2023-12-31 |
| 215 | TLT | Correlation before | 0.22 | 0.215228 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=TLT, 2018-01-01 to 2019-12-31 |
| 215 | TLT | Correlation after | -0.02 | -0.0164968 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=TLT, 2021-02-01 to 2023-12-31 |
| 216 | IEF | NAV slope before | 1.07 | 1.07472 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=IEF, 2018-01-01 to 2019-12-31 |
| 216 | IEF | NAV slope after | unstable | 1.61525 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=IEF, 2021-02-01 to 2023-12-31 |
| 216 | IEF | Correlation before | 0.24 | 0.235315 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=IEF, 2018-01-01 to 2019-12-31 |
| 216 | IEF | Correlation after | 0.07 | 0.0742038 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=IEF, 2021-02-01 to 2023-12-31 |
| 217 | SHY | NAV slope before | 0.62 | 0.618102 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=SHY, 2018-01-01 to 2019-12-31 |
| 217 | SHY | NAV slope after | 0.28 | 0.279069 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=SHY, 2021-02-01 to 2023-12-31 |
| 217 | SHY | Correlation before | 0.18 | 0.181552 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=SHY, 2018-01-01 to 2019-12-31 |
| 217 | SHY | Correlation after | 0.04 | 0.0406994 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=SHY, 2021-02-01 to 2023-12-31 |
| 218 | LQD | NAV slope before | 0.58 | 0.576503 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=LQD, 2018-01-01 to 2019-12-31 |
| 218 | LQD | NAV slope after | 0.62 | 0.622251 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=LQD, 2021-02-01 to 2023-12-31 |
| 218 | LQD | Correlation before | 0.29 | 0.287725 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=LQD, 2018-01-01 to 2019-12-31 |
| 218 | LQD | Correlation after | 0.18 | 0.182259 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=LQD, 2021-02-01 to 2023-12-31 |
| 219 | HYG | NAV slope before | 0.49 | 0.488214 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=HYG, 2018-01-01 to 2019-12-31 |
| 219 | HYG | NAV slope after | 0.54 | 0.544221 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=HYG, 2021-02-01 to 2023-12-31 |
| 219 | HYG | Correlation before | 0.48 | 0.479739 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=HYG, 2018-01-01 to 2019-12-31 |
| 219 | HYG | Correlation after | 0.38 | 0.378818 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=HYG, 2021-02-01 to 2023-12-31 |
| 220 | MUB | NAV slope before | 0.24 | 0.241762 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=MUB, 2018-01-01 to 2019-12-31 |
| 220 | MUB | NAV slope after | 0.48 | 0.484437 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=MUB, 2021-02-01 to 2023-12-31 |
| 220 | MUB | Correlation before | 0.28 | 0.284249 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=MUB, 2018-01-01 to 2019-12-31 |
| 220 | MUB | Correlation after | 0.37 | 0.371976 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=MUB, 2021-02-01 to 2023-12-31 |

### Table 5

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 315 | Treasury | Funds | IEF, SHY, TLT | IEF,SHY,TLT | validation_regressions.csv | level=category, group=Treasury; funds |
| 315 | Treasury | Slope | 0.951 | 0.950531 | validation_regressions.csv | level=category, group=Treasury; b_rN_on_rP |
| 315 | Treasury | SE | 0.013 | 0.0133401 | validation_regressions.csv | level=category, group=Treasury; se |
| 315 | Treasury | 95% CI | [0.924, 0.977] | 0.9243840406364822, 0.9766772787018941 | validation_regressions.csv | level=category, group=Treasury; ci_low, ci_high |
| 315 | Treasury | Shim-Todorov | 0.941 | 0.941 | validation_regressions.csv; spec.md s.11A | level=category, group=Treasury; shim_todorov_b |
| 316 | Investment grade | Funds | IGSB, LQD | IGSB,LQD | validation_regressions.csv | level=category, group=Investment grade; funds |
| 316 | Investment grade | Slope | 0.887 | 0.886672 | validation_regressions.csv | level=category, group=Investment grade; b_rN_on_rP |
| 316 | Investment grade | SE | 0.023 | 0.022849 | validation_regressions.csv | level=category, group=Investment grade; se |
| 316 | Investment grade | 95% CI | [0.842, 0.931] | 0.8418880693509946, 0.9314561858326319 | validation_regressions.csv | level=category, group=Investment grade; ci_low, ci_high |
| 316 | Investment grade | Shim-Todorov | 0.897 / 0.783 | 0.897, 0.783 | Shim and Todorov (2021), Table 3(a) | Inv. Grade and Short Term columns |
| 317 | High yield | Funds | HYG, SHYG | HYG,SHYG | validation_regressions.csv | level=category, group=High yield; funds |
| 317 | High yield | Slope | 0.459 | 0.458716 | validation_regressions.csv | level=category, group=High yield; b_rN_on_rP |
| 317 | High yield | SE | 0.042 | 0.0418993 | validation_regressions.csv | level=category, group=High yield; se |
| 317 | High yield | 95% CI | [0.377, 0.541] | 0.3765930772103466, 0.5408381505288007 | validation_regressions.csv | level=category, group=High yield; ci_low, ci_high |
| 317 | High yield | Shim-Todorov | 0.545 | 0.545 | validation_regressions.csv; spec.md s.11A | level=category, group=High yield; shim_todorov_b |
| 318 | Muni | Funds | MUB, SUB | MUB,SUB | validation_regressions.csv | level=category, group=Muni; funds |
| 318 | Muni | Slope | 0.485 | 0.484846 | validation_regressions.csv | level=category, group=Muni; b_rN_on_rP |
| 318 | Muni | SE | 0.041 | 0.0410007 | validation_regressions.csv | level=category, group=Muni; se |
| 318 | Muni | 95% CI | [0.404, 0.565] | 0.40448448198146836, 0.5652071706579305 | validation_regressions.csv | level=category, group=Muni; ci_low, ci_high |
| 318 | Muni | Shim-Todorov | n/r | blank | validation_regressions.csv; spec.md s.11A | level=category, group=Muni; shim_todorov_b (outside their sample) |
| 319 | Emerging markets | Funds | EMB | EMB | validation_regressions.csv | level=category, group=Emerging markets; funds |
| 319 | Emerging markets | Slope | 0.606 | 0.605874 | validation_regressions.csv | level=category, group=Emerging markets; b_rN_on_rP |
| 319 | Emerging markets | SE | 0.026 | 0.0259519 | validation_regressions.csv | level=category, group=Emerging markets; se |
| 319 | Emerging markets | 95% CI | [0.555, 0.657] | 0.5550082966454677, 0.6567396025560572 | validation_regressions.csv | level=category, group=Emerging markets; ci_low, ci_high |
| 319 | Emerging markets | Shim-Todorov | n/r | blank | validation_regressions.csv; spec.md s.11A | level=category, group=Emerging markets; shim_todorov_b (outside their sample) |

### Table 6

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 354 | All narrowed | Events (weeks) | 192 (126) | 192, 126 | price_share_robust.csv | predictor=all, level=all narrowed events; n_events, n_weeks |
| 354 | All narrowed | Median [CI] | 0.79 [0.43, 1.07] | 0.792627 [0.426652, 1.07318] | price_share_robust.csv | predictor=all, level=all narrowed events; median_share, _ci_low, _ci_high |
| 354 | All narrowed | Aggregate [CI] | 0.47 [-0.07, 0.92] | 0.469213 [-0.066689, 0.924941] | price_share_robust.csv | predictor=all, level=all narrowed events; agg_share, _ci_low, _ci_high |
| 354 | All narrowed | Mean | -0.48 | -0.480521 | price_share_robust.csv | predictor=all, level=all narrowed events; mean_share |
| 354 | All narrowed | Price (bp) | 31.3 | 31.2828 | price_share_robust.csv | predictor=all, level=all narrowed events; mean_RP_bp |
| 354 | All narrowed | NAV (bp) | 35.4 | 35.3747 | price_share_robust.csv | predictor=all, level=all narrowed events; mean_negRN_bp |
| 354 | All narrowed | dagger = under 10 weeks | False | 126 | price_share_robust.csv | predictor=all, level=all narrowed events; n_weeks |
| 356 | Calm | Events (weeks) | 128 (91) | 128, 91 | price_share_robust.csv | predictor=conditions, level=calm; n_events, n_weeks |
| 356 | Calm | Median [CI] | 0.99 [0.71, 1.37] | 0.993621 [0.707518, 1.37089] | price_share_robust.csv | predictor=conditions, level=calm; median_share, _ci_low, _ci_high |
| 356 | Calm | Aggregate [CI] | 0.81 [0.46, 1.14] | 0.810062 [0.455568, 1.1366] | price_share_robust.csv | predictor=conditions, level=calm; agg_share, _ci_low, _ci_high |
| 356 | Calm | Mean | 0.34 | 0.341912 | price_share_robust.csv | predictor=conditions, level=calm; mean_share |
| 356 | Calm | Price (bp) | 49.0 | 49.0015 | price_share_robust.csv | predictor=conditions, level=calm; mean_RP_bp |
| 356 | Calm | NAV (bp) | 11.5 | 11.4777 | price_share_robust.csv | predictor=conditions, level=calm; mean_negRN_bp |
| 356 | Calm | dagger = under 10 weeks | False | 91 | price_share_robust.csv | predictor=conditions, level=calm; n_weeks |
| 357 | 2020 credit stress | Events (weeks) | 16 (7) | 16, 7 | price_share_robust.csv | predictor=conditions, level=credit stress; n_events, n_weeks |
| 357 | 2020 credit stress | Median [CI] | 1.17 [-9.48, 2.95] | 1.16539 [-9.48242, 2.95293] | price_share_robust.csv | predictor=conditions, level=credit stress; median_share, _ci_low, _ci_high |
| 357 | 2020 credit stress | Aggregate [CI] | 0.63 [-8.29, 2.08] | 0.6266 [-8.28585, 2.07761] | price_share_robust.csv | predictor=conditions, level=credit stress; agg_share, _ci_low, _ci_high |
| 357 | 2020 credit stress | Mean | -3.42 | -3.41577 | price_share_robust.csv | predictor=conditions, level=credit stress; mean_share |
| 357 | 2020 credit stress | Price (bp) | 79.8 | 79.7835 | price_share_robust.csv | predictor=conditions, level=credit stress; mean_RP_bp |
| 357 | 2020 credit stress | NAV (bp) | 47.6 | 47.5971 | price_share_robust.csv | predictor=conditions, level=credit stress; mean_negRN_bp |
| 357 | 2020 credit stress | dagger = under 10 weeks | True | 7 | price_share_robust.csv | predictor=conditions, level=credit stress; n_weeks |
| 358 | 2022 rate stress | Events (weeks) | 48 (28) | 48, 28 | price_share_robust.csv | predictor=conditions, level=rate stress; n_events, n_weeks |
| 358 | 2022 rate stress | Median [CI] | -0.67 [-1.45, 0.67] | -0.66989 [-1.45175, 0.665886] | price_share_robust.csv | predictor=conditions, level=rate stress; median_share, _ci_low, _ci_high |
| 358 | 2022 rate stress | Aggregate [CI] | -0.51 [-1.49, 0.42] | -0.510622 [-1.49454, 0.424294] | price_share_robust.csv | predictor=conditions, level=rate stress; agg_share, _ci_low, _ci_high |
| 358 | 2022 rate stress | Mean | -1.70 | -1.69526 | price_share_robust.csv | predictor=conditions, level=rate stress; mean_share |
| 358 | 2022 rate stress | Price (bp) | -32.1 | -32.134 | price_share_robust.csv | predictor=conditions, level=rate stress; mean_RP_bp |
| 358 | 2022 rate stress | NAV (bp) | 95.0 | 95.0259 | price_share_robust.csv | predictor=conditions, level=rate stress; mean_negRN_bp |
| 358 | 2022 rate stress | dagger = under 10 weeks | False | 28 | price_share_robust.csv | predictor=conditions, level=rate stress; n_weeks |
| 360 | Sudden | Events (weeks) | 140 (97) | 140, 97 | price_share_robust.csv | predictor=formation, level=sudden; n_events, n_weeks |
| 360 | Sudden | Median [CI] | 0.82 [0.43, 1.11] | 0.818581 [0.426652, 1.10601] | price_share_robust.csv | predictor=formation, level=sudden; median_share, _ci_low, _ci_high |
| 360 | Sudden | Aggregate [CI] | 0.55 [-0.04, 1.04] | 0.545205 [-0.0403495, 1.04285] | price_share_robust.csv | predictor=formation, level=sudden; agg_share, _ci_low, _ci_high |
| 360 | Sudden | Mean | -0.23 | -0.226027 | price_share_robust.csv | predictor=formation, level=sudden; mean_share |
| 360 | Sudden | Price (bp) | 36.4 | 36.3694 | price_share_robust.csv | predictor=formation, level=sudden; mean_RP_bp |
| 360 | Sudden | NAV (bp) | 30.3 | 30.3186 | price_share_robust.csv | predictor=formation, level=sudden; mean_negRN_bp |
| 360 | Sudden | dagger = under 10 weeks | False | 97 | price_share_robust.csv | predictor=formation, level=sudden; n_weeks |
| 361 | Slow buildup | Events (weeks) | 52 (43) | 52, 43 | price_share_robust.csv | predictor=formation, level=slow buildup; n_events, n_weeks |
| 361 | Slow buildup | Median [CI] | 0.55 [-1.34, 1.26] | 0.545097 [-1.33889, 1.26102] | price_share_robust.csv | predictor=formation, level=slow buildup; median_share, _ci_low, _ci_high |
| 361 | Slow buildup | Aggregate [CI] | 0.26 [-0.93, 1.02] | 0.264198 [-0.934145, 1.01636] | price_share_robust.csv | predictor=formation, level=slow buildup; agg_share, _ci_low, _ci_high |
| 361 | Slow buildup | Mean | -1.17 | -1.16569 | price_share_robust.csv | predictor=formation, level=slow buildup; mean_share |
| 361 | Slow buildup | Price (bp) | 17.6 | 17.588 | price_share_robust.csv | predictor=formation, level=slow buildup; mean_RP_bp |
| 361 | Slow buildup | NAV (bp) | 49.0 | 48.9871 | price_share_robust.csv | predictor=formation, level=slow buildup; mean_negRN_bp |
| 361 | Slow buildup | dagger = under 10 weeks | False | 43 | price_share_robust.csv | predictor=formation, level=slow buildup; n_weeks |
| 363 | Excluded Treasury | Events (weeks) | 42 (40) | 42, 40 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; n_events, n_weeks |
| 363 | Excluded Treasury | Median [CI] | 0.99 [-0.79, 3.38] | 0.988901 [-0.786774, 3.38328] | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; median_share, _ci_low, _ci_high |
| 363 | Excluded Treasury | Aggregate [CI] | 0.79 [-0.72, 2.21] | 0.786094 [-0.720691, 2.21005] | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; agg_share, _ci_low, _ci_high |
| 363 | Excluded Treasury | Mean | 1.07 | 1.06712 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; mean_share |
| 363 | Excluded Treasury | Price (bp) | 31.8 | 31.7527 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; mean_RP_bp |
| 363 | Excluded Treasury | NAV (bp) | 8.6 | 8.63979 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; mean_negRN_bp |
| 363 | Excluded Treasury | dagger = under 10 weeks | False | 40 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; n_weeks |

### Table 7

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 400 | Treasury | Events (weeks) | 4 (4) | 4, 4 | price_share_robust.csv | predictor=category, level=Treasury; n_events, n_weeks |
| 400 | Treasury | Median [CI] | 1.57 [-7.49, 3.68] | 1.57238 [-7.49478, 3.67959] | price_share_robust.csv | predictor=category, level=Treasury; median_share, _ci_low, _ci_high |
| 400 | Treasury | Aggregate [CI] | 0.10 [-4.87, 3.61] | 0.101582 [-4.87086, 3.60733] | price_share_robust.csv | predictor=category, level=Treasury; agg_share, _ci_low, _ci_high |
| 400 | Treasury | Mean | -0.17 | -0.167609 | price_share_robust.csv | predictor=category, level=Treasury; mean_share |
| 400 | Treasury | Price (bp) | 4.6 | 4.60401 | price_share_robust.csv | predictor=category, level=Treasury; mean_RP_bp |
| 400 | Treasury | NAV (bp) | 40.7 | 40.7051 | price_share_robust.csv | predictor=category, level=Treasury; mean_negRN_bp |
| 400 | Treasury | dagger = under 10 weeks | True | 4 | price_share_robust.csv | predictor=category, level=Treasury; n_weeks |
| 401 | Investment grade | Events (weeks) | 29 (28) | 29, 28 | price_share_robust.csv | predictor=category, level=Investment grade; n_events, n_weeks |
| 401 | Investment grade | Median [CI] | 0.39 [-3.14, 1.65] | 0.389961 [-3.13652, 1.65369] | price_share_robust.csv | predictor=category, level=Investment grade; median_share, _ci_low, _ci_high |
| 401 | Investment grade | Aggregate [CI] | -0.39 [-3.05, 1.39] | -0.392165 [-3.04575, 1.38848] | price_share_robust.csv | predictor=category, level=Investment grade; agg_share, _ci_low, _ci_high |
| 401 | Investment grade | Mean | -1.68 | -1.67952 | price_share_robust.csv | predictor=category, level=Investment grade; mean_share |
| 401 | Investment grade | Price (bp) | -16.5 | -16.45 | price_share_robust.csv | predictor=category, level=Investment grade; mean_RP_bp |
| 401 | Investment grade | NAV (bp) | 58.4 | 58.401 | price_share_robust.csv | predictor=category, level=Investment grade; mean_negRN_bp |
| 401 | Investment grade | dagger = under 10 weeks | False | 28 | price_share_robust.csv | predictor=category, level=Investment grade; n_weeks |
| 402 | High yield | Events (weeks) | 85 (65) | 85, 65 | price_share_robust.csv | predictor=category, level=High yield; n_events, n_weeks |
| 402 | High yield | Median [CI] | 0.80 [0.31, 1.19] | 0.801387 [0.313787, 1.195] | price_share_robust.csv | predictor=category, level=High yield; median_share, _ci_low, _ci_high |
| 402 | High yield | Aggregate [CI] | 0.67 [-0.16, 1.28] | 0.668199 [-0.162382, 1.28318] | price_share_robust.csv | predictor=category, level=High yield; agg_share, _ci_low, _ci_high |
| 402 | High yield | Mean | -0.42 | -0.42116 | price_share_robust.csv | predictor=category, level=High yield; mean_share |
| 402 | High yield | Price (bp) | 49.9 | 49.9042 | price_share_robust.csv | predictor=category, level=High yield; mean_RP_bp |
| 402 | High yield | NAV (bp) | 24.8 | 24.7517 | price_share_robust.csv | predictor=category, level=High yield; mean_negRN_bp |
| 402 | High yield | dagger = under 10 weeks | False | 65 | price_share_robust.csv | predictor=category, level=High yield; n_weeks |
| 403 | Muni | Events (weeks) | 19 (19) | 19, 19 | price_share_robust.csv | predictor=category, level=Muni; n_events, n_weeks |
| 403 | Muni | Median [CI] | 0.88 [0.13, 1.50] | 0.881389 [0.127686, 1.50386] | price_share_robust.csv | predictor=category, level=Muni; median_share, _ci_low, _ci_high |
| 403 | Muni | Aggregate [CI] | 0.33 [-1.05, 1.33] | 0.328597 [-1.0512, 1.32735] | price_share_robust.csv | predictor=category, level=Muni; agg_share, _ci_low, _ci_high |
| 403 | Muni | Mean | 0.04 | 0.0427262 | price_share_robust.csv | predictor=category, level=Muni; mean_share |
| 403 | Muni | Price (bp) | 13.2 | 13.2302 | price_share_robust.csv | predictor=category, level=Muni; mean_RP_bp |
| 403 | Muni | NAV (bp) | 27.0 | 27.0332 | price_share_robust.csv | predictor=category, level=Muni; mean_negRN_bp |
| 403 | Muni | dagger = under 10 weeks | False | 19 | price_share_robust.csv | predictor=category, level=Muni; n_weeks |
| 404 | Emerging markets | Events (weeks) | 55 (55) | 55, 55 | price_share_robust.csv | predictor=category, level=Emerging markets; n_events, n_weeks |
| 404 | Emerging markets | Median [CI] | 0.94 [0.12, 1.20] | 0.938697 [0.116887, 1.19942] | price_share_robust.csv | predictor=category, level=Emerging markets; median_share, _ci_low, _ci_high |
| 404 | Emerging markets | Aggregate [CI] | 0.46 [0.01, 0.87] | 0.459617 [0.0085696, 0.870317] | price_share_robust.csv | predictor=category, level=Emerging markets; agg_share, _ci_low, _ci_high |
| 404 | Emerging markets | Mean | -0.14 | -0.143575 | price_share_robust.csv | predictor=category, level=Emerging markets; mean_share |
| 404 | Emerging markets | Price (bp) | 35.8 | 35.8489 | price_share_robust.csv | predictor=category, level=Emerging markets; mean_RP_bp |
| 404 | Emerging markets | NAV (bp) | 42.1 | 42.1447 | price_share_robust.csv | predictor=category, level=Emerging markets; mean_negRN_bp |
| 404 | Emerging markets | dagger = under 10 weeks | False | 55 | price_share_robust.csv | predictor=category, level=Emerging markets; n_weeks |
| 406 | 25-50bp | Events (weeks) | 154 (116) | 154, 116 | price_share_robust.csv | predictor=size, level=25-50bp; n_events, n_weeks |
| 406 | 25-50bp | Median [CI] | 0.81 [0.43, 1.12] | 0.810929 [0.426652, 1.12131] | price_share_robust.csv | predictor=size, level=25-50bp; median_share, _ci_low, _ci_high |
| 406 | 25-50bp | Aggregate [CI] | 0.48 [-0.02, 0.91] | 0.478123 [-0.0209055, 0.909397] | price_share_robust.csv | predictor=size, level=25-50bp; agg_share, _ci_low, _ci_high |
| 406 | 25-50bp | Mean | -0.33 | -0.328013 | price_share_robust.csv | predictor=size, level=25-50bp; mean_share |
| 406 | 25-50bp | Price (bp) | 26.4 | 26.4164 | price_share_robust.csv | predictor=size, level=25-50bp; mean_RP_bp |
| 406 | 25-50bp | NAV (bp) | 28.8 | 28.8209 | price_share_robust.csv | predictor=size, level=25-50bp; mean_negRN_bp |
| 406 | 25-50bp | dagger = under 10 weeks | False | 116 | price_share_robust.csv | predictor=size, level=25-50bp; n_weeks |
| 407 | 50-100bp | Events (weeks) | 34 (27) | 34, 27 | price_share_robust.csv | predictor=size, level=50-100bp; n_events, n_weeks |
| 407 | 50-100bp | Median [CI] | 0.63 [0.12, 1.07] | 0.629999 [0.116887, 1.06975] | price_share_robust.csv | predictor=size, level=50-100bp; median_share, _ci_low, _ci_high |
| 407 | 50-100bp | Aggregate [CI] | 0.26 [-0.79, 0.93] | 0.260733 [-0.78563, 0.927765] | price_share_robust.csv | predictor=size, level=50-100bp; agg_share, _ci_low, _ci_high |
| 407 | 50-100bp | Mean | -1.10 | -1.09934 | price_share_robust.csv | predictor=size, level=50-100bp; mean_share |
| 407 | 50-100bp | Price (bp) | 26.3 | 26.3027 | price_share_robust.csv | predictor=size, level=50-100bp; mean_RP_bp |
| 407 | 50-100bp | NAV (bp) | 74.6 | 74.561 | price_share_robust.csv | predictor=size, level=50-100bp; mean_negRN_bp |
| 407 | 50-100bp | dagger = under 10 weeks | False | 27 | price_share_robust.csv | predictor=size, level=50-100bp; n_weeks |
| 408 | Over 100bp | Events (weeks) | 4 (3) | 4, 3 | price_share_robust.csv | predictor=size, level=>100bp; n_events, n_weeks |
| 408 | Over 100bp | Median [CI] | 1.08 [-9.48, 2.62] | 1.0806 [-9.48242, 2.62299] | price_share_robust.csv | predictor=size, level=>100bp; median_share, _ci_low, _ci_high |
| 408 | Over 100bp | Aggregate [CI] | 1.21 [-9.48, 2.64] | 1.21054 [-9.48242, 2.64415] | price_share_robust.csv | predictor=size, level=>100bp; agg_share, _ci_low, _ci_high |
| 408 | Over 100bp | Mean | -1.09 | -1.09208 | price_share_robust.csv | predictor=size, level=>100bp; mean_share |
| 408 | Over 100bp | Price (bp) | 261.0 | 260.966 | price_share_robust.csv | predictor=size, level=>100bp; mean_RP_bp |
| 408 | Over 100bp | NAV (bp) | -45.4 | -45.3876 | price_share_robust.csv | predictor=size, level=>100bp; mean_negRN_bp |
| 408 | Over 100bp | dagger = under 10 weeks | True | 3 | price_share_robust.csv | predictor=size, level=>100bp; n_weeks |

### Table 8

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 431 | Treasury, before 2021-01-11 | h=1 | -0.08 |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 431 | Treasury, before 2021-01-11 | h=5 | 0.09 |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 432 | Treasury, before 2021-01-11 | h=1 SEs | (0.52) [0.48] |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 432 | Treasury, before 2021-01-11 | h=5 SEs | (1.00) [0.95] |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 433 | Treasury, from 2021-01-11 | h=1 | 1.61 |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 433 | Treasury, from 2021-01-11 | h=5 | 1.90 |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 434 | Treasury, from 2021-01-11 | h=1 SEs | (0.78) [0.72] |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 434 | Treasury, from 2021-01-11 | h=5 SEs | (2.26) [2.10] |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 435 | Investment grade | h=1 | -0.27 |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 435 | Investment grade | h=5 | 0.07 |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 436 | Investment grade | h=1 SEs | (0.68) [0.54] |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 436 | Investment grade | h=5 SEs | (0.77) [0.57] |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 437 | High yield | h=1 | 0.15 |  | alldays_regressions.csv | category=High yield, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 437 | High yield | h=5 | 0.20 |  | alldays_regressions.csv | category=High yield, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 438 | High yield | h=1 SEs | (0.16) [0.12] |  | alldays_regressions.csv | category=High yield, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 438 | High yield | h=5 SEs | (0.17) [0.13] |  | alldays_regressions.csv | category=High yield, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 439 | Muni | h=1 | 0.14 |  | alldays_regressions.csv | category=Muni, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 439 | Muni | h=5 | 0.88 |  | alldays_regressions.csv | category=Muni, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 440 | Muni | h=1 SEs | (0.40) [0.31] |  | alldays_regressions.csv | category=Muni, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 440 | Muni | h=5 SEs | (0.56) [0.41] |  | alldays_regressions.csv | category=Muni, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 441 | Emerging markets | h=1 | -0.09 |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 441 | Emerging markets | h=5 | -0.09 |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 442 | Emerging markets | h=1 SEs | (0.29) [0.29] |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 442 | Emerging markets | h=5 SEs | (0.66) [0.66] |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=5; implied_price_share / share_se, share_se_nw |

### Table 9

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 469 | Primary: all events | Estimate | -2.28 | -2.2788 | v2/v2_b_rates.csv | analysis=primary, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; estimate |
| 469 | Primary: all events | 95% CI | [-8.65, 4.09] | -8.64793, 4.09033 | v2/v2_b_rates.csv | analysis=primary, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; ci_low, ci_high |
| 469 | Primary: all events | p | 0.480 | 0.480221 | v2/v2_b_rates.csv | analysis=primary, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; p_value |
| 469 | Primary: all events | Events (weeks) | 212 (127) |  | v2/v2_b_rates.csv | analysis=primary, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; n_events, n_weeks |
| 469 | Primary: all events | dagger = under 10 weeks | False | 127 | v2/v2_b_rates.csv | analysis=primary, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; n_weeks |
| 470 | Asset-class fixed effects | Estimate | -2.83 | -2.83224 | v2/v2_b_rates.csv | analysis=asset-class fixed effects, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; estimate |
| 470 | Asset-class fixed effects | 95% CI | [-9.62, 3.95] | -9.6166, 3.95212 | v2/v2_b_rates.csv | analysis=asset-class fixed effects, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; ci_low, ci_high |
| 470 | Asset-class fixed effects | p | 0.410 | 0.410279 | v2/v2_b_rates.csv | analysis=asset-class fixed effects, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; p_value |
| 470 | Asset-class fixed effects | Events (weeks) | 212 (127) |  | v2/v2_b_rates.csv | analysis=asset-class fixed effects, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; n_events, n_weeks |
| 470 | Asset-class fixed effects | dagger = under 10 weeks | False | 127 | v2/v2_b_rates.csv | analysis=asset-class fixed effects, statistic=slope_nav_contribution_bp_per_bp_yield, group=all events; n_weeks |
| 471 | Within the 2022 rate shock | Estimate | -10.36 | -10.3606 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=rate stress; estimate |
| 471 | Within the 2022 rate shock | 95% CI | [-14.98, -5.74] | -14.9813, -5.73997 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=rate stress; ci_low, ci_high |
| 471 | Within the 2022 rate shock | p | <0.001 | 1.96443e-05 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=rate stress; p_value |
| 471 | Within the 2022 rate shock | Events (weeks) | 56 (29) |  | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=rate stress; n_events, n_weeks |
| 471 | Within the 2022 rate shock | dagger = under 10 weeks | False | 29 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=rate stress; n_weeks |
| 472 | Outside the rate shock | Estimate | -2.02 | -2.02088 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=outside rate stress; estimate |
| 472 | Outside the rate shock | 95% CI | [-9.04, 4.99] | -9.03647, 4.99471 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=outside rate stress; ci_low, ci_high |
| 472 | Outside the rate shock | p | 0.570 | 0.569657 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=outside rate stress; p_value |
| 472 | Outside the rate shock | Events (weeks) | 156 (98) |  | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=outside rate stress; n_events, n_weeks |
| 472 | Outside the rate shock | dagger = under 10 weeks | False | 98 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_nav_contribution_bp_per_bp_yield, group=outside rate stress; n_weeks |
| 473 | Rate shock minus outside | Estimate | -8.34 | -8.33974 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_difference_nav_contribution_bp_per_bp_yield, group=all events; estimate |
| 473 | Rate shock minus outside | 95% CI | [-16.74, 0.06] | -16.7403, 0.0607879 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_difference_nav_contribution_bp_per_bp_yield, group=all events; ci_low, ci_high |
| 473 | Rate shock minus outside | p | 0.052 | 0.0516555 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_difference_nav_contribution_bp_per_bp_yield, group=all events; p_value |
| 473 | Rate shock minus outside | Events (weeks) | 212 (127) |  | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_difference_nav_contribution_bp_per_bp_yield, group=all events; n_events, n_weeks |
| 473 | Rate shock minus outside | dagger = under 10 weeks | False | 127 | v2/v2_b_rates.csv | analysis=rate-stress interaction, statistic=slope_difference_nav_contribution_bp_per_bp_yield, group=all events; n_weeks |
| 476 | Primary: all conditions | Estimate | -1.38 | -1.37503 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=all; estimate |
| 476 | Primary: all conditions | 95% CI | [-1.87, -0.87] | -1.8695, -0.86846 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=all; ci_low, ci_high |
| 476 | Primary: all conditions | p | <0.001 | 0 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=all; p_value |
| 476 | Primary: all conditions | Events (weeks) | 212 (127) |  | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=all; n_events, n_weeks |
| 476 | Primary: all conditions | dagger = under 10 weeks | False | 127 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=all; n_weeks |
| 477 | Calm | Estimate | -1.25 | -1.24945 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=calm; estimate |
| 477 | Calm | 95% CI | [-1.84, -0.65] | -1.83694, -0.646967 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=calm; ci_low, ci_high |
| 477 | Calm | p | <0.001 | 0 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=calm; p_value |
| 477 | Calm | Events (weeks) | 134 (91) |  | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=calm; n_events, n_weeks |
| 477 | Calm | dagger = under 10 weeks | False | 91 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=calm; n_weeks |
| 478 | 2020 credit stress | Estimate | -3.72 | -3.7199 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=credit stress; estimate |
| 478 | 2020 credit stress | 95% CI | [-6.09, -1.44] | -6.08902, -1.43951 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=credit stress; ci_low, ci_high |
| 478 | 2020 credit stress | p | <0.001 | 0 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=credit stress; p_value |
| 478 | 2020 credit stress | Events (weeks) | 22 (7) |  | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=credit stress; n_events, n_weeks |
| 478 | 2020 credit stress | dagger = under 10 weeks | True | 7 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=credit stress; n_weeks |
| 479 | 2022 rate stress | Estimate | -1.78 | -1.779 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=rate stress; estimate |
| 479 | 2022 rate stress | 95% CI | [-2.59, -0.93] | -2.59241, -0.931652 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=rate stress; ci_low, ci_high |
| 479 | 2022 rate stress | p | <0.001 | 0 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=rate stress; p_value |
| 479 | 2022 rate stress | Events (weeks) | 56 (29) |  | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=rate stress; n_events, n_weeks |
| 479 | 2022 rate stress | dagger = under 10 weeks | False | 29 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct, group=rate stress; n_weeks |
| 480 | Same-day share counts | Estimate | -2.07 | -2.06721 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_unshifted_pct, group=all; estimate |
| 480 | Same-day share counts | 95% CI | [-2.57, -1.55] | -2.57294, -1.55157 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_unshifted_pct, group=all; ci_low, ci_high |
| 480 | Same-day share counts | p | <0.001 | 0 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_unshifted_pct, group=all; p_value |
| 480 | Same-day share counts | Events (weeks) | 212 (127) |  | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_unshifted_pct, group=all; n_events, n_weeks |
| 480 | Same-day share counts | dagger = under 10 weeks | False | 127 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_unshifted_pct, group=all; n_weeks |
| 481 | Adjusted for fund mix | Estimate | -1.43 | -1.43121 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_fund_mix_pct, group=all; estimate |
| 481 | Adjusted for fund mix | 95% CI | [-1.94, -0.91] | -1.94016, -0.909583 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_fund_mix_pct, group=all; ci_low, ci_high |
| 481 | Adjusted for fund mix | p | <0.001 | 0 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_fund_mix_pct, group=all; p_value |
| 481 | Adjusted for fund mix | Events (weeks) | 212 (127) |  | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_fund_mix_pct, group=all; n_events, n_weeks |
| 481 | Adjusted for fund mix | dagger = under 10 weeks | False | 127 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_fund_mix_pct, group=all; n_weeks |

### Table 10

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 520 | Events (weeks) | Taper tantrum | 13 (7) |  | v2/v2_d_taper.csv | statistic=n_narrowed, group=taper tantrum; n_events, n_weeks |
| 520 | Events (weeks) | Rest of 2012-2014 | 46 (35) |  | v2/v2_d_taper.csv | statistic=n_narrowed, group=outside window; n_events, n_weeks |
| 521 | Mean NAV contribution (bp), part 1 | Taper tantrum | 82.8 [-14.6, 182.3] | 82.8359 [-14.6396, 182.345] | v2/v2_d_taper.csv | statistic=mean_nav_contribution_bp, group=taper tantrum; estimate, ci_low, ci_high |
| 521 | Mean NAV contribution (bp), part 1 | Rest of 2012-2014 | 8.6 [-11.2, 27.7] | 8.592 [-11.1889, 27.6653] | v2/v2_d_taper.csv | statistic=mean_nav_contribution_bp, group=outside window; estimate, ci_low, ci_high |
| 522 | Aggregate price share, part 2 | Taper tantrum | -0.12 [-1.16, 1.20] | -0.11871 [-1.16371, 1.19921] | v2/v2_d_taper.csv | statistic=agg_price_share, group=taper tantrum; estimate, ci_low, ci_high |
| 522 | Aggregate price share, part 2 | Rest of 2012-2014 | 0.85 [0.46, 1.18] | 0.851808 [0.464301, 1.17704] | v2/v2_d_taper.csv | statistic=agg_price_share, group=outside window; estimate, ci_low, ci_high |
| 524 | Mean price contribution (bp) | Taper tantrum | -8.8 [-93.1, 87.2] | -8.79003 [-93.08, 87.2107] | v2/v2_d_taper.csv | statistic=mean_price_contribution_bp, group=taper tantrum; estimate, ci_low, ci_high |
| 524 | Mean price contribution (bp) | Rest of 2012-2014 | 49.3 [23.4, 77.6] | 49.2986 [23.4257, 77.584] | v2/v2_d_taper.csv | statistic=mean_price_contribution_bp, group=outside window; estimate, ci_low, ci_high |
| 525 | Median price share | Taper tantrum | 0.56 [-1.22, 1.17] | 0.557271 [-1.21565, 1.16761] | v2/v2_d_taper.csv | statistic=median_price_share, group=taper tantrum; estimate, ci_low, ci_high |
| 525 | Median price share | Rest of 2012-2014 | 0.87 [0.68, 1.18] | 0.871672 [0.682742, 1.17593] | v2/v2_d_taper.csv | statistic=median_price_share, group=outside window; estimate, ci_low, ci_high |
| 526 | Mean price share | Taper tantrum | -0.65 [-2.09, 0.92] | -0.65473 [-2.08658, 0.919626] | v2/v2_d_taper.csv | statistic=mean_price_share, group=taper tantrum; estimate, ci_low, ci_high |
| 526 | Mean price share | Rest of 2012-2014 | 0.65 [0.22, 1.08] | 0.649034 [0.216441, 1.07681] | v2/v2_d_taper.csv | statistic=mean_price_share, group=outside window; estimate, ci_low, ci_high |

### Table 11

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 552 | Baseline (5 days) | Sudden (p) | 0.43 (0.607) | 0.42787, p=0.606832 | robustness_regressions.csv | check=baseline, term=formation[sudden]; estimate, p_value |
| 552 | Baseline (5 days) | Credit stress (p) | -5.20 (0.315) | -5.20361, p=0.315225 | robustness_regressions.csv | check=baseline, term=conditions[credit stress]; estimate, p_value |
| 552 | Baseline (5 days) | Rate stress (p) | -1.93 (0.013) | -1.92732, p=0.0128032 | robustness_regressions.csv | check=baseline, term=conditions[rate stress]; estimate, p_value |
| 552 | Baseline (5 days) | Mean / median share | -0.48 / 0.79 | -0.480521 / 0.792627 | robustness_group_means.csv | check=baseline, predictor=all; mean_price_share, median_price_share |
| 553 | R1: bottom-5% threshold | Sudden (p) | -0.30 (0.593) | -0.304407, p=0.59338 | robustness_regressions.csv | check=R1 q5 threshold, term=formation[sudden]; estimate, p_value |
| 553 | R1: bottom-5% threshold | Credit stress (p) | -0.03 (0.982) | -0.0310512, p=0.981532 | robustness_regressions.csv | check=R1 q5 threshold, term=conditions[credit stress]; estimate, p_value |
| 553 | R1: bottom-5% threshold | Rate stress (p) | -2.00 (0.063) | -1.99933, p=0.0634244 | robustness_regressions.csv | check=R1 q5 threshold, term=conditions[rate stress]; estimate, p_value |
| 553 | R1: bottom-5% threshold | Mean / median share | 0.13 / 0.87 | 0.126893 / 0.87056 | robustness_group_means.csv | check=R1 q5 threshold, predictor=all; mean_price_share, median_price_share |
| 554 | R2: 3-day horizon | Sudden (p) | -0.26 (0.489) | -0.264168, p=0.489487 | robustness_regressions.csv | check=R2 h=3, term=formation[sudden]; estimate, p_value |
| 554 | R2: 3-day horizon | Credit stress (p) | 0.21 (0.834) | 0.207341, p=0.833739 | robustness_regressions.csv | check=R2 h=3, term=conditions[credit stress]; estimate, p_value |
| 554 | R2: 3-day horizon | Rate stress (p) | -0.60 (0.129) | -0.599944, p=0.129126 | robustness_regressions.csv | check=R2 h=3, term=conditions[rate stress]; estimate, p_value |
| 554 | R2: 3-day horizon | Mean / median share | 0.43 / 0.80 | 0.433154 / 0.79964 | robustness_group_means.csv | check=R2 h=3, predictor=all; mean_price_share, median_price_share |
| 555 | R3: excluding Mar-Apr 2020 | Sudden (p) | 1.50 (0.030) | 1.50198, p=0.0297528 | robustness_regressions.csv | check=R3 excluding Mar-Apr 2020, term=formation[sudden]; estimate, p_value |
| 555 | R3: excluding Mar-Apr 2020 | Credit stress (p) | not identified | nan, p=nan | robustness_regressions.csv | check=R3 excluding Mar-Apr 2020, term=conditions[credit stress]; estimate, p_value |
| 555 | R3: excluding Mar-Apr 2020 | Rate stress (p) | -1.81 (0.016) | -1.81254, p=0.016252 | robustness_regressions.csv | check=R3 excluding Mar-Apr 2020, term=conditions[rate stress]; estimate, p_value |
| 555 | R3: excluding Mar-Apr 2020 | Mean / median share | -0.21 / 0.76 | -0.21368 / 0.760825 | robustness_group_means.csv | check=R3 excluding Mar-Apr 2020, predictor=all; mean_price_share, median_price_share |
| 556 | R4: credit split at Mar 23 | Sudden (p) | 0.80 (0.262) | 0.798338, p=0.262359 | robustness_regressions.csv | check=R4 credit stress split at 2020-03-23, term=formation[sudden]; estimate, p_value |
| 556 | R4: credit split at Mar 23 | Credit stress (p) | see note |  | robustness_regressions.csv | check=R4 credit stress split at 2020-03-23, term=conditions[credit stress]; estimate, p_value |
| 556 | R4: credit split at Mar 23 | Rate stress (p) | -1.83 (0.017) | -1.83006, p=0.0173949 | robustness_regressions.csv | check=R4 credit stress split at 2020-03-23, term=conditions_split[rate stress]; estimate, p_value |
| 556 | R4: credit split at Mar 23 | Mean / median share | -0.48 / 0.79 | -0.480521 / 0.792627 | robustness_group_means.csv | check=R4 credit stress split at 2020-03-23, predictor=all; mean_price_share, median_price_share |

### Table 12

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 666 | 3 days, Credit stress minus calm | Estimate | 0.73 | 0.734175 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus calm; estimate |
| 666 | 3 days, Credit stress minus calm | p (DK) | 0.081 | 0.0808457 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus calm; p_value |
| 666 | 3 days, Credit stress minus calm | p (NW) | 0.025 | 0.0246673 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus calm; p_value_nw |
| 667 | 3 days, Rate stress minus calm | Estimate | -0.54 | -0.543083 | alldays_interactions.csv | category=Muni, h=3, term=rate stress minus calm; estimate |
| 667 | 3 days, Rate stress minus calm | p (DK) | 0.141 | 0.140826 | alldays_interactions.csv | category=Muni, h=3, term=rate stress minus calm; p_value |
| 667 | 3 days, Rate stress minus calm | p (NW) | 0.114 | 0.114374 | alldays_interactions.csv | category=Muni, h=3, term=rate stress minus calm; p_value_nw |
| 668 | 3 days, Credit minus rate stress | Estimate | 1.28 | 1.27726 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus rate stress; estimate |
| 668 | 3 days, Credit minus rate stress | p (DK) | 0.016 | 0.0163024 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus rate stress; p_value |
| 668 | 3 days, Credit minus rate stress | p (NW) | 0.004 | 0.00419056 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus rate stress; p_value_nw |
| 669 | 5 days, Credit stress minus calm | Estimate | 1.40 | 1.39507 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus calm; estimate |
| 669 | 5 days, Credit stress minus calm | p (DK) | <0.001 | 5.26264e-05 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus calm; p_value |
| 669 | 5 days, Credit stress minus calm | p (NW) | <0.001 | 2.39515e-07 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus calm; p_value_nw |
| 670 | 5 days, Rate stress minus calm | Estimate | -0.97 | -0.969624 | alldays_interactions.csv | category=Muni, h=5, term=rate stress minus calm; estimate |
| 670 | 5 days, Rate stress minus calm | p (DK) | 0.040 | 0.0399291 | alldays_interactions.csv | category=Muni, h=5, term=rate stress minus calm; p_value |
| 670 | 5 days, Rate stress minus calm | p (NW) | 0.026 | 0.0263522 | alldays_interactions.csv | category=Muni, h=5, term=rate stress minus calm; p_value_nw |
| 671 | 5 days, Credit minus rate stress | Estimate | 2.36 | 2.36469 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus rate stress; estimate |
| 671 | 5 days, Credit minus rate stress | p (DK) | <0.001 | 1.26228e-05 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus rate stress; p_value |
| 671 | 5 days, Credit minus rate stress | p (NW) | <0.001 | 6.06095e-07 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus rate stress; p_value_nw |

Table 1's fund names match the headers of the raw files in `data/raw/nav/`.

## Text, captions, notes and appendices

| Line | Text in paper | Raw | File | Where in file |
|---|---|---|---|---|
| 45 | `212 large-discount events` | 212 | event_outcomes.csv | rows with treasury_timing_affected=False |
| 45 | `ten iShares bond ETFs` | 10 | panel.csv | distinct tickers |
| 45 | `from 2015 to 2026` |  | panel.csv | min, max of date |
| 45 | `cover the 192 events whose gap narrowed by at least a quarter` | 192 | event_outcomes.csv | kept rows; dg_5 >= 0.25 abs(log_gap) |
| 45 | `192 events whose gap narrowed by at least a quarter` | 192 | event_outcomes.csv | kept rows with dg_5 >= 0.25 abs(log_gap) |
| 45 | `which rises 49\bp\ over five trading days` | 49.0015 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 45 | `NAV contribution is indistinguishable from zero` | CI -8.34 to 32.58 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 45 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 45 | `which falls 95\bp\ while` | 95.0259 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 45 | `price change is indistinguishable from zero` | CI -88.91 to 27.58 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 45 | `significantly larger in the rate shock than in calm markets ($p = 0.006$)` | 0.006 | v2/v2_a_difference.csv | group=rate stress minus calm; statistic=mean_nav_contribution_bp; p_value |
| 45 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 45 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 45 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 45 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 45 | `the 44 suspect events` | 44 | event_outcomes.csv | flagged rows |
| 60 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 60 | `the 192 large discounts, of 212, whose gap narrowed by at least a quarter` | 192, 212 | event_outcomes.csv | kept rows; dg_5 >= 0.25 abs(log_gap) |
| 60 | `which rises 49.0\bp\ over the following five trading days (95\% CI 27.0 to 70.2)` | 49.0015 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 60 | `which falls 95.0\bp\ (95\% CI 38.7 to 150.8)` | 95.0259 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 60 | `a decline not distinguishable from zero` | CI -88.91 to 27.58 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 64 | `212 large-discount events` | 212 | event_outcomes.csv | rows with treasury_timing_affected=False |
| 64 | `ten iShares bond ETFs` | 10 | panel.csv | distinct tickers |
| 64 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 64 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 64 | `January 2015 to November 2026` |  | panel.csv | min, max of date |
| 64 | `at least 25 basis points` | -0.0025 | merge_data.py | event threshold |
| 66 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 66 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 66 | `median price share 0.99` | 0.993621 | price_share_robust.csv | predictor=conditions, level=calm; median_share |
| 66 | `the NAV contributes 83.5\bp\ more in the rate shock than in calm markets (95\% CI 22.9 to 141.2, $p = 0.006$)` | 83.5483 | v2/v2_a_difference.csv | group=rate stress minus calm; statistic=mean_nav_contribution_bp |
| 68 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 68 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 68 | `extends beyond 2022` | 2022 | spec.md | text: '2022' |
| 68 | `with narrowed events in only seven calendar weeks` | 7 | v2/v2_d_taper.csv | n_narrowed; n_weeks |
| 70 | `Before January 2021` | 2021-01-11 | docs/data_checks.md | text: '2021-01-11' |
| 70 | `in 2018--2019 the next day's NAV` |  | docs/data_checks.md | s.1 Evidence 3 |
| 70 | `bonds at 3pm, an hour before the 4pm ETF close, until early 2021` | 3pm | docs/data_checks.md | text: '3pm' |
| 70 | `the 44 events that fall under this concern` | 44 | event_outcomes.csv | same |
| 72 | `evidence on 2022` |  | analysis.py | RATE |
| 72 | `2022--2023 tightening cycle` |  | karmaziene2026 abstract | external |
| 82 | `discounts to NAV in March 2020` |  | aramonte2020 | external |
| 82 | `in March 2020` |  | aramonte2020 (external) |  |
| 84 | `2022--2023 tightening cycle` |  | karmaziene2026 abstract | external |
| 84 | `in March 2020` |  | aramonte2020 (external) |  |
| 84 | `for four months` |  | dannhauser2022 abstract | external |
| 90 | `ten iShares bond ETFs` | 10 | panel.csv | distinct tickers |
| 90 | `Every asset class except emerging markets contains at least two funds` | {'Emerging markets': 1, 'High yield': 2, 'Investment grade': 2, 'Muni': 2, 'Treasury': 3} | panel.csv | distinct tickers by category |
| 90 | `rest on EMB alone` |  | panel.csv | same |
| 92 | `two each for SHYG and SUB, in March and April 2016` | 4 | data/corrections/dividend_supplements.csv | four rows |
| 94 | `the 10-year Treasury constant-maturity yield` | 10-year Treasury constant-maturity yield, FRED series DGS10 | spec.md | text: '10-year Treasury constant-maturity yield, FRED ser' |
| 94 | `from January 2012 to December 2014` | from 2012-01-02 to 2014-12-31 | spec.md | text: 'from 2012-01-02 to 2014-12-31' |
| 94 | `(November 1, 2012)` | 2012-11-01 | docs/results_v2.md | text: '2012-11-01' |
| 96 | `January 2, 2015 to November 18, 2026` | 2015-01-02, 2026-11-18 | panel.csv | min, max of date |
| 96 | `2,966 trading days` | 2966 | panel.csv | rows per ticker (all ten equal) |
| 96 | `29,660 fund-days` | 29660 | panel.csv | row count |
| 96 | `LQD's discount on March 19, 2020 is $-5.08\%$` |  | panel.csv | ticker=LQD, date=2020-03-19; discount |
| 98 | `from 0.022\% for SHY to 0.284\% for EMB` | 0.0219845, 0.283893 | panel.csv | mean of discount x 100 by ticker; min and max |
| 98 | `on 10.7\% to 24.7\% of days` | 10.6541, 24.7471 | panel.csv | share of rows with discount < 0 by ticker; min and max |
| 98 | `the deepest discount falls between March 11 and March 20, 2020` | 2020-03-11, 2020-03-20 | panel.csv | date of the lowest discount, nine tickers other than SHY |
| 98 | `SHY's deepest, $-0.11\%$` | -0.114968 | panel.csv | ticker=SHY; lowest discount x 100 |
| 98 | `before and after January 11, 2021` |  | analysis.py | Treasury split date |
| 98 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 124 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 124 | `January 2, 2015 to November 18, 2026` | 2015-01-02, 2026-11-18 | panel.csv | min, max of date |
| 124 | `March 1 to April 30, 2020` |  | analysis.py | CREDIT and RATE windows |
| 124 | `calendar year 2022` |  | analysis.py | CREDIT and RATE windows |
| 124 | `212 events remain` | 212 | event_outcomes.csv | kept rows |
| 124 | `SUB changed benchmarks in September 2021` | 2021-09-15 | docs/data_checks.md | text: '2021-09-15' |
| 152 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 152 | `January 2, 2015 to November 18, 2026` | 2015-01-02, 2026-11-18 | panel.csv | min, max of date |
| 152 | `2,966 trading days` | 2966 | panel.csv | rows per ticker (all ten equal) |
| 152 | `Each fund has 2,966 trading days, January 2, 2015 to November 18, 2026` | 2966 | panel.csv | rows per ticker; min and max of date |
| 152 | `the 44 pre-2021 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 161 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 163 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 163 | `about 70\% for IEF and 80\% for TLT` | 69.3%, 79.2% | panel.csv | 1 minus dispersion ratio |
| 163 | `fell by about 20\%` | 20.4% | panel.csv | 1 minus Table 3 ratio, SHY |
| 163 | `Reserve's 2020 corporate` |  | public event |  |
| 168 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 187 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 187 | `July 1, 2020 to January 8, 2021` |  | docs/data_checks.md | s.1 window |
| 187 | `January 11, 2021 to June 30, 2021` |  | docs/data_checks.md | s.1 window |
| 192 | `January 11 and stayed low` | 2021-01-11 | docs/data_checks.md | text: '2021-01-11' |
| 192 | `February and March 2021` | February to March 2021 | docs/data_checks.md | text: 'February to March 2021' |
| 197 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 197 | `10-day rolling` |  | paper/make_figures.py | rolling window |
| 197 | `November 2020 to April 2021` |  | paper/make_figures.py | figure window |
| 202 | `the ETF's 4pm close` | 4pm | docs/data_checks.md | text: '4pm' |
| 202 | `in 2018--2019, the next-day` |  | docs/data_checks.md | s.1 Evidence 3 |
| 202 | `slopes of 0.95 and 1.07` | 0.9474, 1.0747 | panel.csv | Table 4 regression |
| 202 | `catch-up disappears ($-0.32$)` | -0.3236 | panel.csv | Table 4 regression |
| 213 | `2018--2019 & 2021--2023 & 2018--2019 & 2021--2023` |  | docs/data_checks.md | s.1 Evidence 3 windows |
| 224 | `Before: 2018--2019. After: February 2021 to December 2023` |  | docs/data_checks.md | s.1 Evidence 3 |
| 224 | `(SD 0.025\%)` | 0.0248824 | panel.csv | SD of discount x 100, IEF, 2021-02-01 to 2023-12-31 |
| 229 | `2026 annual shareholder reports` | 2026-02-28 | docs/data_checks.md | s.1 Documentation |
| 229 | `before March 1, 2021 used the index's standard pricing time of 3pm` | prior to March 1, 2021 | docs/data_checks.md | text: 'prior to March 1, 2021' |
| 229 | `custom 4pm pricing variant` | custom 4pm pricing | docs/data_checks.md | text: 'custom 4pm pricing' |
| 229 | `from March 1, 2021 to November 30, 2023` | from March 1, 2021 through November 30, 2023 | docs/data_checks.md | text: 'from March 1, 2021 through November 30, 2023' |
| 229 | `then became 4pm` | from December 1, 2023 | docs/data_checks.md | text: 'from December 1, 2023' |
| 231 | `continued to price at 3pm until` | 3pm | docs/data_checks.md | text: '3pm' |
| 231 | `December 1, 2023` | 2023-12-01 | docs/data_checks.md | text: '2023-12-01' |
| 231 | `(0.017\% vs.\ 0.021\%, 0.019\% vs.\ 0.022\%, and 0.038\% vs.\ 0.039\% in the six months before and after)` |  | panel.csv | SDs around 2023-12-01 |
| 233 | `TLT moved exchanges in February 2016 and IEF and SHY around August 2017` | 2016-02-02 | docs/data_checks.md | text: '2016-02-02' |
| 233 | `November 2020 to February 2021` | 2020-11-01 to 2021-02-28 | docs/data_checks.md | text: '2020-11-01 to 2021-02-28' |
| 235 | `is dated March 1, 2021, seven weeks after the break` |  | docs/data_checks.md | s.1 |
| 239 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 239 | `the 44 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 239 | `(TLT 42, IEF 2)` |  | event_outcomes.csv | flagged rows by ticker |
| 239 | `the six Treasury events` | 6 | event_outcomes.csv | kept Treasury rows |
| 239 | `March and April 2020` |  | analysis.py | CREDIT and RATE windows |
| 239 | `0.44\% to 0.85\%` | 0.004365, 0.008499 | event_outcomes.csv | discount, six kept Treasury rows |
| 239 | `(0.26\% to 0.76\%)` | 0.002611, 0.007592 | event_outcomes.csv | discount, 44 flagged rows |
| 239 | `the 44 excluded events` | 44 | event_outcomes.csv | flagged rows |
| 239 | `split the Treasury sample at January 11` |  | analysis.py | same |
| 259 | `58 of the 256 events contain one, with a maximum discrepancy of 0.90\bp` |  | event_outcomes.csv | div_5, approx_resid_5 |
| 263 | `$d_t \le -0.25\%$` | -0.0025 | merge_data.py | event threshold |
| 263 | `session $t-6$ or earlier` |  | merge_data.py | event spacing |
| 263 | `77 of 336 qualifying episodes` | 77, 336 | panel.csv | re-derived with merge_data.py's event rule |
| 263 | `three more fall within five sessions of the start of the sample` | 3 | panel.csv | same derivation: EMB, SHYG 2015-01-02; HYG 2015-01-05 |
| 263 | `256 events in 146 calendar weeks, and 212 after` |  | event_outcomes.csv | rows; distinct week; kept rows |
| 271 | `$\Delta g_{t,5} \ge 0.25\,\|g_t\|$` | 0.25 | analysis.py | closure-group cutoff |
| 271 | `Of the 212 events, 192 narrowed (in 126 calendar weeks), 6 narrowed by less than a quarter, and 14 widened. Of the 192, 140 ended the window at a premium, and in 56 the ending gap exceeded the starting discount in absolute log terms` |  | event_outcomes.csv | dg_5, log_gap |
| 273 | `LQD on March 6, 2020` |  | event_outcomes.csv | ticker=LQD, date=2020-03-06 |
| 273 | `price return of $-873$\bp\ and a NAV return of $-900$\bp` | -872.62, -900.03 | event_outcomes.csv | same row; RP_5, RN_5 |
| 273 | `narrow the gap by only 27\bp, for a price share of $-31.8$` |  | event_outcomes.csv | LQD 2020-03-06 |
| 273 | `(10,000 draws)` |  | analysis.py | bootstrap constants |
| 278 | `(g_t - g_{t-1}) \le 0.5\,(g_t - g_{t-5})$` | 0.5 | analysis.py | formation rule |
| 279 | `25--50\bp, 50--100\bp, or above 100\bp` |  | analysis.py | size bins |
| 281 | `March 1 to April 30, 2020` |  | analysis.py | CREDIT and RATE windows |
| 281 | `calendar year 2022` |  | analysis.py | CREDIT and RATE windows |
| 292 | `September 2017 to February 2020` | 2017 | spec.md | text: '2017' |
| 296 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 296 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 296 | `On December 30, 2026, after completing the first version` | fbd36f2 2026-12-30 Spec: pre-specify version-2 analyses (sec | git log; spec.md change log | commit fbd36f2 |
| 304 | `our slope of 0.951 closely matches their 0.941` |  | validation_regressions.csv | level=category; b_rN_on_rP, shim_todorov_b |
| 304 | `our 0.459 is lower than their 0.545, and our 95\% interval (0.377 to 0.541)` |  | validation_regressions.csv | level=category; b_rN_on_rP |
| 304 | `the 64 fund-days in the bottom` |  | validation_event_study.csv | n_days |
| 304 | `bottom 5\% of each high-yield fund's premium` |  | validation_event_study.csv | side |
| 304 | `which rose 32.7\bp\ over five days while the NAV fell 10.5\bp` | 32.676, -10.474 | validation_event_study.csv | same row; mean_cum_price_bp, mean_cum_nav_bp |
| 323 | `September 2017 to February 2020` | 2017 | spec.md | text: '2017' |
| 323 | `0.897 for funds holding bonds longer than five years and 0.783 for 1--5 year funds` |  | Shim and Todorov (2021), Table 3(a) | external: Inv. Grade and Short Term columns |
| 330 | `Across the 192 narrowed events` | 192 | event_outcomes.csv | narrowed |
| 330 | `the price contributes 31.3\bp\ and the NAV 35.4\bp` |  | price_share_robust.csv | predictor=all |
| 330 | `price share is 0.79 (95\% CI 0.43 to 1.07)` | 0.792627 | price_share_robust.csv | predictor=all; median_share and CI |
| 330 | `aggregate share 0.47 (95\% CI $-0.07$ to 0.92)` | 0.469213 | price_share_robust.csv | predictor=all; agg_share and CI |
| 330 | `in 66 of the 192 events price and NAV both fell` |  | event_outcomes.csv | RP_5<0, RN_5<0 |
| 330 | `mean price share of $-0.48$` | -0.480521 | price_share_robust.csv | predictor=all |
| 334 | `(128 narrowed events in 91 weeks)` |  | price_share_robust.csv | predictor=conditions, level=calm; n_events, n_weeks |
| 334 | `the price rose 49.0\bp\ over five trading days (95\% CI 27.0 to 70.2)` | 49.0015 | price_share_robust.csv | predictor=conditions, level=calm; mean_RP_bp and CI |
| 334 | `contribution of 11.5\bp\ is indistinguishable from zero (CI $-8.3$ to 32.6)` | 11.4777 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 334 | `median share 0.99, CI 0.71 to 1.37` | 0.993621 | price_share_robust.csv | predictor=conditions, level=calm; median_share and CI |
| 334 | `81\% of total narrowing (aggregate share 0.81, CI 0.46 to 1.14)` | 0.810062 | price_share_robust.csv | predictor=conditions, level=calm; agg_share and CI |
| 336 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 336 | `(48 narrowed events in 28 weeks)` |  | price_share_robust.csv | predictor=conditions, level=rate stress; n_events, n_weeks |
| 336 | `The NAV fell 95.0\bp\ (CI 38.7 to 150.8)` | 95.0259 | price_share_robust.csv | same |
| 336 | `price change of $-32.1$\bp\ is indistinguishable from zero (CI $-88.9$ to 27.6)` | -32.134 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 336 | `($-0.67$ and $-0.51$)` | -0.66989, -0.51062 | price_share_robust.csv | predictor=conditions, level=rate stress; median_share, agg_share |
| 338 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 338 | `it is 0.34 in calm markets and $-1.70$ in the rate shock` |  | price_share_robust.csv | mean_share |
| 338 | `contains only 16 narrowed events in seven weeks` | 16 | price_share_robust.csv | credit stress n_events, n_weeks |
| 340 | `is 83.5\bp\ larger in the rate shock than in calm markets (95\% CI 22.9 to 141.2, $p = 0.006$)` | 83.5483 | v2/v2_a_difference.csv | group=rate stress minus calm; statistic=mean_nav_contribution_bp |
| 340 | `is 81.1\bp\ smaller (CI for the difference $-141.2$ to $-18.7$, $p = 0.010$)` | -81.1355 | v2/v2_a_difference.csv | group=rate stress minus calm; statistic=mean_price_contribution_bp |
| 340 | `the median price share is lower by 1.66 ($p = 0.003$), and the aggregate share is lower by 1.32 ($p = 0.007$)` | -1.66351, -1.32068 | v2/v2_a_difference.csv | group=rate stress minus calm; statistic=median_price_share, aggregate_price_share |
| 340 | `had already shown a similar difference ($p = 0.004$)` | [0.004, 0.004, 0.447] | exploratory_dollar_regressions.csv | conditions[rate stress], price and NAV change; p_value |
| 342 | `the price fell 90.1\bp\ in calm markets and 97.4\bp\ in the rate shock, and the NAV fell 34.4\bp\ and 50.3\bp` | 90.0688, 97.4254, 34.4022, 50.3066 | panel.csv; event_outcomes.csv | kept events, conditions=calm and rate stress, k=-5; mean cumulative price and NAV log return, week-clustered 95% CI (method of event_paths.csv) |
| 342 | `the price had recovered 42.0\bp\ (95\% CI 19.2 to 64.8)` | 42.0328 [19.2343, 64.8314] | panel.csv; event_outcomes.csv | kept events, conditions=calm, k=5; mean cumulative price log return, week-clustered 95% CI (method of event_paths.csv) |
| 342 | `the NAV was down 15.5\bp, not distinguishable from zero` | -15.4559 [-36.7807, 5.86888] | panel.csv; event_outcomes.csv | kept events, conditions=calm, k=5; mean cumulative NAV log return, week-clustered 95% CI (method of event_paths.csv) |
| 342 | `the NAV had fallen 92.6\bp\ (CI 37.7 to 147.4)` | -92.5585 [-147.447, -37.6701] | panel.csv; event_outcomes.csv | kept events, conditions=rate stress, k=5; mean cumulative NAV log return, week-clustered 95% CI (method of event_paths.csv) |
| 342 | `had not recovered ($-39.5$\bp, CI $-96.7$ to 17.7)` | -39.5365 [-96.7496, 17.6765] | panel.csv; event_outcomes.csv | kept events, conditions=rate stress, k=5; mean cumulative price log return, week-clustered 95% CI (method of event_paths.csv) |
| 357 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 358 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 367 | `(10,000 draws)` |  | analysis.py | bootstrap constants |
| 375 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 381 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 381 | `(day 0)` |  | analysis.py | event day |
| 381 | `for calm markets and the 2022 rate shock. All kept events` | 134 events in 91 weeks; 56 in 29 | panel.csv; event_outcomes.csv | figure panel titles: n_events, n_weeks |
| 381 | `Shaded bands are pointwise 95\% intervals` |  | analysis.py | clustered_mean |
| 386 | `(median 0.82 versus 0.55; aggregate 0.55 versus 0.26)` |  | price_share_robust.csv | predictor=formation; median_share, agg_share |
| 386 | `(49.0\bp\ against 17.6\bp\ from the price)` |  | price_share_robust.csv | predictor=formation, level=slow buildup; mean_negRN_bp, mean_RP_bp |
| 388 | `Discounts of 50--100\bp` |  | analysis.py | size bins |
| 388 | `(0.26 versus 0.48)` |  | price_share_robust.csv | predictor=size; agg_share |
| 388 | `the four above 100\bp` | 4 | price_share_robust.csv | predictor=size, level=>100bp; n_events |
| 388 | `only four narrowed events` | 4 | price_share_robust.csv | predictor=category, level=Treasury; n_events |
| 419 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 419 | `for high yield, is 0.15 to 0.20` |  | alldays_regressions.csv | High yield, h=1, 5; implied_price_share |
| 419 | `Splitting the Treasury sample at January 11, 2021` |  | analysis.py |  |
| 419 | `(one-day NAV slope 0.64, price slope 0.05)` |  | alldays_regressions.csv | Treasury before, h=1 |
| 419 | `(price slope $-0.93$)` | -0.934441 | alldays_regressions.csv | Treasury from 2021-01-11, h=1; bP |
| 429 | `& 1 day & 5 days` |  | alldays_regressions.csv | h=1, 5 |
| 431 | `before 2021` | 2021-01-11 | docs/data_checks.md | s.1 break date (rounded to the year) |
| 455 | `NAV contribution of all 212 events, narrowed or not, on the event-day change in the 10-year Treasury yield` | 212 | v2/v2_b_rates.csv | n_events |
| 455 | `The slope is $-2.28$\bp\ of NAV contribution per basis point of yield (95\% CI $-8.65$ to 4.09, $p = 0.480$` | -2.2788 | v2/v2_b_rates.csv | analysis=primary; slope |
| 457 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 457 | `in March 2020` |  | aramonte2020 (external) |  |
| 457 | `With asset-class fixed effects the slope is $-2.83$ ($p = 0.410$)` | -2.83224 | v2/v2_b_rates.csv | analysis=asset-class fixed effects; slope |
| 457 | `it is $-10.36$ within the 2022 rate shock (CI $-14.98$ to $-5.74$, $p < 0.001$)` | -10.3606 | v2/v2_b_rates.csv | rate-stress interaction, group=rate stress; slope |
| 457 | `Outside the rate shock it is $-2.02$ ($p = 0.570$), and the difference between the two slopes is not significant at the 5\% level ($p = 0.052$)` | -2.02088; p=0.05166 | v2/v2_b_rates.csv | rate-stress interaction; slope outside, slope difference |
| 457 | `depends on one week in March 2020, but its interval includes zero with or without that week` | without week of 2020-03-09: 0.1681 [-5.3793, 5.7155] | v2/v2_b_rates_events.csv | slope refitted without week=2020-03-09 |
| 471 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 478 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 479 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 485 | `percentile intervals from 10,000 draws` |  | spec.md | s.18.2 |
| 485 | `the comparison group is 24,005 five-day windows` | 24005 | v2/v2_c_flows_windows.csv | is_event=False |
| 485 | `(22,145 calm, 169 credit stress, and 1,691 rate stress, each row by condition using only its own; 24,014 for same-day counts)` |  | v2/v2_c_flows_windows.csv | is_event=False by conditions; non-missing outcome |
| 493 | `10-year Treasury yield, all 212 events` | 212 | v2/v2_b_rates_events.csv | rows |
| 496 | `compares the five-day change` |  | spec.md | s.18.5 |
| 496 | `after the 212 events with the change` | 212 | v2/v2_c_flows.csv | group=all; n_events |
| 496 | `do not overlap any of the 256 primary events` | 256 | event_outcomes.csv | all rows |
| 496 | `on the holiday row (71\% of fund-days)` | 71% of fund-days | spec.md | s.18.5 Timing |
| 496 | `on the next session (9\%, against 69\% on ordinary days)` | only 9%, against 69% on ordinary days | spec.md | s.18.5 Timing |
| 496 | `Shares fell by 0.90\% on average after events and rose by 0.47\% in other windows, a difference of $-1.38$ percentage points (95\% CI $-1.87$ to $-0.87$, $p < 0.001$)` | -0.904007, 0.471021, -1.37503 | v2/v2_c_flows.csv | group=all; event mean, non-event mean, difference |
| 498 | `both calm markets ($-1.25$) and the rate shock ($-1.78$)` | -1.24945, -1.779 | v2/v2_c_flows.csv | statistic=diff_mean_shares_change_pct |
| 498 | `($-0.76\%$, CI $-1.58$ to 0.09)` | -0.764913 | v2/v2_c_flows.csv | statistic=mean_shares_change_event_pct, group=rate stress |
| 498 | `after events is positive ($+0.05\%$), although this is still below its average in other windows ($+0.31\%$)` | 0.049478, 0.30882 | v2/v2_c_flows_windows.csv | ticker=HYG; mean outcome_shifted_pct by is_event |
| 501 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 501 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 504 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 504 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 504 | `from 2012 to 2014, and committed` | No 2012-2014 ETF price, premium or discount was | spec.md | text: 'No 2012-2014 ETF price, premium or discount was' |
| 504 | `on December 30, 2026 (commit \texttt{fbd36f2})` | fbd36f2 2026-12-30 Spec: pre-specify version-2 analyses (sec | git log; spec.md change log | commit fbd36f2 |
| 504 | `contacts with pre-2015 data` | Contact with pre-2015 data before this plan | spec.md | text: 'Contact with pre-2015 data before this plan' |
| 506 | `from January 2012 to December 2014` | from 2012-01-02 to 2014-12-31 | spec.md | text: 'from 2012-01-02 to 2014-12-31' |
| 506 | `from May 22, 2013, the day of` | 2013-05-22 (Bernanke's testimony) | spec.md | text: "2013-05-22 (Bernanke's testimony)" |
| 506 | `to September 18, 2013, when` | 2013-09-18 (the FOMC's no-taper | spec.md | text: "2013-09-18 (the FOMC's no-taper" |
| 506 | `(1) the mean NAV contribution is positive, with a 95\% interval that excludes zero, and (2) the aggregate price share is below 0.5` | 0.5 | spec.md | s.18.6 prediction |
| 508 | `The window contains 19 events, of which 13 narrowed, in seven calendar weeks, short of the ten the plan requires` | 7 weeks | v2/v2_d_taper.csv | n_events, n_narrowed; spec.md s.18.2 |
| 508 | `four of the six funds` | {'EMB': 4, 'HYG': 4, 'SUB': 3, 'LQD': 2} | v2/v2_d_taper_events.csv | tickers of narrowed taper-tantrum events |
| 508 | `Part 1 was not met` | CI includes zero | v2/v2_d_taper.csv | group=taper tantrum; statistic=mean_nav_contribution_bp |
| 508 | `the mean NAV contribution is 82.8\bp, with an interval of $-14.6$ to 182.3 that includes zero ($p = 0.120$)` | 82.8359 | v2/v2_d_taper.csv | group=taper tantrum; statistic=mean_nav_contribution_bp |
| 508 | `Part 2 was met: the aggregate price share is $-0.12$ (CI $-1.16$ to 1.20)` | -0.11871 | v2/v2_d_taper.csv | group=taper tantrum; statistic=agg_price_share |
| 508 | `without the week of June 17, 2013, the mean NAV contribution is 23.3\bp\ and the aggregate price share is 0.61, so part 2 would not be met either` | 23.344, 0.60776 | v2/v2_d_taper_events.csv | taper-tantrum narrowed events without week=2013-06-17 |
| 508 | `the 2022 pattern extends` | 2022 | spec.md | text: '2022' |
| 513 | `narrowed events, 2012--2014` | 2012-2014 | spec.md | text: '2012-2014' |
| 517 | `Rest of 2012--2014` | 2012-2014 events outside the | spec.md | text: '2012-2014 events outside the' |
| 518 | `(May 22 to Sep 18, 2013)` | 2013-05-22 | spec.md | text: '2013-05-22' |
| 530 | `(10,000 draws)` |  | analysis.py | bootstrap constants |
| 530 | `Of the 19 events in the window, 6 widened; of the 50 outside it, 3 widened and 1 narrowed by less than a quarter` | {'n_events': 50, 'n_narrowed': 46, 'n_insufficiently_narrowed': 1, 'n_widened': 3} | v2/v2_d_taper.csv | n_events, n_widened, n_insufficiently_narrowed |
| 530 | `below 0.99, the 2015--2026 calm median` | 0.5573; calm 0.9936 | v2/v2_d_taper.csv; price_share_robust.csv | median_price_share; conditions=calm median_share |
| 530 | `it is, but its interval includes 0.99` | [-1.216, 1.168] | v2/v2_d_taper.csv | median_price_share; ci_low, ci_high |
| 539 | `between 0.76 and 0.87, while the mean ranges from $-0.48$ to 0.43` |  | robustness_group_means.csv | predictor=all, all checks; median_price_share, mean_price_share |
| 541 | `March and April 2020` |  | analysis.py | CREDIT and RATE windows |
| 541 | `significant at the 5\% level in three` | 3 of 5 | robustness_regressions.csv | rate-stress p_value < 0.05 |
| 541 | `(R3: $+1.50$, $p = 0.030$)` |  | robustness_regressions.csv | R3, formation[sudden] |
| 553 | `bottom-5\%` |  | analysis.py | R1 quantile |
| 555 | `R3: excluding` |  | robustness_regressions.csv |  |
| 560 | `bottom-5\%` |  | analysis.py | R1 quantile |
| 560 | `(192 events in 126 weeks at baseline)` |  | event_outcomes.csv | narrowed rows, distinct weeks |
| 560 | `25--50\bp, slow buildup, calm` |  | analysis.py | reference groups |
| 560 | `March 23, 2020 announcement` | 2020-03-23 | analysis.py | R4 split date |
| 560 | `before, $-15.55$ ($p = 0.041$; six events in three weeks); from, $-1.26$ ($p = 0.627$)` |  | robustness_regressions.csv | R4 split |
| 565 | `the 44 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 565 | `from 256 to 212 and the narrowed events from 234 to 192; all 42 narrowed events removed` |  | event_outcomes.csv | all vs kept |
| 565 | `median share is 0.99 and the aggregate share 0.81 both before and after` | before 0.9936, 0.8058; after 0.9936, 0.8101 | event_outcomes.csv; price_share_robust.csv | calm, with and without flagged rows |
| 565 | `from 44.7\bp\ to 49.0\bp` |  | event_outcomes.csv; price_share_robust.csv | calm mean RP_5 with and without flagged rows |
| 565 | `The mean falls from 0.52 to 0.34 but remains far above the rate shock's $-1.70$` |  | group_means.csv at baseline-pre-rerun; price_share_robust.csv | mean_price_share; mean_share |
| 567 | `differences at the 5\% level` |  | alldays_interactions.csv | p_value vs p_value_nw |
| 567 | `$p = 0.081$ under Driscoll--Kraay and $p = 0.025$ under` |  | alldays_interactions.csv | Muni, h=3, credit stress minus calm |
| 569 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 569 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 569 | `is 0.00 in calm markets, 1.40 in the 2020 credit stress, and $-0.97$ in the 2022 rate shock` |  | alldays_interactions.csv | Muni, h=5, share by condition |
| 569 | `difference of 2.36 is significant under both estimators ($p < 0.001$)` |  | alldays_interactions.csv | Muni h=5 |
| 569 | `in 2020, more of the muni gap` |  | alldays_interactions.csv | Muni credit stress |
| 571 | `all 212 events, including the 20 that did not narrow by at least a quarter` |  | event_outcomes.csv | kept; not narrowed |
| 571 | `the price had risen 8.7\bp\ and 4.5\bp, and the NAV had fallen 48.4\bp\ and 50.5\bp` |  | event_outcomes.csv | kept rows by formation |
| 571 | `did not narrow (12 of the 20); across all 20, the price fell 221\bp\ and the NAV 180\bp` | -220.79, -180.16 | event_outcomes.csv | 20 kept rows outside the narrowed group; formation; mean RP_5, RN_5 |
| 573 | `per \$100` |  | definition / illustration | per-$100 scaling |
| 573 | `for all 212 events` | 212 | exploratory_group_dollar_outcomes.csv | population |
| 573 | `(\$0.58 in calm markets, \$0.66 in credit stress, and \$0.53 in the rate shock)` |  | exploratory_group_dollar_outcomes.csv | discount_change_mean |
| 573 | `the price rises \$0.43 and the NAV falls \$0.15, while in the rate shock both fall (\$0.38 and \$0.91)` |  | exploratory_group_dollar_outcomes.csv | price_change_mean, nav_change_mean |
| 579 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 581 | `in March 2020` |  | aramonte2020 (external) |  |
| 581 | `March 2020.` |  | heading |  |
| 581 | `the relationship within 2022 ran the other way` | -10.3606 | v2/v2_b_rates.csv | rate-stress interaction, group=rate stress; slope < 0 |
| 581 | `the ETF price was the more accurate number in 2022` |  | analysis.py | RATE window |
| 581 | `What moved the NAV in 2022` | 2022 | spec.md | text: '2022' |
| 583 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 583 | `environment of 2022` |  | analysis.py | RATE window |
| 583 | `covering 2017 to 2020` |  | general statement | no number to verify |
| 585 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 585 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 585 | `four to six events` | 4, 6 | price_share_robust.csv; event_outcomes.csv | Treasury narrowed and kept rows |
| 591 | `ten iShares bond ETFs` | 10 | panel.csv | distinct tickers |
| 591 | `from 2015 to 2026` |  | panel.csv | min, max of date |
| 591 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 591 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 591 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 591 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 591 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 591 | `the 44 pre-2021 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 591 | `before 2021` | 2021-01-11 | docs/data_checks.md | s.1 break date (rounded to the year) |
| 593 | `FRED (the 10-year Treasury yield)` | DGS10 | spec.md | text: 'DGS10' |
| 593 | `https://github.com/Maanya07/Quant-Research` | https://github.com/Maanya07/Quant-Research.git | git remote |  |
| 609 | `0.951 (Treasury) versus 0.459 (high yield), 0.485 (muni), and 0.606 (EM)` |  | validation_regressions.csv | level=category; b_rN_on_rP |
| 611 | `(16 events in 7 weeks)` |  | price_share_robust.csv | predictor=conditions, level=credit stress; n_events, n_weeks |
| 611 | `Median price share 1.17, on the price side, with an interval of [$-$9.48, 2.95]` |  | price_share_robust.csv | credit stress |
| 612 | `credit stress (2020)` |  | analysis.py | CREDIT and RATE windows |
| 612 | `rate stress (2022)` |  | analysis.py | CREDIT and RATE windows |
| 612 | `Muni difference 2.36, $p < 0.001$` |  | alldays_interactions.csv | same |
| 613 | `All 50 Treasury events predate the 2021 break; 44 excluded; none after` |  | event_outcomes.csv | Treasury rows |
| 613 | `the 2021 break` | 2021-01-11 | docs/data_checks.md | s.1 |
| 615 | `Additional tests (December 30, 2026); no adjustment` | fbd36f2 2026-12-30 Spec: pre-specify version-2 analyses (sec | git log; spec.md change log | commit fbd36f2 |
| 616 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 616 | `Difference 83.5\bp\ [22.9, 141.2], $p = 0.006$` | 83.5483 | v2/v2_a_difference.csv | group=rate stress minus calm; statistic=mean_nav_contribution_bp |
| 617 | `Slope $-$2.28 [$-$8.65, 4.09], $p = 0.480$; within 2022, $-$10.36, the opposite sign` | -2.2788 | v2/v2_b_rates.csv | primary; interaction rate stress |
| 618 | `Difference $-$1.38 points [$-$1.87, $-$0.87], $p < 0.001$` | -1.37503 | v2/v2_c_flows.csv | group=all |
| 619 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 619 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 619 | `In the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 619 | `Underpowered (13 events in 7 weeks) & Part 1 not met, part 2 met` |  | v2/v2_d_taper.csv | n_narrowed; primary rows' note |
| 626 | `November 28, 2026` | median | final-results:docs/results.md | first commit 2ac4dca, 2026-11-28 |
| 626 | `(mean $-0.20$ against median 0.80 in the original results)` |  | group_means.csv at tag baseline-pre-rerun | all narrowed events |
| 635 | `2026-11-26 & Added SUB` |  | spec.md | change log |
| 636 | `2026-11-28 & Two SUB` |  | spec.md | change log |
| 637 | `2026-11-30 & Analysis plan signed` |  | spec.md | change log |
| 638 | `2026-11-30 & Pre-2021 Treasury` |  | spec.md | change log |
| 638 | `split at 2021-01-11` |  | analysis.py | Treasury split date |
| 639 | `2026-11-30 & Median, aggregate` |  | spec.md | change log |
| 639 | `had been reported on 2026-11-28` |  | git 2ac4dca:docs/results.md |  |
| 640 | `2026-11-30 & Driscoll--Kraay standard` |  | spec.md | change log |
| 641 | `77 of 336 qualifying episodes` | 77, 336 | panel.csv | re-derived with merge_data.py's event rule |
| 641 | `2026-11-30 & Event rule clarified: 77 of 336 qualifying` |  | spec.md | change log |
| 642 | `2026-11-30 & H2 regraded` |  | git 6e1ca74:docs/results.md; spec.md | H2 verdict; change log 2026-12-30 |
| 642 | `Decided on 2026-11-30 but recorded in the change log on 2026-12-30` | in docs/results.md on 2026-11-30, after the primary summaries changed. | spec.md | text: 'in docs/results.md on 2026-11-30, after the primar' |
| 643 | `2026-12-30 & Test A added` | 2026-12-30 / Test A specified | spec.md | text: '2026-12-30 \| Test A specified' |
| 644 | `2026-12-30 & Test B added: NAV contribution on the event-day change in the 10-year Treasury yield` | 2026-12-30 / Test B specified | spec.md | text: '2026-12-30 \| Test B specified' |
| 645 | `2026-12-30 & Test C added` | 2026-12-30 / Test C specified | spec.md | text: '2026-12-30 \| Test C specified' |
| 646 | `the 2013 taper tantrum` | 2013 taper tantrum | spec.md | text: '2013 taper tantrum' |
| 646 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 646 | `2026-12-30 & Test D added` | 2026-12-30 / Test D specified | spec.md | text: '2026-12-30 \| Test D specified' |
| 646 | `2013 taper tantrum. The second part replaced a first draft` | The second part replaces a first draft | spec.md | text: 'The second part replaces a first draft' |
| 646 | `replaced a first draft before any 2012--2014 ETF price` |  | spec.md | change log, Test D row |
| 646 | `Plan commit \texttt{fbd36f2}, December 30, 2026` | fbd36f2 2026-12-30 Spec: pre-specify version-2 analyses (sec | git log; spec.md change log | commit fbd36f2 |
| 653 | `(2) The SUB data were downloaded a week after the other funds` | ['2026-11-19', '2026-11-26'] | data/raw/prices/*_pulled_on.txt |  |
| 653 | `third December 2024 payment` | third December 2024 | docs/data_checks.md | text: 'third December 2024' |
| 653 | `MUB on July 7, 2016 and October 23, 2018, and SHY on October 4, 2017` | SHY 2017-10-04 | docs/data_checks.md | text: 'SHY 2017-10-04' |
| 653 | `every year from 2015 to 2025` | 2015–2025 | docs/data_checks.md | text: '2015–2025' |
| 653 | `For the 2012--2014 data used in Test D` | Checks made before any outcome is computed | spec.md | text: 'Checks made before any outcome is computed' |
| 653 | `missing for each fund on November 1, 2012` | 2012-11-01 | docs/results_v2.md | text: '2012-11-01' |
| 675 | `with $p < 0.4$` | min p 0.443 | alldays_interactions.csv | non-muni differences |
| 685 | `a \$1 discount can close over five days, starting from an ETF price of \$99 and a NAV of \$100` |  | definition / illustration | illustration values, made up |
| 690 | `Python 3.13.5` |  | requirements.txt; docs/data_checks.md s.7 | pinned version |
| 690 | `uses 10,000 resamples` |  | analysis.py | bootstrap |
| 690 | `seven output files differed` |  | docs/data_checks.md | s.7, reported by Om |
| 690 | `$1.9 \times 10^{-12}$` | maximum relative difference 1.9e-12 | docs/data_checks.md | s.7, reported by Om |
| 690 | `Of 95 tests, 93 passed; the two failures` | 93 of 95 tests passed; the 2 failures | docs/data_checks.md | s.7, reported by Om |
| 690 | `Of 95 tests, 93 passed` |  | docs/data_checks.md | s.7, reported by Om |
| 692 | `They were run on Python 3.15.0` | 3.15 | docs/results_v2.md | text: '3.15' |
| 692 | `has 272 tests, of which 270 passed on that machine, with the same two failures` | 272 run, 2 failed | test suite run on 2026-12-30 | python -m unittest discover |

## Figures

| Figure | File | Rows and columns |
|---|---|---|
| 1 (Treasury break, `fig2_treasury_break.pdf`) | data/clean/panel.csv | `discount` for TLT and LQD: 10-day rolling SD x 100, last value of each week |
| 2 (contributions, `fig3_contributions.pdf`) | data/clean/analysis/price_share_robust.csv | predictor=conditions, level=calm and rate stress: `mean_RP_bp`, `mean_negRN_bp`, their CI columns, `n_events`, `n_weeks` |
| 3 (event paths, `fig4_event_paths.pdf`) | data/clean/panel.csv; data/clean/analysis/event_outcomes.csv | kept events by `conditions` (calm, rate stress): mean cumulative price and NAV log return for k = -5 to 5 with week-clustered 95% intervals. Computed in `paper/make_figures.py` with `analysis.py`'s functions, because `event_paths.csv` groups by formation only; the same method reproduces `event_paths.csv` |
| 4 (test B, `fig5_rate_test.pdf`) | data/clean/analysis/v2/v2_b_rates_events.csv | `rate_change_bp`, `nav_contribution_bp`, all 212 rows; line and band are the primary regression, computed with `v2_b_rates.py` |
| 5 (gap closing, `fig1_gap_closing.pdf`) | none | illustrative values |
