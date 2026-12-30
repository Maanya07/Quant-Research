# Data checks

**Scope:** Checks on the inputs to the analysis, run on the panel produced by
`python3 merge_data.py --offline` (10 funds, sample 2015-01-02 to 2026-11-18).

## Summary

| # | Check | Result | Action |
|---|---|---|---|
| 1 | Treasury premium break, 2021-01-11 | The evidence strongly suggests a 3pm-to-4pm pricing change for the Treasury funds: it is supported by iShares documents, a direct data test and a falsification check | Treatment planned in the spec.md change log, applied in the rerun |
| 2 | SUB snapshot | SUB added after the other nine funds; capped at the same end date | None needed |
| 3 | SUB dividends | Two distributions missing from Yahoo (March and April 2016), already supplemented and independently confirmed | None needed |
| 4 | EMB extra dividend | A real third December 2024 distribution, not a duplicate | None needed |
| 5 | Price spikes | All three confirmed as real official closes by a second source | None needed; kept |
| 6 | Bond-market holidays | Every Columbus Day and Veterans Day closure for 2015–2025 matches SIFMA | None needed |
| 7 | Reproducibility | Rerunning the merge reproduces the committed outputs exactly | None needed |

No data errors were found. The only check that changes the analysis is #1.

---

## 1. Treasury premium break, 2021-01-11

### Summary
The daily premium/discount of the intermediate and long Treasury funds (IEF, TLT) became
much less volatile on 2021-01-11, with no change in its average. The size of the drop
scales with duration, it happens within about a week, and it does not appear in the
credit, muni or EM funds. This points to a change in how the Treasury funds' gaps were
measured, not a change in market conditions. iShares documents show that TLT's and IEF's
benchmarks priced bonds at 3pm, one hour before the 4pm ETF close, until March 2021, and
then moved to 4pm. A direct data test shows next-day NAV making up essentially the whole
Treasury gap before the break and none of TLT's after. Together, the evidence strongly
suggests a 3pm-to-4pm timing change. The exact date of the change in the funds' own NAV
pricing is not documented.

### Evidence 1: Before vs. after, all funds
Daily premium/discount, 2020-07-01 to 2021-01-08 (before) vs. 2021-01-11 to 2021-06-30 (after):

| Fund | Category | Mean before | SD before | Mean after | SD after | SD after ÷ before |
|---|---|---|---|---|---|---|
| SHY | Treasury (short) | 0.012% | 0.013% | 0.013% | 0.011% | 0.80 |
| IEF | Treasury (intermediate) | 0.017% | 0.055% | 0.019% | 0.017% | **0.31** |
| TLT | Treasury (long) | 0.040% | 0.183% | 0.026% | 0.038% | **0.21** |
| LQD | Investment grade | 0.247% | 0.191% | 0.059% | 0.118% | 0.62 |
| IGSB | Investment grade | 0.093% | 0.054% | 0.060% | 0.037% | 0.69 |
| HYG | High yield | 0.266% | 0.291% | 0.098% | 0.150% | 0.51 |
| SHYG | High yield | 0.307% | 0.232% | 0.145% | 0.116% | 0.50 |
| MUB | Muni | 0.223% | 0.111% | 0.175% | 0.090% | 0.81 |
| SUB | Muni | 0.299% | 0.073% | 0.273% | 0.055% | 0.75 |
| EMB | Emerging markets | 0.365% | 0.249% | 0.306% | 0.280% | 1.12 |

- **Treasuries:** IEF and TLT spreads fell by about 70% and 80% with averages unchanged.
  SHY's fell by about 20%, from an already very low level. The drop scales with duration
  (SHY < IEF < TLT), which is what a timing mismatch would produce: longer-duration bonds
  move more between an earlier pricing time and the 4pm close.
- **Credit and muni funds:** spreads fell less, and their *averages* fell sharply (e.g.
  LQD 0.247% → 0.059%). This fits the fading of the unusually high premiums that followed
  the Fed's corporate bond backstop in 2020, not a measurement change.
- **EMB:** spread rose, which argues against a firm-wide change.

### Evidence 2: The break is sudden
Weekly 10-day rolling SD of the premium (%), November 2020 to March 2021:
- **TLT:** about 0.10–0.23 through the week of 2021-01-10, then 0.054 (week of Jan 24),
  0.035 (Jan 31), and 0.022–0.046 through March. The week of Jan 17 still reads 0.133
  only because its 10-day window still contains pre-break days.
- **LQD and HYG:** no sustained drop. Both rose during the late February to March 2021
  Treasury selloff (LQD to 0.202, HYG to 0.247, week of 2021-03-07).
- **Key contrast:** during that same selloff, TLT's spread stayed at about 0.03–0.05.
  Before the break, a shock that size would have produced large Treasury gaps. Credit
  funds behaved normally (gaps widened under stress) while Treasury gaps stayed tiny.

### Evidence 3: Direct data test
If NAV is priced before the 4pm close, whatever the market does in between shows up as a
gap at the close, and the next day's NAV catches up. So today's gap should predict
tomorrow's NAV return. Next-day NAV return regressed on today's log gap, 2018–2019 vs.
2021-02 to 2023 (all days, premiums included):

| Fund | NAV slope before | NAV slope after | Correlation before | Correlation after |
|---|---|---|---|---|
| TLT | 0.95 | −0.32 | 0.22 | −0.02 |
| IEF | 1.07 | (unstable) | 0.24 | 0.07 |
| SHY | 0.62 | 0.28 | 0.18 | 0.04 |
| LQD | 0.58 | 0.62 | 0.29 | 0.18 |
| HYG | 0.49 | 0.54 | 0.48 | 0.38 |
| MUB | 0.24 | 0.48 | 0.28 | 0.37 |

- **Treasuries before the break:** next-day NAV made up essentially the entire gap (TLT
  0.95, IEF 1.07) while the price barely moved. Treasuries are the most liquid bonds in
  the world, so for a full one-day NAV lag the evidence strongly suggests NAV being priced before the
  close.
- **TLT after the break:** the NAV catch-up disappears, and the remaining small gaps close
  through the price instead (price slope −0.95).
- **IEF after the break:** gaps are so small (SD 0.017%) that its slopes become unstable;
  the correlation drop (0.24 → 0.07) is the reliable signal.
- **Credit and muni funds:** NAV catch-up persists in both periods, at about half the gap
  for LQD and HYG. Their staleness is genuine, since their bonds trade rarely, and the
  likely timing change did not affect them. The roughly one-half also matches Shim and Todorov's
  high-yield coefficient of 0.545.

### Ruled out: change of listing exchange
A change of primary listing exchange can change how closing prices are set, but neither
fund moved near 2021-01-11:
- TLT moved from NYSE Arca to Nasdaq on 2016-02-02:
  https://miaxglobal.com/alert/2016/02/01/market-underlying-security-used-openings-miax-symbols-mchi-and-tlt
- IEF and SHY moved from NYSE Arca to Nasdaq around 2017-08-01:
  https://www.businesswire.com/news/home/20170630005445/en/BlackRock-Transition-Primary-Listing-Venue-50-iShares

### Documentation
**SEC EDGAR full-text search** (iShares Trust, CIK 1100663, 2020-11-01 to 2021-02-28).
Searched generic phrases ("valuation time", "4:00 p.m." + "net asset value", "pricing
service" + Treasury, "time of valuation"), then by fund name for TLT, IEF and SHY, using a
script that screened every hit for mentions of those funds. No prospectus supplement
announcing a valuation or NAV-timing change was found. Generic phrases like "4:00 p.m."
appear as standard language across nearly all iShares prospectuses. The one hit
mentioning both "4:00 p.m." and "3:00 p.m." (497 filed 2021-02-26,
https://www.sec.gov/Archives/edgar/data/1100663/000119312521060064/d113813d497.htm) is the
MUB prospectus, where "3:00 p.m." refers to creation-unit settlement deadlines, not NAV
timing.

**iShares fund reports.** TLT's and IEF's annual shareholder reports (2026-02-28) describe
their benchmarks' pricing history:
> "Index data prior to March 1, 2021 is for the Index's standard pricing time of 3pm.
> Index data from March 1, 2021 through November 30, 2023 is for a custom 4pm pricing
> variant of the Index."

IEF's report adds that from December 1, 2023 the index's new standard pricing time is 4pm,
which ended the need for the custom variant.
- TLT: https://www.ishares.com/us/literature/annual-report/ar-tlt-en.pdf
- IEF: https://www.ishares.com/us/literature/annual-report/ar-ief-en.pdf
- The same benchmark history appears in the IEI and GOVT summary prospectuses:
  - https://www.ishares.com/us/literature/summary-prospectus/sp-ishares-3-7-year-treasury-bond-etf-2-28.pdf
  - https://www.ishares.com/us/literature/summary-prospectus/sp-ishares-core-us-treasury-bond-etf-10-31.pdf

**Conclusion.** Until March 2021, TLT's and IEF's benchmarks priced bonds at 3pm, one hour
before the 4pm ETF close, after which the benchmarks moved to 4pm pricing. With the data test
above, the evidence strongly suggests a 3pm-to-4pm timing change. One gap remains: the
benchmark switch (March 1, 2021) comes seven weeks after the observed break (January 11,
2021), and TLT's spread shows no further change around March 1, so the exact date of the
change in the funds' own NAV pricing is not documented. When ICE first launched its 4pm
variant was not pursued, since with the two fund reports the evidence already strongly suggests the mechanism.

### Falsification check (passed)
If the funds had still priced at 3pm until the index's own switch, a second break would
appear on 2023-12-01, when ICE moved its standard pricing time to 4pm. None does. Spreads
are flat across that date, 2023-06 to 2023-11 vs. 2023-12 to 2024-05:

| Fund | SD before | SD after |
|---|---|---|
| SHY | 0.017% | 0.021% |
| IEF | 0.019% | 0.022% |
| TLT | 0.038% | 0.039% |

TLT's weekly 10-day spread stays at 0.02–0.05% from October 2023 to February 2024. The
evidence strongly suggests that the funds moved to 4pm pricing around January 2021, ahead of
the benchmark switch.
Six-month NAV slopes are too unstable at these tiny gap sizes to interpret.

### Impact on the project
- **Main analysis likely unaffected:** the credit, muni and EM funds do not show the break.
- **Treasury events are affected:** all 50 primary Treasury events (TLT 46, IEF 4, SHY 0)
  predate the break. Before 2021, TLT's typical gap swing (SD 0.18%) was close to the
  −25bp event threshold, so many of these events are likely timing artifacts. The
  six events from March and April 2020 are kept by a date rule: they fall inside the
  credit-stress window, when Treasury ETF dislocations were large and documented (Haddad,
  Moreira and Muir 2021). Their discounts range from 0.44% to 0.85%, which overlaps the range
  of the 44 excluded events (0.26% to 0.76%), so they may also contain some timing noise.
- **Strengthens H5:** after the break, when the evidence strongly suggests NAVs were priced at 4pm,
  Treasury funds produce zero primary events.
- **Treatment (planned, applied in the rerun):** see the spec.md change log. Pre-2021
  Treasury events outside the credit-stress window will be excluded from price-share
  comparisons and reported separately, and the Treasury all-days regressions will be split
  at 2021-01-11.

---

## 2. SUB snapshot
SUB was added after the other nine funds: NAV file holdings dated 2026-11-25, first
committed in afb299c on 2026-11-26 (provenance in `data/raw/nav/SOURCES.md`). Like every
fund, it is capped at END = 2026-11-18; the merge drops its 5 closes after that date. Its
NAV history begins at inception (2008-11-05), so it covers the full sample, with 2,990 NAV
rows in the sample window, the same as the other funds.

## 3. SUB dividends
Yahoo has no SUB dividends for March or April 2016. `SUB.xls` (sheet Distributions) shows
ex-dates 2016-03-01 ($0.070133) and 2016-04-01 ($0.065497). Both were already added to
`data/corrections/dividend_supplements.csv` (2026-11-28) and are independently confirmed
here. SHYG is missing the same two months from Yahoo, suggesting a gap in Yahoo's iShares
dividend data for March and April 2016. The apparent "missing January / double December"
pattern is normal: iShares bond funds pay January's distribution in late December.

## 4. EMB extra dividend
EMB has one more distribution since 2015 than the other funds (143 vs 142). The extra one
is 2024-12-30, a third December 2024 income distribution that appears in iShares' official
distribution record, so it is a real payment, not a duplicate. No correction needed.
(Source: `docs/results.md`, item 6.)

## 5. Price spikes
Three one-day jumps in the closing price, with NAV flat and the price reverting the next
day, were checked against WSJ's historical prices.

- **MUB 2016-07-07:** Close of 115.19 confirmed by WSJ, matching Yahoo. The close equals
  the day's high, about 1% above the open (114.02) and low (113.97), and reverts the next
  day (113.98), consistent with an anomalous closing trade.
- **MUB 2018-10-23:** Close of 108.15 confirmed by WSJ, matching Yahoo. The close equals
  the day's high, about 0.85% above the open (107.24) and low (107.20), and reverts the
  next day (107.32), the same pattern as 2016-07-07.
- **SHY 2017-10-04:** Close of 84.55 confirmed by WSJ, matching Yahoo. The close equals the
  day's high, about 0.2% above the open (84.38) and low (84.35), and reverts the next day
  (84.37), the same pattern as the two MUB cases.

**Result:** all three are real official closes, not data errors, so no price exclusions
were added. All three are premium days, so none can create a discount event. Occasional
outlier closing prints are one reason outcomes are measured over 5 days rather than 1.

## 6. Bond-market holidays
SIFMA's U.S. Holiday Archive
(https://www.sifma.org/resources/guides-playbooks/us-holiday-archive) lists Veterans Day
2017 as "None" (it fell on a Saturday), matching the script. Every Columbus Day and
Veterans Day closure for 2015–2025 matches `bond_market_holidays()`, including the 2018
Sunday case (observed Monday, 2018-11-12) and 2023 (no closure). All other SIFMA holidays
coincide with NYSE closures, so only these two affect the panel. 2026 dates are not yet in
the archive and follow the same rule.

## 7. Reproducibility
On Om's machine (Python 3.15.0, pandas 3.1.1), all 47 tests pass (`test_merge_data` and
`test_analysis`), and rerunning `python3 merge_data.py --offline` reproduces the committed
outputs exactly: `git status` showed no changes in `data/clean/` or `figures/`.

Reported by Om:

> Final-results reproduction (2026-11-30, run by Om): On a second machine (Python 3.15.0, unpinned package versions), all four pipeline commands were rerun at the final version. 93 of 95 tests passed; the 2 failures were the environment tests flagging the different Python and package versions. Seven output files differed from the committed versions only at floating-point level (maximum relative difference 1.9e-12); a text-column difference in alldays_interactions.csv was a comparison artifact (matching empty cells), confirmed by a direct check showing 0 differences.

---

## Limitations from these checks
- The exact date of the Treasury funds' NAV pricing change is not documented; the 3pm
  benchmark pricing and the January 2021 break are each documented, but not linked by a
  dated filing.
- 2026 bond-market holidays are not yet in SIFMA's archive.
- Closing prices occasionally print at outlier levels (section 5); these are kept as the
  official closes.
- Fund history and mandate changes were not audited in full. Known changes: IGSB
  previously traded as CSJ (renamed around 2018; its price and NAV histories are
  continuous from 2015), and SUB switched benchmarks on 2021-09-15, from the S&P Short
  Term National AMT-Free Municipal Bond Index to an ICE index. Benchmark or mandate
  changes within the sample could affect individual funds.
