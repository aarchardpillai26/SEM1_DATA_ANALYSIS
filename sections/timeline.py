"""
Geopolitical Timeline: every event in the PDFs, how prices moved around dated events,
and whether measured geopolitical risk (the GPR index) moves the oil price.
"""

import numpy as np
import pandas as pd
import streamlit as st

from utils import calculations as calc
from utils import charts, charts_shock, data_loader, market_data as md, stats_tests as stt, style
from utils import year_story as ys

style.page_header(
    "Geopolitical Timeline",
    "Conflicts, sanctions, supply decisions and demand shocks from 2016 to 2026, and what the oil price did.",
)

events = data_loader.events()
annual = data_loader.annual_prices()
shock_events = md.events()
gpr = md.gpr()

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

# ---- 1. Year by year: main issue vs price ------------------------------------------
st.subheader("1. Main issue, events and price, year by year")
main_issue = {
    2016: "OPEC strategy and supply glut", 2017: "OPEC production cuts",
    2018: "Iran sanctions and trade tensions", 2019: "Middle East tensions and trade war",
    2020: "COVID-19 demand shock", 2021: "Post-COVID recovery", 2022: "Russia-Ukraine war",
    2023: "Ukraine and Middle East tensions", 2024: "Red Sea and regional conflicts",
    2025: "Continuing conflicts; OPEC+ decisions", 2026: "Middle Eastern energy supply crisis",
}
summary = calc.add_year_on_year_change(annual, "brent_usd_per_barrel")
summary["Main issue (from PDFs)"] = summary["year"].map(main_issue)
counts = events.groupby("year").size()
conflicts = events[events["category"] == "Conflict & instability"].groupby("year").size()
summary["events"] = summary["year"].map(counts).fillna(0).astype(int)
summary["conflict_events"] = summary["year"].map(conflicts).fillna(0).astype(int)
gpr_year = gpr.groupby(gpr.index.year).mean()
summary["gpr"] = summary["year"].map(gpr_year)
summary["gpr_change"] = summary["gpr"].pct_change() * 100
in_range = summary[summary["year"].between(*year_range)]
year_table = pd.DataFrame({
    "Year": in_range["year"].astype(str),
    "Main issue (from PDFs)": in_range["Main issue (from PDFs)"],
    "Events listed": in_range["events"],
    "of which conflict": in_range["conflict_events"],
    "Geopolitical risk (GPR, avg)": style.as_text(in_range["gpr"], "{:.0f}"),
    "Brent (USD/bbl)": style.as_text(in_range["brent_usd_per_barrel"], "${:.2f}"),
    "Brent change": style.as_text(in_range["change_pct"], "{:+.1f}%"),
    "Status": in_range["status"],
})
st.dataframe(year_table, hide_index=True, width="stretch", height=style.table_height(year_table))
st.caption("Main issues follow the events table in the LAUC slides (p.3) and the comparison table in the report (p.9). "
           "Events listed = rows in the PDFs' events table. GPR = Geopolitical Risk index (Caldara & Iacoviello, "
           "average of the months; 100 = the 1985-2019 average), a measure of how much newspapers write about wars, "
           "threats and terrorism. Brent change and GPR averages are calculated. 2026 is provisional.")

final = summary[(summary["status"] == "final") & summary["change_pct"].notna()]
with_conflict = final[final["conflict_events"] > 0]
without = final[final["conflict_events"] == 0]
low_year = int(final.loc[final['change_pct'].idxmin(), 'year'])
r_gpr = final["change_pct"].corr(final["gpr_change"])
up_with_gpr = int(((final["gpr_change"] > 0) & (final["change_pct"] > 0)).sum())
gpr_up = int((final["gpr_change"] > 0).sum())
with st.container(border=True):
    st.markdown("**What the table says** (calculated, final years 2017-2025)")
    st.markdown(
        f"- **Years with a conflict event** ({', '.join(map(str, with_conflict['year']))}) saw Brent change "
        f"{with_conflict['change_pct'].mean():+.1f}% on average; years without one "
        f"{without['change_pct'].mean():+.1f}%. With {len(final)} years this is a description, not a test.\n"
        f"- **Measured risk and oil moved together only loosely:** geopolitical risk rose in {gpr_up} years, and "
        f"Brent rose in {up_with_gpr} of them. Correlation of yearly changes: r = {r_gpr:.2f} over {len(final)} "
        "years, too few to rely on.\n"
        f"- **Not every big move was a war:** the biggest fall ({low_year}, {final.set_index('year').loc[low_year, 'change_pct']:+.1f}%) "
        f"came from: {main_issue[low_year]}."
    )

# ---- 2. Risk vs oil over 40 years ------------------------------------------------------
st.subheader("2. Does geopolitical risk move the oil price?")
st.markdown("Newspapers' measure of geopolitical risk (top) and the Brent price (bottom), month by month since 1987. "
            "Two panels instead of two y-axes, because the units are different.")
brent_monthly = ys.full_month_average(md.series("Brent"))
panels = {"Geopolitical risk (GPR)": gpr.loc["1987-05":], "Brent (US$/barrel)": brent_monthly}
st.plotly_chart(
    charts_shock.stacked_panels(panels, {"Geopolitical risk (GPR)": style.RED, "Brent (US$/barrel)": style.BLUE},
                                {"Geopolitical risk (GPR)": "GPR index", "Brent (US$/barrel)": "US$/barrel"},
                                shock_events),
    width="stretch", config={"displayModeBar": False},
)

both = pd.DataFrame({"gpr": gpr, "brent": brent_monthly}).dropna()
both["gpr_jump"] = both["gpr"].pct_change() * 100
both["brent_same"] = both["brent"].pct_change() * 100
lags = stt.lag_table(both["gpr_jump"], both["brent_same"], max_lag=3)


def event_name(month):
    """Name of a Part 2 shock (in the month, or its last week before) or a dated Part 1 event in the month."""
    month_end = month + pd.offsets.MonthEnd(0)
    hit = shock_events[shock_events["date"].between(month - pd.Timedelta(days=7), month_end)]
    if len(hit):
        return f"{hit['short_name'].iloc[0]} ({hit['type'].iloc[0]})"
    hit = events[(events["year"] == month.year) & (events["month"] == month.month)]
    return hit["event"].iloc[0] if len(hit) else "not in this project's event lists"


spikes = both.nlargest(8, "gpr_jump").sort_index()
spike_table = pd.DataFrame({
    "Month": [f"{d:%b %Y}" for d in spikes.index],
    "Event in this project": [event_name(d) for d in spikes.index],
    "Risk jump (GPR)": style.as_text(spikes["gpr_jump"], "{:+.0f}%"),
    "Brent, same month": style.as_text(spikes["brent_same"], "{:+.1f}%"),
})
st.markdown("**The 8 biggest monthly jumps in geopolitical risk, and what oil did**")
st.dataframe(spike_table, hide_index=True, width="stretch", height=style.table_height(spike_table))

def months(n):
    return f"{n} month" + ("" if n == 1 else "s")


supply = spikes[[("supply cut" in event_name(d)) for d in spikes.index]]
others = spikes.drop(supply.index)
with st.container(border=True):
    st.markdown("**What this says** (calculated)")
    st.markdown(
        f"- **Fear alone rarely lifts oil.** Across {int(lags.loc[0, 'n'])} months, the change in geopolitical risk "
        f"and the change in Brent in the same month have a correlation of only r = {lags.loc[0, 'r']:.2f} "
        f"({stt.significance_label(lags.loc[0, 'p'])}).\n"
        f"- **Risk plus lost supply does.** Of the 8 biggest risk jumps, those that came with a supply-cut event "
        f"saw Brent move {supply['brent_same'].mean():+.1f}% that month on average ({months(len(supply))}); the "
        f"rest {others['brent_same'].mean():+.1f}% ({months(len(others))}).\n"
        "- This matches the Part 2 event study: supply cuts last, risk-only spikes fade."
    )
st.caption("GPR: Caldara & Iacoviello. Brent: EIA daily prices via FRED, averaged by full month. All changes "
           "calculated. A month in the table is matched to an event only if one of this project's event lists has "
           "an event in that month.")
st.page_link("sections/shock_event_study.py", label="Supply cut vs risk only: the event study",
             icon=":material/stacked_line_chart:")

# ---- 3. Dated events with monthly prices ---------------------------------
first, last = year_range
st.subheader(f"3. Prices around dated events, {first}-{last}")
monthly = ys.eia_monthly_table(first, last)
st.plotly_chart(charts.all_monthly_chart(monthly, events), width="stretch", config={"displayModeBar": False})
gap_max, gap_mean, gap_n = ys.pdf_vs_eia_difference()
st.caption(
    "Monthly averages of EIA daily Brent (via FRED), because the PDFs have monthly prices only for 2016-2020. "
    f"Check: across the {gap_n} months both sources cover, the EIA averages differ from the PDFs' monthly prices by at "
    f"most ${gap_max:.2f} (average ${gap_mean:.3f}), so the two agree."
)

monthly = monthly.sort_values(["year", "month_number"]).reset_index(drop=True)
rows = []
dated = events.dropna(subset=["month"])
for _, ev in dated[dated["year"].between(first, last)].iterrows():
    position = monthly.index[(monthly.year == ev.year) & (monthly.month_number == ev.month)]
    if len(position) == 0:
        continue
    i = position[0]
    before = monthly.loc[i - 1, "brent_usd_per_barrel"] if i - 1 >= 0 else np.nan
    during = monthly.loc[i, "brent_usd_per_barrel"]
    after = monthly.loc[i + 2, "brent_usd_per_barrel"] if i + 2 < len(monthly) else np.nan
    rows.append({
        "Event": ev.event, "Type": ev.category,
        "Month": f"{monthly.loc[i, 'month']} {int(ev.year)}",
        "Month before": style.usd(before) if pd.notna(before) else "—",
        "Event month": style.usd(during),
        "2 months later": style.usd(after) if pd.notna(after) else "—",
        "change_in": calc.percent_change(before, during) if pd.notna(before) else np.nan,
        "change_after": calc.percent_change(during, after) if pd.notna(after) else np.nan,
    })
event_table = pd.DataFrame(rows)
if event_table.empty:
    st.info("No events with a stated month in these years.")
else:
    show = event_table.drop(columns=["change_in", "change_after"]).copy()
    show["Change in"] = style.as_text(event_table["change_in"], "{:+.1f}%")
    show["Change after"] = style.as_text(event_table["change_after"], "{:+.1f}%")
    st.dataframe(show, hide_index=True, width="stretch", height=style.table_height(show))
    by_type = event_table.groupby("Type")["change_in"].agg(["mean", "count"])
    st.markdown(
        "**Average change in the event month, by type** (calculated): "
        + "; ".join(f"{t} {row['mean']:+.1f}% ({int(row['count'])} events)" for t, row in by_type.iterrows())
        + ". Few events per type, so these are descriptions, not proof."
    )
    st.caption(
        "Change in = month before to event month. Change after = event month to two months later. — means the needed "
        "month is outside the selected years. A price move in the same month as an event shows they happened "
        "together; it does not prove the event caused it."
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
