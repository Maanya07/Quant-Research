# Price Recovery or NAV Adjustment? How Bond ETF Discounts Close

**Om Patel and Maanya Jagannathan**, NU Disrupt Research, Northeastern University

Working paper: [`paper/main.pdf`](paper/main.pdf) (this version: December 30, 2026)

## Summary

When a bond ETF trades below its net asset value (NAV), the gap can close because the ETF
price recovers or because the NAV falls to meet it. We study 212 large-discount events in
ten iShares bond ETFs from 2015 to 2026 and ask which features of a discount predict how
the gap closes. The estimates cover the 192 events whose gap narrowed by at least a quarter.

- **Calm markets:** discounts close mainly through the price, which rises 49 bp over five
  trading days while the NAV contribution is indistinguishable from zero.
- **The 2022 rate shock:** discounts close mainly through the NAV, which falls 95 bp while
  the price change is indistinguishable from zero.
- **Other features** (formation speed, discount size, asset class) do not reliably
  predict how the gap closes, and the 2020 credit-stress window is too thin to support
  conclusions.
- **A measurement finding:** the evidence strongly suggests a pricing-time mismatch in
  pre-2021 Treasury ETF data, consistent with benchmark bond prices struck an hour before
  the ETF close, that likely produced spurious discounts. Excluding the 44 suspect events
  leaves the main result unchanged.

These are associations in historical data, not a trading strategy. The rate-shock evidence
comes from a single episode and should be read as a lead, not a confirmed effect.

## Repository structure

| Path | Contents |
|---|---|
| `paper/` | The working paper (LaTeX source, figures, compiled PDF, and `sources.md` mapping every number to its source file) |
| `spec.md` | The analysis plan, with a dated log of every deviation |
| `merge_data.py` | Builds the daily fund panel from the raw data |
| `analysis.py` | The main analysis, robustness checks, and price-share summaries |
| `exploratory.py` | The exploratory dollar-outcome view |
| `test_*.py` | The test suite |
| `data/raw/` | The frozen NAV and price downloads, with sources and fingerprints |
| `data/corrections/` | Documented corrections, each with its source and reason |
| `data/clean/` | The merged panel and all analysis outputs |
| `docs/` | Results, data checks, and robustness documentation |

## Reproducing the results

The outputs were produced with Python 3.13.5 and the package versions pinned in
`requirements.txt`.

```
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
source .venv/bin/activate
```

**Data.** All data come from free public sources. The frozen snapshot used in the paper is
included, so no download is needed.

- **NAVs:** each fund's historical data file from its iShares product page is saved as
  `data/raw/nav/<TICKER>.xls`. `data/raw/nav/SOURCES.md` lists the source and SHA-256
  fingerprint of each file.
- **Prices and distributions:** the Yahoo Finance downloads are saved in `data/raw/prices/`.
  `python merge_data.py --refresh` downloads them again and **overwrites** the snapshot. Data
  providers occasionally revise history, so a fresh download may differ slightly.

**Run everything**, from the repository root, in this order:

```
python merge_data.py                          # merge: cached data only
python analysis.py                            # main analysis
python analysis.py --price-share-robust       # primary price-share summaries
python exploratory.py                         # exploratory dollar outcomes
python -m unittest discover -p "test_*.py"    # tests
```

`merge_data.py` also accepts `--offline` (already the default), `--start`, `--end` and
`--root`. `docs/running.md` describes each step, its flags and its outputs.

## Documentation

- `spec.md`: the analysis plan and change log, including which decisions were made after
  results were seen
- `docs/results.md`: the full results
- `docs/data_checks.md`: every data check, including the Treasury pricing-time evidence
- `docs/price_share_robustness.md`: the primary price-share summaries
- `docs/running.md`: how to run each step, its flags and its outputs

## Citation

```bibtex
@techreport{patel2026bondetf,
  author      = {Patel, Om and Jagannathan, Maanya},
  title       = {Price Recovery or {NAV} Adjustment? How Bond {ETF} Discounts Close},
  institution = {NU Disrupt Research, Northeastern University},
  type        = {Working Paper},
  year        = {2026}
}
```

## License

The code is released under the MIT License (see `LICENSE`). The license covers this
repository's code and documentation only. Fund data belong to their providers (iShares by
BlackRock, Yahoo Finance, and SIFMA) and are subject to their terms.
