"""
Calculations for the Impact on India page: the Brent - US dollar - rupee link, and how Indian
sectors and company groups moved around each conflict.

Words used below:
  return         % change in price from one trading day to another (day 0 = first trading day on or after the event)
  excess return  the sector's return minus the Nifty 50's return over the same days, in percentage points.
                 Positive = the sector did better than the market as a whole.
  oil beta       slope of a regression of a stock's weekly % change on Brent's weekly % change.
                 +0.2 means that in a week Brent rises 10%, the stock rises about 2% on average.
"""

import numpy as np
import pandas as pd
import streamlit as st

from utils import event_study as es
from utils import market_data as md
from utils import stats_tests as stt

BENCHMARK = "Nifty 50"


@st.cache_data
def event_returns(names, start_day=0, end_day=20):
    """Table: one row per event, one column per series, % change from start_day to end_day (NaN = no data)."""
    events = md.events()
    return pd.DataFrame(
        {name: [es.window_return(md.series(name), d, start_day, end_day) for d in events["date"]] for name in names},
        index=events["short_name"],
    )


@st.cache_data
def group_returns(start_day=0, end_day=20):
    """
    Return of each company group (md.INDIA_GROUPS) for each event = simple average of the companies with data.
    Also returns how many companies were averaged (a group can have fewer members for early events).
    """
    companies = [c for members in md.INDIA_GROUPS.values() for c in members]
    single = event_returns(companies, start_day, end_day)
    averages, counts = {}, {}
    for group, members in md.INDIA_GROUPS.items():
        averages[group] = single[members].mean(axis=1)          # mean() skips companies with no data
        counts[group] = single[members].notna().sum(axis=1)
    return pd.DataFrame(averages), pd.DataFrame(counts)


def excess(table, start_day=0, end_day=20):
    """Subtract the Nifty 50's return from every column (percentage points). NaN where Nifty has no data."""
    nifty = event_returns([BENCHMARK], start_day, end_day)[BENCHMARK]
    return table.sub(nifty, axis=0)


def weekly_change(name, start="2011-01-01"):
    """% change from one Friday close to the next (weekly, so Indian and London closing times don't matter)."""
    prices = md.series(name).loc[start:]
    return prices.resample("W-FRI").last().pct_change(fill_method=None) * 100


@st.cache_data
def oil_betas(names, start="2011-01-01"):
    """Weekly oil beta, correlation and p-value of each series against Brent, from `start`."""
    oil = weekly_change("Brent", start)
    rows = []
    for name in names:
        fit = stt.regression(oil, weekly_change(name, start))
        rows.append({"Series": name, "Oil beta": fit["slope"], "r": fit["r"], "p": fit["p"], "Weeks": fit["n"]})
    return pd.DataFrame(rows)


@st.cache_data
def rupee_oil_monthly(start="2004-01-01"):
    """
    Monthly % changes of Brent (US$) and of USD/INR (rupees per dollar, so + = weaker rupee), from `start`.
    Monthly averages are used so one noisy day doesn't decide the month.
    """
    brent = md.series("Brent").resample("MS").mean().pct_change(fill_method=None) * 100
    rupee = md.series("USD/INR").resample("MS").mean().pct_change(fill_method=None) * 100
    table = pd.DataFrame({"Brent % change": brent, "USD/INR % change": rupee}).dropna().loc[start:]
    # Drop the latest month if it is not finished yet (a few days would not be a fair monthly average).
    last_day = md.series("Brent").index.max()
    if (last_day + pd.offsets.BDay(1)).month == last_day.month:
        table = table.loc[:last_day.to_period("M").to_timestamp() - pd.Timedelta(days=1)]
    return table


def split_rupee_effect(oil_pct, fx_pct):
    """
    Brent in rupees = Brent in dollars x rupees per dollar, so (1 + total) = (1 + oil) x (1 + fx).
    Returns the total % change and the share of it that came from the rupee (using logarithms, which add up).
    """
    total = ((1 + oil_pct / 100) * (1 + fx_pct / 100) - 1) * 100
    if pd.isna(total) or abs(total) < 0.5:
        return total, np.nan                                     # share is meaningless for a tiny change
    return total, np.log(1 + fx_pct / 100) / np.log(1 + total / 100) * 100
