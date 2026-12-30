# Sources for every number in main.tex

Checked against the repo at the `final-results` tag, plus the documentation corrections of 2026-12-30. CSV files are in `data/clean/analysis/` unless a path is given;
`panel.csv` is `data/clean/panel.csv`. Line numbers refer to `paper/main.tex`.

- **Raw** is the unrounded value. Every printed value equals it after rounding.
- Values marked `panel.csv` or `event_outcomes.csv` are computed from that file's rows as described. The others are read directly from the named column.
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
| 317 | 0.897 and 0.783 come from Shim and Todorov (2021), Table 3(a). 0.941 and 0.545 are in spec.md and were also confirmed there | not in repo |
| 581 | $1, $99 and $100 are illustrative values | not in repo |

Statements about what other cited papers find are also outside the repo. The statements about Shim and Todorov (2021) were checked against the paper; those about Karmaziene and Terrada (2026), Kuong et al. (2024), Koont et al. (2025) and Dannhauser and Hoseinzade (2022) were checked against their abstracts. The Appendix F reproduction is recorded in `docs/data_checks.md` section 7 as reported by Om; it was not re-run for this file.

## Tables

### Table 1

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 105 | SHY | Events | 0 | 0 | event_counts.csv | row by=ticker, group=SHY (no row: zero events); events |
| 105 | SHY | Calm / credit / rate | 0 / 0 / 0 | 0, 0, 0 | event_counts.csv | row by=ticker, group=SHY (no row: zero events); events_calm, events_credit stress, events_rate stress |
| 105 | SHY | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=SHY (no row: zero events); treasury_timing_affected |
| 105 | SHY | Asset class | Treasury |  | panel.csv | ticker=SHY; category |
| 106 | IEF | Events | 4 | 4 | event_counts.csv | row by=ticker, group=IEF; events |
| 106 | IEF | Calm / credit / rate | 2 / 2 / 0 | 2, 2, 0 | event_counts.csv | row by=ticker, group=IEF; events_calm, events_credit stress, events_rate stress |
| 106 | IEF | Excluded | 2 | 2 | event_counts.csv | row by=ticker, group=IEF; treasury_timing_affected |
| 106 | IEF | Asset class | Treasury |  | panel.csv | ticker=IEF; category |
| 107 | TLT | Events | 46 | 46 | event_counts.csv | row by=ticker, group=TLT; events |
| 107 | TLT | Calm / credit / rate | 42 / 4 / 0 | 42, 4, 0 | event_counts.csv | row by=ticker, group=TLT; events_calm, events_credit stress, events_rate stress |
| 107 | TLT | Excluded | 42 | 42 | event_counts.csv | row by=ticker, group=TLT; treasury_timing_affected |
| 107 | TLT | Asset class | Treasury |  | panel.csv | ticker=TLT; category |
| 108 | IGSB | Events | 5 | 5 | event_counts.csv | row by=ticker, group=IGSB; events |
| 108 | IGSB | Calm / credit / rate | 3 / 1 / 1 | 3, 1, 1 | event_counts.csv | row by=ticker, group=IGSB; events_calm, events_credit stress, events_rate stress |
| 108 | IGSB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=IGSB; treasury_timing_affected |
| 108 | IGSB | Asset class | Investment grade |  | panel.csv | ticker=IGSB; category |
| 109 | LQD | Events | 26 | 26 | event_counts.csv | row by=ticker, group=LQD; events |
| 109 | LQD | Calm / credit / rate | 16 / 2 / 8 | 16, 2, 8 | event_counts.csv | row by=ticker, group=LQD; events_calm, events_credit stress, events_rate stress |
| 109 | LQD | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=LQD; treasury_timing_affected |
| 109 | LQD | Asset class | Investment grade |  | panel.csv | ticker=LQD; category |
| 110 | SHYG | Events | 35 | 35 | event_counts.csv | row by=ticker, group=SHYG; events |
| 110 | SHYG | Calm / credit / rate | 19 / 3 / 13 | 19, 3, 13 | event_counts.csv | row by=ticker, group=SHYG; events_calm, events_credit stress, events_rate stress |
| 110 | SHYG | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=SHYG; treasury_timing_affected |
| 110 | SHYG | Asset class | High yield |  | panel.csv | ticker=SHYG; category |
| 111 | HYG | Events | 58 | 58 | event_counts.csv | row by=ticker, group=HYG; events |
| 111 | HYG | Calm / credit / rate | 39 / 4 / 15 | 39, 4, 15 | event_counts.csv | row by=ticker, group=HYG; events_calm, events_credit stress, events_rate stress |
| 111 | HYG | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=HYG; treasury_timing_affected |
| 111 | HYG | Asset class | High yield |  | panel.csv | ticker=HYG; category |
| 112 | SUB | Events | 6 | 6 | event_counts.csv | row by=ticker, group=SUB; events |
| 112 | SUB | Calm / credit / rate | 4 / 1 / 1 | 4, 1, 1 | event_counts.csv | row by=ticker, group=SUB; events_calm, events_credit stress, events_rate stress |
| 112 | SUB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=SUB; treasury_timing_affected |
| 112 | SUB | Asset class | Muni |  | panel.csv | ticker=SUB; category |
| 113 | MUB | Events | 18 | 18 | event_counts.csv | row by=ticker, group=MUB; events |
| 113 | MUB | Calm / credit / rate | 12 / 3 / 3 | 12, 3, 3 | event_counts.csv | row by=ticker, group=MUB; events_calm, events_credit stress, events_rate stress |
| 113 | MUB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=MUB; treasury_timing_affected |
| 113 | MUB | Asset class | Muni |  | panel.csv | ticker=MUB; category |
| 114 | EMB | Events | 58 | 58 | event_counts.csv | row by=ticker, group=EMB; events |
| 114 | EMB | Calm / credit / rate | 41 / 2 / 15 | 41, 2, 15 | event_counts.csv | row by=ticker, group=EMB; events_calm, events_credit stress, events_rate stress |
| 114 | EMB | Excluded | 0 | 0 | event_counts.csv | row by=ticker, group=EMB; treasury_timing_affected |
| 114 | EMB | Asset class | Emerging markets |  | panel.csv | ticker=EMB; category |
| 116 | All | Events | 256 | 256 | event_counts.csv | row by=ticker, group=ALL; events |
| 116 | All | Calm / credit / rate | 178 / 22 / 56 | 178, 22, 56 | event_counts.csv | row by=ticker, group=ALL; events_calm, events_credit stress, events_rate stress |
| 116 | All | Excluded | 44 | 44 | event_counts.csv | row by=ticker, group=ALL; treasury_timing_affected |

### Table 2

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 135 | SHY | Mean | 0.022 | 0.0219845 | panel.csv | ticker=SHY; mean of discount x 100, all rows |
| 135 | SHY | Median | 0.021 | 0.0212649 | panel.csv | ticker=SHY; median of discount x 100, all rows |
| 135 | SHY | SD | 0.022 | 0.0217236 | panel.csv | ticker=SHY; SD of discount x 100, all rows |
| 135 | SHY | Minimum | -0.11 | -0.114968 | panel.csv | ticker=SHY; minimum of discount x 100, all rows |
| 135 | SHY | Date of minimum | 2025-04-04 |  | panel.csv | ticker=SHY; date of the lowest discount |
| 135 | SHY | Days at a discount | 12.0 | 12.0027 | panel.csv | ticker=SHY; share of rows with discount < 0, x 100 |
| 135 | SHY | Primary events | 0 | 0 | panel.csv; event_counts.csv | ticker=SHY; event = True |
| 136 | IEF | Mean | 0.025 | 0.0253293 | panel.csv | ticker=IEF; mean of discount x 100, all rows |
| 136 | IEF | Median | 0.029 | 0.0287586 | panel.csv | ticker=IEF; median of discount x 100, all rows |
| 136 | IEF | SD | 0.066 | 0.065623 | panel.csv | ticker=IEF; SD of discount x 100, all rows |
| 136 | IEF | Minimum | -1.08 | -1.08159 | panel.csv | ticker=IEF; minimum of discount x 100, all rows |
| 136 | IEF | Date of minimum | 2020-03-11 |  | panel.csv | ticker=IEF; date of the lowest discount |
| 136 | IEF | Days at a discount | 19.6 | 19.5887 | panel.csv | ticker=IEF; share of rows with discount < 0, x 100 |
| 136 | IEF | Primary events | 4 | 4 | panel.csv; event_counts.csv | ticker=IEF; event = True |
| 137 | TLT | Mean | 0.036 | 0.0361408 | panel.csv | ticker=TLT; mean of discount x 100, all rows |
| 137 | TLT | Median | 0.047 | 0.0470419 | panel.csv | ticker=TLT; median of discount x 100, all rows |
| 137 | TLT | SD | 0.206 | 0.205633 | panel.csv | ticker=TLT; SD of discount x 100, all rows |
| 137 | TLT | Minimum | -4.98 | -4.97652 | panel.csv | ticker=TLT; minimum of discount x 100, all rows |
| 137 | TLT | Date of minimum | 2020-03-11 |  | panel.csv | ticker=TLT; date of the lowest discount |
| 137 | TLT | Days at a discount | 24.7 | 24.7471 | panel.csv | ticker=TLT; share of rows with discount < 0, x 100 |
| 137 | TLT | Primary events | 46 | 46 | panel.csv; event_counts.csv | ticker=TLT; event = True |
| 138 | IGSB | Mean | 0.055 | 0.0551418 | panel.csv | ticker=IGSB; mean of discount x 100, all rows |
| 138 | IGSB | Median | 0.054 | 0.0538434 | panel.csv | ticker=IGSB; median of discount x 100, all rows |
| 138 | IGSB | SD | 0.229 | 0.228906 | panel.csv | ticker=IGSB; SD of discount x 100, all rows |
| 138 | IGSB | Minimum | -6.93 | -6.93323 | panel.csv | ticker=IGSB; minimum of discount x 100, all rows |
| 138 | IGSB | Date of minimum | 2020-03-19 |  | panel.csv | ticker=IGSB; date of the lowest discount |
| 138 | IGSB | Days at a discount | 15.2 | 15.2394 | panel.csv | ticker=IGSB; share of rows with discount < 0, x 100 |
| 138 | IGSB | Primary events | 5 | 5 | panel.csv; event_counts.csv | ticker=IGSB; event = True |
| 139 | LQD | Mean | 0.108 | 0.107643 | panel.csv | ticker=LQD; mean of discount x 100, all rows |
| 139 | LQD | Median | 0.088 | 0.0882999 | panel.csv | ticker=LQD; median of discount x 100, all rows |
| 139 | LQD | SD | 0.285 | 0.28496 | panel.csv | ticker=LQD; SD of discount x 100, all rows |
| 139 | LQD | Minimum | -5.08 | -5.08037 | panel.csv | ticker=LQD; minimum of discount x 100, all rows |
| 139 | LQD | Date of minimum | 2020-03-19 |  | panel.csv | ticker=LQD; date of the lowest discount |
| 139 | LQD | Days at a discount | 21.5 | 21.5105 | panel.csv | ticker=LQD; share of rows with discount < 0, x 100 |
| 139 | LQD | Primary events | 26 | 26 | panel.csv; event_counts.csv | ticker=LQD; event = True |
| 140 | SHYG | Mean | 0.239 | 0.239349 | panel.csv | ticker=SHYG; mean of discount x 100, all rows |
| 140 | SHYG | Median | 0.231 | 0.230722 | panel.csv | ticker=SHYG; median of discount x 100, all rows |
| 140 | SHYG | SD | 0.262 | 0.262369 | panel.csv | ticker=SHYG; SD of discount x 100, all rows |
| 140 | SHYG | Minimum | -1.59 | -1.59125 | panel.csv | ticker=SHYG; minimum of discount x 100, all rows |
| 140 | SHYG | Date of minimum | 2020-03-20 |  | panel.csv | ticker=SHYG; date of the lowest discount |
| 140 | SHYG | Days at a discount | 10.7 | 10.6541 | panel.csv | ticker=SHYG; share of rows with discount < 0, x 100 |
| 140 | SHYG | Primary events | 35 | 35 | panel.csv; event_counts.csv | ticker=SHYG; event = True |
| 141 | HYG | Mean | 0.208 | 0.207527 | panel.csv | ticker=HYG; mean of discount x 100, all rows |
| 141 | HYG | Median | 0.188 | 0.188154 | panel.csv | ticker=HYG; median of discount x 100, all rows |
| 141 | HYG | SD | 0.303 | 0.302788 | panel.csv | ticker=HYG; SD of discount x 100, all rows |
| 141 | HYG | Minimum | -1.28 | -1.27995 | panel.csv | ticker=HYG; minimum of discount x 100, all rows |
| 141 | HYG | Date of minimum | 2020-03-20 |  | panel.csv | ticker=HYG; date of the lowest discount |
| 141 | HYG | Days at a discount | 16.7 | 16.6554 | panel.csv | ticker=HYG; share of rows with discount < 0, x 100 |
| 141 | HYG | Primary events | 58 | 58 | panel.csv; event_counts.csv | ticker=HYG; event = True |
| 142 | SUB | Mean | 0.105 | 0.10471 | panel.csv | ticker=SUB; mean of discount x 100, all rows |
| 142 | SUB | Median | 0.100 | 0.100359 | panel.csv | ticker=SUB; median of discount x 100, all rows |
| 142 | SUB | SD | 0.204 | 0.204443 | panel.csv | ticker=SUB; SD of discount x 100, all rows |
| 142 | SUB | Minimum | -5.90 | -5.9043 | panel.csv | ticker=SUB; minimum of discount x 100, all rows |
| 142 | SUB | Date of minimum | 2020-03-19 |  | panel.csv | ticker=SUB; date of the lowest discount |
| 142 | SUB | Days at a discount | 19.0 | 18.9818 | panel.csv | ticker=SUB; share of rows with discount < 0, x 100 |
| 142 | SUB | Primary events | 6 | 6 | panel.csv; event_counts.csv | ticker=SUB; event = True |
| 143 | MUB | Mean | 0.089 | 0.088977 | panel.csv | ticker=MUB; mean of discount x 100, all rows |
| 143 | MUB | Median | 0.090 | 0.0901119 | panel.csv | ticker=MUB; median of discount x 100, all rows |
| 143 | MUB | SD | 0.228 | 0.227792 | panel.csv | ticker=MUB; SD of discount x 100, all rows |
| 143 | MUB | Minimum | -5.77 | -5.76713 | panel.csv | ticker=MUB; minimum of discount x 100, all rows |
| 143 | MUB | Date of minimum | 2020-03-18 |  | panel.csv | ticker=MUB; date of the lowest discount |
| 143 | MUB | Days at a discount | 24.3 | 24.3425 | panel.csv | ticker=MUB; share of rows with discount < 0, x 100 |
| 143 | MUB | Primary events | 18 | 18 | panel.csv; event_counts.csv | ticker=MUB; event = True |
| 144 | EMB | Mean | 0.284 | 0.283893 | panel.csv | ticker=EMB; mean of discount x 100, all rows |
| 144 | EMB | Median | 0.274 | 0.274204 | panel.csv | ticker=EMB; median of discount x 100, all rows |
| 144 | EMB | SD | 0.417 | 0.417311 | panel.csv | ticker=EMB; SD of discount x 100, all rows |
| 144 | EMB | Minimum | -7.72 | -7.72017 | panel.csv | ticker=EMB; minimum of discount x 100, all rows |
| 144 | EMB | Date of minimum | 2020-03-18 |  | panel.csv | ticker=EMB; date of the lowest discount |
| 144 | EMB | Days at a discount | 11.5 | 11.5307 | panel.csv | ticker=EMB; share of rows with discount < 0, x 100 |
| 144 | EMB | Primary events | 58 | 58 | panel.csv; event_counts.csv | ticker=EMB; event = True |

### Table 3

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 170 | SHY | SD before | 0.013 | 0.013426 | panel.csv | SD of discount x 100, ticker=SHY, 2020-07-01 to 2021-01-08 |
| 170 | SHY | SD after | 0.011 | 0.0106898 | panel.csv | SD of discount x 100, ticker=SHY, 2021-01-11 to 2021-06-30 |
| 170 | SHY | After / before | 0.80 | 0.7962 | panel.csv | ratio of the two unrounded SDs, ticker=SHY |
| 171 | IEF | SD before | 0.055 | 0.0550782 | panel.csv | SD of discount x 100, ticker=IEF, 2020-07-01 to 2021-01-08 |
| 171 | IEF | SD after | 0.017 | 0.016906 | panel.csv | SD of discount x 100, ticker=IEF, 2021-01-11 to 2021-06-30 |
| 171 | IEF | After / before | 0.31 | 0.306945 | panel.csv | ratio of the two unrounded SDs, ticker=IEF |
| 172 | TLT | SD before | 0.183 | 0.182707 | panel.csv | SD of discount x 100, ticker=TLT, 2020-07-01 to 2021-01-08 |
| 172 | TLT | SD after | 0.038 | 0.0380629 | panel.csv | SD of discount x 100, ticker=TLT, 2021-01-11 to 2021-06-30 |
| 172 | TLT | After / before | 0.21 | 0.208327 | panel.csv | ratio of the two unrounded SDs, ticker=TLT |
| 173 | LQD | SD before | 0.191 | 0.190569 | panel.csv | SD of discount x 100, ticker=LQD, 2020-07-01 to 2021-01-08 |
| 173 | LQD | SD after | 0.118 | 0.118275 | panel.csv | SD of discount x 100, ticker=LQD, 2021-01-11 to 2021-06-30 |
| 173 | LQD | After / before | 0.62 | 0.620639 | panel.csv | ratio of the two unrounded SDs, ticker=LQD |
| 174 | IGSB | SD before | 0.054 | 0.0539199 | panel.csv | SD of discount x 100, ticker=IGSB, 2020-07-01 to 2021-01-08 |
| 174 | IGSB | SD after | 0.037 | 0.0370586 | panel.csv | SD of discount x 100, ticker=IGSB, 2021-01-11 to 2021-06-30 |
| 174 | IGSB | After / before | 0.69 | 0.687289 | panel.csv | ratio of the two unrounded SDs, ticker=IGSB |
| 175 | HYG | SD before | 0.291 | 0.291421 | panel.csv | SD of discount x 100, ticker=HYG, 2020-07-01 to 2021-01-08 |
| 175 | HYG | SD after | 0.150 | 0.14971 | panel.csv | SD of discount x 100, ticker=HYG, 2021-01-11 to 2021-06-30 |
| 175 | HYG | After / before | 0.51 | 0.513725 | panel.csv | ratio of the two unrounded SDs, ticker=HYG |
| 176 | SHYG | SD before | 0.232 | 0.231743 | panel.csv | SD of discount x 100, ticker=SHYG, 2020-07-01 to 2021-01-08 |
| 176 | SHYG | SD after | 0.116 | 0.116106 | panel.csv | SD of discount x 100, ticker=SHYG, 2021-01-11 to 2021-06-30 |
| 176 | SHYG | After / before | 0.50 | 0.501011 | panel.csv | ratio of the two unrounded SDs, ticker=SHYG |
| 177 | MUB | SD before | 0.111 | 0.111238 | panel.csv | SD of discount x 100, ticker=MUB, 2020-07-01 to 2021-01-08 |
| 177 | MUB | SD after | 0.090 | 0.0904035 | panel.csv | SD of discount x 100, ticker=MUB, 2021-01-11 to 2021-06-30 |
| 177 | MUB | After / before | 0.81 | 0.812707 | panel.csv | ratio of the two unrounded SDs, ticker=MUB |
| 178 | SUB | SD before | 0.073 | 0.0727757 | panel.csv | SD of discount x 100, ticker=SUB, 2020-07-01 to 2021-01-08 |
| 178 | SUB | SD after | 0.055 | 0.0545511 | panel.csv | SD of discount x 100, ticker=SUB, 2021-01-11 to 2021-06-30 |
| 178 | SUB | After / before | 0.75 | 0.749578 | panel.csv | ratio of the two unrounded SDs, ticker=SUB |
| 179 | EMB | SD before | 0.249 | 0.249458 | panel.csv | SD of discount x 100, ticker=EMB, 2020-07-01 to 2021-01-08 |
| 179 | EMB | SD after | 0.280 | 0.279886 | panel.csv | SD of discount x 100, ticker=EMB, 2021-01-11 to 2021-06-30 |
| 179 | EMB | After / before | 1.12 | 1.12198 | panel.csv | ratio of the two unrounded SDs, ticker=EMB |

### Table 4

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 211 | TLT | NAV slope before | 0.95 | 0.947402 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=TLT, 2018-01-01 to 2019-12-31 |
| 211 | TLT | NAV slope after | -0.32 | -0.323595 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=TLT, 2021-02-01 to 2023-12-31 |
| 211 | TLT | Correlation before | 0.22 | 0.215228 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=TLT, 2018-01-01 to 2019-12-31 |
| 211 | TLT | Correlation after | -0.02 | -0.0164968 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=TLT, 2021-02-01 to 2023-12-31 |
| 212 | IEF | NAV slope before | 1.07 | 1.07472 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=IEF, 2018-01-01 to 2019-12-31 |
| 212 | IEF | NAV slope after | unstable | 1.61525 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=IEF, 2021-02-01 to 2023-12-31 |
| 212 | IEF | Correlation before | 0.24 | 0.235315 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=IEF, 2018-01-01 to 2019-12-31 |
| 212 | IEF | Correlation after | 0.07 | 0.0742038 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=IEF, 2021-02-01 to 2023-12-31 |
| 213 | SHY | NAV slope before | 0.62 | 0.618102 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=SHY, 2018-01-01 to 2019-12-31 |
| 213 | SHY | NAV slope after | 0.28 | 0.279069 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=SHY, 2021-02-01 to 2023-12-31 |
| 213 | SHY | Correlation before | 0.18 | 0.181552 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=SHY, 2018-01-01 to 2019-12-31 |
| 213 | SHY | Correlation after | 0.04 | 0.0406994 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=SHY, 2021-02-01 to 2023-12-31 |
| 214 | LQD | NAV slope before | 0.58 | 0.576503 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=LQD, 2018-01-01 to 2019-12-31 |
| 214 | LQD | NAV slope after | 0.62 | 0.622251 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=LQD, 2021-02-01 to 2023-12-31 |
| 214 | LQD | Correlation before | 0.29 | 0.287725 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=LQD, 2018-01-01 to 2019-12-31 |
| 214 | LQD | Correlation after | 0.18 | 0.182259 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=LQD, 2021-02-01 to 2023-12-31 |
| 215 | HYG | NAV slope before | 0.49 | 0.488214 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=HYG, 2018-01-01 to 2019-12-31 |
| 215 | HYG | NAV slope after | 0.54 | 0.544221 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=HYG, 2021-02-01 to 2023-12-31 |
| 215 | HYG | Correlation before | 0.48 | 0.479739 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=HYG, 2018-01-01 to 2019-12-31 |
| 215 | HYG | Correlation after | 0.38 | 0.378818 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=HYG, 2021-02-01 to 2023-12-31 |
| 216 | MUB | NAV slope before | 0.24 | 0.241762 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=MUB, 2018-01-01 to 2019-12-31 |
| 216 | MUB | NAV slope after | 0.48 | 0.484437 | panel.csv; docs/data_checks.md s.1 Evidence 3 | slope of next-day NAV log return on log_gap, ticker=MUB, 2021-02-01 to 2023-12-31 |
| 216 | MUB | Correlation before | 0.28 | 0.284249 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=MUB, 2018-01-01 to 2019-12-31 |
| 216 | MUB | Correlation after | 0.37 | 0.371976 | panel.csv; docs/data_checks.md s.1 Evidence 3 | correlation of next-day NAV log return on log_gap, ticker=MUB, 2021-02-01 to 2023-12-31 |

### Table 5

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 309 | Treasury | Funds | IEF, SHY, TLT | IEF,SHY,TLT | validation_regressions.csv | level=category, group=Treasury; funds |
| 309 | Treasury | Slope | 0.951 | 0.950531 | validation_regressions.csv | level=category, group=Treasury; b_rN_on_rP |
| 309 | Treasury | SE | 0.013 | 0.0133401 | validation_regressions.csv | level=category, group=Treasury; se |
| 309 | Treasury | 95% CI | [0.924, 0.977] | 0.9243840406364822, 0.9766772787018941 | validation_regressions.csv | level=category, group=Treasury; ci_low, ci_high |
| 309 | Treasury | Shim-Todorov | 0.941 | 0.941 | validation_regressions.csv; spec.md s.11A | level=category, group=Treasury; shim_todorov_b |
| 310 | Investment grade | Funds | IGSB, LQD | IGSB,LQD | validation_regressions.csv | level=category, group=Investment grade; funds |
| 310 | Investment grade | Slope | 0.887 | 0.886672 | validation_regressions.csv | level=category, group=Investment grade; b_rN_on_rP |
| 310 | Investment grade | SE | 0.023 | 0.022849 | validation_regressions.csv | level=category, group=Investment grade; se |
| 310 | Investment grade | 95% CI | [0.842, 0.931] | 0.8418880693509946, 0.9314561858326319 | validation_regressions.csv | level=category, group=Investment grade; ci_low, ci_high |
| 310 | Investment grade | Shim-Todorov | 0.897 / 0.783 | 0.897, 0.783 | Shim and Todorov (2021), Table 3(a) | Inv. Grade and Short Term columns |
| 311 | High yield | Funds | HYG, SHYG | HYG,SHYG | validation_regressions.csv | level=category, group=High yield; funds |
| 311 | High yield | Slope | 0.459 | 0.458716 | validation_regressions.csv | level=category, group=High yield; b_rN_on_rP |
| 311 | High yield | SE | 0.042 | 0.0418993 | validation_regressions.csv | level=category, group=High yield; se |
| 311 | High yield | 95% CI | [0.377, 0.541] | 0.3765930772103466, 0.5408381505288007 | validation_regressions.csv | level=category, group=High yield; ci_low, ci_high |
| 311 | High yield | Shim-Todorov | 0.545 | 0.545 | validation_regressions.csv; spec.md s.11A | level=category, group=High yield; shim_todorov_b |
| 312 | Muni | Funds | MUB, SUB | MUB,SUB | validation_regressions.csv | level=category, group=Muni; funds |
| 312 | Muni | Slope | 0.485 | 0.484846 | validation_regressions.csv | level=category, group=Muni; b_rN_on_rP |
| 312 | Muni | SE | 0.041 | 0.0410007 | validation_regressions.csv | level=category, group=Muni; se |
| 312 | Muni | 95% CI | [0.404, 0.565] | 0.40448448198146836, 0.5652071706579305 | validation_regressions.csv | level=category, group=Muni; ci_low, ci_high |
| 312 | Muni | Shim-Todorov | n/r | blank | validation_regressions.csv; spec.md s.11A | level=category, group=Muni; shim_todorov_b (outside their sample) |
| 313 | Emerging markets | Funds | EMB | EMB | validation_regressions.csv | level=category, group=Emerging markets; funds |
| 313 | Emerging markets | Slope | 0.606 | 0.605874 | validation_regressions.csv | level=category, group=Emerging markets; b_rN_on_rP |
| 313 | Emerging markets | SE | 0.026 | 0.0259519 | validation_regressions.csv | level=category, group=Emerging markets; se |
| 313 | Emerging markets | 95% CI | [0.555, 0.657] | 0.5550082966454677, 0.6567396025560572 | validation_regressions.csv | level=category, group=Emerging markets; ci_low, ci_high |
| 313 | Emerging markets | Shim-Todorov | n/r | blank | validation_regressions.csv; spec.md s.11A | level=category, group=Emerging markets; shim_todorov_b (outside their sample) |

### Table 6

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 346 | All narrowed | Events (weeks) | 192 (126) | 192, 126 | price_share_robust.csv | predictor=all, level=all narrowed events; n_events, n_weeks |
| 346 | All narrowed | Median [CI] | 0.79 [0.43, 1.07] | 0.792627 [0.426652, 1.07318] | price_share_robust.csv | predictor=all, level=all narrowed events; median_share, _ci_low, _ci_high |
| 346 | All narrowed | Aggregate [CI] | 0.47 [-0.07, 0.92] | 0.469213 [-0.066689, 0.924941] | price_share_robust.csv | predictor=all, level=all narrowed events; agg_share, _ci_low, _ci_high |
| 346 | All narrowed | Mean | -0.48 | -0.480521 | price_share_robust.csv | predictor=all, level=all narrowed events; mean_share |
| 346 | All narrowed | Price (bp) | 31.3 | 31.2828 | price_share_robust.csv | predictor=all, level=all narrowed events; mean_RP_bp |
| 346 | All narrowed | NAV (bp) | 35.4 | 35.3747 | price_share_robust.csv | predictor=all, level=all narrowed events; mean_negRN_bp |
| 346 | All narrowed | dagger = under 10 weeks | False | 126 | price_share_robust.csv | predictor=all, level=all narrowed events; n_weeks |
| 348 | Calm | Events (weeks) | 128 (91) | 128, 91 | price_share_robust.csv | predictor=conditions, level=calm; n_events, n_weeks |
| 348 | Calm | Median [CI] | 0.99 [0.71, 1.37] | 0.993621 [0.707518, 1.37089] | price_share_robust.csv | predictor=conditions, level=calm; median_share, _ci_low, _ci_high |
| 348 | Calm | Aggregate [CI] | 0.81 [0.46, 1.14] | 0.810062 [0.455568, 1.1366] | price_share_robust.csv | predictor=conditions, level=calm; agg_share, _ci_low, _ci_high |
| 348 | Calm | Mean | 0.34 | 0.341912 | price_share_robust.csv | predictor=conditions, level=calm; mean_share |
| 348 | Calm | Price (bp) | 49.0 | 49.0015 | price_share_robust.csv | predictor=conditions, level=calm; mean_RP_bp |
| 348 | Calm | NAV (bp) | 11.5 | 11.4777 | price_share_robust.csv | predictor=conditions, level=calm; mean_negRN_bp |
| 348 | Calm | dagger = under 10 weeks | False | 91 | price_share_robust.csv | predictor=conditions, level=calm; n_weeks |
| 349 | 2020 credit stress | Events (weeks) | 16 (7) | 16, 7 | price_share_robust.csv | predictor=conditions, level=credit stress; n_events, n_weeks |
| 349 | 2020 credit stress | Median [CI] | 1.17 [-9.48, 2.95] | 1.16539 [-9.48242, 2.95293] | price_share_robust.csv | predictor=conditions, level=credit stress; median_share, _ci_low, _ci_high |
| 349 | 2020 credit stress | Aggregate [CI] | 0.63 [-8.29, 2.08] | 0.6266 [-8.28585, 2.07761] | price_share_robust.csv | predictor=conditions, level=credit stress; agg_share, _ci_low, _ci_high |
| 349 | 2020 credit stress | Mean | -3.42 | -3.41577 | price_share_robust.csv | predictor=conditions, level=credit stress; mean_share |
| 349 | 2020 credit stress | Price (bp) | 79.8 | 79.7835 | price_share_robust.csv | predictor=conditions, level=credit stress; mean_RP_bp |
| 349 | 2020 credit stress | NAV (bp) | 47.6 | 47.5971 | price_share_robust.csv | predictor=conditions, level=credit stress; mean_negRN_bp |
| 349 | 2020 credit stress | dagger = under 10 weeks | True | 7 | price_share_robust.csv | predictor=conditions, level=credit stress; n_weeks |
| 350 | 2022 rate stress | Events (weeks) | 48 (28) | 48, 28 | price_share_robust.csv | predictor=conditions, level=rate stress; n_events, n_weeks |
| 350 | 2022 rate stress | Median [CI] | -0.67 [-1.45, 0.67] | -0.66989 [-1.45175, 0.665886] | price_share_robust.csv | predictor=conditions, level=rate stress; median_share, _ci_low, _ci_high |
| 350 | 2022 rate stress | Aggregate [CI] | -0.51 [-1.49, 0.42] | -0.510622 [-1.49454, 0.424294] | price_share_robust.csv | predictor=conditions, level=rate stress; agg_share, _ci_low, _ci_high |
| 350 | 2022 rate stress | Mean | -1.70 | -1.69526 | price_share_robust.csv | predictor=conditions, level=rate stress; mean_share |
| 350 | 2022 rate stress | Price (bp) | -32.1 | -32.134 | price_share_robust.csv | predictor=conditions, level=rate stress; mean_RP_bp |
| 350 | 2022 rate stress | NAV (bp) | 95.0 | 95.0259 | price_share_robust.csv | predictor=conditions, level=rate stress; mean_negRN_bp |
| 350 | 2022 rate stress | dagger = under 10 weeks | False | 28 | price_share_robust.csv | predictor=conditions, level=rate stress; n_weeks |
| 352 | Sudden | Events (weeks) | 140 (97) | 140, 97 | price_share_robust.csv | predictor=formation, level=sudden; n_events, n_weeks |
| 352 | Sudden | Median [CI] | 0.82 [0.43, 1.11] | 0.818581 [0.426652, 1.10601] | price_share_robust.csv | predictor=formation, level=sudden; median_share, _ci_low, _ci_high |
| 352 | Sudden | Aggregate [CI] | 0.55 [-0.04, 1.04] | 0.545205 [-0.0403495, 1.04285] | price_share_robust.csv | predictor=formation, level=sudden; agg_share, _ci_low, _ci_high |
| 352 | Sudden | Mean | -0.23 | -0.226027 | price_share_robust.csv | predictor=formation, level=sudden; mean_share |
| 352 | Sudden | Price (bp) | 36.4 | 36.3694 | price_share_robust.csv | predictor=formation, level=sudden; mean_RP_bp |
| 352 | Sudden | NAV (bp) | 30.3 | 30.3186 | price_share_robust.csv | predictor=formation, level=sudden; mean_negRN_bp |
| 352 | Sudden | dagger = under 10 weeks | False | 97 | price_share_robust.csv | predictor=formation, level=sudden; n_weeks |
| 353 | Slow buildup | Events (weeks) | 52 (43) | 52, 43 | price_share_robust.csv | predictor=formation, level=slow buildup; n_events, n_weeks |
| 353 | Slow buildup | Median [CI] | 0.55 [-1.34, 1.26] | 0.545097 [-1.33889, 1.26102] | price_share_robust.csv | predictor=formation, level=slow buildup; median_share, _ci_low, _ci_high |
| 353 | Slow buildup | Aggregate [CI] | 0.26 [-0.93, 1.02] | 0.264198 [-0.934145, 1.01636] | price_share_robust.csv | predictor=formation, level=slow buildup; agg_share, _ci_low, _ci_high |
| 353 | Slow buildup | Mean | -1.17 | -1.16569 | price_share_robust.csv | predictor=formation, level=slow buildup; mean_share |
| 353 | Slow buildup | Price (bp) | 17.6 | 17.588 | price_share_robust.csv | predictor=formation, level=slow buildup; mean_RP_bp |
| 353 | Slow buildup | NAV (bp) | 49.0 | 48.9871 | price_share_robust.csv | predictor=formation, level=slow buildup; mean_negRN_bp |
| 353 | Slow buildup | dagger = under 10 weeks | False | 43 | price_share_robust.csv | predictor=formation, level=slow buildup; n_weeks |
| 355 | Excluded Treasury | Events (weeks) | 42 (40) | 42, 40 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; n_events, n_weeks |
| 355 | Excluded Treasury | Median [CI] | 0.99 [-0.79, 3.38] | 0.988901 [-0.786774, 3.38328] | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; median_share, _ci_low, _ci_high |
| 355 | Excluded Treasury | Aggregate [CI] | 0.79 [-0.72, 2.21] | 0.786094 [-0.720691, 2.21005] | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; agg_share, _ci_low, _ci_high |
| 355 | Excluded Treasury | Mean | 1.07 | 1.06712 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; mean_share |
| 355 | Excluded Treasury | Price (bp) | 31.8 | 31.7527 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; mean_RP_bp |
| 355 | Excluded Treasury | NAV (bp) | 8.6 | 8.63979 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; mean_negRN_bp |
| 355 | Excluded Treasury | dagger = under 10 weeks | False | 40 | price_share_robust.csv | predictor=treasury_timing_affected, level=flagged, excluded from price-share summaries; n_weeks |

### Table 7

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 392 | Treasury | Events (weeks) | 4 (4) | 4, 4 | price_share_robust.csv | predictor=category, level=Treasury; n_events, n_weeks |
| 392 | Treasury | Median [CI] | 1.57 [-7.49, 3.68] | 1.57238 [-7.49478, 3.67959] | price_share_robust.csv | predictor=category, level=Treasury; median_share, _ci_low, _ci_high |
| 392 | Treasury | Aggregate [CI] | 0.10 [-4.87, 3.61] | 0.101582 [-4.87086, 3.60733] | price_share_robust.csv | predictor=category, level=Treasury; agg_share, _ci_low, _ci_high |
| 392 | Treasury | Mean | -0.17 | -0.167609 | price_share_robust.csv | predictor=category, level=Treasury; mean_share |
| 392 | Treasury | Price (bp) | 4.6 | 4.60401 | price_share_robust.csv | predictor=category, level=Treasury; mean_RP_bp |
| 392 | Treasury | NAV (bp) | 40.7 | 40.7051 | price_share_robust.csv | predictor=category, level=Treasury; mean_negRN_bp |
| 392 | Treasury | dagger = under 10 weeks | True | 4 | price_share_robust.csv | predictor=category, level=Treasury; n_weeks |
| 393 | Investment grade | Events (weeks) | 29 (28) | 29, 28 | price_share_robust.csv | predictor=category, level=Investment grade; n_events, n_weeks |
| 393 | Investment grade | Median [CI] | 0.39 [-3.14, 1.65] | 0.389961 [-3.13652, 1.65369] | price_share_robust.csv | predictor=category, level=Investment grade; median_share, _ci_low, _ci_high |
| 393 | Investment grade | Aggregate [CI] | -0.39 [-3.05, 1.39] | -0.392165 [-3.04575, 1.38848] | price_share_robust.csv | predictor=category, level=Investment grade; agg_share, _ci_low, _ci_high |
| 393 | Investment grade | Mean | -1.68 | -1.67952 | price_share_robust.csv | predictor=category, level=Investment grade; mean_share |
| 393 | Investment grade | Price (bp) | -16.5 | -16.45 | price_share_robust.csv | predictor=category, level=Investment grade; mean_RP_bp |
| 393 | Investment grade | NAV (bp) | 58.4 | 58.401 | price_share_robust.csv | predictor=category, level=Investment grade; mean_negRN_bp |
| 393 | Investment grade | dagger = under 10 weeks | False | 28 | price_share_robust.csv | predictor=category, level=Investment grade; n_weeks |
| 394 | High yield | Events (weeks) | 85 (65) | 85, 65 | price_share_robust.csv | predictor=category, level=High yield; n_events, n_weeks |
| 394 | High yield | Median [CI] | 0.80 [0.31, 1.19] | 0.801387 [0.313787, 1.195] | price_share_robust.csv | predictor=category, level=High yield; median_share, _ci_low, _ci_high |
| 394 | High yield | Aggregate [CI] | 0.67 [-0.16, 1.28] | 0.668199 [-0.162382, 1.28318] | price_share_robust.csv | predictor=category, level=High yield; agg_share, _ci_low, _ci_high |
| 394 | High yield | Mean | -0.42 | -0.42116 | price_share_robust.csv | predictor=category, level=High yield; mean_share |
| 394 | High yield | Price (bp) | 49.9 | 49.9042 | price_share_robust.csv | predictor=category, level=High yield; mean_RP_bp |
| 394 | High yield | NAV (bp) | 24.8 | 24.7517 | price_share_robust.csv | predictor=category, level=High yield; mean_negRN_bp |
| 394 | High yield | dagger = under 10 weeks | False | 65 | price_share_robust.csv | predictor=category, level=High yield; n_weeks |
| 395 | Muni | Events (weeks) | 19 (19) | 19, 19 | price_share_robust.csv | predictor=category, level=Muni; n_events, n_weeks |
| 395 | Muni | Median [CI] | 0.88 [0.13, 1.50] | 0.881389 [0.127686, 1.50386] | price_share_robust.csv | predictor=category, level=Muni; median_share, _ci_low, _ci_high |
| 395 | Muni | Aggregate [CI] | 0.33 [-1.05, 1.33] | 0.328597 [-1.0512, 1.32735] | price_share_robust.csv | predictor=category, level=Muni; agg_share, _ci_low, _ci_high |
| 395 | Muni | Mean | 0.04 | 0.0427262 | price_share_robust.csv | predictor=category, level=Muni; mean_share |
| 395 | Muni | Price (bp) | 13.2 | 13.2302 | price_share_robust.csv | predictor=category, level=Muni; mean_RP_bp |
| 395 | Muni | NAV (bp) | 27.0 | 27.0332 | price_share_robust.csv | predictor=category, level=Muni; mean_negRN_bp |
| 395 | Muni | dagger = under 10 weeks | False | 19 | price_share_robust.csv | predictor=category, level=Muni; n_weeks |
| 396 | Emerging markets | Events (weeks) | 55 (55) | 55, 55 | price_share_robust.csv | predictor=category, level=Emerging markets; n_events, n_weeks |
| 396 | Emerging markets | Median [CI] | 0.94 [0.12, 1.20] | 0.938697 [0.116887, 1.19942] | price_share_robust.csv | predictor=category, level=Emerging markets; median_share, _ci_low, _ci_high |
| 396 | Emerging markets | Aggregate [CI] | 0.46 [0.01, 0.87] | 0.459617 [0.0085696, 0.870317] | price_share_robust.csv | predictor=category, level=Emerging markets; agg_share, _ci_low, _ci_high |
| 396 | Emerging markets | Mean | -0.14 | -0.143575 | price_share_robust.csv | predictor=category, level=Emerging markets; mean_share |
| 396 | Emerging markets | Price (bp) | 35.8 | 35.8489 | price_share_robust.csv | predictor=category, level=Emerging markets; mean_RP_bp |
| 396 | Emerging markets | NAV (bp) | 42.1 | 42.1447 | price_share_robust.csv | predictor=category, level=Emerging markets; mean_negRN_bp |
| 396 | Emerging markets | dagger = under 10 weeks | False | 55 | price_share_robust.csv | predictor=category, level=Emerging markets; n_weeks |
| 398 | 25-50bp | Events (weeks) | 154 (116) | 154, 116 | price_share_robust.csv | predictor=size, level=25-50bp; n_events, n_weeks |
| 398 | 25-50bp | Median [CI] | 0.81 [0.43, 1.12] | 0.810929 [0.426652, 1.12131] | price_share_robust.csv | predictor=size, level=25-50bp; median_share, _ci_low, _ci_high |
| 398 | 25-50bp | Aggregate [CI] | 0.48 [-0.02, 0.91] | 0.478123 [-0.0209055, 0.909397] | price_share_robust.csv | predictor=size, level=25-50bp; agg_share, _ci_low, _ci_high |
| 398 | 25-50bp | Mean | -0.33 | -0.328013 | price_share_robust.csv | predictor=size, level=25-50bp; mean_share |
| 398 | 25-50bp | Price (bp) | 26.4 | 26.4164 | price_share_robust.csv | predictor=size, level=25-50bp; mean_RP_bp |
| 398 | 25-50bp | NAV (bp) | 28.8 | 28.8209 | price_share_robust.csv | predictor=size, level=25-50bp; mean_negRN_bp |
| 398 | 25-50bp | dagger = under 10 weeks | False | 116 | price_share_robust.csv | predictor=size, level=25-50bp; n_weeks |
| 399 | 50-100bp | Events (weeks) | 34 (27) | 34, 27 | price_share_robust.csv | predictor=size, level=50-100bp; n_events, n_weeks |
| 399 | 50-100bp | Median [CI] | 0.63 [0.12, 1.07] | 0.629999 [0.116887, 1.06975] | price_share_robust.csv | predictor=size, level=50-100bp; median_share, _ci_low, _ci_high |
| 399 | 50-100bp | Aggregate [CI] | 0.26 [-0.79, 0.93] | 0.260733 [-0.78563, 0.927765] | price_share_robust.csv | predictor=size, level=50-100bp; agg_share, _ci_low, _ci_high |
| 399 | 50-100bp | Mean | -1.10 | -1.09934 | price_share_robust.csv | predictor=size, level=50-100bp; mean_share |
| 399 | 50-100bp | Price (bp) | 26.3 | 26.3027 | price_share_robust.csv | predictor=size, level=50-100bp; mean_RP_bp |
| 399 | 50-100bp | NAV (bp) | 74.6 | 74.561 | price_share_robust.csv | predictor=size, level=50-100bp; mean_negRN_bp |
| 399 | 50-100bp | dagger = under 10 weeks | False | 27 | price_share_robust.csv | predictor=size, level=50-100bp; n_weeks |
| 400 | Over 100bp | Events (weeks) | 4 (3) | 4, 3 | price_share_robust.csv | predictor=size, level=>100bp; n_events, n_weeks |
| 400 | Over 100bp | Median [CI] | 1.08 [-9.48, 2.62] | 1.0806 [-9.48242, 2.62299] | price_share_robust.csv | predictor=size, level=>100bp; median_share, _ci_low, _ci_high |
| 400 | Over 100bp | Aggregate [CI] | 1.21 [-9.48, 2.64] | 1.21054 [-9.48242, 2.64415] | price_share_robust.csv | predictor=size, level=>100bp; agg_share, _ci_low, _ci_high |
| 400 | Over 100bp | Mean | -1.09 | -1.09208 | price_share_robust.csv | predictor=size, level=>100bp; mean_share |
| 400 | Over 100bp | Price (bp) | 261.0 | 260.966 | price_share_robust.csv | predictor=size, level=>100bp; mean_RP_bp |
| 400 | Over 100bp | NAV (bp) | -45.4 | -45.3876 | price_share_robust.csv | predictor=size, level=>100bp; mean_negRN_bp |
| 400 | Over 100bp | dagger = under 10 weeks | True | 3 | price_share_robust.csv | predictor=size, level=>100bp; n_weeks |

### Table 8

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 423 | Treasury, before 2021-01-11 | h=1 | -0.08 |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 423 | Treasury, before 2021-01-11 | h=5 | 0.09 |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 424 | Treasury, before 2021-01-11 | h=1 SEs | (0.52) [0.48] |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 424 | Treasury, before 2021-01-11 | h=5 SEs | (1.00) [0.95] |  | alldays_regressions.csv | category=Treasury, period=before 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 425 | Treasury, from 2021-01-11 | h=1 | 1.61 |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 425 | Treasury, from 2021-01-11 | h=5 | 1.90 |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 426 | Treasury, from 2021-01-11 | h=1 SEs | (0.78) [0.72] |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=1; implied_price_share / share_se, share_se_nw |
| 426 | Treasury, from 2021-01-11 | h=5 SEs | (2.26) [2.10] |  | alldays_regressions.csv | category=Treasury, period=from 2021-01-11, h=5; implied_price_share / share_se, share_se_nw |
| 427 | Investment grade | h=1 | -0.27 |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 427 | Investment grade | h=5 | 0.07 |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 428 | Investment grade | h=1 SEs | (0.68) [0.54] |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 428 | Investment grade | h=5 SEs | (0.77) [0.57] |  | alldays_regressions.csv | category=Investment grade, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 429 | High yield | h=1 | 0.15 |  | alldays_regressions.csv | category=High yield, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 429 | High yield | h=5 | 0.20 |  | alldays_regressions.csv | category=High yield, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 430 | High yield | h=1 SEs | (0.16) [0.12] |  | alldays_regressions.csv | category=High yield, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 430 | High yield | h=5 SEs | (0.17) [0.13] |  | alldays_regressions.csv | category=High yield, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 431 | Muni | h=1 | 0.14 |  | alldays_regressions.csv | category=Muni, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 431 | Muni | h=5 | 0.88 |  | alldays_regressions.csv | category=Muni, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 432 | Muni | h=1 SEs | (0.40) [0.31] |  | alldays_regressions.csv | category=Muni, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 432 | Muni | h=5 SEs | (0.56) [0.41] |  | alldays_regressions.csv | category=Muni, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 433 | Emerging markets | h=1 | -0.09 |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 433 | Emerging markets | h=5 | -0.09 |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=5; implied_price_share / share_se, share_se_nw |
| 434 | Emerging markets | h=1 SEs | (0.29) [0.29] |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=1; implied_price_share / share_se, share_se_nw |
| 434 | Emerging markets | h=5 SEs | (0.66) [0.66] |  | alldays_regressions.csv | category=Emerging markets, period=full sample, h=5; implied_price_share / share_se, share_se_nw |

### Table 9

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 460 | Baseline (5 days) | Sudden (p) | 0.43 (0.607) | 0.42787, p=0.606832 | robustness_regressions.csv | check=baseline, term=formation[sudden]; estimate, p_value |
| 460 | Baseline (5 days) | Credit stress (p) | -5.20 (0.315) | -5.20361, p=0.315225 | robustness_regressions.csv | check=baseline, term=conditions[credit stress]; estimate, p_value |
| 460 | Baseline (5 days) | Rate stress (p) | -1.93 (0.013) | -1.92732, p=0.0128032 | robustness_regressions.csv | check=baseline, term=conditions[rate stress]; estimate, p_value |
| 460 | Baseline (5 days) | Mean / median share | -0.48 / 0.79 | -0.480521 / 0.792627 | robustness_group_means.csv | check=baseline, predictor=all; mean_price_share, median_price_share |
| 461 | R1: bottom-5% threshold | Sudden (p) | -0.30 (0.593) | -0.304407, p=0.59338 | robustness_regressions.csv | check=R1 q5 threshold, term=formation[sudden]; estimate, p_value |
| 461 | R1: bottom-5% threshold | Credit stress (p) | -0.03 (0.982) | -0.0310512, p=0.981532 | robustness_regressions.csv | check=R1 q5 threshold, term=conditions[credit stress]; estimate, p_value |
| 461 | R1: bottom-5% threshold | Rate stress (p) | -2.00 (0.063) | -1.99933, p=0.0634244 | robustness_regressions.csv | check=R1 q5 threshold, term=conditions[rate stress]; estimate, p_value |
| 461 | R1: bottom-5% threshold | Mean / median share | 0.13 / 0.87 | 0.126893 / 0.87056 | robustness_group_means.csv | check=R1 q5 threshold, predictor=all; mean_price_share, median_price_share |
| 462 | R2: 3-day horizon | Sudden (p) | -0.26 (0.489) | -0.264168, p=0.489487 | robustness_regressions.csv | check=R2 h=3, term=formation[sudden]; estimate, p_value |
| 462 | R2: 3-day horizon | Credit stress (p) | 0.21 (0.834) | 0.207341, p=0.833739 | robustness_regressions.csv | check=R2 h=3, term=conditions[credit stress]; estimate, p_value |
| 462 | R2: 3-day horizon | Rate stress (p) | -0.60 (0.129) | -0.599944, p=0.129126 | robustness_regressions.csv | check=R2 h=3, term=conditions[rate stress]; estimate, p_value |
| 462 | R2: 3-day horizon | Mean / median share | 0.43 / 0.80 | 0.433154 / 0.79964 | robustness_group_means.csv | check=R2 h=3, predictor=all; mean_price_share, median_price_share |
| 463 | R3: excluding Mar-Apr 2020 | Sudden (p) | 1.50 (0.030) | 1.50198, p=0.0297528 | robustness_regressions.csv | check=R3 excluding Mar-Apr 2020, term=formation[sudden]; estimate, p_value |
| 463 | R3: excluding Mar-Apr 2020 | Credit stress (p) | not identified | nan, p=nan | robustness_regressions.csv | check=R3 excluding Mar-Apr 2020, term=conditions[credit stress]; estimate, p_value |
| 463 | R3: excluding Mar-Apr 2020 | Rate stress (p) | -1.81 (0.016) | -1.81254, p=0.016252 | robustness_regressions.csv | check=R3 excluding Mar-Apr 2020, term=conditions[rate stress]; estimate, p_value |
| 463 | R3: excluding Mar-Apr 2020 | Mean / median share | -0.21 / 0.76 | -0.21368 / 0.760825 | robustness_group_means.csv | check=R3 excluding Mar-Apr 2020, predictor=all; mean_price_share, median_price_share |
| 464 | R4: credit split at Mar 23 | Sudden (p) | 0.80 (0.262) | 0.798338, p=0.262359 | robustness_regressions.csv | check=R4 credit stress split at 2020-03-23, term=formation[sudden]; estimate, p_value |
| 464 | R4: credit split at Mar 23 | Credit stress (p) | see note |  | robustness_regressions.csv | check=R4 credit stress split at 2020-03-23, term=conditions[credit stress]; estimate, p_value |
| 464 | R4: credit split at Mar 23 | Rate stress (p) | -1.83 (0.017) | -1.83006, p=0.0173949 | robustness_regressions.csv | check=R4 credit stress split at 2020-03-23, term=conditions_split[rate stress]; estimate, p_value |
| 464 | R4: credit split at Mar 23 | Mean / median share | -0.48 / 0.79 | -0.480521 / 0.792627 | robustness_group_means.csv | check=R4 credit stress split at 2020-03-23, predictor=all; mean_price_share, median_price_share |

### Table 10

| Line | Row | Column | Printed | Raw | File | Row and column in file |
|---|---|---|---|---|---|---|
| 562 | 3 days, Credit stress minus calm | Estimate | 0.73 | 0.734175 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus calm; estimate |
| 562 | 3 days, Credit stress minus calm | p (DK) | 0.081 | 0.0808457 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus calm; p_value |
| 562 | 3 days, Credit stress minus calm | p (NW) | 0.025 | 0.0246673 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus calm; p_value_nw |
| 563 | 3 days, Rate stress minus calm | Estimate | -0.54 | -0.543083 | alldays_interactions.csv | category=Muni, h=3, term=rate stress minus calm; estimate |
| 563 | 3 days, Rate stress minus calm | p (DK) | 0.141 | 0.140826 | alldays_interactions.csv | category=Muni, h=3, term=rate stress minus calm; p_value |
| 563 | 3 days, Rate stress minus calm | p (NW) | 0.114 | 0.114374 | alldays_interactions.csv | category=Muni, h=3, term=rate stress minus calm; p_value_nw |
| 564 | 3 days, Credit minus rate stress | Estimate | 1.28 | 1.27726 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus rate stress; estimate |
| 564 | 3 days, Credit minus rate stress | p (DK) | 0.016 | 0.0163024 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus rate stress; p_value |
| 564 | 3 days, Credit minus rate stress | p (NW) | 0.004 | 0.00419056 | alldays_interactions.csv | category=Muni, h=3, term=credit stress minus rate stress; p_value_nw |
| 565 | 5 days, Credit stress minus calm | Estimate | 1.40 | 1.39507 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus calm; estimate |
| 565 | 5 days, Credit stress minus calm | p (DK) | <0.001 | 5.26264e-05 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus calm; p_value |
| 565 | 5 days, Credit stress minus calm | p (NW) | <0.001 | 2.39515e-07 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus calm; p_value_nw |
| 566 | 5 days, Rate stress minus calm | Estimate | -0.97 | -0.969624 | alldays_interactions.csv | category=Muni, h=5, term=rate stress minus calm; estimate |
| 566 | 5 days, Rate stress minus calm | p (DK) | 0.040 | 0.0399291 | alldays_interactions.csv | category=Muni, h=5, term=rate stress minus calm; p_value |
| 566 | 5 days, Rate stress minus calm | p (NW) | 0.026 | 0.0263522 | alldays_interactions.csv | category=Muni, h=5, term=rate stress minus calm; p_value_nw |
| 567 | 5 days, Credit minus rate stress | Estimate | 2.36 | 2.36469 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus rate stress; estimate |
| 567 | 5 days, Credit minus rate stress | p (DK) | <0.001 | 1.26228e-05 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus rate stress; p_value |
| 567 | 5 days, Credit minus rate stress | p (NW) | <0.001 | 6.06095e-07 | alldays_interactions.csv | category=Muni, h=5, term=credit stress minus rate stress; p_value_nw |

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
| 68 | `Before January 2021` | 2021-01-11 | docs/data_checks.md | text: '2021-01-11' |
| 68 | `in 2018--2019 the next day's NAV` |  | docs/data_checks.md | s.1 Evidence 3 |
| 68 | `bonds at 3pm, an hour before the 4pm ETF close, until early 2021` | 3pm | docs/data_checks.md | text: '3pm' |
| 68 | `the 44 events that fall under this concern` | 44 | event_outcomes.csv | same |
| 70 | `evidence on 2022` |  | analysis.py | RATE |
| 70 | `2022--2023 tightening cycle` |  | karmaziene2026 abstract | external |
| 80 | `discounts to NAV in March 2020` |  | aramonte2020 | external |
| 80 | `in March 2020` |  | aramonte2020 (external) |  |
| 82 | `2022--2023 tightening cycle` |  | karmaziene2026 abstract | external |
| 82 | `in March 2020` |  | aramonte2020 (external) |  |
| 82 | `for four months` |  | dannhauser2022 abstract | external |
| 88 | `ten iShares bond ETFs` | 10 | panel.csv | distinct tickers |
| 88 | `Every asset class except emerging markets contains at least two funds` | {'Emerging markets': 1, 'High yield': 2, 'Investment grade': 2, 'Muni': 2, 'Treasury': 3} | panel.csv | distinct tickers by category |
| 88 | `rest on EMB alone` |  | panel.csv | same |
| 90 | `two each for SHYG and SUB, in March and April 2016` | 4 | data/corrections/dividend_supplements.csv | four rows |
| 92 | `January 2, 2015 to November 18, 2026` | 2015-01-02, 2026-11-18 | panel.csv | min, max of date |
| 92 | `2,966 trading days` | 2966 | panel.csv | rows per ticker (all ten equal) |
| 92 | `29,660 fund-days` | 29660 | panel.csv | row count |
| 92 | `LQD's discount on March 19, 2020 is $-5.08\%$` |  | panel.csv | ticker=LQD, date=2020-03-19; discount |
| 94 | `from 0.022\% for SHY to 0.284\% for EMB` | 0.0219845, 0.283893 | panel.csv | mean of discount x 100 by ticker; min and max |
| 94 | `on 10.7\% to 24.7\% of days` | 10.6541, 24.7471 | panel.csv | share of rows with discount < 0 by ticker; min and max |
| 94 | `the deepest discount falls between March 11 and March 20, 2020` | 2020-03-11, 2020-03-20 | panel.csv | date of the lowest discount, nine tickers other than SHY |
| 94 | `SHY's deepest, $-0.11\%$` | -0.114968 | panel.csv | ticker=SHY; lowest discount x 100 |
| 94 | `before and after January 11, 2021` |  | analysis.py | Treasury split date |
| 94 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 120 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 120 | `January 2, 2015 to November 18, 2026` | 2015-01-02, 2026-11-18 | panel.csv | min, max of date |
| 120 | `March 1 to April 30, 2020` |  | analysis.py | CREDIT and RATE windows |
| 120 | `calendar year 2022` |  | analysis.py | CREDIT and RATE windows |
| 120 | `212 events remain` | 212 | event_outcomes.csv | kept rows |
| 120 | `SUB changed benchmarks in September 2021` | 2021-09-15 | docs/data_checks.md | text: '2021-09-15' |
| 148 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 148 | `January 2, 2015 to November 18, 2026` | 2015-01-02, 2026-11-18 | panel.csv | min, max of date |
| 148 | `2,966 trading days` | 2966 | panel.csv | rows per ticker (all ten equal) |
| 148 | `Each fund has 2,966 trading days, January 2, 2015 to November 18, 2026` | 2966 | panel.csv | rows per ticker; min and max of date |
| 148 | `the 44 pre-2021 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 157 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 159 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 159 | `about 70\% for IEF and 80\% for TLT` | 69.3%, 79.2% | panel.csv | 1 minus dispersion ratio |
| 159 | `fell by about 20\%` | 20.4% | panel.csv | 1 minus Table 3 ratio, SHY |
| 159 | `Reserve's 2020 corporate` |  | public event |  |
| 164 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 183 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 183 | `July 1, 2020 to January 8, 2021` |  | docs/data_checks.md | s.1 window |
| 183 | `January 11, 2021 to June 30, 2021` |  | docs/data_checks.md | s.1 window |
| 188 | `January 11 and stayed low` | 2021-01-11 | docs/data_checks.md | text: '2021-01-11' |
| 188 | `February and March 2021` | February to March 2021 | docs/data_checks.md | text: 'February to March 2021' |
| 193 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 193 | `10-day rolling` |  | paper/make_figures.py | rolling window |
| 193 | `November 2020 to April 2021` |  | paper/make_figures.py | figure window |
| 198 | `the ETF's 4pm close` | 4pm | docs/data_checks.md | text: '4pm' |
| 198 | `in 2018--2019, the next-day` |  | docs/data_checks.md | s.1 Evidence 3 |
| 198 | `slopes of 0.95 and 1.07` | 0.9474, 1.0747 | panel.csv | Table 4 regression |
| 198 | `catch-up disappears ($-0.32$)` | -0.3236 | panel.csv | Table 4 regression |
| 209 | `2018--2019 & 2021--2023 & 2018--2019 & 2021--2023` |  | docs/data_checks.md | s.1 Evidence 3 windows |
| 220 | `Before: 2018--2019. After: February 2021 to December 2023` |  | docs/data_checks.md | s.1 Evidence 3 |
| 220 | `(SD 0.025\%)` | 0.0248824 | panel.csv | SD of discount x 100, IEF, 2021-02-01 to 2023-12-31 |
| 225 | `2026 annual shareholder reports` | 2026-02-28 | docs/data_checks.md | s.1 Documentation |
| 225 | `before March 1, 2021 used the index's standard pricing time of 3pm` | prior to March 1, 2021 | docs/data_checks.md | text: 'prior to March 1, 2021' |
| 225 | `custom 4pm pricing variant` | custom 4pm pricing | docs/data_checks.md | text: 'custom 4pm pricing' |
| 225 | `from March 1, 2021 to November 30, 2023` | from March 1, 2021 through November 30, 2023 | docs/data_checks.md | text: 'from March 1, 2021 through November 30, 2023' |
| 225 | `then became 4pm` | from December 1, 2023 | docs/data_checks.md | text: 'from December 1, 2023' |
| 227 | `continued to price at 3pm until` | 3pm | docs/data_checks.md | text: '3pm' |
| 227 | `December 1, 2023` | 2023-12-01 | docs/data_checks.md | text: '2023-12-01' |
| 227 | `(0.017\% vs.\ 0.021\%, 0.019\% vs.\ 0.022\%, and 0.038\% vs.\ 0.039\% in the six months before and after)` |  | panel.csv | SDs around 2023-12-01 |
| 229 | `TLT moved exchanges in February 2016 and IEF and SHY around August 2017` | 2016-02-02 | docs/data_checks.md | text: '2016-02-02' |
| 229 | `November 2020 to February 2021` | 2020-11-01 to 2021-02-28 | docs/data_checks.md | text: '2020-11-01 to 2021-02-28' |
| 231 | `is dated March 1, 2021, seven weeks after the break` |  | docs/data_checks.md | s.1 |
| 235 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 235 | `the 44 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 235 | `(TLT 42, IEF 2)` |  | event_outcomes.csv | flagged rows by ticker |
| 235 | `the six Treasury events` | 6 | event_outcomes.csv | kept Treasury rows |
| 235 | `March and April 2020` |  | analysis.py | CREDIT and RATE windows |
| 235 | `0.44\% to 0.85\%` | 0.004365, 0.008499 | event_outcomes.csv | discount, six kept Treasury rows |
| 235 | `(0.26\% to 0.76\%)` | 0.002611, 0.007592 | event_outcomes.csv | discount, 44 flagged rows |
| 235 | `the 44 excluded events` | 44 | event_outcomes.csv | flagged rows |
| 235 | `split the Treasury sample at January 11` |  | analysis.py | same |
| 255 | `58 of the 256 events contain one, with a maximum discrepancy of 0.90\bp` |  | event_outcomes.csv | div_5, approx_resid_5 |
| 259 | `$d_t \le -0.25\%$` | -0.0025 | merge_data.py | event threshold |
| 259 | `session $t-6$ or earlier` |  | merge_data.py | event spacing |
| 259 | `77 of 336 qualifying episodes` | 77, 336 | panel.csv | re-derived with merge_data.py's event rule |
| 259 | `three more fall within five sessions of the start of the sample` | 3 | panel.csv | same derivation: EMB, SHYG 2015-01-02; HYG 2015-01-05 |
| 259 | `256 events in 146 calendar weeks, and 212 after` |  | event_outcomes.csv | rows; distinct week; kept rows |
| 267 | `$\Delta g_{t,5} \ge 0.25\,\|g_t\|$` | 0.25 | analysis.py | closure-group cutoff |
| 267 | `Of the 212 events, 192 narrowed (in 126 calendar weeks), 6 narrowed by less than a quarter, and 14 widened. Of the 192, 140 ended the window at a premium, and in 56 the ending gap exceeded the starting discount in absolute log terms` |  | event_outcomes.csv | dg_5, log_gap |
| 269 | `LQD on March 6, 2020` |  | event_outcomes.csv | ticker=LQD, date=2020-03-06 |
| 269 | `price return of $-873$\bp\ and a NAV return of $-900$\bp` | -872.62, -900.03 | event_outcomes.csv | same row; RP_5, RN_5 |
| 269 | `narrow the gap by only 27\bp, for a price share of $-31.8$` |  | event_outcomes.csv | LQD 2020-03-06 |
| 269 | `(10,000 draws)` |  | analysis.py | bootstrap constants |
| 274 | `(g_t - g_{t-1}) \le 0.5\,(g_t - g_{t-5})$` | 0.5 | analysis.py | formation rule |
| 275 | `25--50\bp, 50--100\bp, or above 100\bp` |  | analysis.py | size bins |
| 277 | `March 1 to April 30, 2020` |  | analysis.py | CREDIT and RATE windows |
| 277 | `calendar year 2022` |  | analysis.py | CREDIT and RATE windows |
| 288 | `September 2017 to February 2020` | 2017 | spec.md | text: '2017' |
| 298 | `our slope of 0.951 closely matches their 0.941` |  | validation_regressions.csv | level=category; b_rN_on_rP, shim_todorov_b |
| 298 | `our 0.459 is lower than their 0.545, and our 95\% interval (0.377 to 0.541)` |  | validation_regressions.csv | level=category; b_rN_on_rP |
| 298 | `the 64 fund-days in the bottom` |  | validation_event_study.csv | n_days |
| 298 | `bottom 5\% of each high-yield fund's premium` |  | validation_event_study.csv | side |
| 298 | `which rose 32.7\bp\ over five days while the NAV fell 10.5\bp` | 32.676, -10.474 | validation_event_study.csv | same row; mean_cum_price_bp, mean_cum_nav_bp |
| 317 | `September 2017 to February 2020` | 2017 | spec.md | text: '2017' |
| 317 | `0.897 for funds holding bonds longer than five years and 0.783 for 1--5 year funds` |  | Shim and Todorov (2021), Table 3(a) | external: Inv. Grade and Short Term columns |
| 324 | `Across the 192 narrowed events` | 192 | event_outcomes.csv | narrowed |
| 324 | `the price contributes 31.3\bp\ and the NAV 35.4\bp` |  | price_share_robust.csv | predictor=all |
| 324 | `price share is 0.79 (95\% CI 0.43 to 1.07)` | 0.792627 | price_share_robust.csv | predictor=all; median_share and CI |
| 324 | `aggregate share 0.47 (95\% CI $-0.07$ to 0.92)` | 0.469213 | price_share_robust.csv | predictor=all; agg_share and CI |
| 324 | `in 66 of the 192 events price and NAV both fell` |  | event_outcomes.csv | RP_5<0, RN_5<0 |
| 324 | `mean price share of $-0.48$` | -0.480521 | price_share_robust.csv | predictor=all |
| 328 | `(128 narrowed events in 91 weeks)` |  | price_share_robust.csv | predictor=conditions, level=calm; n_events, n_weeks |
| 328 | `the price rose 49.0\bp\ over five trading days (95\% CI 27.0 to 70.2)` | 49.0015 | price_share_robust.csv | predictor=conditions, level=calm; mean_RP_bp and CI |
| 328 | `contribution of 11.5\bp\ is indistinguishable from zero (CI $-8.3$ to 32.6)` | 11.4777 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 328 | `median share 0.99, CI 0.71 to 1.37` | 0.993621 | price_share_robust.csv | predictor=conditions, level=calm; median_share and CI |
| 328 | `81\% of total narrowing (aggregate share 0.81, CI 0.46 to 1.14)` | 0.810062 | price_share_robust.csv | predictor=conditions, level=calm; agg_share and CI |
| 330 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 330 | `(48 narrowed events in 28 weeks)` |  | price_share_robust.csv | predictor=conditions, level=rate stress; n_events, n_weeks |
| 330 | `The NAV fell 95.0\bp\ (CI 38.7 to 150.8)` | 95.0259 | price_share_robust.csv | same |
| 330 | `price change of $-32.1$\bp\ is indistinguishable from zero (CI $-88.9$ to 27.6)` | -32.134 | price_share_robust.csv | predictor=conditions; mean_RP_bp, mean_negRN_bp and CIs |
| 330 | `($-0.67$ and $-0.51$)` | -0.66989, -0.51062 | price_share_robust.csv | predictor=conditions, level=rate stress; median_share, agg_share |
| 332 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 332 | `it is 0.34 in calm markets and $-1.70$ in the rate shock` |  | price_share_robust.csv | mean_share |
| 332 | `contains only 16 narrowed events in seven weeks` | 16 | price_share_robust.csv | credit stress n_events, n_weeks |
| 334 | `the price fell 90.1\bp\ in calm markets and 97.4\bp\ in the rate shock, and the NAV fell 34.4\bp\ and 50.3\bp` | 90.0688, 97.4254, 34.4022, 50.3066 | panel.csv; event_outcomes.csv | kept events, conditions=calm and rate stress, k=-5; mean cumulative price and NAV log return, week-clustered 95% CI (method of event_paths.csv) |
| 334 | `the price had recovered 42.0\bp\ (95\% CI 19.2 to 64.8)` | 42.0328 [19.2343, 64.8314] | panel.csv; event_outcomes.csv | kept events, conditions=calm, k=5; mean cumulative price log return, week-clustered 95% CI (method of event_paths.csv) |
| 334 | `the NAV was down 15.5\bp, not distinguishable from zero` | -15.4559 [-36.7807, 5.86888] | panel.csv; event_outcomes.csv | kept events, conditions=calm, k=5; mean cumulative NAV log return, week-clustered 95% CI (method of event_paths.csv) |
| 334 | `the NAV had fallen 92.6\bp\ (CI 37.7 to 147.4)` | -92.5585 [-147.447, -37.6701] | panel.csv; event_outcomes.csv | kept events, conditions=rate stress, k=5; mean cumulative NAV log return, week-clustered 95% CI (method of event_paths.csv) |
| 334 | `had not recovered ($-39.5$\bp, CI $-96.7$ to 17.7)` | -39.5365 [-96.7496, 17.6765] | panel.csv; event_outcomes.csv | kept events, conditions=rate stress, k=5; mean cumulative price log return, week-clustered 95% CI (method of event_paths.csv) |
| 349 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 350 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 359 | `(10,000 draws)` |  | analysis.py | bootstrap constants |
| 367 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 373 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 373 | `(day 0)` |  | analysis.py | event day |
| 373 | `for calm markets and the 2022 rate shock. All kept events` | 134 events in 91 weeks; 56 in 29 | panel.csv; event_outcomes.csv | figure panel titles: n_events, n_weeks |
| 373 | `Shaded bands are pointwise 95\% intervals` |  | analysis.py | clustered_mean |
| 378 | `(median 0.82 versus 0.55; aggregate 0.55 versus 0.26)` |  | price_share_robust.csv | predictor=formation; median_share, agg_share |
| 378 | `(49.0\bp\ against 17.6\bp\ from the price)` |  | price_share_robust.csv | predictor=formation, level=slow buildup; mean_negRN_bp, mean_RP_bp |
| 380 | `Discounts of 50--100\bp` |  | analysis.py | size bins |
| 380 | `(0.26 versus 0.48)` |  | price_share_robust.csv | predictor=size; agg_share |
| 380 | `the four above 100\bp` | 4 | price_share_robust.csv | predictor=size, level=>100bp; n_events |
| 380 | `only four narrowed events` | 4 | price_share_robust.csv | predictor=category, level=Treasury; n_events |
| 411 | `January 11, 2021` | January 11 | docs/data_checks.md | text: 'January 11' |
| 411 | `for high yield, is 0.15 to 0.20` |  | alldays_regressions.csv | High yield, h=1, 5; implied_price_share |
| 411 | `Splitting the Treasury sample at January 11, 2021` |  | analysis.py |  |
| 411 | `(one-day NAV slope 0.64, price slope 0.05)` |  | alldays_regressions.csv | Treasury before, h=1 |
| 411 | `(price slope $-0.93$)` | -0.934441 | alldays_regressions.csv | Treasury from 2021-01-11, h=1; bP |
| 421 | `& 1 day & 5 days` |  | alldays_regressions.csv | h=1, 5 |
| 423 | `before 2021` | 2021-01-11 | docs/data_checks.md | s.1 break date (rounded to the year) |
| 447 | `between 0.76 and 0.87, while the mean ranges from $-0.48$ to 0.43` |  | robustness_group_means.csv | predictor=all, all checks; median_price_share, mean_price_share |
| 449 | `March and April 2020` |  | analysis.py | CREDIT and RATE windows |
| 449 | `significant at the 5\% level in three` | 3 of 5 | robustness_regressions.csv | rate-stress p_value < 0.05 |
| 449 | `(R3: $+1.50$, $p = 0.030$)` |  | robustness_regressions.csv | R3, formation[sudden] |
| 461 | `bottom-5\%` |  | analysis.py | R1 quantile |
| 463 | `R3: excluding` |  | robustness_regressions.csv |  |
| 468 | `bottom-5\%` |  | analysis.py | R1 quantile |
| 468 | `(192 events in 126 weeks at baseline)` |  | event_outcomes.csv | narrowed rows, distinct weeks |
| 468 | `25--50\bp, slow buildup, calm` |  | analysis.py | reference groups |
| 468 | `March 23, 2020 announcement` | 2020-03-23 | analysis.py | R4 split date |
| 468 | `before, $-15.55$ ($p = 0.041$; six events in three weeks); from, $-1.26$ ($p = 0.627$)` |  | robustness_regressions.csv | R4 split |
| 473 | `the 44 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 473 | `from 256 to 212 and the narrowed events from 234 to 192; all 42 narrowed events removed` |  | event_outcomes.csv | all vs kept |
| 473 | `median share is 0.99 and the aggregate share 0.81 both before and after` | before 0.9936, 0.8058; after 0.9936, 0.8101 | event_outcomes.csv; price_share_robust.csv | calm, with and without flagged rows |
| 473 | `from 44.7\bp\ to 49.0\bp` |  | event_outcomes.csv; price_share_robust.csv | calm mean RP_5 with and without flagged rows |
| 473 | `The mean falls from 0.52 to 0.34 but remains far above the rate shock's $-1.70$` |  | group_means.csv at baseline-pre-rerun; price_share_robust.csv | mean_price_share; mean_share |
| 475 | `differences at the 5\% level` |  | alldays_interactions.csv | p_value vs p_value_nw |
| 475 | `$p = 0.081$ under Driscoll--Kraay and $p = 0.025$ under` |  | alldays_interactions.csv | Muni, h=3, credit stress minus calm |
| 477 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 477 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 477 | `is 0.00 in calm markets, 1.40 in the 2020 credit stress, and $-0.97$ in the 2022 rate shock` |  | alldays_interactions.csv | Muni, h=5, share by condition |
| 477 | `difference of 2.36 is significant under both estimators ($p < 0.001$)` |  | alldays_interactions.csv | Muni h=5 |
| 477 | `in 2020, more of the muni gap` |  | alldays_interactions.csv | Muni credit stress |
| 479 | `all 212 events, including the 20 that did not narrow by at least a quarter` |  | event_outcomes.csv | kept; not narrowed |
| 479 | `the price had risen 8.7\bp\ and 4.5\bp, and the NAV had fallen 48.4\bp\ and 50.5\bp` |  | event_outcomes.csv | kept rows by formation |
| 479 | `did not narrow (12 of the 20); across all 20, the price fell 221\bp\ and the NAV 180\bp` | -220.79, -180.16 | event_outcomes.csv | 20 kept rows outside the narrowed group; formation; mean RP_5, RN_5 |
| 481 | `per \$100` |  | definition / illustration | per-$100 scaling |
| 481 | `for all 212 events` | 212 | exploratory_group_dollar_outcomes.csv | population |
| 481 | `(\$0.58 in calm markets, \$0.66 in credit stress, and \$0.53 in the rate shock)` |  | exploratory_group_dollar_outcomes.csv | discount_change_mean |
| 481 | `the price rises \$0.43 and the NAV falls \$0.15, while in the rate shock both fall (\$0.38 and \$0.91)` |  | exploratory_group_dollar_outcomes.csv | price_change_mean, nav_change_mean |
| 487 | `the ETF price was the more accurate number in 2022` |  | analysis.py | RATE window |
| 489 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 489 | `environment of 2022` |  | analysis.py | RATE window |
| 489 | `covering 2017 to 2020` |  | general statement | no number to verify |
| 491 | `four to six events` | 4, 6 | price_share_robust.csv; event_outcomes.csv | Treasury narrowed and kept rows |
| 491 | `2013 taper tantrum` |  | dannhauser2022 | external |
| 497 | `ten iShares bond ETFs` | 10 | panel.csv | distinct tickers |
| 497 | `from 2015 to 2026` |  | panel.csv | min, max of date |
| 497 | `2022 rate` |  | analysis.py | CREDIT and RATE windows |
| 497 | `2020 credit` |  | analysis.py | CREDIT and RATE windows |
| 497 | `pre-2021` | 2021-01-11 | docs/data_checks.md | s.1 |
| 497 | `the 44 pre-2021 Treasury events` | 44 | event_outcomes.csv | flagged rows |
| 497 | `before 2021` | 2021-01-11 | docs/data_checks.md | s.1 break date (rounded to the year) |
| 515 | `0.951 (Treasury) versus 0.459 (high yield), 0.485 (muni), and 0.606 (EM)` |  | validation_regressions.csv | level=category; b_rN_on_rP |
| 517 | `(16 events in 7 weeks)` |  | price_share_robust.csv | predictor=conditions, level=credit stress; n_events, n_weeks |
| 517 | `Median price share 1.17, on the price side, with an interval of [$-$9.48, 2.95]` |  | price_share_robust.csv | credit stress |
| 518 | `credit stress (2020)` |  | analysis.py | CREDIT and RATE windows |
| 518 | `rate stress (2022)` |  | analysis.py | CREDIT and RATE windows |
| 518 | `Muni difference 2.36, $p < 0.001$` |  | alldays_interactions.csv | same |
| 519 | `All 50 Treasury events predate the 2021 break; 44 excluded; none after` |  | event_outcomes.csv | Treasury rows |
| 519 | `the 2021 break` | 2021-01-11 | docs/data_checks.md | s.1 |
| 526 | `November 28, 2026` | median | final-results:docs/results.md | first commit 2ac4dca, 2026-11-28 |
| 526 | `(mean $-0.20$ against median 0.80 in the original results)` |  | group_means.csv at tag baseline-pre-rerun | all narrowed events |
| 535 | `2026-11-26 & Added SUB` |  | spec.md | change log |
| 536 | `2026-11-28 & Two SUB` |  | spec.md | change log |
| 537 | `2026-11-30 & Analysis plan signed` |  | spec.md | change log |
| 538 | `2026-11-30 & Pre-2021 Treasury` |  | spec.md | change log |
| 538 | `split at 2021-01-11` |  | analysis.py | Treasury split date |
| 539 | `2026-11-30 & Median, aggregate` |  | spec.md | change log |
| 539 | `had been reported on 2026-11-28` |  | git 2ac4dca:docs/results.md |  |
| 540 | `2026-11-30 & Driscoll--Kraay standard` |  | spec.md | change log |
| 541 | `77 of 336 qualifying episodes` | 77, 336 | panel.csv | re-derived with merge_data.py's event rule |
| 541 | `2026-11-30 & Event rule clarified: 77 of 336 qualifying` |  | spec.md | change log |
| 542 | `2026-11-30 & H2 regraded` |  | git 6e1ca74:docs/results.md; spec.md | H2 verdict; change log 2026-12-30 |
| 549 | `(2) The SUB data were downloaded a week after the other funds` | ['2026-11-19', '2026-11-26'] | data/raw/prices/*_pulled_on.txt |  |
| 549 | `third December 2024 payment` | third December 2024 | docs/data_checks.md | text: 'third December 2024' |
| 549 | `MUB on July 7, 2016 and October 23, 2018, and SHY on October 4, 2017` | SHY 2017-10-04 | docs/data_checks.md | text: 'SHY 2017-10-04' |
| 549 | `every year from 2015 to 2025` | 2015–2025 | docs/data_checks.md | text: '2015–2025' |
| 571 | `with $p < 0.4$` | min p 0.443 | alldays_interactions.csv | non-muni differences |
| 581 | `a \$1 discount can close over five days, starting from an ETF price of \$99 and a NAV of \$100` |  | definition / illustration | illustration values, made up |
| 586 | `Python 3.13.5` |  | requirements.txt; docs/data_checks.md s.7 | pinned version |
| 586 | `uses 10,000 resamples` |  | analysis.py | bootstrap |
| 586 | `seven output files differed` |  | docs/data_checks.md | s.7, reported by Om |
| 586 | `$1.9 \times 10^{-12}$` | maximum relative difference 1.9e-12 | docs/data_checks.md | s.7, reported by Om |
| 586 | `Of 95 tests, 93 passed; the two failures` | 93 of 95 tests passed; the 2 failures | docs/data_checks.md | s.7, reported by Om |
| 586 | `Of 95 tests, 93 passed` |  | docs/data_checks.md | s.7, reported by Om |

## Figures

| Figure | File | Rows and columns |
|---|---|---|
| 1 (Treasury break, `fig2_treasury_break.pdf`) | data/clean/panel.csv | `discount` for TLT and LQD: 10-day rolling SD x 100, last value of each week |
| 2 (contributions, `fig3_contributions.pdf`) | data/clean/analysis/price_share_robust.csv | predictor=conditions, level=calm and rate stress: `mean_RP_bp`, `mean_negRN_bp`, their CI columns, `n_events`, `n_weeks` |
| 3 (event paths, `fig4_event_paths.pdf`) | data/clean/panel.csv; data/clean/analysis/event_outcomes.csv | kept events by `conditions` (calm, rate stress): mean cumulative price and NAV log return for k = -5 to 5 with week-clustered 95% intervals. Computed in `paper/make_figures.py` with `analysis.py`'s functions, because `event_paths.csv` groups by formation only; the same method reproduces `event_paths.csv` |
| 4 (gap closing, `fig1_gap_closing.pdf`) | none | illustrative values |
