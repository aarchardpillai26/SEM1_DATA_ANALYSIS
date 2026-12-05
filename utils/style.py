"""
Colours, page styling and small formatting helpers shared by every page.
"""

import pandas as pd
import streamlit as st

# ---- Colour palette -------------------------------------------------------
# A colour-blind-checked categorical order. Each colour is tied to a meaning
# and never changes between charts.
BLUE = "#257de0"        # Brent (main series)
LIGHT_BLUE = "#9dc8f7"  # Brent, years that are not selected
ORANGE = "#f47230"      # WTI / second series
AQUA = "#00b894"
YELLOW = "#f2a600"
RED = "#ec4647"         # used only for "price fell" bars
GREY = "#9c9c9c"        # provisional / missing

INK = "#191919"         # main text
INK_SOFT = "#666666"    # axis labels, notes
GRID = "#e7e7e7"
AXIS = "#c2c2c2"

# Event categories always get the same colour on every chart.
CATEGORY_COLOURS = {
    "Conflict & instability": BLUE,
    "Sanctions & policy": ORANGE,
    "Supply & OPEC": AQUA,
    "Demand & economy": YELLOW,
}

PROVISIONAL_NOTE = "2026 is provisional: 1 January to 13 November only, not a full-year average."
MISSING_TEXT = "Not available in source"

# Short names for the two research PDFs, used in source notes.
DOC_A = "LAUC Data collection.pdf"
DOC_B = "Geopolitics_Oil_and_Markets_2021_2026.pdf"


def apply_page_style():
    """A little extra CSS on top of the theme in .streamlit/config.toml."""
    st.markdown(
        """
        <style>
        .block-container {padding-top: 2rem; max-width: 1200px;}
        h1 {font-weight: 700; letter-spacing: -0.02em;}
        .subtitle {color: #666666; font-size: 1.05rem; margin-top: -0.6rem; margin-bottom: 1.2rem;}
        .source-note {color: #666666; font-size: 0.82rem; margin-top: -0.4rem;}
        .tag {display: inline-block; padding: 2px 10px; border-radius: 999px;
              font-size: 0.78rem; font-weight: 600; margin-right: 6px;}
        .tag-provisional {background: #fff4dc; color: #7a5200;}
        .tag-final {background: #e3f0fd; color: #1757ac;}
        div[data-testid="stMetricValue"] {font-size: 1.7rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title, subtitle):
    apply_page_style()
    st.title(title)
    st.markdown(f"<div class='subtitle'>{subtitle}</div>", unsafe_allow_html=True)


def source_note(text):
    st.markdown(f"<div class='source-note'>Source: {text}</div>", unsafe_allow_html=True)


def usd(value, decimals=2, suffix=""):
    """Format a number as US dollars, or say it is missing."""
    if pd.isna(value):
        return MISSING_TEXT
    return f"${value:,.{decimals}f}{suffix}"


def as_text(series, pattern):
    """
    Turn a column of numbers into text for a table, e.g. pattern "${:,.2f}".
    Missing values become an em dash instead of 'None', so the reader can see
    that the PDF does not give a value.
    """
    return series.map(lambda v: "—" if pd.isna(v) else pattern.format(v))


def table_height(df):
    """Height in pixels that shows every row of a st.dataframe without scrolling."""
    return (len(df) + 1) * 35 + 3


def pct(value, decimals=1, signed=True):
    """Format a percentage, or say it is missing."""
    if pd.isna(value):
        return MISSING_TEXT
    sign = "+" if signed and value > 0 else ""
    return f"{sign}{value:.{decimals}f}%"
