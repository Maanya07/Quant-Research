# Q&A prep: the 10 hardest questions

Who answers follows the split in the deck: **Maanya** takes method, results and robustness; **Om**
takes data checks, the Treasury problem, the change log and sources. Each answer gives a short
version to say out loud, the evidence behind it, and the backup slide to put up. Every number is
from the repo at the `final-results` tag (the baseline tag only where marked); `sources.md` maps
each one to its file and column.

---

## 1. Why did you exclude the Treasury events? Isn't that cherry-picking?

**Answers: Om. Show slides 15 to 19.**

**Say:** Before 2021, Treasury fund NAVs were built from 3pm bond prices, an hour before the ETF's
4pm close. Any move in that hour showed up as a fake gap, so those discounts were a measurement
problem, not a market signal. We flagged the 44 affected events, kept the 6 inside the March to
April 2020 credit-stress window, and report the flagged ones separately. Removing them didn't change
the calm result: median 0.99 before and after, aggregate 0.81 before and after.

**Evidence:**
- TLT's premium swings (SD) fell from 0.183% to 0.038% after 2021-01-11, and IEF's from 0.055% to
  0.017%. SHY barely moved (0.85 of its earlier level), and no credit, muni or EM fund shows the break
  (`docs/data_checks.md` section 1, Evidence 1).
- Before the break, next-day NAV made up the whole Treasury gap (NAV slope 0.95 for TLT); after, the
  TLT slope is -0.32 (Evidence 3).
- TLT's and IEF's annual reports say the benchmark used a 3pm pricing time until March 1, 2021. There
  is no second break when the index itself moved to 4pm on December 1, 2023: TLT's SD went from 0.038%
  to 0.039% (Falsification check).
- 44 flagged events (TLT 42, IEF 2), all from 2015-01-13 to 2020-10-30 (`treasury_flagged_summary.csv`).
- 2022 rate stress has no Treasury events at all, so the treatment cannot touch the headline's
  rate-shock side (`event_counts.csv`).

**Be honest about:** the change log says this was *not* decided before the affected results were
seen ("No. Decided from data-quality evidence, not from its effect on results."). And the exact date
the funds' own NAV pricing switched is undocumented: the break is 2021-01-11, the benchmark change
March 1, 2021.

---

## 2. Didn't you change your methods after seeing the results?

**Answers: Om. Show slides 31 and 22.**

**Say:** Yes, twice, and both are in the change log with that admission. The spec was signed after
the first results existed. We moved from the mean to the median and aggregate share after seeing
that a few extreme events swung the mean. We excluded the Treasury timing artifacts after the data
checks found them. What didn't change: the question, the event rule, the four predictors and the
stress windows. And the headline holds under the original measure too.

**Evidence:**
- Change log (`spec.md`): the spec was signed after the Day 2 results existed (made before results:
  "No"); the switch to median, aggregate share and bp contributions ("No"); the Treasury treatment
  ("No. Decided from data-quality evidence"); Newey-West next to Driscoll-Kraay ("No").
- The disclosure in `docs/price_share_robustness.md`, quoted on slide 22: the switch "was logged in
  `spec.md` at 19:56 on 2026-11-30, after the original mean results were seen and before the robust
  results existed (committed 20:04)."
- The original measures still give the same ordering. Mean share: calm 0.34 vs 2022 -1.70. The
  spec's own regression: rate stress -1.93 (SE 0.76, p 0.013) (`price_share_robust.csv`,
  `robustness_regressions.csv`).
- `spec.md` section 10: "No other predictors are added after results are seen."

---

## 3. How many independent episodes are behind the rate-stress result?

**Answers: Maanya. Show slides 21 and 25.**

**Say:** Really one: the 2022 rate shock. Inside it there are 48 narrowed events spread over 28
calendar weeks, across investment-grade, high-yield, muni and EM funds. Our intervals resample whole
weeks, so they count weeks rather than events. But weeks in one year are still one macro regime, which
is why "the rate-shock result rests on one episode" is a stated limitation on slide 8.

**Evidence:**
- 2022 rate stress: 48 narrowed events in 28 weeks (`price_share_robust.csv`); 56 events in 29 weeks
  before the narrowing filter (`event_counts.csv`). No Treasury events.
- Intervals: 10,000 calendar-week bootstrap resamples, seed 42 (`docs/price_share_robustness.md`).
- The rate-stress regression coefficient is negative in all 5 checks and below p = 0.05 in 3
  (`robustness_regressions.csv`). That is stability across specifications, not more independent
  episodes.

---

## 4. Why isn't the mean price share your headline?

**Answers: Maanya. Show slide 22.**

**Say:** Price share is a ratio: price move divided by gap change. When price and NAV both move a
lot and the gap barely changes, one event can produce a huge number. On 6 March 2020, LQD's price fell
873 bp and NAV 900 bp, the gap closed only 27 bp, and its price share was -31.8. A handful of events
like that drag the mean around. The median and aggregate share don't have that problem. We still
report the mean, and it tells the same calm-vs-2022 story.

**Evidence:**
- Final results: mean -0.48 vs median 0.79 across 192 narrowed events (`price_share_robust.csv`).
- Across the robustness checks the median stays between 0.76 and 0.87; the mean ranges from -0.48 to
  0.43 (`docs/results.md` section 7).
- In the original results the gap was mean -0.20 vs median 0.80 (`docs/price_share_robustness.md`).
- Calm vs 2022 under the mean: 0.34 vs -1.70.

---

## 5. The 2022 median and aggregate intervals include zero. Is the rate-shock result real?

**Answers: Maanya. Show slides 6, 7 and 26.**

**Say:** We don't claim the 2022 price share is significantly negative. The claim is about what
moved. In 2022, NAV fell 95.0 bp on average, with an interval of 38.7 to 150.8 that clears zero,
while the price change (-32.1, interval -88.9 to 27.6) could be zero. In calm markets it's the
reverse: the price rose 49.0 bp (interval 27.0 to 70.2) while NAV barely moved (11.5, interval -8.3
to 32.6). And calm sits above 2022 under all three summaries.

**Evidence:**
- Contributions and bootstrap intervals: `price_share_robust.csv`, rows conditions = calm and rate
  stress.
- 2022 median -0.67 [-1.45, 0.67], aggregate -0.51 [-1.49, 0.42]; calm median 0.99 [0.71, 1.37],
  aggregate 0.81 [0.46, 1.14].
- Rate stress is negative in all 5 regression checks, significant in 3 (`robustness_regressions.csv`).

**Be honest about:** many comparisons were run, so `docs/results.md` (section 9) calls the
rate-stress and muni findings "associations to examine further, not confirmed effects."

---

## 6. Isn't the 2022 result obvious? Bond prices fell, so of course NAV fell.

**Answers: Maanya. Show slide 30.**

**Say:** Both fell; the question is which one moved more relative to the gap. NAV fell 95.0 bp
against 32.1 for the price, so the gap closed because NAV caught down to the price, not because the
price bounced. That is the stale-price-tag story. And it matters for anyone who bought the discount:
in 2022 the discount shrank, but the price still fell.

**Evidence:**
- Exploratory dollar outcomes per $100 of starting NAV over 5 days (`exploratory_group_dollar_outcomes.csv`,
  labeled exploratory): the discount shrank by about the same amount in every condition (calm
  -$0.58, 2022 rate stress -$0.53, 2020 credit stress -$0.66), but in 2022 the price fell $0.38
  and NAV $0.91, while in calm markets the price rose $0.43.

---

## 7. Can I trade on this? Is it a forecast?

**Answers: Maanya. Show slide 8.**

**Say:** No. Everything here is an association in past data. We never tested it on dates the
analysis hadn't seen, we ignore trading costs, and the stress windows are calendar periods we can
only label in hindsight. In our own results doc's words, we have not demonstrated reliable
prediction.

**Evidence:**
- `docs/results.md`, opening: "There was no out-of-time evaluation, so nothing here measures
  forecasting accuracy on unseen dates. We have not demonstrated reliable prediction."
- Credit stress is 2020-03-01 to 2020-04-30 and rate stress is calendar 2022 (`spec.md` section 10):
  they are labels for known episodes, not signals available in real time.
- The closing price is the last trade, not the 4pm bid/ask midpoint, and NAV and the close are not
  struck at the same moment (`docs/results.md` section 9).

---

## 8. March 2020 was the biggest bond dislocation in years. Why are your credit-stress results so weak?

**Answers: Maanya. Show slides 25 and 26.**

**Say:** Because it's short: 16 narrowed events in 7 weeks. The median interval runs from -9.48 to
2.95, so the data can't tell us much either way. We say "too few to test" rather than reading
anything into it.

**Evidence:**
- Credit stress: median 1.17 [-9.48, 2.95], aggregate 0.63 [-8.29, 2.08], 16 events in 7 weeks
  (`price_share_robust.csv`); 22 events before the narrowing filter (`event_counts.csv`).
- Regression coefficient -5.20 (p 0.315); in check R4 the before-3/23 estimate is -15.55 (p 0.041)
  but rests on 6 events in 3 weeks (`robustness_regressions.csv`, `docs/results.md` section 7).
- H3 (more NAV closing in credit stress) is graded "Not supported; underpowered". In the all-days
  regressions munis go the opposite way: implied share 1.40 in credit stress vs 0.00 in calm
  (`alldays_interactions.csv`).

---

## 9. How do you know your data are right?

**Answers: Om. Show slides 14, 13 and 32.**

**Say:** Seven checks, no data errors. We confirmed odd closing prices against the WSJ, filled two
missing distributions from iShares' own records, matched every bond-market holiday to SIFMA, kept
the raw NAV files byte-for-byte with checksums, and rebuilt the outputs on a second machine. As a
sense check, our Treasury NAV-on-price slope is 0.951 against Shim and Todorov's 0.941.

**Evidence:**
- `docs/data_checks.md` summary: 7 checks; only the Treasury break changed the analysis.
- Price spikes (MUB twice, SHY once) confirmed as real closes; SUB's two missing March and April 2016
  distributions confirmed and supplemented (SHYG has 2 supplements too); EMB's extra December 2024
  distribution is real; Columbus Day and Veterans Day closures for 2015-2025 match SIFMA.
- `data/raw/nav/SOURCES.md`: NAV files retrieved 2026-11-19, unmodified, with SHA-256 checksums.
- Reproducibility: final outputs come from Python 3.13.5 with pinned packages (`README.md`). The
  baseline was regenerated on Om's machine (Python 3.15.0) with floating-point differences only
  (commit 781a117).
- Validation: `validation_regressions.csv` (Treasury 0.951 vs 0.941; high yield 0.459 vs 0.545).

**Don't claim:** an exact digit-level agreement between machines. No repo file states one.

---

## 10. Why only iShares, and can two funds really stand for munis?

**Answers: Om. Show slides 13 and 33.**

**Say:** iShares publishes the same NAV file format for every fund, which made a clean, free,
reproducible pipeline possible. The cost is a single issuer, which we list as a limitation. Munis are
the weakest category: two funds that behave differently, so muni results are leads, not conclusions.

**Evidence:**
- `spec.md` section 4: all funds are iShares "so every NAV file has the same format"; single issuer
  is a listed limitation (section 14; `docs/results.md` section 9).
- SUB's same-day NAV-on-price slope is 0.21 against MUB's 0.53 (`validation_regressions.csv`, by fund),
  so the muni category pools two quite different funds.
- SUB switched benchmarks on 2021-09-15, and the fund-history audit is not complete
  (`docs/data_checks.md`, Limitations).
