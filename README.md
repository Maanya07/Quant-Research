# Bond ETF discount project

Research question, rules and change log: `spec.md` (signed 2026-11-30). Results:
`docs/results.md`. Input checks: `docs/data_checks.md`.

## Setup
Outputs were produced with **Python 3.13.5** and the exact package versions pinned in
`requirements.txt` (openpyxl is not imported directly; pandas uses it to read Excel files;
certifi is used by `edgar_search.py`, the SEC search script behind `docs/data_checks.md`).
```
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
source .venv/bin/activate        # so `python` below is this environment
```

## Data (frozen snapshot)
- `data/raw/nav/`: one iShares download per fund (10 funds), named by ticker (`LQD.xls`, ...).
  Provenance in `data/raw/nav/SOURCES.md`.
- `data/raw/prices/`: cached yfinance closes and dividends, pulled 2026-11-19 (SUB 2026-11-26).
- Nothing in `data/raw/` is ever edited. Documented fixes live in `data/corrections/`
  (excluded prices, verified missing distributions) and are applied at processing time.
- The sample is frozen at 2015-01-02 to 2026-11-18 (spec section 5); the data is not refreshed.

## Run everything
Run from the repository root, in this order:
```
python merge_data.py                          # 1. merge: cached data only, no network
python analysis.py                            # 2. full analysis (spec sections 11-13)
python analysis.py --price-share-robust       # 3. primary price-share summaries
python exploratory.py                         # 4. exploratory dollar outcomes
python -m unittest discover -p "test_*.py"    # 5. all tests
```

### 1. Merge: `merge_data.py`
Reads the NAV files and the cached prices, applies `data/corrections/`, drops bond-market
holidays, computes discounts and flags events. Writes `data/clean/panel.csv`,
`data/clean/events.csv`, `data/clean/validation_report.txt` and `figures/discount_<TICKER>.png`.

| Flag | Effect |
|---|---|
| (none) | Default. Uses only the cached files in `data/raw/prices/`; never downloads. |
| `--refresh` | Downloads prices from yfinance and **overwrites** `data/raw/prices/`. Not used for the frozen snapshot. |
| `--offline` | Accepted for compatibility with older instructions; offline is already the default. |
| `--start`, `--end` | Sample window (defaults 2015-01-01 and 2026-11-18). |
| `--root` | Project folder containing `data/` and `figures/` (default: current folder). |

### 2. Full analysis: `python analysis.py`
Validation (11A), event outcomes, the mean price share and the price_share regression
(secondary summaries), the all-days regressions with Driscoll-Kraay and Newey-West standard
errors (11C; Treasury split at 2021-01-11), counts and the section 12 robustness checks.
Treasury events before 2021-01-11 outside the credit-stress window are flagged
(`treasury_timing_affected`), excluded from price-share summaries and Figure 1, and reported in
`treasury_flagged_summary.csv` (spec change log, 2026-11-30). Writes `data/clean/analysis/*.csv`,
`figures/fig1_event_paths.png` and `figures/fig2_price_share.png`.

### 3. Primary price-share summaries: `python analysis.py --price-share-robust`
Median share, aggregate share and price and NAV contributions in basis points, with
calendar-week bootstrap intervals (10,000 resamples, seed 42). These are the primary summaries
(spec change log, 2026-11-30). Writes only `data/clean/analysis/price_share_robust.csv`,
`figures/fig_contributions.png` and `docs/price_share_robustness.md`.

### 4. Exploratory dollar outcomes: `python exploratory.py`
Exploratory (added after the original results were seen): price, NAV and discount changes per
$100 of starting NAV. Writes `data/clean/analysis/exploratory_*.csv` and
`figures/fig3_exploratory_price_nav_change.png`.

### 5. Tests
```
python -m unittest discover -p "test_*.py"     # everything
python -m unittest -v test_merge_data          # one module
```
Modules: `test_merge_data`, `test_analysis`, `test_price_share_robust`, `test_exploratory`,
`test_environment` (pinned versions and this README).

## Outputs
- `data/clean/panel.csv`: one row per fund per day (ticker, category, date, close, nav, div,
  discount, log_gap, event, event_q5, q5_threshold)
- `data/clean/events.csv`: the primary events (discount <= -0.25%, spec section 8)
- `data/clean/validation_report.txt`: coverage, duplicates, worst discount, the LQD March 2020 check
- `data/clean/analysis/`: analysis tables; `populations.csv` lists the population and exclusions
  behind each result
- `figures/`: discount charts, Figure 1 (price and NAV paths), Figure 2 (mean price share,
  secondary), the contributions chart and the exploratory chart
