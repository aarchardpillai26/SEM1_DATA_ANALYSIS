"""Geopolitical Timeline: every event in the PDFs, and how prices moved around dated events."""

import pandas as pd
import streamlit as st

from utils import calculations as calc
from utils import charts, data_loader, style

style.page_header(
    "Geopolitical Timeline",
    "Conflicts, sanctions, supply decisions and demand shocks from 2016 to 2026.",
)

events = data_loader.events()
annual = data_loader.annual_prices()
monthly = data_loader.monthly_prices()

# ---- Filters ----------------------------------------------------------------
f1, f2 = st.columns([2, 1])
categories = f1.multiselect("Event type", list(style.CATEGORY_COLOURS), default=list(style.CATEGORY_COLOURS))
year_range = f2.slider("Years", 2016, 2026, (2016, 2026))

shown = events[events["category"].isin(categories) & events["year"].between(*year_range)]

# ---- Timeline chart ---------------------------------------------------------
legend = " &nbsp; ".join(
    f"<span style='color:{c}; font-size:1.1rem;'>&#9679;</span> {name}" for name, c in style.CATEGORY_COLOURS.items()
)
st.markdown(legend, unsafe_allow_html=True)
if shown.empty:
    st.info("No events match these filters.")
else:
    st.plotly_chart(charts.timeline_chart(shown), width="stretch", config={"displayModeBar": False})
st.caption("Filled dot = the PDF states the month. Hollow dot = only the year is stated, so it is placed mid-year. "
           "Event types are this project's own grouping; the events and their stated impacts come from the PDFs.")

# ---- Year by year: main issue vs price ------------------------------------------
st.subheader("Main issue and price, year by year")
main_issue = {
    2016: "OPEC strategy and supply glut", 2017: "OPEC production cuts",
    2018: "Iran sanctions and trade tensions", 2019: "Middle East tensions and trade war",
    2020: "COVID-19 demand shock", 2021: "Post-COVID recovery", 2022: "Russia-Ukraine war",
    2023: "Ukraine and Middle East tensions", 2024: "Red Sea and regional conflicts",
    2025: "Continuing conflicts; OPEC+ decisions", 2026: "Middle Eastern energy supply crisis",
}
summary = calc.add_year_on_year_change(annual, "brent_usd_per_barrel")
summary["Main issue (from PDFs)"] = summary["year"].map(main_issue)
summary["Direction"] = summary["change_pct"].apply(
    lambda v: "" if pd.isna(v) else ("Up" if v > 0 else "Down"))
summary = summary[summary["year"].between(*year_range)]
year_table = pd.DataFrame({
    "Year": summary["year"].astype(str),
    "Main issue (from PDFs)": summary["Main issue (from PDFs)"],
    "Brent (USD/bbl)": style.as_text(summary["brent_usd_per_barrel"], "${:.2f}"),
    "Change (calculated)": style.as_text(summary["change_pct"], "{:+.2f}%"),
    "Direction": summary["Direction"],
    "Status": summary["status"],
})
st.dataframe(year_table, hide_index=True, width="stretch", height=style.table_height(year_table))
st.caption("Main issues follow the events table in the LAUC slides (p.3) and the comparison table in the report (p.9). "
           "Change is calculated.")

# ---- Dated events with monthly prices (2016-2020) ---------------------------------
st.subheader("Prices around dated events, 2016-2020")
st.plotly_chart(charts.all_monthly_chart(monthly, events), width="stretch", config={"displayModeBar": False})

monthly = monthly.sort_values(["year", "month_number"]).reset_index(drop=True)
rows = []
dated = events.dropna(subset=["month"])
for _, ev in dated[dated["year"] <= 2020].iterrows():
    position = monthly.index[(monthly.year == ev.year) & (monthly.month_number == ev.month)]
    i = position[0]
    before = monthly.loc[i - 1, "brent_usd_per_barrel"] if i - 1 >= 0 else float("nan")
    during = monthly.loc[i, "brent_usd_per_barrel"]
    after = monthly.loc[i + 2, "brent_usd_per_barrel"] if i + 2 < len(monthly) else float("nan")
    rows.append({
        "Event": ev.event,
        "Month": f"{monthly.loc[i, 'month']} {int(ev.year)}",
        "Month before": style.usd(before) if pd.notna(before) else "—",
        "Event month": style.usd(during),
        "2 months later": style.usd(after) if pd.notna(after) else "—",
        "Change in": style.as_text(pd.Series([calc.percent_change(before, during)]), "{:+.1f}%")[0],
        "Change after": style.as_text(pd.Series([calc.percent_change(during, after)]), "{:+.1f}%")[0],
    })
event_table = pd.DataFrame(rows)
st.dataframe(event_table, hide_index=True, width="stretch", height=style.table_height(event_table))
st.caption(
    "Change in = month before to event month. Change after = event month to two months later. "
    "Calculated from monthly averages; — means the needed month is outside the 2016-2020 data. "
    "A price move in the same month as an event shows they happened together; it does not prove the event "
    "caused it. Events from 2021 onwards cannot be checked this way because the PDFs have no monthly prices after 2020."
)

# ---- Full event list --------------------------------------------------------
with st.expander(f"All {len(shown)} events in the selected range"):
    table = shown.copy()
    table["month"] = table["month"].apply(lambda m: "" if pd.isna(m) else f"{int(m):02d}")
    st.dataframe(
        table.rename(columns={"year": "Year", "month": "Month", "event": "Event", "category": "Type",
                              "stated_impact": "Impact stated in source", "source": "PDF page"}),
        hide_index=True, width="stretch",
        column_config={"Year": st.column_config.NumberColumn(format="%d")},
    )
    st.caption("PDF page: A = LAUC Data collection.pdf, B = Geopolitics_Oil_and_Markets_2021_2026.pdf.")
