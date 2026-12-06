"""
Numbers behind the Year Explorer's "in context" story. Everything here is calculated from the
datasets; nothing is typed in by hand, so the story changes automatically with the selected year.

Sources
  Annual Brent             : the research PDFs (Part 1)
  Monthly Brent 2016-2020  : the research PDFs (Part 1)
  Monthly Brent 2021-2026  : EIA daily Brent via FRED, averaged by month (Part 2 download)
  Rupee, WPI, CPI          : Yahoo Finance, Office of the Economic Adviser, OECD (Part 2 downloads)
"""

import numpy as np
import pandas as pd

from utils import data_loader, market_data as md, price_chain as pc

MONTHS = "January February March April May June July August September October November December".split()


def ordinal(n):
    if n == 1:
        return "highest"
    suffix = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix} highest"


def rank_text(annual, year):
    """Where the year's average sits among the final years, e.g. '2nd highest of 10 years'."""
    final = data_loader.final_years_only(annual)
    price = annual.loc[annual.year == year, "brent_usd_per_barrel"].iloc[0]
    mean = final["brent_usd_per_barrel"].mean()
    rank = int((final["brent_usd_per_barrel"] > price).sum()) + 1
    return {"rank": rank, "of": len(final), "label": ordinal(rank),
            "vs_mean_pct": (price / mean - 1) * 100, "mean": mean,
            "first": int(final.year.min()), "last": int(final.year.max())}


def monthly_brent(year):
    """
    Monthly Brent for one year, in the same layout as data/brent_monthly.csv.
    Uses the PDFs when they have the year (2016-2020); otherwise EIA daily prices averaged by month.
    Returns (table, source text).
    """
    pdf = data_loader.monthly_prices()
    pdf_year = pdf[pdf["year"] == year]
    if not pdf_year.empty:
        return pdf_year, "research PDFs"
    eia = full_month_average(md.series("Brent"))
    eia = eia[eia.index.year == year].dropna()
    table = pd.DataFrame({
        "year": year, "month_number": eia.index.month, "month": [MONTHS[m - 1] for m in eia.index.month],
        "brent_usd_per_barrel": eia.values,
    })
    return table, "EIA daily Brent (via FRED), averaged by month - not from the PDFs"


def full_month_average(daily):
    """Monthly average of a daily series, leaving out a month that has only just started (< 10 trading days)."""
    daily = daily.dropna()
    average = daily.resample("MS").mean()
    return average[daily.resample("MS").count() >= 10]


def biggest_move(month_table):
    """Month with the largest % change from the month before (within the year): (name, number, % change)."""
    s = month_table.set_index("month_number")["brent_usd_per_barrel"]
    change = s.pct_change() * 100
    if change.dropna().empty:
        return None, None, np.nan
    number = int(change.abs().idxmax())
    name = month_table.loc[month_table["month_number"] == number, "month"].iloc[0]
    return name, number, change[number]


def events_for_chart(year):
    """Part 1 events with a stated month + Part 2 shock events in the year, in the Part 1 layout."""
    part1 = data_loader.events()
    part1 = part1[part1["year"] == year]
    shocks = md.events()
    shocks = shocks[shocks["date"].dt.year == year]
    extra = pd.DataFrame({"year": year, "month": shocks["date"].dt.month, "event": shocks["name"],
                          "category": "Conflict shock (Part 2)", "stated_impact": None})
    # Keep a Part 2 event only if no Part 1 event is already marked in that month.
    extra = extra[~extra["month"].isin(part1["month"].dropna())]
    return pd.concat([part1, extra], ignore_index=True)


def same_months_change(series, year):
    """
    % change of the average over the months available in `year` against the SAME months of the year before
    (so a part-year is never compared with a full year). Returns (% change, months used).
    """
    s = series.dropna()
    this = s[s.index.year == year]
    if this.empty:
        return np.nan, 0
    before = s[(s.index.year == year - 1) & s.index.month.isin(this.index.month)]
    if len(before) != len(this):
        return np.nan, len(this)
    return (this.mean() / before.mean() - 1) * 100, len(this)


def india_year(year):
    """Year-on-year change (same months) of Brent in US$, Brent in rupees, the rupee, WPI and CPI."""
    levels = pc.monthly_levels()
    series = {
        pc.BRENT_USD: full_month_average(md.series("Brent")),
        pc.BRENT_INR: full_month_average(md.brent_in_rupees()),
        "Rupee value vs US$": full_month_average(md.currency_value_vs_usd("USD/INR")),
        pc.WPI_OIL: levels[pc.WPI_OIL],
        pc.WPI_ALL: levels[pc.WPI_ALL],
        pc.CPI: levels[pc.CPI],
    }
    rows = []
    for name, s in series.items():
        change, months = same_months_change(s, year)
        rows.append({"Series": name, "change": change, "months": months})
    return pd.DataFrame(rows).set_index("Series")


def india_through_year(year):
    """Monthly levels during `year`, indexed to December of the year before = 100."""
    levels = pc.monthly_levels()
    base_month = pd.Timestamp(f"{year - 1}-12-01")
    window = levels.loc[base_month:f"{year}-12-01"]
    if base_month not in window.index:
        return pd.DataFrame()
    indexed = window / window.loc[base_month] * 100
    return indexed.dropna(how="all", axis=1).dropna(how="all")


def eia_monthly_table(first_year, last_year):
    """EIA monthly Brent averages (full months only) in the layout of data/brent_monthly.csv."""
    eia = full_month_average(md.series("Brent"))
    eia = eia[(eia.index.year >= first_year) & (eia.index.year <= last_year)]
    return pd.DataFrame({
        "year": eia.index.year, "month_number": eia.index.month,
        "month": [MONTHS[m - 1][:3] for m in eia.index.month], "brent_usd_per_barrel": eia.values,
    })


def pdf_vs_eia_difference():
    """Largest and average absolute gap between the PDFs' monthly Brent and the EIA monthly averages."""
    pdf = data_loader.monthly_prices()
    dates = pd.to_datetime(dict(year=pdf["year"], month=pdf["month_number"], day=1))
    pdf_series = pd.Series(pdf["brent_usd_per_barrel"].values, index=dates)
    gap = (pdf_series - full_month_average(md.series("Brent")).reindex(dates)).abs().dropna()
    return gap.max(), gap.mean(), len(gap)
