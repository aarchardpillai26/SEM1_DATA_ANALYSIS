"""Economic Impact: military spending, shipping disruption, the 2026 supply shock and who pays."""

import numpy as np
import pandas as pd
import streamlit as st

from content.impact_notes import BRENT_INFLUENCES, WHO_BENEFITS, WHO_PAYS
from utils import calculations as calc
from utils import charts, charts_shock, data_loader, event_study as es, market_data as md
from utils import price_chain as pc, style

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

# "What the numbers say": calculated from the table above and the PDFs' Brent averages.
years_n = int(last.year - first.year)
mil_cagr = calc.compound_annual_growth_rate(first.global_usd_billion, last.global_usd_billion, years_n)
brent_by_year = annual.set_index("year")["brent_usd_per_barrel"]
oil_cagr = calc.compound_annual_growth_rate(brent_by_year[int(first.year)], brent_by_year[int(last.year)], years_n)
oil_change = brent_by_year.pct_change() * 100
apart = [int(y) for y, g in zip(known["year"], known["global_usd_billion"].pct_change())
         if g > 0 and oil_change.get(int(y), 0) < 0]
with st.container(border=True):
    st.markdown("**What the numbers say** (calculated)")
    st.markdown(
        f"- **{'Defence budgets rose every year' if known['global_usd_billion'].is_monotonic_increasing else 'Defence budgets mostly rose'}:** "
        f"global military spending grew {mil_cagr:+.1f}% a year (nominal, "
        f"{int(first.year)}-{int(last.year)}), adding ${increase:,.0f} billion. Over the same years the Brent average "
        f"changed {oil_cagr:+.1f}% a year.\n"
        f"- **They did not move together:** spending rose while oil fell in "
        f"{', '.join(map(str, apart)) if apart else 'none of the years'}. Defence budgets kept growing after the "
        "2022 oil spike had faded.\n"
        f"- **{int(last.year)}:** {last.share_of_world_gdp_pct:.1f}% of world GDP, about "
        f"{style.usd(last.spending_per_person_usd, 0)} per person on Earth.".replace("$", "\\$")  # not maths
    )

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
peak_oil = int(both.loc[both["oil_index"].idxmax(), "year"])
mil_rose_every_year = bool((both["military_index"].diff().dropna() > 0).all())
c2.markdown(
    f"""
Both series are rescaled so that 2021 = 100, which lets two different units share one axis.
Military spending {"rose every year" if mil_rose_every_year else "did not rise every year"}
(to {both["military_index"].iloc[-1]:.0f} by {int(both["year"].iloc[-1])}), while the oil price peaked in {peak_oil}
at {both["oil_index"].max():.0f} and ended at {both["oil_index"].iloc[-1]:.0f}.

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

shock_events = md.events().set_index("event_id")
red_sea = shock_events.loc["redsea_2023", "date"]
brent_daily = md.series("Brent")
rs20, rs60 = es.window_return(brent_daily, red_sea, 0, 20), es.window_return(brent_daily, red_sea, 0, 60)
ttf20 = es.window_return(md.series("TTF gas (Europe)"), red_sea, 0, 20)
with st.container(border=True):
    st.markdown("**What happened to the oil price?** (Part 2 data, calculated)")
    st.markdown(
        f"Ships took the long way round Africa, but the oil still arrived. In the 20 trading days after the attacks "
        f"began ({red_sea:%d %b %Y}) Brent moved **{rs20:+.1f}%**, and **{rs60:+.1f}%** after 60 days; European gas "
        f"(TTF) moved {ttf20:+.1f}% over 20 days. A **detour** costs time and freight, but it is not a **loss of "
        "supply**, so the price shock stayed small. That is why the Part 2 event study classes the Red Sea attacks "
        "as *risk only*."
    )
    st.page_link("sections/shock_event_study.py", label="Supply cut vs risk only: the event study",
                 icon=":material/show_chart:")

st.subheader("The 2026 energy supply shock (provisional)")
t1, t2, t3 = st.columns(3)
t1.metric("Initial global supply reduction", "~10 mb/d", border=True)
t2.metric("Cumulative supply lost (to Nov 2026)", "2.8 billion barrels", border=True)
t3.metric("Brent, Jan - 13 Nov 2026", style.usd(annual.loc[annual.year == 2026, "brent_usd_per_barrel"].iloc[0]),
          border=True)
st.caption("Sources as cited in the report (p.6): World Bank Commodity Markets Outlook, April 2026; IEA, November 2026. "
           "All 2026 figures are provisional.")

st.markdown("**From lost barrels to India's prices: 2022 vs 2026** (Part 2 data, calculated)")
left_col, right_col = st.columns(2)
chains = {}
for col, event_id in [(left_col, "ukraine_2022"), (right_col, "hormuz_2026")]:
    event = shock_events.loc[event_id]
    changes, start, end = pc.shock_chain(event["date"])
    chains[event_id] = changes
    with col.container(border=True):
        st.markdown(f"**{event['short_name']}**, {start:%b} to {end:%b %Y}")
        st.plotly_chart(charts.chain_bars(changes, pc.CHAIN_COLOURS, height=260), width="stretch",
                        config={"displayModeBar": False}, key=f"chain_{event_id}")
        st.caption(
            f"Brent rose {changes[pc.BRENT_USD]:+.1f}% but Indian consumer prices only {changes[pc.CPI]:+.1f}%: "
            f"about {changes[pc.CPI] / changes[pc.BRENT_INR] * 100:.0f}% of the rise in rupee oil prices."
        )
a, b = chains["ukraine_2022"], chains["hormuz_2026"]
bigger = "2026" if b[pc.BRENT_USD] > a[pc.BRENT_USD] else "2022"
cpi_bigger = "2026" if b[pc.CPI] > a[pc.CPI] else "2022"
st.caption(
    f"% change from the month before the event to two months after. The oil shock was bigger in {bigger} "
    f"(Brent {a[pc.BRENT_USD]:+.1f}% in 2022 vs {b[pc.BRENT_USD]:+.1f}% in 2026), and consumer prices moved more in "
    f"{cpi_bigger} ({a[pc.CPI]:+.1f}% vs {b[pc.CPI]:+.1f}%). Wholesale fuel rose {a[pc.WPI_OIL]:+.1f}% and "
    f"{b[pc.WPI_OIL]:+.1f}%, so much of the shock stopped between wholesale and retail, where fuel pricing and taxes "
    "sit. See the Price Trends page for the full chain."
)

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

st.markdown("**Who actually paid? Share prices after the shock** (Part 2 data, calculated)")
pick = st.segmented_control("Shock", ["ukraine_2022", "hormuz_2026"], default="hormuz_2026",
                            format_func=lambda e: shock_events.loc[e, "short_name"])
if pick is not None:
    date = shock_events.loc[pick, "date"]
    players = {f"{name} ({kind.lower()})": name for name, kind in md.INDIA_STOCKS.items()}
    players.update({"Nifty 50 (India, importer)": "Nifty 50", "Nikkei 225 (Japan, importer)": "Nikkei 225",
                    "DAX (Germany, importer)": "DAX", "OBX (Norway, exporter)": "OBX (Norway)",
                    "TSX (Canada, exporter)": "TSX (Canada)"})
    moves = pd.Series({label: es.window_return(md.series(col), date, 0, 20) for label, col in players.items()})
    moves = moves.dropna().sort_values(ascending=False)
    st.plotly_chart(charts_shock.signed_bars(list(moves.index), list(moves.values)), width="stretch",
                    config={"displayModeBar": False}, key=f"winners_{pick}")
    producers = moves[[i for i in moves.index if "(producer)" in i]].mean()
    users = moves[[i for i in moves.index if any(k in i for k in ["oil marketer", "airline", "paint maker"])]].mean()
    exporters = moves[[i for i in moves.index if "exporter" in i]].mean()
    importers = moves[[i for i in moves.index if "importer" in i]].mean()
    st.markdown(
        f"Over the 20 trading days after day 0, Indian **oil producers** averaged **{producers:+.1f}%** while companies "
        f"that **buy** oil (fuel retailers, the airline, the paint maker) averaged **{users:+.1f}%**. Stock markets of "
        f"**exporting** countries averaged **{exporters:+.1f}%**, **importing** countries **{importers:+.1f}%**."
    )
    st.caption("Share-price or index change, day 0 to +20 trading days, from Yahoo Finance. One event each, so this "
               "illustrates the cards above; the Markets and Nations pages test it across all 8 events.")
