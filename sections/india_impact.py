"""
Impact on India.

The two research PDFs have no India-specific numbers, so this page combines
  * what the report says (qualitative effects), and
  * real India data downloaded for Part 2 (rupee, CPI inflation, Nifty, India VIX, bond yield),
plus the report's illustrative import-cost calculator.
"""

import pandas as pd
import streamlit as st

from content.impact_notes import INDIA_EFFECTS, INDIA_FACTS
from utils import calculations as calc
from utils import charts_shock, country_impact as ci, data_loader, event_study as es
from utils import market_data as md, price_chain as pc, stats_tests as stt, style
from utils import year_story as ys

style.page_header(
    "Impact on India",
    "India imports most of its crude oil, so world prices, and the rupee they are paid in, reach its economy.",
)

annual = data_loader.annual_prices()
events = md.events()
brent_usd = md.series("Brent")
brent_inr = md.brent_in_rupees()
usd_inr = md.series("USD/INR")
cpi_india = md.cpi_inflation()["India"].dropna()
yield_india = md.bond_yields()["India"].dropna()

st.info(
    "The two research PDFs contain **no India-specific numbers**. The figures on this page come from the "
    "datasets downloaded for Part 2: the rupee exchange rate and Indian stock prices (Yahoo Finance), India's CPI "
    "inflation and 10-year bond yield (OECD) and Brent (EIA via FRED). Brent in rupees is **calculated** as Brent in "
    "dollars × USD/INR. India's actual import volume and import bill are still **not in any dataset** used here, "
    "so the import-cost calculator at the bottom stays hypothetical."
)

# ---- The story in four numbers (all calculated below the line, shown first) ---------------------
monthly = pd.DataFrame({
    "Brent in US dollars": ys.full_month_average(brent_usd),
    "Brent in rupees": ys.full_month_average(brent_inr),
    "Rupees per US$": ys.full_month_average(usd_inr),
}).dropna().loc["2016-01":]
# Compare full calendar years (2016 vs the last complete year), not single months:
# January 2016 was oil's lowest month and would exaggerate the rise.
year_avg = monthly.groupby(monthly.index.year).mean()
full_years = monthly.groupby(monthly.index.year).size()
first_year, last_year = int(year_avg.index[0]), int(full_years[full_years == 12].index.max())
growth = (year_avg.loc[last_year] / year_avg.loc[first_year] - 1) * 100
oil_lag = int(pc.relationships().set_index("Index").loc[pc.WPI_OIL, "Strongest at lag (months)"])
oil_change = md.brent_monthly_average().pct_change(fill_method=None) * 100
lags = stt.lag_table(oil_change, cpi_india.diff())
best = lags.loc[lags["r2"].idxmax()]
hormuz = events.set_index("event_id").loc["hormuz_2026"]
chain, chain_start, chain_end = pc.shock_chain(hormuz["date"])
stocks = pd.DataFrame({
    f"{name} ({kind})": [es.window_return(md.series(name), d, 0, 20) for d in events["date"]]
    for name, kind in md.INDIA_STOCKS.items()
}, index=events["short_name"])
producers_cols = [c for c in stocks.columns if "(Producer)" in c]
buyers_cols = [c for c in stocks.columns if "(Producer)" not in c]
h = stocks.loc[hormuz["short_name"]]

st.subheader("India's oil story in four numbers")
n1, n2, n3, n4 = st.columns(4)
n1.metric(f"Brent {first_year} → {last_year}, in rupees", f"{growth['Brent in rupees']:+.0f}%",
          f"{growth['Brent in US dollars']:+.0f}% in dollars", delta_color="off", border=True,
          help=f"Change in the yearly average, {first_year} to {last_year}. The gap is the weaker rupee.")
n2.metric(f"Hormuz 2026: oil in rupees → consumer prices", f"{chain[pc.BRENT_INR]:+.0f}% → {chain[pc.CPI]:+.1f}%",
          f"{chain_start:%b} to {chain_end:%b %Y}", delta_color="off", border=True,
          help="Brent in rupees vs India's CPI, month before the event to two months after.")
n3.metric("Oil reaches inflation after", f"{int(best['lag_months'])} months",
          f"+10% oil ≈ {best['slope'] * 10:+.2f} pts inflation", delta_color="off", border=True,
          help=f"Lagged regression over {int(best['n'])} months; R² = {best['r2']:.3f}.")
n4.metric("Hormuz 2026: oil buyers' shares", f"{h[buyers_cols].mean():+.1f}%",
          f"producers {h[producers_cols].mean():+.1f}%", delta_color="off", border=True,
          help="Average share-price change over the 20 trading days after day 0. Buyers = oil marketers, IndiGo, "
               "Asian Paints; producers = ONGC, Oil India.")
st.markdown(
    f"**The story:** India pays for oil in dollars, so a weaker rupee ({growth['Rupees per US$']:+.0f}% more rupees per "
    f"dollar, {first_year} to {last_year}) makes every barrel dearer. When a war cuts supply, the rupee price of oil "
    f"jumps; wholesale fuel follows most closely after {oil_lag} month{'s' if oil_lag != 1 else ''}, consumer inflation "
    f"after {int(best['lag_months'])} and only a little. After Hormuz, companies that buy oil fell "
    f"{h[buyers_cols].mean():+.1f}% while producers moved {h[producers_cols].mean():+.1f}%."
)

# ---- 1. Today -------------------------------------------------------------------------
st.subheader("1. India's oil numbers now")


def latest_and_year_ago(s):
    """Latest value, and the value about one year earlier (last observation on or before that date)."""
    last_date = s.index[-1]
    earlier = s.loc[:last_date - pd.DateOffset(years=1)]
    return last_date, s.iloc[-1], (earlier.iloc[-1] if len(earlier) else None)


k = st.columns(4)
for col, (label, s, fmt, unit, date_fmt) in zip(k, [
    ("Brent in rupees", brent_inr, "₹{:,.0f}", " per barrel", "%d %b %Y"),
    ("Rupees per US dollar", usd_inr, "₹{:.2f}", "", "%d %b %Y"),
    ("India CPI inflation", cpi_india, "{:.2f}%", " on a year earlier", "%b %Y"),
    ("India 10-year bond yield", yield_india, "{:.2f}%", "", "%b %Y"),
]):
    date, now, before = latest_and_year_ago(s)
    change = "" if before is None else (
        f"{(now / before - 1) * 100:+.1f}% on a year earlier" if "%" not in fmt
        else f"{now - before:+.2f} pts on a year earlier")
    col.metric(label, fmt.format(now), change, delta_color="off", border=True,
               help=f"Latest value: {date:{date_fmt}}{unit}.")
style.source_note("Brent: EIA via FRED. USD/INR: Yahoo Finance. CPI and bond yield: OECD. Brent in rupees and "
                  "changes: calculated.")

# ---- 2. Oil in rupees ----------------------------------------------------------------------
st.subheader("2. A weaker rupee makes oil dearer for India")
st.markdown(
    "India pays for oil in dollars. When the rupee loses value, the same dollar price costs more rupees. The chart "
    "puts Brent in dollars and Brent in rupees on **one scale**, both indexed to their 2016 average = 100 (the first "
    "year in the PDFs). The gap between the lines is the effect of the rupee."
)
two = monthly[["Brent in US dollars", "Brent in rupees"]]
indexed = two / two.loc[str(first_year)].mean() * 100
fig = charts_shock.line_chart(indexed, indexed.columns, [style.BLUE, style.ORANGE],
                              f"Monthly average, {first_year} average = 100")
fig = charts_shock.add_event_markers(fig, events, start=two.index[0])
gap = indexed.iloc[-1]["Brent in rupees"] - indexed.iloc[-1]["Brent in US dollars"]
fig.add_annotation(x=indexed.index[-1], y=indexed.iloc[-1]["Brent in rupees"], text=f"rupee effect: +{gap:.0f} points",
                   showarrow=True, arrowhead=0, ax=-70, ay=-30, font=dict(size=11, color=style.INK_SOFT))
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.markdown(
    f"From the {first_year} average to the {last_year} average, Brent changed **{growth['Brent in US dollars']:+.0f}%** in "
    f"dollars, the dollar bought **{growth['Rupees per US$']:+.0f}%** more rupees, so Brent in rupees changed "
    f"**{growth['Brent in rupees']:+.0f}%**. (1 + {growth['Brent in US dollars'] / 100:.2f}) × "
    f"(1 + {growth['Rupees per US$'] / 100:.2f}) = {(1 + growth['Brent in rupees'] / 100):.2f}: the two effects "
    "multiply."
)

yearly = pd.DataFrame({
    "Brent (US$/barrel)": brent_usd.groupby(brent_usd.index.year).mean(),
    "Rupees per US$": usd_inr.groupby(usd_inr.index.year).mean(),
    "Brent (₹/barrel)": brent_inr.groupby(brent_inr.index.year).mean(),
    "India CPI inflation (%)": cpi_india.groupby(cpi_india.index.year).mean(),
}).loc[2016:]
yearly["Brent change in US$ (%)"] = yearly["Brent (US$/barrel)"].pct_change() * 100
yearly["Brent change in ₹ (%)"] = yearly["Brent (₹/barrel)"].pct_change() * 100
show = pd.DataFrame({"Year": [f"{y} (to date)" if y == yearly.index.max() else str(y) for y in yearly.index]})
for col, pattern in [("Brent (US$/barrel)", "${:.2f}"), ("Rupees per US$", "₹{:.2f}"),
                     ("Brent (₹/barrel)", "₹{:,.0f}"), ("Brent change in US$ (%)", "{:+.1f}%"),
                     ("Brent change in ₹ (%)", "{:+.1f}%"), ("India CPI inflation (%)", "{:.2f}%")]:
    show[col] = style.as_text(yearly[col].reset_index(drop=True), pattern)
st.dataframe(show, hide_index=True, width="stretch", height=style.table_height(show))
st.caption(
    "Calendar-year averages of daily prices (CPI: average of the monthly values), calculated. The latest year is "
    "incomplete. These Brent averages come from EIA daily prices, so they can differ slightly from the annual "
    "averages printed in the PDFs (used on the Part 1 pages). — = no data."
)

# ---- 3. Around each conflict ---------------------------------------------------------------------
st.subheader("3. What happened in India after each conflict")
rows = []
for e in events.itertuples():
    rows.append({
        "Event": e.short_name,
        "Brent in ₹": es.window_return(brent_inr, e.date, 0, 20),
        "Rupee vs US$": es.window_return(md.currency_value_vs_usd("USD/INR"), e.date, 0, 20),
        "Nifty 50": es.window_return(md.series("Nifty 50"), e.date, 0, 20),
        "India VIX": es.window_return(md.series("India VIX"), e.date, 0, 20),
        "CPI inflation (pts)": ci.monthly_change(cpi_india, e.date),
        "10-yr yield (pts)": ci.monthly_change(yield_india, e.date),
    })
around = pd.DataFrame(rows)
show = around[["Event"]].copy()
for col in around.columns[1:]:
    show[col] = style.as_text(around[col], "{:+.2f}" if "pts" in col else "{:+.1f}%")
st.dataframe(show, hide_index=True, width="stretch", height=style.table_height(show))
st.caption(
    "Day 0 to +20 trading days for Brent in rupees, the rupee (positive = stronger), Nifty 50 and India VIX (the "
    "market's fear gauge). CPI inflation and the bond yield are monthly, so they show the change from the month "
    "before the event to the month after (percentage points). — = no data: the Yahoo rupee series starts in December "
    "2003, Nifty in 2007, India VIX in 2008 and the OECD India bond yield in December 2011."
)
have = around.dropna(subset=["Brent in ₹", "Rupee vs US$"])
rose = have[have["Brent in ₹"] > 0]
st.markdown(
    f"**Pattern** (calculated): in the {len(rose)} events where oil in rupees rose, the rupee also weakened in "
    f"{int((rose['Rupee vs US$'] < 0).sum())} and India VIX rose in {int((rose['India VIX'] > 0).sum())}. "
    + ("When both happen, India is hit twice: dearer oil and a weaker currency to pay for it. "
       if (rose["Rupee vs US$"] < 0).sum() * 2 > len(rose) else "")
    + "Too few events to call it a rule."
    if len(rose) else "No event with both series available."
)
st.page_link("sections/shock_nations.py", label="Compare India with other countries", icon=":material/public:")

# ---- 4. Inflation --------------------------------------------------------------------------
st.subheader("4. Does oil reach Indian consumer prices?")
fig = charts_shock.line_chart(cpi_india.loc["2004-01":].to_frame("India CPI inflation"), ["India CPI inflation"],
                              [style.ORANGE], "CPI inflation, % on a year earlier", height=380)
fig = charts_shock.add_event_markers(fig, events, start=pd.Timestamp("2004-01-01"))
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.markdown(
    f"Across {int(best['n'])} months, a change in Brent explains India's inflation best **{int(best['lag_months'])} "
    f"months later**: each 1% rise in Brent goes with inflation about **{best['slope']:.4f} percentage points** "
    f"higher (so +10% oil ≈ +{best['slope'] * 10:.2f} points), {stt.significance_label(best['p'])}. "
    f"Oil alone explains only {best['r2'] * 100:.1f}% of the month-to-month changes (R²): many other things, such "
    "as food prices and government fuel pricing, move Indian inflation too."
)
st.page_link("sections/shock_pass_through.py", label="Pass-through for every country and the CPI nowcast model",
             icon=":material/trending_up:")

# ---- 5. Winners and losers on the stock market ---------------------------------------------------------
st.subheader("5. Indian companies: who gains, who pays?")
st.plotly_chart(charts_shock.value_heatmap(stocks.dropna(how="all")), width="stretch",
                config={"displayModeBar": False})
by_event = pd.DataFrame({"producers": stocks[producers_cols].mean(axis=1), "buyers": stocks[buyers_cols].mean(axis=1),
                         "brent": [es.window_return(brent_usd, d, 0, 20) for d in events["date"]]},
                        index=stocks.index).dropna()
oil_up = by_event[by_event["brent"] > 0]
gap_up = (oil_up["producers"] - oil_up["buyers"])
st.markdown(
    f"**When oil rose** after an event ({len(oil_up)} events with share data), producers beat oil buyers in "
    f"**{int((gap_up > 0).sum())} of {len(oil_up)}**, by {gap_up.mean():+.1f} points on average. "
    f"When oil fell ({len(by_event) - len(oil_up)} events), the gap was "
    f"{(by_event.drop(oil_up.index)['producers'] - by_event.drop(oil_up.index)['buyers']).mean():+.1f} points. "
    "Few events, so this illustrates rather than proves."
)
st.caption("Share-price change, day 0 to +20 trading days, calculated from Yahoo Finance (NSE). Producers sell oil; "
           "oil marketers, the airline and the paint maker buy it. Events before the shares' Yahoo history are left out.")

# ---- 6. What the report says ------------------------------------------------------------------
st.subheader("6. What the report says about India")
cols = st.columns(len(INDIA_EFFECTS))
for col, (title, text) in zip(cols, INDIA_EFFECTS):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{title}**")
        st.caption(text)
style.source_note(f"{style.DOC_B}, p.9")
for year, text, source in INDIA_FACTS:
    st.markdown(f"- **{year}:** {text} :gray[({source})]")

# ---- 7. Calculator ---------------------------------------------------------------
st.subheader("7. Import-cost calculator (hypothetical volume)")
st.markdown(
    "The report illustrates the cost of a price rise like this: "
    "*5,000,000 barrels/day x \\$10 = \\$50 million per day, or \\$1.5 billion over 30 days.* "
    "Change the inputs below to explore the same formula. **The default volume is the report's example, not "
    "India's actual import quantity**, which is not in this project's data. The project deck cites India importing "
    "about 88% of its crude oil (PPAC, FY25)."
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
rate_date, rate = usd_inr.index[-1], usd_inr.iloc[-1]

r1, r2, r3 = st.columns(3)
r1.metric("Extra cost per day", f"${per_day / 1e6:,.1f} million", border=True)
r2.metric(f"Extra cost over {days} days", f"${total / 1e9:,.2f} billion", border=True)
r3.metric(f"Over {days} days, in rupees", f"₹{total * rate / 1e7:,.0f} crore", f"at ₹{rate:.2f} per US$",
          delta_color="off", border=True, help=f"Latest USD/INR rate in the data ({rate_date:%d %b %Y}).")

st.code(
    f"extra per day = {barrels:,} barrels x ${increase:,.2f} = ${per_day:,.0f}\n"
    f"extra total   = ${per_day:,.0f} x {days} days = ${total:,.0f}\n"
    f"in rupees     = ${total:,.0f} x {rate:.2f} = Rs {total * rate:,.0f}  (1 crore = 10,000,000)",
    language=None,
)
st.caption("A negative result means savings (the price fell). This is a hypothetical illustration, not India's "
           "recorded expenditure. Domestic fuel prices also depend on taxes and pricing decisions not covered here.")
