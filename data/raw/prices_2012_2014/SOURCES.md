# 2012-2014 prices and distributions: provenance

Used only by version 2, test D (spec.md section 18.6). Kept apart from data/raw/prices/, which holds
the 2015-2026 snapshot.

Retrieved: 2026-12-30 (19:09 EST) from Yahoo Finance through yfinance 1.8.0, after the plan was
committed (fbd36f2, 2026-12-30 19:06 EST).

- Closes: `yf.download(ticker, start="2012-01-02", end="2015-01-01", auto_adjust=False, actions=False)`,
  column `Close`, passed through `merge_data.normalize_close`.
- Distributions: `yf.Ticker(ticker).history(start="2012-01-02", end="2015-01-01", auto_adjust=False,
  actions=True)`, column `Dividends`, nonzero rows, passed through `merge_data.normalize_dividends`.
- Source pages: `https://finance.yahoo.com/quote/<TICKER>/history/`

| File | Rows | Dates | Bytes | SHA-256 |
|---|---|---|---|---|
| EMB_close.csv | 754 | 2012-01-03 to 2014-12-31 | 22016 | f8f58452140693b620ee6c2ff6dfa966c018743768ce7a4751eacaf0ff0c9091 |
| EMB_dividends.csv | 35 | 2012-02-01 to 2014-12-24 | 595 | 4dc205d870b38bc8074ba81bcfdf58de8b084bf92e58f4d9eac2cc45c869ed25 |
| HYG_close.csv | 754 | 2012-01-03 to 2014-12-31 | 21309 | 57ee3d1ec156d477975c72ca453999a9e21736593f1b26c9fa73ed30089ef968 |
| HYG_dividends.csv | 35 | 2012-02-01 to 2014-12-24 | 599 | 6d1fcd23eb62c7e6f410f1685f9ad10b3f18c17617420eb536c866b17c803032 |
| IGSB_close.csv | 754 | 2012-01-03 to 2014-12-31 | 21721 | 0c39d1271eadb7b5069655cdf01abb1fe918fec82c8c63e95ace22a00edb4ef6 |
| IGSB_dividends.csv | 35 | 2012-02-01 to 2014-12-24 | 622 | 97707603fbf122b721e307e66684231a915c191a951ea6788cdc44f9d9db3077 |
| LQD_close.csv | 754 | 2012-01-03 to 2014-12-31 | 21974 | 3720e2a875493af24696bf29d68cac36610f158a873ecaf0f145f17695f8868e |
| LQD_dividends.csv | 35 | 2012-02-01 to 2014-12-24 | 600 | 9713bc39639d7e0e78265e69d822485b20f3b773e64f1cae46dda1e2a11d0cf7 |
| MUB_close.csv | 754 | 2012-01-03 to 2014-12-31 | 22083 | 0f637ed1fc67a56a191d14a254690942b8cf1c9e207214a6149a1a2c311ef974 |
| MUB_dividends.csv | 35 | 2012-02-01 to 2014-12-24 | 598 | 1eaed417dc9b78921d8fc64a98baab22bb6b0b88d1f1b793afb9872628820a98 |
| SUB_close.csv | 754 | 2012-01-03 to 2014-12-31 | 22139 | bddb5fd08276cfe39e33964d0a4b84ed14299f7f020ae5db397afd3d7b6d41c3 |
| SUB_dividends.csv | 35 | 2012-02-01 to 2014-12-24 | 600 | c71c509e5be8bb82710fbfae5a95e9ba548c146d769db5b0fee1ad9721c61f91 |

## Checks made before any outcome was computed (spec.md 18.6)

1. **Holidays.** SIFMA's archive of holiday recommendations lists full closes on Columbus Day and
   Veterans Day on 2012-10-08, 2012-11-12, 2013-10-14, 2013-11-11, 2014-10-13 and 2014-11-11, the same
   dates as `merge_data.bond_market_holidays`. On every other full close (including Hurricane Sandy,
   2012-10-30) the stock market was closed too, so no other day is dropped. On 2012-10-29 SIFMA
   recommended an early close and stocks did not trade.
   Source: https://www.sifma.org/wp-content/uploads/2017/08/Misc-US-Historical-Holiday-Market-Recommendations-SIFMA.pdf
   (SHA-256 b180ccbc97d74a282b7f5f7aaa97929d7eff6f8dc3c64721b7d26577bbc150b9, read 2026-12-30, not stored here).
2. **Units.** Median close / NAV: HYG 1.0031, LQD 1.0017, IGSB 1.0009, MUB 1.0012, SUB 1.0012,
   EMB 1.0041. All lie between 0.98 and 1.02. Yahoo lists one split for these funds, IGSB 2-for-1 on
   2018-08-08; Yahoo's closes and the iShares NAVs are both already adjusted for it.
3. **Distributions.** Yahoo has 35 per fund and the iShares files have 36. The missing one is ex-date
   2012-11-01 for all six funds. It is added from
   data/corrections/dividend_supplements_2012_2014.csv. All others match within $0.0006.
4. **IGSB (formerly CSJ).** Yahoo's IGSB series has a close on all 754 dates on which HYG and LQD both
   do, so its history counts as continuous. Yahoo returns nothing for CSJ, and it is not needed.

The NAV files have a NAV on every date with a close. Weekend NAVs (IGSB 2013-06-30; EMB 2013-06-30 and
2013-08-31) have no close and are dropped by the join.
