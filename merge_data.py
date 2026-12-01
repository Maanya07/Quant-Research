"""
merge_data.py  -  Day 1 merge script for the bond ETF discount project.

What it does
  1. Reads each fund's iShares NAV download (the "Historical" sheet).
  2. Reads RAW closing prices and dividends (yfinance, auto_adjust=False) from the cache in
     data/raw/prices/; downloads and overwrites that cache only with --refresh.
  3. Joins price and NAV by date, drops bond-market holidays, moves any dividend that
     falls on a dropped day to the next trading day.
  4. Computes the daily discount (close / NAV - 1) and log gap (ln(close / NAV)).
  5. Flags large-discount events per spec.md section 8:
       event     primary: discount <= -0.25% (same for every fund)
       event_q5  robustness: discount <= the fund's own full-sample 5% quantile (look-ahead)
     Both use the same rules: only the first qualifying session of a continuous episode,
     the previous event at session t-6 or earlier, and at least 5 sessions of data before
     and after the event.
  6. Writes a validation report and one discount chart per fund.

Folder layout (relative to where you run it)
  data/raw/nav/      one iShares download per fund, RENAMED to start with the ticker,
                     e.g. LQD.xls, HYG.xlsx, or LQD.csv if you re-saved it
  data/raw/prices/   filled automatically with cached yfinance pulls
  data/corrections/  documented fixes applied at processing time (raw files stay untouched):
                     price_exclusions.csv, dividend_supplements.csv
  data/clean/        outputs: panel.csv, events.csv, validation_report.txt
  figures/           outputs: discount_<TICKER>.png

Usage
  python merge_data.py              # default: cached prices in data/raw/prices/ only, no network
  python merge_data.py --refresh    # downloads prices from yfinance and OVERWRITES the cache
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

TICKERS = ["SHY", "IEF", "TLT", "LQD", "IGSB", "HYG", "SHYG", "MUB", "EMB", "SUB"]
CATEGORY = {                      # spec.md section 4
    "SHY": "Treasury", "IEF": "Treasury", "TLT": "Treasury",
    "IGSB": "Investment grade", "LQD": "Investment grade",
    "SHYG": "High yield", "HYG": "High yield",
    "SUB": "Muni", "MUB": "Muni",
    "EMB": "Emerging markets",
}
START = "2015-01-01"
END = "2026-11-18"                # frozen snapshot end (spec.md section 5); applied to NAV and prices
EVENT_THRESHOLD = -0.0025         # primary event: discount <= -0.25% (spec.md section 8)
EVENT_PCT = 0.05                  # robustness event_q5: bottom 5% of the fund's own full sample
MIN_SPACING = 6                   # previous event at session t-6 or earlier
EDGE = 5                          # sessions of data required before and after an event

SS_NS = "urn:schemas-microsoft-com:office:spreadsheet"


# --------------------------------------------------------------------------- NAV files

def load_ishares_nav(path: str | Path) -> pd.DataFrame:
    """Return a DataFrame with columns [date, nav], sorted by date, from an iShares download.

    Handles: real Excel files (.xlsx/.xls), the old XML "SpreadsheetML" format iShares
    often serves with a .xls extension, and CSVs you re-saved yourself.
    """
    path = Path(path)
    if path.suffix.lower() == ".csv":
        return _standardize_nav(pd.read_csv(path))

    raw = path.read_bytes()
    if raw.lstrip()[:5] == b"<?xml" or SS_NS.encode() in raw[:2000]:
        return _standardize_nav(_read_spreadsheetml_sheet(raw, "Historical"))

    return _standardize_nav(pd.read_excel(path, sheet_name="Historical"))


def _read_spreadsheetml_sheet(raw: bytes, sheet_name: str) -> pd.DataFrame:
    text = raw.decode("utf-8-sig", errors="replace")
    # iShares files sometimes contain bare "&" characters, which break XML parsers.
    text = re.sub(r"&(?!(?:amp|lt|gt|quot|apos);|#\d+;|#x[0-9a-fA-F]+;)", "&amp;", text)
    root = ET.fromstring(text)

    for ws in root.iter(f"{{{SS_NS}}}Worksheet"):
        if ws.get(f"{{{SS_NS}}}Name", "").strip().lower() != sheet_name.lower():
            continue
        rows = []
        for row in ws.iter(f"{{{SS_NS}}}Row"):
            cells: list[str | None] = []
            for cell in row.findall(f"{{{SS_NS}}}Cell"):
                idx = cell.get(f"{{{SS_NS}}}Index")      # SpreadsheetML can skip empty cells
                if idx is not None:
                    cells.extend([None] * (int(idx) - 1 - len(cells)))
                data = cell.find(f"{{{SS_NS}}}Data")
                cells.append(data.text if data is not None else None)
            rows.append(cells)

        header_i = next((i for i, r in enumerate(rows)
                         if any(c and "nav" in c.lower() for c in r)), None)
        if header_i is None:
            raise ValueError(f"No header row containing 'NAV' in sheet '{sheet_name}'")
        header = [c.strip() if c else f"col{j}" for j, c in enumerate(rows[header_i])]
        body = [r + [None] * (len(header) - len(r)) for r in rows[header_i + 1:]]
        return pd.DataFrame([r[:len(header)] for r in body], columns=header)

    raise ValueError(f"No worksheet named '{sheet_name}' found")


def _standardize_nav(df: pd.DataFrame) -> pd.DataFrame:
    cols = {c: str(c).strip().lower() for c in df.columns}
    date_col = next((c for c, l in cols.items() if "as of" in l or l == "date" or "date" in l), None)
    nav_col = next((c for c, l in cols.items() if "nav per share" in l), None) \
        or next((c for c, l in cols.items() if "nav" in l), None)
    if date_col is None or nav_col is None:
        raise ValueError(f"Could not find date and NAV columns. Columns were: {list(df.columns)}")

    out = pd.DataFrame({
        "date": pd.to_datetime(df[date_col], errors="coerce", format="mixed"),
        "nav": pd.to_numeric(df[nav_col].astype(str).str.replace(",", "").str.strip(),
                             errors="coerce"),
    })
    out = out.dropna()
    out["date"] = out["date"].dt.normalize()
    out = out.drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)
    return out


# --------------------------------------------------------------------------- prices

def normalize_close(raw: pd.DataFrame) -> pd.Series:
    """Pull the RAW 'Close' column out of a yfinance download (never 'Adj Close')."""
    if isinstance(raw.columns, pd.MultiIndex):
        close = raw.xs("Close", axis=1, level=0)
    else:
        close = raw["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    idx = pd.DatetimeIndex(close.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    close = pd.Series(close.to_numpy(dtype=float), index=idx.normalize(), name="close")
    return close.dropna()


def normalize_dividends(divs: pd.Series) -> pd.Series:
    """Ex-dividend dates as tz-naive dates, amounts summed per day."""
    if divs is None or len(divs) == 0:
        return pd.Series(dtype=float, index=pd.DatetimeIndex([]), name="div")
    idx = pd.DatetimeIndex(divs.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    s = pd.Series(np.asarray(divs, dtype=float), index=idx.normalize(), name="div")
    return s.groupby(level=0).sum()


def fetch_prices(ticker: str, start: str, cache_dir: Path, offline: bool):
    """Return (close, dividends) for a ticker, using/refreshing the local cache."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    close_f = cache_dir / f"{ticker}_close.csv"
    div_f = cache_dir / f"{ticker}_dividends.csv"

    if not offline:
        import yfinance as yf  # imported here so offline runs work without it installed
        raw = yf.download(ticker, start=start, auto_adjust=False, actions=False, progress=False)
        if raw is None or raw.empty:
            raise RuntimeError(f"yfinance returned no price data for {ticker}")
        close = normalize_close(raw)
        divs = normalize_dividends(yf.Ticker(ticker).dividends)
        close.rename_axis("date").to_csv(close_f)
        divs.rename_axis("date").to_csv(div_f)
        (cache_dir / f"{ticker}_pulled_on.txt").write_text(dt.date.today().isoformat())

    if not close_f.exists():
        raise FileNotFoundError(f"No cached prices for {ticker}. Run once with --refresh to download them.")
    close = pd.read_csv(close_f, parse_dates=["date"]).set_index("date")["close"]
    divs = (pd.read_csv(div_f, parse_dates=["date"]).set_index("date")["div"]
            if div_f.exists() else normalize_dividends(None))
    return close, divs


# --------------------------------------------------------------------------- corrections
# Documented corrections live in data/corrections/ and are applied here, at processing
# time. The raw caches in data/raw/ are never edited.

def load_corrections(path: Path, date_col: str) -> pd.DataFrame:
    """Read a corrections CSV (ticker + date column + notes); empty frame if absent."""
    if not path.exists():
        return pd.DataFrame(columns=["ticker", date_col])
    df = pd.read_csv(path, dtype={"ticker": str})
    df[date_col] = pd.to_datetime(df[date_col]).dt.normalize()
    return df


def apply_price_exclusions(close: pd.Series, ticker: str, exclusions: pd.DataFrame) -> pd.Series:
    """Drop listed (ticker, date) closes so they can never enter the merge, even if a
    NAV for that date is supplied later."""
    bad = set(exclusions.loc[exclusions["ticker"] == ticker, "date"])
    return close[~pd.DatetimeIndex(close.index).normalize().isin(bad)]


def apply_dividend_supplements(divs: pd.Series, ticker: str, supplements: pd.DataFrame) -> pd.Series:
    """Add verified distributions missing from the cache. An ex-date the cache already
    has is left alone, so a later re-pull that fills the gap cannot double count."""
    divs = normalize_dividends(divs)
    add = supplements[supplements["ticker"] == ticker]
    add = add[~add["ex_date"].isin(divs.index)]
    if add.empty:
        return divs
    extra = pd.Series(add["amount"].astype(float).to_numpy(), index=pd.DatetimeIndex(add["ex_date"]), name="div")
    return pd.concat([divs, extra]).groupby(level=0).sum().rename("div")


# --------------------------------------------------------------------------- calendar

def bond_market_holidays(start_year: int, end_year: int) -> set[pd.Timestamp]:
    """Days the US bond market is closed but stocks trade: Columbus Day and Veterans Day.

    Columbus Day = 2nd Monday of October. Veterans Day = Nov 11 if a weekday,
    the following Monday if it falls on a Sunday, none if it falls on a Saturday.
    Double-check against SIFMA's published calendar for your sample years.
    """
    days: set[pd.Timestamp] = set()
    for y in range(start_year, end_year + 1):
        oct1 = pd.Timestamp(y, 10, 1)
        first_monday = oct1 + pd.Timedelta(days=(0 - oct1.weekday()) % 7)
        days.add(first_monday + pd.Timedelta(days=7))

        vet = pd.Timestamp(y, 11, 11)
        if vet.weekday() < 5:
            days.add(vet)
        elif vet.weekday() == 6:
            days.add(vet + pd.Timedelta(days=1))
    return days


# --------------------------------------------------------------------------- merge

def merge_fund(ticker: str, close: pd.Series, nav: pd.DataFrame, divs: pd.Series,
               holidays: set[pd.Timestamp]) -> pd.DataFrame:
    """Join price and NAV for one fund, drop holidays, align dividends, compute the gap."""
    px = close.rename("close").rename_axis("date").reset_index()
    px["date"] = pd.to_datetime(px["date"]).dt.normalize()
    df = nav.merge(px, on="date", how="inner")
    df = df[~df["date"].isin(holidays)].sort_values("date").reset_index(drop=True)

    # Put each dividend on the first remaining trading day on or after its ex-date,
    # so a dividend on a dropped day is not silently lost.
    df["div"] = 0.0
    dates = df["date"].to_numpy()
    # Ex-dates before the first merged day are outside the sample: skip them rather than
    # letting searchsorted pile every earlier dividend onto row 0.
    for d, amt in normalize_dividends(divs).items():
        if len(dates) == 0 or np.datetime64(d) < dates[0]:
            continue
        i = np.searchsorted(dates, np.datetime64(d))
        if i < len(df):
            df.loc[i, "div"] += float(amt)

    df["discount"] = df["close"] / df["nav"] - 1.0
    df["log_gap"] = np.log(df["close"] / df["nav"])
    df.insert(0, "ticker", ticker)
    return df[["ticker", "date", "close", "nav", "div", "discount", "log_gap"]]


# --------------------------------------------------------------------------- events

def category_for(ticker: str) -> str:
    if ticker not in CATEGORY:
        raise KeyError(f"No category for {ticker}; add it to CATEGORY (spec.md section 4)")
    return CATEGORY[ticker]


def in_window(dates, start: str = START, end: str = END) -> np.ndarray:
    """True for dates inside [start, end] (inclusive)."""
    d = pd.DatetimeIndex(pd.to_datetime(dates)).normalize()
    return np.asarray((d >= pd.Timestamp(start)) & (d <= pd.Timestamp(end)))


def mark_events(discount, cutoff: float, min_spacing: int = MIN_SPACING, edge: int = EDGE) -> np.ndarray:
    """Event flags for ONE fund's discounts in session order (spec.md section 8).

    A session qualifies if discount <= cutoff. An episode is an unbroken run of qualifying
    sessions. A session is an event only if it is the first session of its episode, the
    previous event was at least `min_spacing` sessions earlier (t-6 or earlier for 6), and
    at least `edge` sessions exist before and after it. An episode whose first session fails
    any rule produces no event at all, and later days of the same episode never fire.
    Sessions that fail the rules do not block later events.
    """
    d = np.asarray(discount, dtype=float)
    n = len(d)
    qual = d <= cutoff
    starts = qual & ~np.r_[False, qual[:-1]]
    event = np.zeros(n, dtype=bool)
    last = None
    for i in np.flatnonzero(starts):
        if i < edge or i > n - 1 - edge:
            continue
        if last is not None and i - last < min_spacing:
            continue
        event[i] = True
        last = i
    return event


def flag_events(panel: pd.DataFrame, threshold: float = EVENT_THRESHOLD, pct: float = EVENT_PCT,
                min_spacing: int = MIN_SPACING, edge: int = EDGE) -> pd.DataFrame:
    """Add `event` (fixed threshold) and `event_q5` (each fund's own `pct` quantile, computed
    over that fund's rows in `panel`) plus `q5_threshold`. Same episode, spacing and edge
    rules for both. Sessions are a fund's own panel rows in date order."""
    out = []
    for _, g in panel.sort_values(["ticker", "date"]).groupby("ticker", sort=False):
        g = g.copy()
        q5 = g["discount"].quantile(pct)
        g["event"] = mark_events(g["discount"], threshold, min_spacing, edge)
        g["event_q5"] = mark_events(g["discount"], q5, min_spacing, edge)
        g["q5_threshold"] = q5
        out.append(g)
    return pd.concat(out).reset_index(drop=True)


# --------------------------------------------------------------------------- checks + plots

def validation_report(panel: pd.DataFrame, notes: list[str] | None = None) -> str:
    lines = ["VALIDATION REPORT", "=" * 60,
             f"Sample window: {START} to {END} (END applied to NAV and prices).",
             "Event rules (spec.md section 8; spec.md is an unsigned draft):",
             f"  event     (primary)    discount <= {EVENT_THRESHOLD:.2%}, same cutoff for every fund",
             f"  event_q5  (robustness) discount <= the fund's own full-sample {EVENT_PCT:.0%} quantile",
             "            (uses the whole sample, so it has look-ahead)",
             "  Both: only the first qualifying session of a continuous episode; previous event at",
             f"  session t-{MIN_SPACING} or earlier; at least {EDGE} sessions of data before and after.",
             "  An episode whose first session fails a rule produces no event. Sessions are the",
             "  fund's own panel rows (Columbus/Veterans Day already dropped).",
             "=" * 60]
    for t, g in panel.groupby("ticker"):
        worst = g.loc[g["discount"].idxmin()]
        lines += [
            f"{t} ({g['category'].iloc[0]}): {g['date'].min().date()} to {g['date'].max().date()}, "
            f"{len(g)} days, {int(g['event'].sum())} events, {int(g['event_q5'].sum())} event_q5",
            f"   duplicate dates: {int(g['date'].duplicated().sum())} | "
            f"missing values: {int(g[['close', 'nav']].isna().sum().sum())} | "
            f"days with |gap| > 10%: {int((g['discount'].abs() > 0.10).sum())} | "
            f"largest |daily log move| NAV {np.log(g['nav']).diff().abs().max():.2%}, "
            f"close {np.log(g['close']).diff().abs().max():.2%}",
            f"   worst discount: {worst['discount']:.2%} on {worst['date'].date()} | "
            f"q5 cutoff: {g['q5_threshold'].iloc[0]:.2%}",
        ]
    lines += ["=" * 60,
              f"Total: {int(panel['event'].sum())} primary events, {int(panel['event_q5'].sum())} event_q5.",
              "Split check: no share splits are visible if no daily NAV or close log move is near",
              "ln(2) or larger (see 'largest |daily log move|' above)."]
    lqd = panel[(panel["ticker"] == "LQD") & (panel["date"] == "2020-03-19")]
    lines.append("=" * 60)
    if len(lqd):
        lines.append(f"LQD on 2020-03-19: {lqd['discount'].iloc[0]:.2%}  (expect roughly -5%)")
    else:
        lines.append("LQD on 2020-03-19: not in data, so the March 2020 check could not run")
    if notes:
        lines += ["=" * 60, "Corrections and warnings (data/corrections/):"] + [f"   {n}" for n in notes]
    return "\n".join(lines)


def plot_discounts(panel: pd.DataFrame, fig_dir: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)
    for t, g in panel.groupby("ticker"):
        fig, ax = plt.subplots(figsize=(10, 3.5))
        ax.plot(g["date"], g["discount"] * 100, lw=0.8, label="Premium / discount")
        ev = g[g["event"]]
        ax.scatter(ev["date"], ev["discount"] * 100, s=12, color="crimson", zorder=3,
                   label=f"Primary event (discount <= {EVENT_THRESHOLD:.2%})")
        ax.axhline(0, color="grey", lw=0.6)
        ax.axhline(EVENT_THRESHOLD * 100, color="crimson", lw=0.6, ls="--")
        ax.set_title(f"{t}: closing price vs NAV")
        ax.set_ylabel("% (negative = discount)")
        ax.legend(loc="lower left", fontsize=8)
        fig.tight_layout()
        fig.savefig(fig_dir / f"discount_{t}.png", dpi=150)
        plt.close(fig)


# --------------------------------------------------------------------------- main

def find_nav_file(nav_dir: Path, ticker: str) -> Path | None:
    hits = [p for p in nav_dir.glob("*") if p.is_file() and p.name.upper().startswith(ticker.upper())
            and p.name.upper()[len(ticker):len(ticker) + 1] in {".", "_", "-", " "}]
    if len(hits) > 1:
        raise RuntimeError(f"More than one NAV file for {ticker}: {[h.name for h in hits]}")
    return hits[0] if hits else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true",
                    help="download prices from yfinance and overwrite data/raw/prices/ (never done by default)")
    ap.add_argument("--offline", action="store_true",
                    help="accepted for compatibility; offline is already the default")
    ap.add_argument("--start", default=START)
    ap.add_argument("--end", default=END)
    ap.add_argument("--root", default=".", help="project folder containing data/ and figures/")
    args = ap.parse_args(argv)

    root = Path(args.root)
    nav_dir, price_dir = root / "data/raw/nav", root / "data/raw/prices"
    clean_dir, fig_dir = root / "data/clean", root / "figures"
    clean_dir.mkdir(parents=True, exist_ok=True)
    corr_dir = root / "data/corrections"
    price_excl = load_corrections(corr_dir / "price_exclusions.csv", "date")
    div_supp = load_corrections(corr_dir / "dividend_supplements.csv", "ex_date")
    notes: list[str] = []

    frames = []
    for t in TICKERS:
        nav_path = find_nav_file(nav_dir, t)
        if nav_path is None:
            print(f"[skip] {t}: no NAV file in {nav_dir} (name it like {t}.xls)")
            continue
        nav = load_ishares_nav(nav_path)
        nav = nav[in_window(nav["date"], args.start, args.end)]
        close, divs = fetch_prices(t, args.start, price_dir, offline=not args.refresh)

        n_close = len(close)
        close = apply_price_exclusions(close, t, price_excl)
        if len(close) < n_close:
            notes.append(f"{t}: {n_close - len(close)} cached close(s) excluded per price_exclusions.csv")
        after_end = close[close.index > pd.Timestamp(args.end)]
        if len(after_end):
            notes.append(f"{t}: {len(after_end)} cached close(s) after END={args.end} dropped "
                         f"({after_end.index.min().date()} to {after_end.index.max().date()})")
        close = close[in_window(close.index, args.start, args.end)]
        pulled = price_dir / f"{t}_pulled_on.txt"
        if pulled.exists() and len(close) and close.index.max() >= pd.Timestamp(pulled.read_text().strip()):
            msg = (f"WARNING {t}: cached close on {close.index.max().date()} is dated on/after the pull "
                   f"date and may be intraday; add it to data/corrections/price_exclusions.csv if so")
            print(msg)
            notes.append(msg)

        n_div = len(normalize_dividends(divs))
        divs = apply_dividend_supplements(divs, t, div_supp)
        if len(divs) > n_div:
            notes.append(f"{t}: {len(divs) - n_div} distribution(s) added per dividend_supplements.csv")

        years = (min(nav["date"].min(), close.index.min()).year,
                 max(nav["date"].max(), close.index.max()).year)
        merged = merge_fund(t, close, nav, divs, bond_market_holidays(*years))
        merged.insert(1, "category", category_for(t))
        frames.append(merged)
        print(f"[ok]   {t}: {len(frames[-1])} merged days")

    if not frames:
        print("Nothing merged. Put the NAV files in data/raw/nav/ first.")
        return 1

    panel = flag_events(pd.concat(frames, ignore_index=True))
    panel = panel[["ticker", "category", "date", "close", "nav", "div", "discount", "log_gap",
                   "event", "event_q5", "q5_threshold"]]
    panel.to_csv(clean_dir / "panel.csv", index=False)
    panel[panel["event"]].to_csv(clean_dir / "events.csv", index=False)
    report = validation_report(panel, notes)
    (clean_dir / "validation_report.txt").write_text(report)
    plot_discounts(panel, fig_dir)

    print("\n" + report)
    print(f"\nWrote {clean_dir/'panel.csv'}, {clean_dir/'events.csv'} and charts in {fig_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
