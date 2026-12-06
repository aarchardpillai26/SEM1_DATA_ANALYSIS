"""
Impact on India.

The two research PDFs have no India-specific numbers, so this page combines
  * what the report says (qualitative effects), and
  * real India data downloaded for Part 2 (rupee, CPI inflation, Nifty, India VIX, bond yield),
plus the report's illustrative import-cost calculator.
"""

import numpy as np
import pandas as pd
import streamlit as st

from content.impact_notes import INDIA_EFFECTS, INDIA_FACTS
from utils import calculations as calc
from utils import charts_shock, country_impact as ci, data_loader, event_study as es, india_markets as im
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
groups_hormuz = im.group_returns()[0].loc[hormuz["short_name"]]      # company groups, day 0 to +20
nifty_hormuz = es.window_return(md.series(im.BENCHMARK), hormuz["date"], 0, 20)
reliance_h, omc_h = groups_hormuz["Private refiner (Reliance)"], groups_hormuz["Government oil marketers"]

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
n4.metric("Hormuz 2026: Reliance vs government oil marketers", f"{reliance_h:+.1f}% vs {omc_h:+.1f}%",
          f"Nifty 50 {nifty_hormuz:+.1f}%", delta_color="off", border=True,
          help="Share-price change over the 20 trading days after day 0. Government oil marketers = average of IOC, "
               "BPCL and HPCL. See section 7.")
st.markdown(
    f"**The story:** India pays for oil in dollars, so a weaker rupee ({growth['Rupees per US$']:+.0f}% more rupees per "
    f"dollar, {first_year} to {last_year}) makes every barrel dearer. When a war cuts supply, the rupee price of oil "
    f"jumps; wholesale fuel follows most closely after {oil_lag} month{'s' if oil_lag != 1 else ''}, consumer inflation "
    f"after {int(best['lag_months'])} and only a little. On the stock market the same shock splits India's oil "
    f"companies: after Hormuz, Reliance moved {reliance_h:+.1f}% while the government oil marketers moved "
    f"{omc_h:+.1f}% (Nifty 50 {nifty_hormuz:+.1f}%)."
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

# ---- 3. Brent, the dollar and the rupee ---------------------------------------------------------------
st.subheader("3. Oil, the dollar and the rupee: how are they linked?")
st.markdown(
    "Brent in rupees = **Brent in dollars × rupees per dollar**. So the rupee price of oil has two parts: the oil "
    "price itself and the exchange rate. The three panels show them month by month. Rupees per dollar going **up** "
    "means the rupee got **weaker**."
)
panels = {
    "Brent (US$ per barrel)": brent_usd.resample("MS").mean(),
    "Rupees per US$": usd_inr.resample("MS").mean(),
    "Brent (₹ per barrel)": brent_inr.resample("MS").mean(),
}
panels = {name: s.loc["2004-01":] for name, s in panels.items()}
st.plotly_chart(
    charts_shock.stacked_panels(
        panels,
        colours=dict(zip(panels, [style.BLUE, "#4a5568", style.ORANGE])),
        y_titles=dict(zip(panels, ["US$ per barrel", "₹", "₹ per barrel"])),
        events_table=events, height=600),
    width="stretch", config={"displayModeBar": False},
)
st.caption("Monthly averages of daily prices, from January 2004 (the Yahoo rupee series starts in December 2003). "
           "Brent: EIA via FRED. USD/INR: Yahoo Finance. Brent in rupees: calculated.")

link = im.rupee_oil_monthly()
same_month = stt.regression(link["Brent % change"], link["USD/INR % change"])
big_up = link[link["Brent % change"] > 10]["USD/INR % change"]
big_down = link[link["Brent % change"] < -10]["USD/INR % change"]
r1, r2, r3 = st.columns(3)
r1.metric("Normal months: +10% oil → rupees per US$", f"{same_month['slope'] * 10:+.2f}%",
          f"r = {same_month['r']:.2f} · {same_month['n']} months", delta_color="off", border=True,
          help="Slope of a regression of the monthly % change in USD/INR on the monthly % change in Brent, "
               "same month, since 2004. Negative = the rupee tended to get slightly stronger when oil rose.")
r2.metric(f"Months when oil rose more than 10% ({len(big_up)})", f"{big_up.mean():+.2f}%",
          "average change in rupees per US$", delta_color="off", border=True)
r3.metric(f"Months when oil fell more than 10% ({len(big_down)})", f"{big_down.mean():+.2f}%",
          "average change in rupees per US$", delta_color="off", border=True)

# Rolling correlation: does the link change over time?
rolling = link["Brent % change"].rolling(36).corr(link["USD/INR % change"]).dropna()
fig = charts_shock.line_chart(rolling.to_frame("Correlation"), ["Correlation"], [style.BLUE],
                              "Correlation, last 36 months", height=320)
fig.add_hline(y=0, line_color=style.AXIS, line_width=1)
fig = charts_shock.add_event_markers(fig, events, start=rolling.index[0])
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.caption("Correlation of the monthly % changes of Brent and USD/INR over the previous 36 months (calculated). "
           "Above 0 = oil rising went with a weaker rupee; below 0 = oil rising went with a stronger rupee.")

# Each event: how much of the rupee oil price change came from the rupee?
split_rows = []
for e in events.itertuples():
    oil = es.window_return(brent_usd, e.date, 0, 20)
    fx = es.window_return(usd_inr, e.date, 0, 20)
    if pd.isna(oil) or pd.isna(fx):
        continue
    total, share = im.split_rupee_effect(oil, fx)
    split_rows.append({"Event": e.short_name, "Brent in US$": oil, "Rupees per US$": fx, "Brent in ₹": total,
                       "Share of the ₹ change from the rupee": share})
split = pd.DataFrame(split_rows)
split_show = split[["Event"]].copy()
for col in split.columns[1:]:
    split_show[col] = style.as_text(split[col], "{:+.1f}%" if "Share" not in col else "{:.0f}%")
st.dataframe(split_show, hide_index=True, width="stretch", height=style.table_height(split_show))
st.caption("Day 0 to +20 trading days. Brent in ₹ = (1 + Brent change) × (1 + rupee change) − 1. The share uses "
           "logarithms, which add up: log(1 + rupee change) ÷ log(1 + ₹ change). Not shown when the ₹ change is "
           "below 0.5%.")

oil_jumps = split[split["Brent in US$"] > 10]
weaker = oil_jumps[oil_jumps["Rupees per US$"] > 0]
latest_corr = rolling.iloc[-1]
with st.container(border=True):
    st.markdown("**What the link says** (calculated)")
    normal = (f"- **Normal months:** since 2004, a 10% oil rise in a month went with rupees per dollar changing "
              f"{same_month['slope'] * 10:+.2f}% in the same month "
              f"({'a slightly stronger' if same_month['slope'] < 0 else 'a slightly weaker'} rupee; "
              f"{stt.significance_label(same_month['p'])}). Rupees per dollar changed {big_up.mean():+.2f}% on "
              f"average in the {len(big_up)} months when oil rose more than 10%, and {big_down.mean():+.2f}% in the "
              f"{len(big_down)} months when it fell more than 10%.")
    if same_month["slope"] < 0 and big_down.mean() > big_up.mean():
        normal += " So in ordinary times a big oil rise did **not** usually come with a weaker rupee."
    st.markdown(normal)
    st.markdown(
        f"- **In war shocks it is different.** In the {len(oil_jumps)} events where Brent rose more than 10% in "
        f"20 days, the rupee weakened in **{len(weaker)}** ({', '.join(weaker['Event'])})"
        + ": India paid twice, for dearer oil and with a weaker currency."
        if len(oil_jumps) else "- No event with an oil rise above 10% and rupee data."
    )
    st.markdown(
        f"- **The link has changed over time:** the 36-month correlation was {rolling.min():+.2f} at its lowest "
        f"({rolling.idxmin():%b %Y}) and is {latest_corr:+.2f} now ({rolling.index[-1]:%b %Y}), "
        + ("so recently a rising oil price has gone with a weaker rupee." if latest_corr > 0.2 else
           "so recently the two have moved mostly independently." if latest_corr > -0.2 else
           "so recently a rising oil price has gone with a stronger rupee.")
    )
    shares = split.set_index("Event")["Share of the ₹ change from the rupee"].dropna()
    rupee_led = shares[shares.abs() >= 50].index.tolist()
    big_oil = shares.loc[[e for e in oil_jumps["Event"] if e in shares.index]]
    text = "- **Which part matters more?** "
    if len(big_oil):
        text += ("When oil jumped, the dollar oil price did most of the work: the rupee's share of the change was "
                 + ", ".join(f"{e} {s:.0f}%" for e, s in big_oil.items())
                 + (" (negative = the rupee got stronger and took a little off the rise)" if (big_oil < 0).any() else "")
                 + ". ")
    if rupee_led:
        text += (f"But in {', '.join(rupee_led)} the exchange rate moved the rupee oil price more than oil did, "
                 "because oil itself barely moved.")
    st.markdown(text)
    st.caption("A possible reason for the normal pattern, not tested here: oil and emerging-market currencies such "
               "as the rupee both tend to rise when the world economy is strong and the US dollar is weak.")

# ---- 4. Around each conflict ---------------------------------------------------------------------
st.subheader("4. What happened in India after each conflict")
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
st.subheader("5. Does oil reach Indian consumer prices?")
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
st.subheader("6. Which Indian sectors win and lose?")
st.markdown(
    "A war can move the whole market, so the fair question is whether a sector did **better or worse than the "
    "market**. *Compared with the Nifty 50* shows each NSE sector index's change minus the Nifty 50's change over "
    "the same 20 trading days, in percentage points."
)
brent_20 = pd.Series([es.window_return(brent_usd, d, 0, 20) for d in events["date"]], index=events["short_name"])
sector_raw = im.event_returns(md.SECTOR_INDICES + [im.BENCHMARK])
sector_ex = im.excess(sector_raw[md.SECTOR_INDICES])
have_nifty = sector_raw[im.BENCHMARK].notna()
sector_view = st.segmented_control("Show", ["Compared with the Nifty 50", "Actual % change"],
                                   default="Compared with the Nifty 50", key="sector_view")
if sector_view == "Actual % change":
    heat = sector_raw[have_nifty][[im.BENCHMARK] + md.SECTOR_INDICES]
    st.plotly_chart(charts_shock.value_heatmap(heat), width="stretch", config={"displayModeBar": False})
else:
    heat = sector_ex[have_nifty]
    st.plotly_chart(charts_shock.value_heatmap(heat, fmt="{:+.1f}", colorbar_title="pts vs Nifty"), width="stretch",
                    config={"displayModeBar": False})
st.caption("Day 0 to +20 trading days, calculated from Yahoo Finance (NSE sector indices). Most sector indices on Yahoo "
           "start in 2011, so the 1990 and 2003 events are left out; — = that index had not started yet.")

beats = (sector_ex[have_nifty] > 0).sum()
counted = sector_ex[have_nifty].notna().sum()
beat_share = (beats / counted).sort_values(ascending=False)
oil_up_events = brent_20[have_nifty & (brent_20 > 10)].index.tolist()
up_ex = sector_ex.loc[oil_up_events].mean().sort_values()
with st.container(border=True):
    st.markdown("**What the sectors say** (calculated)")
    st.markdown(
        f"- **Most reliable winner:** {beat_share.index[0]} beat the Nifty 50 in "
        f"**{beats[beat_share.index[0]]} of {counted[beat_share.index[0]]}** events. "
        f"Least reliable: {beat_share.index[-1]} ({beats[beat_share.index[-1]]} of {counted[beat_share.index[-1]]}).\n"
        f"- **When oil jumped more than 10%** ({', '.join(oil_up_events)}), the sectors that did best against the "
        f"market on average were {up_ex.index[-1]} ({up_ex.iloc[-1]:+.1f} pts) and {up_ex.index[-2]} "
        f"({up_ex.iloc[-2]:+.1f}); the worst were {up_ex.index[0]} ({up_ex.iloc[0]:+.1f}) and {up_ex.index[1]} "
        f"({up_ex.iloc[1]:+.1f})."
    )
    hormuz_row = sector_raw.loc[hormuz["short_name"]]
    fell = hormuz_row[md.SECTOR_INDICES].dropna()
    st.markdown(
        f"- **Hormuz 2026:** the Nifty 50 fell {hormuz_row[im.BENCHMARK]:+.1f}%; {int((fell < 0).sum())} of "
        f"{len(fell)} sectors fell. The smallest change was {fell.idxmax()} ({fell.max():+.1f}%), the biggest fall "
        f"{fell.idxmin()} ({fell.min():+.1f}%)."
    )
    st.caption("With six events, one unusual month (for example other news in the same 20 days) can decide a count. "
               "Read these as patterns to check, not rules.")

# ---- 7. Refiners: government vs Reliance ---------------------------------------------------------------
st.subheader("7. Did India's refiners gain? Government companies vs Reliance")
groups_20, group_n = im.group_returns()
refine_cols = ["Private refiner (Reliance)", "Government oil marketers", "Government standalone refiners",
               "Oil & gas producers"]
refine_ex = im.excess(groups_20[refine_cols])
refine = pd.concat([brent_20.rename("Brent in US$ (%)"), refine_ex], axis=1)[have_nifty]
refine_show = refine.reset_index(names="Event")
refine_show["Brent in US$ (%)"] = style.as_text(refine_show["Brent in US$ (%)"], "{:+.1f}%")
for col in refine_cols:
    refine_show[col] = style.as_text(refine_show[col], "{:+.1f}")
st.dataframe(refine_show, hide_index=True, width="stretch", height=style.table_height(refine_show))
st.caption(
    "Company groups: points better (+) or worse (−) than the Nifty 50 over days 0 to +20, calculated. Each group is a "
    "simple average of its companies, made by this project (not an NSE index). Government oil marketers = IOC, BPCL, "
    "HPCL. Government standalone refiners = MRPL, Chennai Petroleum (they refine but have few petrol pumps). "
    "Producers = ONGC, Oil India. Reliance also owns Jio and Reliance Retail, so its share price is not only about oil."
)

up = refine.loc[[e for e in oil_up_events if e in refine.index]]
refiner_lines = []
for col in refine_cols:
    known = up[col].dropna()
    if len(known):
        refiner_lines.append(f"{col}: beat the Nifty in **{int((known > 0).sum())} of {len(known)}** "
                             f"(average {known.mean():+.1f} pts)")
betas = im.oil_betas(["Reliance", "IOC", "BPCL", "HPCL", "MRPL", "Chennai Petroleum", "ONGC", "Oil India"])
with st.container(border=True):
    st.markdown("**What this says** (calculated)")
    st.markdown(
        f"- **When oil jumped more than 10%** ({', '.join(up.index)}): " + "; ".join(refiner_lines) + ".\n"
        "- **Not all refiners are the same.** The government oil marketers also run petrol pumps and sell fuel in "
        "India; the standalone refiners and Reliance mainly refine. The numbers above show which group gained."
    )
    st.markdown(
        "- **In ordinary weeks too** (weekly oil beta since 2011, + = the share tends to rise when oil rises): "
        + ", ".join(f"{s} {b:+.2f}" for s, b in zip(betas["Series"], betas["Oil beta"])) + "."
    )
    st.caption(
        "Context, not from this project's data: in recent years retail petrol and diesel prices in India have "
        "changed rarely, so when crude rises the government oil marketers' margin on each litre can shrink. That "
        "would fit a negative oil beta, but this page does not measure margins."
    )

# ---- 8. Defence ----------------------------------------------------------------------------------
st.subheader("8. Did defence stocks rise?")
defence_after = im.excess(groups_20[["Defence"]])["Defence"]
groups_before, _ = im.group_returns(-20, 0)
defence_before = im.excess(groups_before[["Defence"]], -20, 0)["Defence"]
defence = pd.DataFrame({
    "Companies in the basket": group_n["Defence"],
    "Defence basket, day 0 to +20 (%)": groups_20["Defence"],
    "Nifty 50, day 0 to +20 (%)": sector_raw[im.BENCHMARK],
    "Vs Nifty after (pts)": defence_after,
    "Vs Nifty in the 20 days before (pts)": defence_before,
})[have_nifty]
defence_show = defence.reset_index(names="Event")
defence_show["Companies in the basket"] = defence_show["Companies in the basket"].astype(int)
for col in defence.columns[1:]:
    defence_show[col] = style.as_text(defence_show[col], "{:+.1f}" + ("%" if "%" in col else ""))
st.dataframe(defence_show, hide_index=True, width="stretch", height=style.table_height(defence_show))
st.caption(
    "Defence basket = simple average of the listed defence companies with data on that date, made by this project: "
    "BEL and BEML (from 2002), Cochin Shipyard (2017), HAL and Bharat Dynamics (2018), Mazagon Dock (2020). The NSE's "
    "own Nifty India Defence index is not available from the data source used here."
)
after_known = defence["Vs Nifty after (pts)"].dropna()
before_up = defence[(defence["Vs Nifty after (pts)"] > 0) & (defence["Vs Nifty in the 20 days before (pts)"] > 0)]
defence_beta = im.oil_betas(md.INDIA_GROUPS["Defence"])
with st.container(border=True):
    st.markdown("**What this says** (calculated)")
    st.markdown(
        f"- Defence shares beat the Nifty 50 after **{int((after_known > 0).sum())} of {len(after_known)}** events, "
        f"by {after_known.mean():+.1f} points on average.\n"
        f"- But in {len(before_up)} of those wins ({', '.join(before_up.index) or 'none'}) they were **already beating "
        "the market in the 20 days before** the event, so part of the gain may be a trend that was under way, not "
        "the conflict.\n"
        f"- Defence shares hardly follow oil in ordinary weeks (oil betas {defence_beta['Oil beta'].min():+.2f} to "
        f"{defence_beta['Oil beta'].max():+.2f}): when they move on a war, it is the war news, not the oil price."
    )

# ---- 9. Other links the data shows --------------------------------------------------------------------
st.subheader("9. Other links in the data")
st.markdown("**In an ordinary week, which sectors move with oil?**")
sector_betas = im.oil_betas([im.BENCHMARK] + md.SECTOR_INDICES).sort_values("Oil beta", ascending=False)
st.plotly_chart(charts_shock.beta_bars(sector_betas["Series"], sector_betas["Oil beta"], sector_betas["p"]),
                width="stretch", config={"displayModeBar": False})
st.caption("Oil beta = slope of a regression of the index's weekly % change on Brent's weekly % change, January 2011 "
           "to the latest week (calculated). Weekly changes are used because Indian markets close before Brent settles "
           "in London. Pale bars: p ≥ 0.05, so the slope could be zero.")

# IT companies earn in dollars: does a weaker rupee help them?
it_ex = (im.weekly_change("Nifty IT") - im.weekly_change(im.BENCHMARK))
it_fit = stt.regression(im.weekly_change("USD/INR"), it_ex)
it_events = pd.DataFrame({"IT vs Nifty": sector_ex["Nifty IT"],
                          "Rupees per US$": [es.window_return(usd_inr, d, 0, 20) for d in events["date"]]},
                         index=events["short_name"]).dropna()
same_sign = int((np.sign(it_events["IT vs Nifty"]) == np.sign(it_events["Rupees per US$"])).sum())
airlines = groups_20["Airlines"].sub(sector_raw[im.BENCHMARK])
air_up = airlines.loc[[e for e in oil_up_events if e in airlines.index]].dropna()
with st.container(border=True):
    st.markdown("**What else the data says** (calculated)")
    top, bottom = sector_betas.iloc[0], sector_betas.iloc[-1]
    st.markdown(
        f"- **Oil followers:** {top['Series']} has the highest oil beta ({top['Oil beta']:+.3f}); "
        f"{bottom['Series']} the lowest ({bottom['Oil beta']:+.3f}). All betas are small: in an ordinary week "
        "Indian sectors follow the Indian market far more than the oil price.\n"
        f"- **IT and the rupee:** IT companies earn much of their income in dollars. In weeks when rupees per dollar "
        f"rose 1%, Nifty IT did {it_fit['slope']:+.2f} points better than the Nifty 50 on average "
        f"({stt.significance_label(it_fit['p'])}, {it_fit['n']} weeks). Around the events, IT beat the market when "
        f"the rupee weakened, and lagged when it strengthened, in {same_sign} of {len(it_events)} cases.\n"
        + (f"- **Airlines** (IndiGo, SpiceJet) did worse than the Nifty after {int((air_up < 0).sum())} of "
           f"{len(air_up)} big oil jumps (average {air_up.mean():+.1f} pts): fuel is one of their largest costs."
           if len(air_up) else "")
    )
style.source_note("NSE sector indices and company share prices: Yahoo Finance (NSE/BSE closing prices, not adjusted "
                  "for dividends). Brent: EIA via FRED. USD/INR: Yahoo Finance. Groups, excess returns and betas: "
                  "calculated.")

# ---- 6. What the report says ------------------------------------------------------------------
st.subheader("10. What the report says about India")
cols = st.columns(len(INDIA_EFFECTS))
for col, (title, text) in zip(cols, INDIA_EFFECTS):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{title}**")
        st.caption(text)
style.source_note(f"{style.DOC_B}, p.9")
for year, text, source in INDIA_FACTS:
    st.markdown(f"- **{year}:** {text} :gray[({source})]")

# ---- 7. Calculator ---------------------------------------------------------------
st.subheader("11. Import-cost calculator (hypothetical volume)")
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
