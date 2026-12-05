"""
All the maths used on the website, in one place.

Each function is small and does one calculation, so you can test it on paper.
Values that are missing (NaN) stay missing; nothing is estimated or filled in.
"""

import numpy as np
import pandas as pd


def percent_change(old, new):
    """Percentage change = (new - old) / old x 100."""
    if pd.isna(old) or pd.isna(new) or old == 0:
        return np.nan
    return (new - old) / old * 100


def add_year_on_year_change(df, value_column):
    """
    Add a column 'change_pct' with the % change from the previous row.
    The first row has no previous year, so its change is NaN.
    """
    df = df.sort_values("year").copy()
    df["change_pct"] = df[value_column].pct_change() * 100
    return df


def monthly_summary(month_df, value_column="brent_usd_per_barrel"):
    """
    Descriptive statistics for one year of monthly prices.

    Standard deviation uses the sample formula (divide by n - 1), which is
    what pandas uses by default.
    Coefficient of variation (CV) = standard deviation / mean x 100.
    It measures volatility relative to the price level, so years with
    different price levels can be compared fairly.
    """
    values = month_df[value_column]
    highest_row = month_df.loc[values.idxmax()]
    lowest_row = month_df.loc[values.idxmin()]
    mean = values.mean()
    std = values.std()
    return {
        "months": int(values.count()),
        "mean": mean,
        "median": values.median(),
        "std": std,
        "cv_pct": std / mean * 100,
        "highest_value": highest_row[value_column],
        "highest_month": highest_row["month"],
        "lowest_value": lowest_row[value_column],
        "lowest_month": lowest_row["month"],
        "range": values.max() - values.min(),
    }


def add_month_on_month_change(month_df, value_column="brent_usd_per_barrel"):
    """% change from the previous month (January has no previous month in the same table)."""
    df = month_df.sort_values("month_number").copy()
    df["change_pct"] = df[value_column].pct_change() * 100
    return df


def linear_trend(years, values):
    """
    Fit a straight line  price = slope x year + intercept  using least squares.
    Returns (slope, intercept). Slope = average change in USD per year.
    """
    slope, intercept = np.polyfit(years, values, deg=1)
    return slope, intercept


def compound_annual_growth_rate(first_value, last_value, number_of_years):
    """CAGR = (last / first) ^ (1 / years) - 1, shown as a percentage."""
    return ((last_value / first_value) ** (1 / number_of_years) - 1) * 100


def index_to_base(values, base_value):
    """Rescale a series so the base year = 100. Lets two different units share one axis."""
    return values / base_value * 100


def extra_import_cost(barrels_per_day, price_increase_per_barrel, days):
    """
    The illustrative calculation from the report (page 9):
        extra cost per day = barrels per day x price increase
        extra cost total   = extra cost per day x number of days
    """
    per_day = barrels_per_day * price_increase_per_barrel
    return per_day, per_day * days
