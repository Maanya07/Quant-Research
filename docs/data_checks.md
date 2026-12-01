# Data checks

## 1. Treasury premium break, 2021-01-11

### Summary
The daily premium/discount of the intermediate and long Treasury funds (IEF, TLT) became
much less volatile on 2021-01-11, with no change in its average. The size of the drop
scales with duration, it happens within about a week, and it does not appear in the
credit, muni or EM funds. This pattern points to a change in how the Treasury funds'
gaps were measured (most likely the timing of NAV pricing relative to the 4 p.m. close),
not a change in market conditions. iShares documents show its Treasury funds moved to
"4 PM" benchmark pricing in early 2021, which supports this explanation, but no filing
confirming the exact date of a NAV change was found.

### Evidence 1: Before vs. after, all funds
Daily premium/discount, 2020-07-01 to 2021-01-08 (before) vs. 2021-01-11 to 2021-06-30 (after):

| Fund | Category | Mean before | SD before | Mean after | SD after | SD after ÷ before |
|---|---|---|---|---|---|---|
| SHY | Treasury (short) | 0.012% | 0.013% | 0.013% | 0.011% | 0.85 |
| IEF | Treasury (intermediate) | 0.017% | 0.055% | 0.019% | 0.017% | **0.31** |
| TLT | Treasury (long) | 0.040% | 0.183% | 0.026% | 0.038% | **0.21** |
| LQD | Investment grade | 0.247% | 0.191% | 0.059% | 0.118% | 0.62 |
| IGSB | Investment grade | 0.093% | 0.054% | 0.060% | 0.037% | 0.69 |
| HYG | High yield | 0.266% | 0.291% | 0.098% | 0.150% | 0.52 |
| SHYG | High yield | 0.307% | 0.232% | 0.145% | 0.116% | 0.50 |
| MUB | Muni | 0.223% | 0.111% | 0.175% | 0.090% | 0.81 |
| SUB | Muni | 0.299% | 0.073% | 0.273% | 0.055% | 0.75 |
| EMB | Emerging markets | 0.365% | 0.249% | 0.306% | 0.280% | 1.12 |

- **Treasuries:** IEF and TLT spreads fell by about 70% and 80% with averages unchanged.
  SHY barely changed. The drop scales with duration (SHY < IEF < TLT), which is what a
  timing mismatch would produce: longer-duration bonds move more between an earlier
  pricing time and the 4 p.m. close.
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

### Ruled out: change of listing exchange
A change of primary listing exchange can change how closing prices are set, but neither
fund moved near 2021-01-11:
- TLT moved from NYSE Arca to Nasdaq on 2016-02-02:
  https://miaxglobal.com/alert/2016/02/01/market-underlying-security-used-openings-miax-symbols-mchi-and-tlt
- IEF and SHY moved from NYSE Arca to Nasdaq around 2017-08-01:
  https://www.businesswire.com/news/home/20170630005445/en/BlackRock-Transition-Primary-Listing-Venue-50-iShares

### Documentation search
- **SEC EDGAR full-text search** (iShares Trust, CIK 1100663, 2020-11-01 to 2021-02-28):
  searched generic phrases ("valuation time", "4:00 p.m." + "net asset value",
  "pricing service" + Treasury, "time of valuation"), then by fund name for TLT, IEF and
  SHY, with a script that screened every hit for mentions of those funds. No prospectus
  supplement announcing a valuation or NAV-timing change was found. Generic phrases like
  "4:00 p.m." appear as standard language across nearly all iShares prospectuses.
- The one hit mentioning both "4:00 p.m." and "3:00 p.m." (497 filed 2021-02-26,
  https://www.sec.gov/Archives/edgar/data/1100663/000119312521060064/d113813d497.htm)
  is the MUB prospectus; "3:00 p.m." refers to creation-unit settlement deadlines, not
  NAV timing.
- iShares benchmark history (supporting): Before 2021-03-01, the benchmarks of iShares' Treasury funds used the ICE index's standard pricing time of 3pm. From 2021-03-01 to 2023-11-30 they used a custom 4pm pricing variant, and from 2023-12-01 ICE's standard pricing time itself moved to 4pm. Sources:
TLT annual shareholder report (2026-02-28): https://www.ishares.com/us/literature/annual-report/ar-tlt-en.pdf
IEF annual shareholder report (2026-02-28): https://www.ishares.com/us/literature/annual-report/ar-ief-en.pdf
The same benchmark history appears for IEI and GOVT (summary prospectuses above).

Conclusion: Until March 2021, TLT's and IEF's benchmarks priced bonds at 3pm, one hour before the 4pm ETF close, after which iShares switched to 4pm pricing. The data test independently shows next-day NAV making up about 95–107% of the Treasury gap before the break and none of TLT's after, so the evidence strongly supports a 3pm-to-4pm timing change. One gap remains: the benchmark switch (March 1, 2021) comes seven weeks after the observed break (January 11, 2021), so the exact date of the change in the funds' own NAV pricing is not documented. Finding when ICE launched the 4pm variant was not pursued, since the two fund reports already settle the mechanism.

### Direct data test
**[PENDING]** If NAV was priced before the 4 p.m. close, today's gap should predict
tomorrow's NAV return (NAV "catches up"). Test: correlation and slope of the next-day
NAV return on today's log gap, 2018–2019 vs. 2021-02 to 2023, for TLT, IEF, SHY, LQD,
HYG and MUB. Prediction under the timing explanation: strong for TLT/IEF before and
near zero after; positive in both periods for the credit and muni funds.

### Impact on the project
- **Main analysis likely unaffected:** the credit, muni and EM funds do not show the break.
- **Treasury events are affected:** all 50 primary Treasury events (TLT 46, IEF 4,
  SHY 0) predate the break. Before 2021, TLT's typical gap swing (SD 0.18%) was close
  to the −25bp event threshold, so many of these events are likely timing artifacts.
  The March 2020 events are real (TLT's −4.98% on 2020-03-11 is far beyond timing noise).
- **Strengthens H5:** after the break, with clean measurement, Treasury funds produce
  zero primary events.
- **Treatment:** see the change log in spec.md. Pre-2021 Treasury events outside the
  credit-stress window are excluded from price-share comparisons, and the Treasury
  all-days regressions are split at 2021-01-11.









## 2. SUB snapshot





## 3. SUB dividends




## 4. EMB extra dividend (see results.md)
EMB has one more distribution since 2015 than the other funds (143 vs 142). The extra one
is 2024-12-30, a third December 2024 income distribution that appears in iShares'
official distribution record, so it's a real payment, not a duplicate. No correction
needed. (Source: docs/results.md, item 6.)



## 5. Price spikes
MUB 2016-07-07: Close of 115.19 confirmed by WSJ, which matches Yahoo. The close equals the day's high, about 1% above the open (114.02) and low (113.97), and reverts the next day (113.98), consistent with an anomalous closing trade. Kept as the official close; it's a premium day, so it can't create a discount event.

MUB 2018-10-23: Close of 108.15 confirmed by WSJ, which matches Yahoo. The close equals the day's high, about 0.85% above the open (107.24) and low (107.20), and reverts the next day (107.32), the same pattern as 2016-07-07. Kept as the official close; it's a premium day, so it can't create a discount event.

SHY 2017-10-04: Close of 84.55 confirmed by WSJ, which matches Yahoo. The close equals the day's high, about 0.2% above the open (84.38) and low (84.35), and reverts the next day (84.37), the same pattern as the two MUB cases. Kept as the official close; it's a premium day, so it can't create a discount event.

Summary: All three spikes are real official closes, not data errors. No price exclusions were added.





## 6. Veterans Day 2017

