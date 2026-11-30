# Data checks

## 1. Treasury premium break, 2021-01-11
**Finding:** The spread of the daily premium dropped sharply on 2021-01-11 for IEF
(0.055% → 0.017%) and TLT (0.183% → 0.038%), with averages unchanged. SHY barely moved
(0.013% → 0.011%). The drop scales with duration. TLT's weekly 10-day rolling spread fell
from about 0.10–0.23% to about 0.02–0.05% within two weeks and stayed low through the
February 2021 Treasury selloff.
**Other funds:** Credit funds' spreads fell less (to 0.50–0.69× of before) and their
averages fell, consistent with fading post-Fed premiums from late 2020. EMB's spread rose.
LQD/HYG weekly check: [gradual or sudden?]
**Ruled out:** Change of listing exchange. TLT moved from NYSE Arca to Nasdaq on
2016-02-02 (https://miaxglobal.com/alert/2016/02/01/market-underlying-security-used-openings-miax-symbols-mchi-and-tlt);
IEF and SHY moved around 2017-08-01
(https://www.businesswire.com/news/home/20170630005445/en/BlackRock-Transition-Primary-Listing-Venue-50-iShares).
**Hypothesis (unconfirmed):** a change in NAV calculation timing for Treasury funds.
**Documentation search:** [what you searched and what you found, with links]
**Proposed treatment:** see change log

LQD/HYG weekly check: No sustained drop. Both spreads rose during the late February to March 2021 selloff (LQD to about 0.20%, HYG to about 0.25% the week of 2021-03-07), while TLT's stayed around 0.03–0.05% over the same weeks. The break is specific to the Treasury funds.




## 2. SUB snapshot
## 3. SUB dividends
## 4. EMB extra dividend (see results.md)


## 5. Price spikes
MUB 2016-07-07: Close of 115.19 confirmed by WSJ, which matches Yahoo. The close equals the day's high, about 1% above the open (114.02) and low (113.97), and reverts the next day (113.98), consistent with an anomalous closing trade. Kept as the official close; it's a premium day, so it can't create a discount event.

MUB 2018-10-23: Close of 108.15 confirmed by WSJ, which matches Yahoo. The close equals the day's high, about 0.85% above the open (107.24) and low (107.20), and reverts the next day (107.32), the same pattern as 2016-07-07. Kept as the official close; it's a premium day, so it can't create a discount event.

SHY 2017-10-04: Close of 84.55 confirmed by WSJ, which matches Yahoo. The close equals the day's high, about 0.2% above the open (84.38) and low (84.35), and reverts the next day (84.37), the same pattern as the two MUB cases. Kept as the official close; it's a premium day, so it can't create a discount event.

Summary: All three spikes are real official closes, not data errors. No price exclusions were added.



## 6. Veterans Day 2017