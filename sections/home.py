"""Homepage / dashboard: headline numbers, the main chart and links to every section."""

import pandas as pd
import streamlit as st

from content.year_notes import YEAR_NOTES
from utils import calculations as calc
from utils import charts, data_loader, event_study as es, market_data as md, price_chain as pc
from utils import stats_tests as stt, style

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
fig = charts.annual_price_bars(annual)
# Label the highest, the lowest and the provisional year with the PDFs' own one-line title for that year.
for year in [int(highest.year), int(lowest.year), int(annual["year"].max())]:
    fig.add_annotation(x=year, y=price_in(year), text=YEAR_NOTES[year]["title"].replace(" (provisional)", ""),
                       showarrow=True, arrowhead=0, arrowcolor=style.AXIS, ax=0, ay=-52, yshift=14,
                       font=dict(size=11, color=style.INK_SOFT), bgcolor="rgba(255,255,255,0.85)")
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.caption("Bars are annual averages in US dollars per barrel. " + style.PROVISIONAL_NOTE +
           " The outlined bar marks it as provisional.")

# ---- Key findings: every number below is calculated from the data ------------------------
@st.cache_data
def shock_findings():
    """Part 2 headline numbers (cached: they need every event's daily prices)."""
    events = md.events()
    brent = md.series("Brent")
    halves = pd.DataFrame([{"type": e.type, "half_life": es.half_life(brent, e.date)["half_life_days"],
                            "d60": es.window_return(brent, e.date, 0, 60)} for e in events.itertuples()])
    hormuz = events.set_index("event_id").loc["hormuz_2026", "date"]
    chain, _, _ = pc.shock_chain(hormuz)
    gpr_change = md.gpr().pct_change() * 100
    brent_change = md.brent_monthly_average().pct_change() * 100
    r_risk = stt.regression(gpr_change, brent_change)["r"]
    return {
        "hl_supply": halves.loc[halves.type == "supply cut", "half_life"].median(),
        "hl_risk": halves.loc[halves.type == "risk only", "half_life"].median(),
        "d60_supply": halves.loc[halves.type == "supply cut", "d60"].mean(),
        "d60_risk": halves.loc[halves.type == "risk only", "d60"].mean(),
        "chain": chain, "r_risk": r_risk,
    }


changes = calc.add_year_on_year_change(final, "brent_usd_per_barrel").set_index("year")["change_pct"]
peak = int(highest.year)
after_peak = changes.loc[peak + 1:]
falls_after_peak = int((after_peak < 0).sum())
mil_known = mil.dropna(subset=["global_usd_billion"])
mil_every_year = bool(mil_known["global_usd_billion"].is_monotonic_increasing)
f = shock_findings()
ch = f["chain"]

left, right = st.columns([3, 2])
with left:
    st.subheader("What the data shows")
    st.markdown("**From the research PDFs, 2016-2026**")
    st.markdown(
        f"- **{peak}** had the highest annual average (${highest.brent_usd_per_barrel:.2f}): "
        f"{YEAR_NOTES[peak]['title']}.\n"
        f"- **{int(lowest.year)}** had the lowest (${lowest.brent_usd_per_barrel:.2f}): "
        f"{YEAR_NOTES[int(lowest.year)]['title']}, not a war.\n"
        f"- **After {peak}** the price fell in {falls_after_peak} of the next {len(after_peak)} years even though "
        "conflicts continued, so a war does not automatically mean higher prices.\n"
        f"- **2026** (provisional) is {calc.percent_change(price_in(2025), price_in(2026)):+.0f}% above 2025: "
        f"{YEAR_NOTES[2026]['title'].replace(' (provisional)', '')}.\n"
        f"- **Military spending** {'rose every year' if mil_every_year else 'mostly rose'} from "
        f"{int(mil_known.year.min())} to {int(mil_known.year.max())}, whether oil went up or down."
        .replace("$", "\\$")   # "$" escaped so Streamlit doesn't read it as maths
    )
    st.markdown("**From the conflict shock study, 8 events since 1990**")
    st.markdown(
        f"- **Supply cuts last, fear fades:** half of a supply-cut spike took a median {f['hl_supply']:.0f} trading "
        f"days to fade, against {f['hl_risk']:g} for risk-only events; 60 days on, Brent averaged "
        f"{f['d60_supply']:+.1f}% vs {f['d60_risk']:+.1f}%.\n"
        f"- **Risk alone barely moves oil:** month to month, geopolitical risk and Brent correlate at only "
        f"r = {f['r_risk']:.2f}.\n"
        f"- **The shock shrinks on its way to Indian households:** in the Hormuz crisis Brent rose "
        f"{ch[pc.BRENT_INR]:+.0f}% in rupees, wholesale fuel {ch[pc.WPI_OIL]:+.0f}%, all wholesale prices "
        f"{ch[pc.WPI_ALL]:+.1f}% and consumer prices {ch[pc.CPI]:+.1f}%."
    )
with right:
    st.subheader("Data coverage")
    st.markdown(
        """
| Dataset | Years |
|---|---|
| Annual Brent average (PDFs) | 2016-2025, 2026* |
| Monthly Brent (PDFs) | 2016-2020 |
| Global military spending (PDFs) | 2021-2025 |
| Daily Brent, WTI, gas (EIA) | 1986-2026 |
| Markets, currencies, Indian stocks (Yahoo) | from 1985-2017, to 2026 |
| CPI and bond yields, 8 countries (OECD) | 1989-2026 |
| India WPI (Office of the Economic Adviser) | Apr 2012 - Apr 2026 |
| NSE sector indices, Indian companies (Yahoo) | 2011-2026; companies from 1996-2020 |
| Geopolitical risk index (GPR) | 1985-2026 |
        """
    )
    st.caption("*Provisional. Exact date ranges for every series are on the Data & Sources page.")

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
    ("sections/india_impact.py", "Impact on India", ":material/flag:", "Oil, the rupee, sectors, refiners and defence stocks."),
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
st.page_link("sections/glossary.py", label="New to these terms? The Glossary explains every indicator and key word",
             icon=":material/menu_book:")

style.source_note(f"Part 1: {style.DOC_A}; {style.DOC_B}. Part 2: EIA/FRED, Yahoo Finance, OECD, GPR index. "
                  "Calculated values are labelled as calculated.")
