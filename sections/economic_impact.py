"""Economic Impact: military spending, shipping disruption, the 2026 supply shock and who pays."""

import numpy as np
import pandas as pd
import streamlit as st

from content.impact_notes import BRENT_INFLUENCES, WHO_BENEFITS, WHO_PAYS
from utils import calculations as calc
from utils import charts, data_loader, style

style.page_header(
    "Economic Impact",
    "What conflicts cost beyond the oil price: defence budgets, shipping routes and household bills.",
)

annual = data_loader.annual_prices()
mil = data_loader.military_spending()
ship = data_loader.supply_shipping()

# ---- Why Brent matters ------------------------------------------------------
st.subheader("Why the Brent price matters")
cols = st.columns(len(BRENT_INFLUENCES))
for col, item in zip(cols, BRENT_INFLUENCES):
    col.container(border=True).markdown(f"**{item}**")
style.source_note(f"{style.DOC_A}, p.4")

# ---- Military spending ------------------------------------------------------
st.subheader("Global military expenditure, 2021-2025")
left, right = st.columns([3, 2])
with left:
    st.plotly_chart(charts.military_bars(mil), width="stretch", config={"displayModeBar": False})
with right:
    known = mil.dropna(subset=["global_usd_billion"])
    first, last = known.iloc[0], known.iloc[-1]
    increase = last.global_usd_billion - first.global_usd_billion
    st.metric(f"Increase {int(first.year)}-{int(last.year)}", f"${increase:,.0f} B",
              style.pct(calc.percent_change(first.global_usd_billion, last.global_usd_billion), 2), border=True)
    st.metric("2025 spending per person", style.usd(last.spending_per_person_usd, 0), border=True)
    st.metric("2026", "Not yet available", border=True)

nominal_growth = mil["global_usd_billion"].pct_change(fill_method=None) * 100
table = pd.DataFrame({
    "Year": mil["year"].astype(str),
    "Total (USD billion)": style.as_text(mil["global_usd_billion"], "${:,.0f}"),
    "Nominal growth (calculated)": style.as_text(nominal_growth, "{:+.2f}%"),
    "Real growth (SIPRI, as cited)": style.as_text(mil["real_growth_pct"], "{:+.1f}%"),
    "Share of world GDP": style.as_text(mil["share_of_world_gdp_pct"], "{:.1f}%"),
})
st.dataframe(table, hide_index=True, width="stretch", height=style.table_height(table))
st.caption(
    "— = not given in the PDF (or cannot be calculated). Nominal growth is calculated from the dollar totals; real growth is "
    "inflation-adjusted and reported by SIPRI, which is why the two columns differ. Compare like with like."
)
style.source_note(f"{style.DOC_B}, pp.2-6 (citing SIPRI)")

# ---- Oil vs military, on a common base -------------------------------------------
st.subheader("Oil price vs military spending (2021 = 100)")
both = annual.merge(mil, on="year").dropna(subset=["global_usd_billion"])
both = both[both["status"] == "final"]
both["oil_index"] = calc.index_to_base(both["brent_usd_per_barrel"], both["brent_usd_per_barrel"].iloc[0])
both["military_index"] = calc.index_to_base(both["global_usd_billion"], both["global_usd_billion"].iloc[0])
st.plotly_chart(charts.indexed_comparison(both), width="stretch", config={"displayModeBar": False})

r = np.corrcoef(both["brent_usd_per_barrel"], both["global_usd_billion"])[0, 1]
c1, c2 = st.columns([1, 3])
c1.metric("Pearson correlation r", f"{r:.2f}", border=True)
c2.markdown(
    f"""
Both series are rescaled so that 2021 = 100, which lets two different units share one axis.
Military spending rose every year, while the oil price rose in 2022 and then fell.

The correlation is **r = {r:.2f}**, but it uses only **{len(both)} years**. That is far too few to support any
conclusion, so treat it as a classroom exercise, not evidence. The report itself notes that
defence budgets can rise even when oil prices fall.
    """
)

# ---- Warring countries ------------------------------------------------------
st.subheader("Military spending of Russia and Ukraine")
cm = data_loader.country_military()
a, b = st.columns(2)
for col, year in zip((a, b), (2022, 2023)):
    part = cm[cm["year"] == year]
    col.markdown(f"**{year}**")
    col.plotly_chart(charts.horizontal_bars(part["country"], part["usd_billion"], " billion USD", height=180),
                     width="stretch", config={"displayModeBar": False}, key=f"cm_{year}")
st.caption("Ukraine 2022: rose by approximately 640% (as stated). Russia 2022 is an estimate; 2023 values are approximate.")

# ---- Shipping and supply -------------------------------------------------------
st.subheader("Shipping disruption: the Red Sea, 2024")
bab_2023 = ship[(ship.measure.str.contains("Bab")) & (ship.period == "2023")]["value"].iloc[0]
bab_2024 = ship[(ship.measure.str.contains("Bab")) & (ship.period == "Jan-Aug 2024")]["value"].iloc[0]
cape_2024 = ship[ship.measure.str.contains("Cape")]["value"].iloc[0]
s1, s2, s3 = st.columns(3)
s1.metric("Bab el-Mandeb, 2023", f"{bab_2023} mb/d", border=True)
s2.metric("Bab el-Mandeb, Jan-Aug 2024", f"{bab_2024} mb/d",
          style.pct(calc.percent_change(bab_2023, bab_2024)) + " (calculated)", border=True)
s3.metric("Cape of Good Hope, Jan-Aug 2024", f"{cape_2024} mb/d", border=True)
st.caption("mb/d = million barrels per day. The PDF gives no 2023 figure for the Cape of Good Hope, so its change "
           "cannot be calculated. Source: report p.5, citing EIA.")

st.subheader("The 2026 energy supply shock (provisional)")
t1, t2, t3 = st.columns(3)
t1.metric("Initial global supply reduction", "~10 mb/d", border=True)
t2.metric("Cumulative supply lost (to Nov 2026)", "2.8 billion barrels", border=True)
t3.metric("Brent, Jan - 13 Nov 2026", style.usd(annual.loc[annual.year == 2026, "brent_usd_per_barrel"].iloc[0]),
          border=True)
st.caption("Sources as cited in the report (p.6): World Bank Commodity Markets Outlook, April 2026; IEA, November 2026. "
           "All 2026 figures are provisional.")

st.subheader("Long-term cost: Ukraine reconstruction")
st.metric("Estimated recovery and reconstruction needs over the next decade", "~$588 billion", border=True)
st.caption("World Bank, Government of Ukraine, European Commission and UN assessment (February 2026), "
           "based on damage up to December 2025, as cited in the report p.6.")

# ---- Who pays ---------------------------------------------------------------
st.subheader("Who actually pays for a war?")
cards = [(f"{i + 1}. {group}", text) for i, (group, text) in enumerate(WHO_PAYS)]
cards.append(("Who may benefit?", WHO_BENEFITS))
for start in range(0, len(cards), 3):  # three cards per row
    row = st.columns(3)
    for col, (title, text) in zip(row, cards[start:start + 3]):
        with col.container(border=True, height="stretch"):
            st.markdown(f"**{title}**")
            st.caption(text)
style.source_note(f"{style.DOC_B}, p.7")
