"""Conflict shock study, part 1: the question, the three layers, the 8 events and the data coverage."""

import pandas as pd
import streamlit as st

from utils import charts_shock, event_study as es, market_data as md, style

style.page_header(
    "One shock, traced through three layers",
    "Project 4.1 &nbsp;|&nbsp; War and global oil prices: a statistical and mathematical analysis",
)

st.info(
    "**Core question.** Do geopolitical conflicts move crude oil in a measurable, repeatable way, and does "
    "that shock land on every country, market and household the same way?"
)

c1, c2, c3 = st.columns(3)
with c1.container(border=True, height="stretch"):
    st.markdown("**1 · Energy**")
    st.caption("Brent and WTI crude, natural gas (US Henry Hub, European TTF). Price changes, % and log returns, volatility.")
    st.page_link("sections/shock_event_study.py", label="Event study and volatility", icon=":material/arrow_forward:")
with c2.container(border=True, height="stretch"):
    st.markdown("**2 · Economy**")
    st.caption("Inflation before vs after, exchange rates, the country comparison and oil-to-inflation pass-through.")
    st.page_link("sections/shock_nations.py", label="Do all nations feel it?", icon=":material/arrow_forward:")
    st.page_link("sections/shock_pass_through.py", label="Inflation pass-through", icon=":material/arrow_forward:")
with c3.container(border=True, height="stretch"):
    st.markdown("**3 · Markets**")
    st.caption("Stock indices (Nifty, S&P 500, DAX, Nikkei, Tadawul), gold, silver and the VIX fear gauges.")
    st.page_link("sections/shock_markets.py", label="Where money runs", icon=":material/arrow_forward:")

# ---- The event set ---------------------------------------------------------------
st.subheader("The event set")
events = md.events()
show = events[["short_name", "date", "region", "type", "type_reason", "date_note"]].copy()
show["date"] = show["date"].dt.strftime("%d %b %Y")
st.dataframe(
    show.rename(columns={"short_name": "Event", "date": "Event date", "region": "Region", "type": "Type",
                         "type_reason": "Why this type", "date_note": "What happened on that date"}),
    hide_index=True, width="stretch", height=style.table_height(show),
)
st.caption(
    "Day 0 in every analysis is the first trading day on or after the event date. The 'supply cut' / 'risk only' "
    "label is this project's classification (the deck asks for it and names 2022 and 2026 as supply cuts). "
    "The 2026 date (28 Feb 2026, US and Israeli strikes on Iran, followed by closure of the Strait of Hormuz) is "
    "from the US Congressional Research Service report on the conflict."
)

# ---- Data coverage ----------------------------------------------------------------
st.subheader("Which data exists for which event?")
assets = list(md.ASSETS)
coverage = pd.DataFrame(
    {a: ["✓" if es.has_data_at(md.series(a), e.date) else "—" for e in events.itertuples()] for a in assets},
    index=events["short_name"],
)
st.dataframe(coverage, width="stretch", height=style.table_height(coverage))
st.caption(
    "✓ = daily prices are available on the event date. Older events have less data: Yahoo Finance's gold, silver "
    "and gas futures start in 2000, Nifty in 2007, India VIX in 2008 and TTF gas in 2017. Tadawul (Saudi stock "
    "market) is not available from Yahoo Finance at all. Brent, WTI and Henry Hub use EIA spot prices from FRED, "
    "which reach back to 1987 (gas: 1997)."
)

# ---- Long-run trend, nominal vs real ---------------------------------------------
st.subheader("Brent since 1987: nominal vs inflation-adjusted")
brent_m = md.brent_monthly_average()
cpi = md.us_cpi_index()
latest = cpi.dropna().index.max()
real = brent_m * cpi.loc[latest] / cpi.reindex(brent_m.index)
trend = pd.DataFrame({"Nominal (USD)": brent_m, f"Real ({latest:%b %Y} USD)": real})
fig = charts_shock.line_chart(trend, trend.columns, [style.BLUE, style.ORANGE], "USD per barrel (monthly average)")
st.plotly_chart(charts_shock.add_event_markers(fig, events), width="stretch", config={"displayModeBar": False})
st.caption(
    f"Real price = nominal price x (US CPI in {latest:%b %Y} / US CPI in that month). The deck's watch-out: compare "
    "1990 and 2026 only after adjusting for inflation. Months after the latest CPI release have no real price."
)

g90 = real.loc["1990-08":"1990-12"].max()
h26 = real.loc["2026-03":"2026-06"].max()
k1, k2 = st.columns(2)
k1.metric("Highest real monthly Brent, Aug-Dec 1990", style.usd(g90), border=True)
k2.metric("Highest real monthly Brent, Mar-Jun 2026", style.usd(h26), border=True)

# ---- Toolkit and watch-outs -----------------------------------------------------------
st.subheader("Toolkit used in this study")
st.markdown(
    "Mean and standard deviation · % and log returns · volatility · correlation · regression · "
    "time-series trends · event study"
)
with st.expander("Data watch-outs (from the project deck)"):
    st.markdown(
        """
- **Correlation is not causation.** Oil also moves on OPEC+ decisions, demand and recessions. 2008 and 2020 are not in the event set for this reason.
- **Overlapping shocks.** 2022 had a war and the fastest interest-rate rises in decades. Results for 2022 mix both.
- **Calendar traps.** Markets close on different days and in different time zones, so every series is aligned on its own trading days.
- **Nominal vs real.** See the chart above.
- **A live, painful event.** The 2026 crisis is ongoing. This project analyses prices and data, not sides.
        """
    )
style.source_note("EIA via FRED (Brent, WTI, Henry Hub), FRED (US CPI), Yahoo Finance via yfinance (markets). "
                  "Download dates: Data & Sources page.")
