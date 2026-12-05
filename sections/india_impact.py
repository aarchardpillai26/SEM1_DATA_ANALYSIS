"""Impact on India: what the PDFs say, plus an interactive version of the report's illustrative calculation."""

import streamlit as st

from content.impact_notes import INDIA_EFFECTS, INDIA_FACTS
from utils import calculations as calc
from utils import data_loader, style

style.page_header(
    "Impact on India",
    "India depends heavily on imported crude oil, so international price changes can raise its import bill.",
)

annual = data_loader.annual_prices()

st.warning(
    "The two PDFs contain **no India-specific numbers**: no import volumes, no import bill, no rupee "
    "exchange rates and no Indian fuel prices. This page therefore shows only the qualitative effects described "
    "in the report and a **hypothetical** calculator. To add real figures you would need official Indian data "
    "(for example, oil-import statistics from the Government of India)."
)

# ---- Effects -------------------------------------------------------------------
st.subheader("Possible effects on India")
cols = st.columns(len(INDIA_EFFECTS))
for col, (title, text) in zip(cols, INDIA_EFFECTS):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{title}**")
        st.caption(text)
style.source_note(f"{style.DOC_B}, p.9")

st.subheader("India in the year-wise data")
for year, text, source in INDIA_FACTS:
    st.markdown(f"- **{year}:** {text} :gray[({source})]")

# ---- Calculator ---------------------------------------------------------------
st.subheader("Import-cost calculator (hypothetical)")
st.markdown(
    "The report illustrates the cost of a price rise like this: "
    "*5,000,000 barrels/day x \\$10 = \\$50 million per day, or \\$1.5 billion over 30 days.* "
    "Change the inputs below to explore the same formula. **The default volume is the report's example, not "
    "India's actual import quantity.**"
)

mode = st.radio("Price increase", ["Enter my own", "Use a change between two years in the dataset"], horizontal=True)

c1, c2, c3 = st.columns(3)
barrels = c1.number_input("Barrels imported per day", min_value=0, value=5_000_000, step=250_000)
days = c3.number_input("Number of days", min_value=1, value=30, step=1)

if mode == "Enter my own":
    increase = c2.number_input("Price increase (USD per barrel)", value=10.0, step=1.0)
else:
    years = annual["year"].tolist()
    y1, y2 = c2.columns(2)
    year_from = y1.selectbox("From", years, index=years.index(2021))
    year_to = y2.selectbox("To", years, index=years.index(2022))
    p_from = annual.loc[annual.year == year_from, "brent_usd_per_barrel"].iloc[0]
    p_to = annual.loc[annual.year == year_to, "brent_usd_per_barrel"].iloc[0]
    increase = p_to - p_from
    c2.caption(f"Brent {year_from}: ${p_from:.2f} -> {year_to}: ${p_to:.2f}  =  {increase:+.2f} USD/barrel")
    if 2026 in (year_from, year_to):
        c2.caption(style.PROVISIONAL_NOTE)

per_day, total = calc.extra_import_cost(barrels, increase, days)

r1, r2 = st.columns(2)
r1.metric("Extra cost per day", f"${per_day / 1e6:,.1f} million", border=True)
r2.metric(f"Extra cost over {days} days", f"${total / 1e9:,.2f} billion", border=True)

st.code(
    f"extra per day = {barrels:,} barrels x ${increase:,.2f} = ${per_day:,.0f}\n"
    f"extra total   = ${per_day:,.0f} x {days} days = ${total:,.0f}",
    language=None,
)
st.caption("A negative result means savings (the price fell). This is a hypothetical illustration, not India's "
           "recorded expenditure. Domestic fuel prices also depend on taxes and pricing decisions not covered here.")
