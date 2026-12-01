# Bond ETF discount project

## Setup
Outputs were produced with **Python 3.13.5** and the exact package versions pinned in
`requirements.txt` (openpyxl is not imported directly; pandas uses it to read Excel files;
certifi is used by `edgar_search.py`, the SEC search script behind `docs/data_checks.md`).
```
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Before running
1. Download each fund's data file from its iShares page.
2. Rename each one so it starts with the ticker: `LQD.xls`, `HYG.xls`, ...
3. Put all 10 in `data/raw/nav/`. Don't edit them; the script reads them as-is.
   If a file won't open, re-save it from Excel as CSV with the same name (`LQD.csv`).
4. Documented fixes in `data/corrections/` (excluded prices, verified missing distributions)
   are applied automatically at processing time; raw files are never edited. See its README.

## Run
```
python merge_data.py            # first run: pulls prices from yfinance and caches them
python merge_data.py --offline  # later runs: uses the cached prices
python analysis.py              # Day 2 analysis (spec.md sections 7-12); needs panel.csv
python -m unittest -v test_merge_data test_analysis   # run the tests
```

## Outputs
- `data/clean/panel.csv`: one row per fund per day (ticker, category, date, close, nav, div,
  discount, log_gap, event, event_q5, q5_threshold)
- `data/clean/events.csv`: just the primary events (discount <= -0.25%, spec.md section 8)
- `data/clean/validation_report.txt`: coverage, duplicates, worst discount, the LQD March 2020 check
- `figures/discount_<TICKER>.png`: each fund's discount over time, events marked in red
- `data/clean/analysis/*.csv`, `figures/fig1_event_paths.png`, `figures/fig2_price_share.png`:
  analysis outputs, explained in `docs/results.md`

## Check before Day 2
- LQD on 2020-03-19 should show a discount of roughly 5%.
- Compare the holiday list in `bond_market_holidays()` against SIFMA's calendar.
- Every fund's chart should look sensible: no huge spikes outside March 2020.
