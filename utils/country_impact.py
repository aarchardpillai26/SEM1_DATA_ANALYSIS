"""
Country-by-country effects of one event (deck slide 4, "Same shock, very different bills").

For each country we measure, after the event:
  Currency     % change in the currency's value against the US dollar, day 0 -> +20 (trading days)
  Stock index  % change in the main stock index, day 0 -> +20
  CPI          change in CPI inflation (percentage points) from the month before the event to the month after
  Bond yield   change in the 10-year government bond yield (percentage points), same months as CPI

CPI and bond yields are monthly, so they cannot be measured over exactly 20 trading days.
"""

import numpy as np
import pandas as pd

from utils import event_study as es
from utils import market_data as md

# For the heatmap colour: +1 means "a rise hurts the country", -1 means "a fall hurts".
HURT_SIGN = {"Currency": -1, "Stock index": -1, "CPI": +1, "Bond yield": +1}


def monthly_change(series, event_date):
    """Value in the month after the event minus the value in the month before (NaN if either is missing)."""
    month = pd.Timestamp(event_date).to_period("M")
    before, after = (month - 1).to_timestamp(), (month + 1).to_timestamp()
    if before not in series.index or after not in series.index:
        return np.nan
    return series.loc[after] - series.loc[before]


def country_table(event_date, days=20):
    cpi, yields = md.cpi_inflation(), md.bond_yields()
    rows = []
    for name, group, continent, index_col, currency_col, _ in md.COUNTRIES:
        currency = md.currency_value_vs_usd(currency_col) if currency_col else pd.Series(dtype=float)
        rows.append({
            "Country": name, "Group": group, "Continent": continent,
            "Currency": es.window_return(currency, event_date, 0, days),
            "Stock index": es.window_return(md.series(index_col), event_date, 0, days),
            "CPI": monthly_change(cpi[name], event_date) if name in cpi else np.nan,
            "Bond yield": monthly_change(yields[name], event_date) if name in yields else np.nan,
        })
    return pd.DataFrame(rows).set_index("Country")


def cell_text(table):
    text = pd.DataFrame(index=table.index, columns=["Currency", "Stock index", "CPI", "Bond yield"])
    for col, fmt in [("Currency", "{:+.1f}%"), ("Stock index", "{:+.1f}%"), ("CPI", "{:+.2f} pts"),
                     ("Bond yield", "{:+.2f} pts")]:
        text[col] = table[col].map(lambda v: "no data" if pd.isna(v) else fmt.format(v))
    if "USA" in text.index:
        text.loc["USA", "Currency"] = "base (USD)"
    return text
