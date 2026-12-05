"""Homepage / dashboard: headline numbers, the main chart and links to every section."""

import streamlit as st

from utils import calculations as calc
from utils import charts, data_loader, style

style.page_header(
    "Impact of Geopolitical Conflicts on Crude Oil Prices",
    "A statistical and mathematical analysis of Brent crude, 2016-2026 &nbsp;|&nbsp; "
    "LAUC Lab project, B.Tech CSE (AI & ML)",
)

annual = data_loader.annual_prices()
final = data_loader.final_years_only(annual)
mil = data_loader.military_spending()


def price_in(year):
    return annual.loc[annual["year"] == year, "brent_usd_per_barrel"].iloc[0]


# ---- Headline numbers -----------------------------------------------------
highest = final.loc[final["brent_usd_per_barrel"].idxmax()]
lowest = final.loc[final["brent_usd_per_barrel"].idxmin()]
mean_all = final["brent_usd_per_barrel"].mean()

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric(f"Highest annual average ({int(highest.year)})", style.usd(highest.brent_usd_per_barrel),
              style.pct(calc.percent_change(price_in(highest.year - 1), highest.brent_usd_per_barrel)) + " vs previous year",
              border=True)
with c2:
    st.metric(f"Lowest annual average ({int(lowest.year)})", style.usd(lowest.brent_usd_per_barrel),
              style.pct(calc.percent_change(price_in(lowest.year - 1), lowest.brent_usd_per_barrel)) + " vs previous year",
              border=True)
with c3:
    st.metric(f"Mean, {final.year.min()}-{final.year.max()} (calculated)", style.usd(mean_all),
              help=f"Mean of the {len(final)} final annual averages. 2026 is excluded because it is provisional.",
              border=True)
with c4:
    st.metric("2026 provisional (to 13 Nov)", style.usd(price_in(2026)),
              style.pct(calc.percent_change(price_in(2025), price_in(2026))) + " vs 2025",
              delta_color="off", border=True,
              help="Not like-for-like: a partial-year average compared with a full-year average.")

# ---- Main chart -------------------------------------------------------------
st.subheader("Annual average Brent crude price")
st.plotly_chart(charts.annual_price_bars(annual), width="stretch", config={"displayModeBar": False})
st.caption("Bars are annual averages in US dollars per barrel. " + style.PROVISIONAL_NOTE +
           " The outlined bar marks it as provisional.")

# ---- Key message ------------------------------------------------------------
left, right = st.columns([3, 2])
with left:
    st.subheader("What the data shows")
    st.markdown(
        """
- **2022** had the highest annual average in the dataset, the year Russia launched its full-scale invasion of Ukraine.
- **2020** had the lowest, driven by the COVID-19 demand collapse rather than a war.
- **2023-2025**: prices fell even though conflicts continued, so a war does not automatically mean higher prices.
- **2026** (provisional): disruption in the Strait of Hormuz coincided with a sharp rise again.
- Global military spending rose every year from 2021 to 2025, whether oil prices went up or down.
        """
    )
with right:
    st.subheader("Data coverage")
    st.markdown(
        """
| Dataset | Years |
|---|---|
| Annual Brent average | 2016-2025, 2026* |
| Monthly Brent | 2016-2020 only |
| Monthly WTI | 2016 only |
| Global military spending | 2021-2025 |
| Shipping and supply figures | 2023, 2024, 2026 |
        """
    )
    st.caption("*Provisional. Full details on the Data & Sources page.")

# ---- Section links ----------------------------------------------------------
st.subheader("Explore the project")
st.info("**Core question:** Do geopolitical conflicts move crude oil in a measurable, repeatable way, and does that "
        "shock land on every country, market and household the same way?")


def link_cards(links):
    cols = st.columns(3)
    for i, (path, title, icon, blurb) in enumerate(links):
        with cols[i % 3].container(border=True, height="stretch"):
            st.page_link(path, label=title, icon=icon)
            st.caption(blurb)


st.markdown("**Part 1 · Research PDFs, 2016-2026** (annual and monthly data from the two research documents)")
link_cards([
    ("sections/price_graph.py", "Price Trends", ":material/show_chart:", "Trend line, yearly changes and monthly volatility."),
    ("sections/year_explorer.py", "Year Explorer", ":material/calendar_month:", "Click any year for its prices, events and statistics."),
    ("sections/timeline.py", "Geopolitical Timeline", ":material/timeline:", "Events from 2016 to 2026 alongside the price."),
    ("sections/economic_impact.py", "Economic Impact", ":material/payments:", "Military spending, shipping disruption and who pays."),
    ("sections/india_impact.py", "Impact on India", ":material/flag:", "How price changes affect an oil-importing country."),
    ("sections/about_data.py", "Data & Sources", ":material/fact_check:", "Where every number comes from, and known gaps."),
])
st.markdown("**Part 2 · Conflict shock study** (8 events from 1990 to 2026, daily market data)")
link_cards([
    ("sections/shock_question.py", "Question & Event Set", ":material/help:", "The three layers, the 8 events and nominal vs real oil."),
    ("sections/shock_event_study.py", "War & Oil Event Study", ":material/stacked_line_chart:", "Event overlay, spike half-life and rolling volatility."),
    ("sections/shock_nations.py", "Do All Nations Feel It?", ":material/public:", "Country heatmap, importers vs exporters, subsidies."),
    ("sections/shock_markets.py", "Markets, Gold & Silver", ":material/candlestick_chart:", "Where money runs: indices, metals, Indian stocks."),
    ("sections/shock_pass_through.py", "Inflation Pass-Through", ":material/trending_up:", "Lagged regressions and the CPI nowcast model."),
    ("sections/shocklens.py", "ShockLens & Roadmap", ":material/rocket_launch:", "Startup angle, stages, existing apps, team split."),
])

style.source_note(f"Part 1: {style.DOC_A}; {style.DOC_B}. Part 2: EIA/FRED, Yahoo Finance, OECD, GPR index. "
                  "Calculated values are labelled as calculated.")
