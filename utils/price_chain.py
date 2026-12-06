"""
How an oil price shock travels through Indian prices.

The chain we follow:
    Brent (US$)  ->  Brent in rupees  ->  WPI mineral oils  ->  WPI all commodities  ->  CPI
    world price      what India pays     wholesale fuel        all wholesale goods      what households pay

Data
  Brent annual        : the research PDFs (Part 1), US$/barrel
  Brent monthly, Rs.  : EIA daily Brent x USD/INR (calculated), monthly average
  WPI                 : Office of the Economic Adviser, base 2011-12 = 100 (April 2012 to April 2026)
  CPI                 : OECD, India all items, 2015 = 100

Every series is put on the same scale by indexing (value / value in the base period x 100),
so one y-axis can be used for all of them. Nothing is filled in: a year or month with no data
simply has no point.
"""

import numpy as np
import pandas as pd

from utils import market_data as md
from utils import stats_tests as stt

# Display names, used for columns, legends and table rows (in chain order).
BRENT_USD = "Brent (US$)"
BRENT_INR = "Brent in rupees"
WPI_OIL = "WPI mineral oils"
WPI_ALL = "WPI all commodities"
CPI = "CPI (consumer prices)"

# One colour per link of the chain, shared by every page so a series always looks the same.
CHAIN_COLOURS = {BRENT_USD: "#257de0", BRENT_INR: "#1757ac", WPI_OIL: "#f2a600",
                 WPI_ALL: "#f47230", CPI: "#00b894"}


def monthly_levels():
    """Monthly levels of Brent in rupees, WPI mineral oils, WPI all and CPI (not indexed)."""
    return _monthly_inputs()


def _monthly_inputs():
    wpi = md.india_wpi()
    return pd.DataFrame({
        BRENT_INR: md.brent_in_rupees().resample("MS").mean(),
        WPI_OIL: wpi["wpi_mineral_oils_2011_12"],
        WPI_ALL: wpi["wpi_all_2011_12"],
        CPI: md.india_cpi_index(),
    })


def annual_comparison(annual_brent, base_year=2016, first_year=2016):
    """
    Annual Brent (PDF) with India's WPI and CPI from first_year, each indexed to base_year = 100.
    Returns (indexed table, months covered per series per year).
    WPI and CPI annual values are the average of the months available in that year.
    """
    monthly = _monthly_inputs()[[WPI_ALL, CPI]]
    by_year = monthly.groupby(monthly.index.year)
    levels = by_year.mean()
    months = by_year.count()
    levels[BRENT_USD] = annual_brent.set_index("year")["brent_usd_per_barrel"]
    levels = levels.loc[first_year:annual_brent["year"].max(), [BRENT_USD, WPI_ALL, CPI]]
    indexed = levels / levels.loc[base_year] * 100
    return indexed, months.loc[indexed.index]


def monthly_comparison(base_year=2016):
    """
    Monthly Brent in rupees, WPI mineral oils, WPI all and CPI from January 2016,
    each indexed so that its average over base_year = 100 (same base as the annual chart).
    """
    monthly = _monthly_inputs().loc[f"{min(base_year, 2016)}-01":].dropna(how="all")
    base = monthly.loc[str(base_year)].mean()
    return monthly / base * 100


def relationships(max_lag=6):
    """
    For each Indian price index: how strongly, how much and how fast does it follow Brent in rupees?
    Uses month-on-month % changes (so long-run trends don't create fake correlations) and
    regresses the index's change in month t on Brent's change in month t-k, k = 0..max_lag.
    """
    changes = _monthly_inputs().pct_change(fill_method=None) * 100
    brent = changes[BRENT_INR]
    rows = []
    for name in [WPI_OIL, WPI_ALL, CPI]:
        table = stt.lag_table(brent, changes[name], max_lag=max_lag)
        best = table.loc[table["r2"].idxmax()]
        rows.append({
            "Index": name,
            "Strongest at lag (months)": int(best["lag_months"]),
            "Correlation r": best["r"],
            "Response to a 10% Brent rise": best["slope"] * 10,
            "p-value": best["p"],
            "Months used": int(best["n"]),
        })
    return pd.DataFrame(rows)


def shock_chain(event_date, months_after=2):
    """
    % change of each link in the chain from the month before the event to `months_after` months after it.
    Returns (Series of % changes in chain order, start month, end month). NaN where a month is missing.
    """
    month = pd.Timestamp(event_date).to_period("M")
    start, end = (month - 1).to_timestamp(), (month + months_after).to_timestamp()
    monthly = _monthly_inputs()
    monthly.insert(0, BRENT_USD, md.brent_monthly_average())
    changes = {}
    for name in monthly.columns:
        s = monthly[name]
        ok = start in s.index and end in s.index and pd.notna(s.get(start)) and pd.notna(s.get(end))
        changes[name] = (s.loc[end] / s.loc[start] - 1) * 100 if ok else np.nan
    return pd.Series(changes), start, end


def wpi_last_month():
    """Last month of the 2011-12 base WPI (the series used here)."""
    return md.india_wpi()["wpi_all_2011_12"].dropna().index.max()
