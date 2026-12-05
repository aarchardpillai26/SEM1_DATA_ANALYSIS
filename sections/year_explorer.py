"""Year Explorer: click a bar (or a year button) to see everything the PDFs say about that year."""

import pandas as pd
import streamlit as st

from content.year_notes import YEAR_NOTES
from utils import calculations as calc
from utils import charts, data_loader, style

style.page_header(
    "Year Explorer",
    "Click a bar in the chart, or a year button, to open that year's details.",
)

annual = data_loader.annual_prices()
monthly = data_loader.monthly_prices()
events = data_loader.events()
mil = data_loader.military_spending()
years = annual["year"].tolist()

# The selected year is kept in st.session_state under the key "year".
if "year" not in st.session_state:
    st.session_state["year"] = 2022


st.pills("Year", years, key="year", label_visibility="collapsed")
selected = st.session_state["year"]

# The chart gets a new key for each selected year, so it always starts with
# nothing selected and any bar can be clicked straight away.
chart_key = f"price_chart_{selected}"


def on_chart_click():
    """Runs when a bar is clicked: copy the clicked year into the year buttons."""
    points = st.session_state[chart_key].selection.points
    if points:
        st.session_state["year"] = int(points[0]["x"])


st.plotly_chart(
    charts.annual_price_bars(annual, selected_year=selected),
    key=chart_key, on_select=on_chart_click, selection_mode="points",
    width="stretch", config={"displayModeBar": False},
)

if selected is None:
    st.info("Select a year to see its details.")
    st.stop()

# ---------------------------------------------------------------------------
row = annual[annual["year"] == selected].iloc[0]
notes = YEAR_NOTES[selected]
is_provisional = row["status"] == "provisional"

tag = ("<span class='tag tag-provisional'>Provisional</span>" if is_provisional
       else "<span class='tag tag-final'>Final annual average</span>")
st.markdown(f"## {selected}: {notes['title']} {tag}", unsafe_allow_html=True)

if "warning" in notes:
    st.warning(notes["warning"])

# ---- Key numbers ------------------------------------------------------------
previous = annual[annual["year"] == selected - 1]
change = (calc.percent_change(previous["brent_usd_per_barrel"].iloc[0], row["brent_usd_per_barrel"])
          if not previous.empty else float("nan"))
mil_row = mil[mil["year"] == selected]
mil_value = mil_row["global_usd_billion"].iloc[0] if not mil_row.empty else float("nan")

c1, c2, c3 = st.columns(3)
c1.metric("Brent annual average", style.usd(row["brent_usd_per_barrel"], suffix=" /bbl"), border=True)
c2.metric(f"Change from {selected - 1} (calculated)", style.pct(change, 2), border=True)
c3.metric("Global military spending", style.usd(mil_value, 0, " B"), border=True)

if mil_row.empty:
    st.caption("Military spending figures in the PDFs cover 2021-2025 only.")

# ---- Story and events -------------------------------------------------------
left, right = st.columns([1, 1])
with left:
    st.subheader("What happened")
    for point in notes["points"]:
        st.markdown(f"- {point}")
    style.source_note(notes["source"].replace("A,", "LAUC slides,").replace("B,", "report,"))

with right:
    st.subheader("Events listed for this year")
    year_events = events[events["year"] == selected]
    for _, ev in year_events.iterrows():
        month = f"{int(ev['month']):02d}/{selected}" if pd.notna(ev["month"]) else "Month not stated"
        with st.container(border=True):
            st.markdown(f"**{ev['event']}**  \n:gray[{month} &middot; {ev['category']}]")
            if isinstance(ev["stated_impact"], str):
                st.caption(f"Impact stated in source: {ev['stated_impact']}")

# ---- Monthly detail (2016-2020 only) ---------------------------------------
st.subheader("Monthly prices")
month_data = monthly[monthly["year"] == selected]
if month_data.empty:
    st.info(f"The PDFs do not contain monthly prices for {selected}. Monthly data is available for 2016-2020 only.")
else:
    wti = data_loader.wti_monthly()
    wti_year = wti[wti["year"] == selected]
    st.plotly_chart(
        charts.monthly_price_chart(month_data, wti_year if not wti_year.empty else None, year_events),
        width="stretch", config={"displayModeBar": False},
    )
    s = calc.monthly_summary(month_data)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Highest month", f"{s['highest_month']}: ${s['highest_value']:.2f}", border=True)
    m2.metric("Lowest month", f"{s['lowest_month']}: ${s['lowest_value']:.2f}", border=True)
    m3.metric("Range", style.usd(s["range"]), border=True)
    m4.metric("Std deviation", style.usd(s["std"]), border=True)
    st.caption("Statistics above are calculated from the 12 monthly values. Vertical lines mark events "
               "whose month is stated in the PDFs.")

    with st.expander("Month-on-month change (calculated)"):
        mom = calc.add_month_on_month_change(month_data)
        st.plotly_chart(charts.change_bars(mom, "Change vs previous month"), width="stretch",
                        config={"displayModeBar": False})

# ---- Extra data that exists only for some years ---------------------------
if selected == 2016:
    st.subheader("Brent vs WTI, 2016")
    wti = data_loader.wti_monthly()
    spread = month_data.merge(wti, on=["year", "month_number", "month"])
    spread["Brent - WTI"] = spread["brent_usd_per_barrel"] - spread["wti_usd_per_barrel"]
    st.dataframe(spread[["month", "brent_usd_per_barrel", "wti_usd_per_barrel", "Brent - WTI"]].rename(
        columns={"month": "Month", "brent_usd_per_barrel": "Brent", "wti_usd_per_barrel": "WTI"}),
        hide_index=True, width="stretch",
        column_config={c: st.column_config.NumberColumn(format="$%.2f") for c in ["Brent", "WTI", "Brent - WTI"]})
    st.caption("Brent - WTI spread is calculated. 2016 is the only year with monthly WTI in the PDFs.")

if selected == 2019:
    st.subheader("Benchmark comparison, 2019")
    bench = data_loader.benchmarks_2019()
    st.plotly_chart(charts.horizontal_bars(bench["benchmark"], bench["average_usd_per_barrel"], " USD/barrel"),
                    width="stretch", config={"displayModeBar": False})
    st.caption("'Global Crude Oil Average' is not defined in the PDF; a simple mean of the other three "
               "would be $61.50, not $61.40, so it was calculated some other way.")

if selected == 2020:
    st.subheader("Daily price statistics, 2020")
    daily = data_loader.daily_stats_2020()
    cols = st.columns(len(daily))
    for col, (_, d) in zip(cols, daily.iterrows()):
        value = f"{d['value']:+.1f}%" if d["unit"] == "%" else f"${d['value']:.2f}"
        col.metric(d["statistic"], value, border=True)
    st.caption("From LAUC slides p.13. The PDF does not give the dates of the high, low, opening and closing prices.")

if selected in (2022, 2023):
    st.subheader(f"Military spending of the warring countries, {selected}")
    cm = data_loader.country_military()
    cm = cm[cm["year"] == selected]
    st.plotly_chart(charts.horizontal_bars(cm["country"], cm["usd_billion"], " billion USD", height=200),
                    width="stretch", config={"displayModeBar": False})
    st.caption("; ".join(f"{r.country}: {r.note}" for r in cm.itertuples() if isinstance(r.note, str)))

if selected in (2023, 2024, 2026):
    st.subheader("Supply and shipping figures")
    ship = data_loader.supply_shipping()
    ship = ship[ship["period"].astype(str).str.contains(str(selected))]
    st.dataframe(ship[["measure", "period", "value", "unit", "cited_source"]], hide_index=True, width="stretch")

if is_provisional:
    st.info(style.PROVISIONAL_NOTE)
