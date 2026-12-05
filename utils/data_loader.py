"""
Loads the CSV files in the data/ folder into pandas DataFrames.

Empty cells in a CSV become NaN ("not a number"). We never fill them in:
a missing value in the PDF stays missing on the website.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

# The data/ folder sits next to this utils/ folder.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data  # read each file once, then reuse it
def load_csv(file_name):
    return pd.read_csv(DATA_DIR / file_name)


def annual_prices():
    """Annual average Brent price, 2016-2026 (2026 is provisional)."""
    return load_csv("brent_annual.csv")


def monthly_prices():
    """Monthly Brent price, 2016-2020 only (the PDFs have no monthly data after 2020)."""
    return load_csv("brent_monthly.csv")


def wti_monthly():
    """Monthly WTI price - only 2016 is available in the PDFs."""
    return load_csv("wti_monthly.csv")


def benchmarks_2019():
    return load_csv("benchmarks_2019.csv")


def daily_stats_2020():
    return load_csv("daily_stats_2020.csv")


def military_spending():
    """Global military expenditure, 2021-2025 (2026 row is empty: not yet available)."""
    return load_csv("military_expenditure.csv")


def country_military():
    return load_csv("country_military.csv")


def supply_shipping():
    return load_csv("supply_shipping.csv")


def events():
    return load_csv("events.csv")


def final_years_only(df):
    """Drop provisional rows (2026) so they don't distort averages and trends."""
    return df[df["status"] == "final"].copy()
