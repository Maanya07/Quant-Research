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

This version adds four tests to the first version of the paper (tagged `paper-v1`). A, B and C
were designed after the main results had been seen. D was specified before its data were
examined (`spec.md`, section 18, commit `fbd36f2`, December 30, 2026).

| Test | Question | Verdict | Result |
|---|---|---|---|
| A | Is the calm vs rate-shock difference significant? | Held | The NAV contributes 84 bp more in the rate shock (95% CI 23 to 141, p = 0.006). This largely confirms a relationship already glimpsed. |
| B | Do NAVs fall more after bigger rate jumps, as lagging NAVs would imply? | Failed | The slope is −2.28 bp per bp of yield (95% CI −8.65 to 4.09, p = 0.480). The test did not support the lagging-NAV explanation. |
| C | Do shares outstanding fall after discounts? | Held | Their five-day change is 1.38 percentage points lower after events than in other windows (95% CI −1.87 to −0.87). This appears in both calm markets and the rate shock, so it does not explain their difference, and it does not show that redemptions closed the discounts. |
| D | Does the pattern appear in the 2013 taper tantrum? | Underpowered | Narrowed events fall in 7 calendar weeks; the plan required 10. No conclusion is drawn. |

Why the NAV does more of the closing in the rate shock remains open. No adjustment is made for
running four tests.

These are associations in historical data, not a trading strategy. The rate-shock evidence
comes from a single episode and should be read as a lead, not a confirmed effect.

## Repository structure

| Path | Contents |
|---|---|
| `paper/` | The working paper (LaTeX source, figures, compiled PDF, and `sources.md` mapping every number to its source file) |
| `spec.md` | The analysis plan, with a dated log of every material deviation |
| `merge_data.py` | Builds the daily fund panel from the raw data |
| `analysis.py` | The main analysis, robustness checks, and price-share summaries |
| `exploratory.py` | The exploratory dollar-outcome view |
| `v2_*.py` | The four additional tests (A to D) and their shared code |
| `test_*.py` | The test suite |
| `data/raw/` | The frozen NAV, price and Treasury-yield downloads |
| `data/corrections/` | Documented corrections, each with its source and reason |
| `data/clean/` | The merged panel and all analysis outputs (`analysis/v2/` for tests A to D) |
| `figures/` | Figures written by the analysis scripts (`v2/` for tests A to D) |
| `docs/` | Results, data checks, and robustness documentation |

## Reproducing the results

The main outputs were produced with Python 3.13.5 and the package versions pinned in
`requirements.txt`. Tests A to D were run on a newer Python version; `docs/results_v2.md`
lists it and the package versions.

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
- **Additional tests:** the 10-year Treasury yield (FRED series DGS10) is saved in
  `data/raw/fred/`, and the 2012-2014 prices and distributions in `data/raw/prices_2012_2014/`,
  each with a `SOURCES.md`.

**Run everything**, from the repository root, in this order:

```
python merge_data.py                          # merge: cached data only
python analysis.py                            # main analysis
python analysis.py --price-share-robust       # primary price-share summaries
python exploratory.py                         # exploratory dollar outcomes
python v2_a_difference.py                     # test A: calm vs rate shock
python v2_b_rates.py                          # test B: NAVs and rate jumps
python v2_c_flows.py                          # test C: shares outstanding
python v2_d_taper.py                          # test D: 2013 taper tantrum
python -m unittest discover -p "test_*.py"    # tests
```

`merge_data.py` also accepts `--offline` (already the default), `--start`, `--end` and
`--root`. `docs/running.md` describes each step of the main analysis, its flags and its outputs.

## Documentation

- `spec.md`: the analysis plan and change log, including which decisions were made after
  results were seen
- `docs/results.md`: the full results
- `docs/results_v2.md`: the full results of the four additional tests
- `docs/data_checks.md`: the data checks for the main analysis, including the Treasury pricing-time evidence
- `docs/price_share_robustness.md`: the primary price-share summaries
- `docs/running.md`: how to run each step of the main analysis, its flags and its outputs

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
BlackRock, Yahoo Finance, FRED, and SIFMA) and are subject to their terms.
