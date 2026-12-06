"""
Impact of Geopolitical Conflicts on Crude Oil Prices
A Statistical and Mathematical Analysis - LAUC Lab project

Run with:   streamlit run app.py

This file only sets up the page navigation. Each page lives in the
sections/ folder so it can be read and changed on its own.
"""

import streamlit as st

st.set_page_config(
    page_title="Geopolitics & Crude Oil Prices",
    page_icon=":material/oil_barrel:",
    layout="wide",
)

pages = {
    "Overview": [
        st.Page("sections/home.py", title="Dashboard", icon=":material/dashboard:", default=True),
    ],
    "Part 1 · Research PDFs, 2016-2026": [
        st.Page("sections/price_graph.py", title="Price Trends", icon=":material/show_chart:"),
        st.Page("sections/year_explorer.py", title="Year Explorer", icon=":material/calendar_month:"),
        st.Page("sections/timeline.py", title="Geopolitical Timeline", icon=":material/timeline:"),
        st.Page("sections/economic_impact.py", title="Economic Impact", icon=":material/payments:"),
        st.Page("sections/india_impact.py", title="Impact on India", icon=":material/flag:"),
    ],
    "Part 2 · Conflict shock study, 8 events": [
        st.Page("sections/shock_question.py", title="Question & Event Set", icon=":material/help:"),
        st.Page("sections/shock_event_study.py", title="War & Oil Event Study", icon=":material/stacked_line_chart:"),
        st.Page("sections/shock_nations.py", title="Do All Nations Feel It?", icon=":material/public:"),
        st.Page("sections/shock_markets.py", title="Markets, Gold & Silver", icon=":material/candlestick_chart:"),
        st.Page("sections/shock_pass_through.py", title="Inflation Pass-Through", icon=":material/trending_up:"),
        st.Page("sections/shocklens.py", title="ShockLens & Roadmap", icon=":material/rocket_launch:"),
    ],
    "Reference": [
        st.Page("sections/about_data.py", title="Data & Sources", icon=":material/fact_check:"),
        st.Page("sections/glossary.py", title="Glossary", icon=":material/menu_book:"),
    ],
}

st.navigation(pages).run()
