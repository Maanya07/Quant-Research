# 10-year Treasury yield: provenance

Used only by version 2, test B (spec.md section 18.4). Saved once and never refreshed.

Retrieved: 2026-12-30 (19:09 EST) from FRED, Federal Reserve Bank of St. Louis. Unmodified download.

Series: DGS10, market yield on US Treasury securities at 10-year constant maturity, daily, percent.
Original source: Board of Governors of the Federal Reserve System, H.15 Selected Interest Rates.

| File | Source URL | Bytes | SHA-256 |
|---|---|---|---|
| DGS10.csv | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10&cosd=2014-12-01&coed=2026-11-18 | 49471 | 3cfcb9e4df4b67aab4b5be36e2fb0b8657890705de8fd1304b949f3c1eb6ec48 |

Coverage: 2014-12-01 to 2026-11-18, 3123 weekdays, 130 of them with no value (market holidays).
Nothing is filled.

## Time of day at which the yield is observed (read 2026-12-30)

- US Treasury, yield curve methodology page: the input quotes are "obtained by the Federal Reserve Bank
  of New York at or near 3:30 PM each trading day", and are indicative bid-side quotes, not trades.
  https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology
- Federal Reserve H.15: describes "closing market bid yields" and gives no time of day.
  https://www.federalreserve.gov/releases/h15/
- FRED's series page gives no time and refers to the two pages above.

The Treasury text is the current one. We could not read the description in force before the December
2021 change of method, so the 3:30 PM time is confirmed only for the current method. The yield is
therefore observed about half an hour before the 4pm stock-market close.
