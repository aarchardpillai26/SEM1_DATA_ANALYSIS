"""
Loads the downloaded datasets in data/raw/ (made by scripts/download_data.py)
and the events table data/shock_events.csv.

All values are exactly as downloaded. Missing values stay missing.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent.parent / "data"
RAW = DATA / "raw"

# Which column of the daily table each asset comes from.
# Brent uses the EIA spot price (via FRED) because it goes back to 1987,
# which the 1990 Gulf War event needs. Yahoo's Brent futures only start in 2007.
ASSETS = {
    "Brent": "brent",
    "WTI": "wti",
    "Henry Hub gas": "henry_hub",
    "TTF gas (Europe)": "TTF gas futures",
    "Gold": "Gold",
    "Silver": "Silver",
    "Nifty 50": "Nifty 50",
    "S&P 500": "S&P 500",
    "DAX": "DAX",
    "Nikkei 225": "Nikkei 225",
    "Tadawul": "Tadawul",
    "VIX": "VIX",
    "India VIX": "India VIX",
    "USD/INR": "USD/INR",
}

# Countries in the deck's heatmap: importers above the line, exporters below.
COUNTRIES = [
    # name,          group,      continent,      stock index column,   currency column, currency is "per USD"?
    ("India",        "Importer", "Asia",         "Nifty 50",           "USD/INR",  True),
    ("Japan",        "Importer", "Asia",         "Nikkei 225",         "USD/JPY",  True),
    ("Germany",      "Importer", "Europe",       "DAX",                "EUR/USD",  False),
    ("Turkey",       "Importer", "Europe/Asia",  "BIST 100 (Turkey)",  "USD/TRY",  True),
    ("Saudi Arabia", "Exporter", "Middle East",  "Tadawul",            "USD/SAR",  True),
    ("Norway",       "Exporter", "Europe",       "OBX (Norway)",       "USD/NOK",  True),
    ("Canada",       "Exporter", "North America", "TSX (Canada)",      "USD/CAD",  True),
    ("USA",          "Exporter", "North America", "S&P 500",           None,       True),
]

INDIA_STOCKS = {
    "ONGC": "Producer", "Oil India": "Producer",
    "IOC": "Oil marketer", "BPCL": "Oil marketer", "HPCL": "Oil marketer",
    "IndiGo": "Airline", "Asian Paints": "Paint maker",
}

# NSE sector indices (Yahoo Finance; most start in 2011). Nifty 50 is the benchmark they are compared with.
SECTOR_INDICES = ["Nifty Energy", "Nifty PSE", "Nifty Metal", "Nifty Infra", "Nifty Pharma", "Nifty IT",
                  "Nifty FMCG", "Nifty Consumption", "Nifty Auto", "Nifty Bank", "Nifty PSU Bank",
                  "Nifty Financial Services", "Nifty Realty"]

# Company groups for the India page. Each group's return = simple average of its companies that have data
# (an equal-weight basket made by this project, NOT an official NSE index).
INDIA_GROUPS = {
    "Private refiner (Reliance)": ["Reliance"],
    "Government oil marketers": ["IOC", "BPCL", "HPCL"],
    "Government standalone refiners": ["MRPL", "Chennai Petroleum"],
    "Oil & gas producers": ["ONGC", "Oil India"],
    "Gas companies": ["GAIL", "Petronet LNG"],
    "Defence": ["HAL", "BEL", "Bharat Dynamics", "Mazagon Dock", "BEML", "Cochin Shipyard"],
    "Shipping": ["Shipping Corporation", "GE Shipping"],
    "Airlines": ["IndiGo", "SpiceJet"],
    "Oil-based inputs (paints, adhesives, tyres)": ["Asian Paints", "Pidilite", "Apollo Tyres"],
    "Cars": ["Maruti Suzuki"],
}

# SpiceJet began flying in May 2005; before that the same listed company was not an airline.
SPICEJET_AIRLINE_FROM = "2005-05-23"


@st.cache_data
def events():
    table = pd.read_csv(DATA / "shock_events.csv", parse_dates=["date"])
    return table


@st.cache_data
def daily():
    """One table of daily prices: FRED energy spot prices + Yahoo Finance markets + NSE sectors and companies."""
    energy = pd.read_csv(RAW / "energy_daily_fred.csv", parse_dates=["date"], index_col="date")
    markets = pd.read_csv(RAW / "market_daily.csv", parse_dates=["date"], index_col="date")
    table = energy.join(markets, how="outer")
    sectors_file = RAW / "india_sectors_daily.csv"
    if sectors_file.exists():
        sectors = pd.read_csv(sectors_file, parse_dates=["date"], index_col="date")
        table = table.join(sectors, how="outer").sort_index()
        table.loc[:SPICEJET_AIRLINE_FROM, "SpiceJet"] = float("nan")
    table = table.sort_index()
    # A price of zero or below can't be used for returns (e.g. data glitches); treat as missing.
    return table.where(table > 0)


@st.cache_data
def monthly_table(file_name):
    return pd.read_csv(RAW / file_name, parse_dates=["date"], index_col="date").sort_index()


def cpi_inflation():
    """CPI inflation, % change on a year earlier, monthly, one column per country (OECD)."""
    return monthly_table("cpi_inflation_monthly.csv")


def bond_yields():
    """10-year government bond yields, %, monthly, one column per country (OECD)."""
    return monthly_table("bond_yield_monthly.csv")


def us_cpi_index():
    return monthly_table("us_cpi_monthly.csv")["us_cpi_index"]


def gpr():
    return monthly_table("gpr_monthly.csv")["GPR"]


@st.cache_data
def manifest():
    return pd.read_csv(RAW / "manifest.csv")


def series(name):
    """Daily price series for an asset name from ASSETS (or any column name)."""
    table = daily()
    column = ASSETS.get(name, name)
    if column not in table.columns:
        return pd.Series(dtype=float)
    return table[column].dropna()


def currency_value_vs_usd(column):
    """
    Value of the local currency in US dollars, so that UP = currency got stronger.
    Most Yahoo pairs are 'local units per USD' and must be inverted; EUR/USD is already USD per EUR.
    """
    for _, _, _, _, currency, per_usd in COUNTRIES:
        if currency == column:
            prices = series(column)
            return 1 / prices if per_usd else prices
    return pd.Series(dtype=float)


def brent_monthly_average():
    return series("Brent").resample("MS").mean()


def india_cpi_index():
    """India consumer price index, all items, 2015 = 100, monthly (OECD)."""
    return monthly_table("india_cpi_index_monthly.csv")["india_cpi_index_2015"].dropna()


def india_wpi():
    """
    India Wholesale Price Index, monthly (Office of the Economic Adviser).
    Columns: wpi_<all | fuel_power | mineral_oils>_<2011_12 | 2022_23> (the base year).
    The two bases are different series and are never mixed in one level.
    """
    return monthly_table("india_wpi_monthly.csv")


def brent_in_rupees():
    """
    Daily Brent price in Indian rupees per barrel (calculated) = Brent (USD) x USD/INR.
    Only days that have both prices are kept; nothing is filled in.
    """
    both = pd.concat([series("Brent").rename("usd"), series("USD/INR").rename("inr_per_usd")],
                     axis=1, sort=True).dropna()
    return both["usd"] * both["inr_per_usd"]
