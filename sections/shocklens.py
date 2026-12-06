"""ShockLens: the startup angle, roadmap, existing apps, team split and project checklist (deck slides 6-11)."""

import pandas as pd
import streamlit as st

from utils import style

style.page_header(
    "ShockLens: the conflict-to-wallet tracker",
    "Spikes, lags and a product people can use.",
)

with st.container(border=True):
    st.markdown("#### Startup angle")
    st.markdown(
        "Pick any conflict, or follow a live one. See how oil, gas, gold, silver, stock indices and currencies moved "
        "across countries, and what it means for an Indian household's fuel, LPG and grocery bill."
    )
    st.markdown("**ML inside:** event-study engine + a next-month CPI nowcast from oil, the rupee and the GPR risk index.")
    a, b = st.columns(2)
    a.page_link("sections/shock_event_study.py", label="Event-study engine (built)", icon=":material/check_circle:")
    b.page_link("sections/shock_pass_through.py", label="CPI nowcast model (built)", icon=":material/check_circle:")

# ---- Roadmap ------------------------------------------------------------------
st.subheader("From notebook to product in three stages")
stages = [
    ("Stage 1 · This semester", "Notebook",
     "Colab notebook covering 8 events and ~15 countries. Charts, tests, a GitHub README with the findings.",
     "Done in this project: 8 events, 8 countries in the heatmap, notebook in notebooks/, README with findings."),
    ("Stage 2 · Semester 2", "Live dashboard",
     "Streamlit app on free hosting. A scheduled GitHub Action refreshes prices daily. Event picker + country comparison.",
     "Streamlit app and event picker built; scripts/download_data.py is the refresh step. Hosting and the daily "
     "GitHub Action are not set up yet."),
    ("Stage 3 · Year 2 onwards", "Public product",
     "Website + weekly 'Shock Brief' newsletter. Alerts when the GPR index or chokepoint traffic jumps. "
     "Household-cost calculator.", "Not started."),
]
cols = st.columns(3)
for col, (when, title, plan, status) in zip(cols, stages):
    with col.container(border=True, height="stretch"):
        st.caption(when)
        st.markdown(f"**{title}**")
        st.write(plan)
        st.caption(f"Status: {status}")

u, e = st.columns(2)
with u.container(border=True, height="stretch"):
    st.markdown("**Who would use it**")
    st.markdown("- Students and teachers of economics\n- Journalists and newsletter writers\n"
                "- Small importers and transporters budgeting for fuel\n- Retail investors learning how risk spreads")
with e.container(border=True, height="stretch"):
    st.markdown("**How it could earn**")
    st.markdown("- Free core site builds the audience\n- Paid alerts and a data API for small businesses\n"
                "- Newsletter sponsorship\n- Licensed classroom version for colleges")
st.warning("**Guardrail.** Stay educational: show what happened and why, never buy/sell calls. Investment advice "
           "and research in India are SEBI-regulated.")

# ---- Existing apps ---------------------------------------------------------------
st.subheader("What already exists, and the gap to fill")
apps = pd.DataFrame([
    ["TradingView", "Charts for almost any market, with overlays", "Clean multi-asset comparison charts",
     "No event-aligned view, no country comparison"],
    ["Trading Economics", "CPI, GDP, FX and more for ~200 countries", "Country pages, consistent indicators",
     "Numbers, not the story of one shock"],
    ["Investing.com", "Prices, news and an economic calendar", "The calendar of market-moving events",
     "Trader-focused, ignores household impact"],
    ["FRED (St. Louis Fed)", "Free economic time series with an API", "Clean downloads, simple API", "Mostly US data"],
    ["GPR Index (Caldara & Iacoviello)", "News-based geopolitical risk, monthly and daily; 44 countries",
     "A ready-made 'conflict intensity' variable", "Research data, no app"],
    ["IMF PortWatch", "Daily ship counts through Hormuz, Suez, Bab el-Mandeb and more",
     "A physical supply signal, not just prices", "Shipping only, no price link"],
    ["ACLED · UCDP", "Event-level conflict data: dates, places, actors", "Precise event dates for the event set",
     "ACLED is free for non-commercial use only"],
], columns=["Site", "What it does", "Borrow this", "The gap"])
st.dataframe(apps, hide_index=True, width="stretch", height=style.table_height(apps))

# ---- Data and build plan ------------------------------------------------------------
st.subheader("Data and build plan: what this project used")
plan = pd.DataFrame([
    ["EIA spot prices · FRED", "Daily Brent and WTI since 1987; Henry Hub gas", "Used (FRED CSV download)"],
    ["yfinance (Yahoo Finance)", "Daily indices, gold, silver, FX, futures", "Used, cached to CSV (Tadawul unavailable)"],
    ["World Bank Pink Sheet · FAO Food Price Index", "Monthly commodities incl. food and fertiliser", "Not yet used"],
    ["World Bank WDI · IMF · OECD", "GDP growth and CPI by country", "OECD used for CPI inflation and bond yields; GDP not yet used"],
    ["MOSPI (CPI) · OEA (WPI) · RBI DBIE · PPAC", "India inflation, wholesale fuel prices, ₹ rate, Indian basket",
     "India CPI via OECD; WPI from OEA; RBI and PPAC not yet used"],
    ["GPR Index · IMF PortWatch · UCDP / ACLED", "Conflict intensity, chokepoint traffic, event dates",
     "GPR used; PortWatch and ACLED not yet used (event dates from CRS and standard references)"],
], columns=["Dataset", "What's inside", "Status in this project"])
st.dataframe(plan, hide_index=True, width="stretch", height=style.table_height(plan))
steps = [
    ("Build an events table: name, date, region, type (supply cut or risk only)", "data/shock_events.csv"),
    ("Pull prices with yfinance; compute % and log returns", "scripts/download_data.py, utils/event_study.py"),
    ("Align windows (-30 to +90 trading days); index to 100", "Event study page"),
    ("Rolling volatility, correlations, before/after t-tests", "Event study and Markets pages"),
    ("Lagged regression: CPI ~ oil(t-k), per country", "Pass-through page"),
    ("Group by importer/exporter and continent; heatmap", "Nations page"),
]
st.dataframe(pd.DataFrame(steps, columns=["Python plan step", "Where it is done"]), hide_index=True, width="stretch")

# ---- Team split ----------------------------------------------------------------------
st.subheader("Team split")
roles = [("Data engineer", "Events table, download scripts, cached CSVs, the daily refresh"),
         ("Economist", "Inflation, food prices, GDP, exchange rates; the country comparison"),
         ("Markets analyst", "Indices, gold, silver; volatility and the event study"),
         ("Product builder", "Streamlit dashboard, README, the ShockLens one-page pitch")]
cols = st.columns(4)
for col, (role, work) in zip(cols, roles):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{role}**")
        st.caption(work)
st.caption("Working solo? Do the roles in this order, one per week.")

# ---- Standout checklist -----------------------------------------------------------------
st.subheader("What separates a standout first-year project")
checks = [
    ("A sharp question", "Stated at the top of the Question & Event Set page."),
    ("Honest testing", "t-tests and regressions report p-values; small samples are flagged; correlation is not called causation."),
    ("One real model", "The India CPI nowcast, evaluated against a no-change baseline on unseen months."),
    ("Reproducible", "scripts/download_data.py rebuilds every dataset; the notebook runs top to bottom."),
    ("Limitations stated", "Data & Sources page lists every gap and each series' date range."),
    ("Shared publicly", "GitHub README with the key findings."),
]
cols = st.columns(3)
for i, (title, how) in enumerate(checks):
    with cols[i % 3].container(border=True, height="stretch"):
        st.markdown(f"**{title}**")
        st.caption(how)
