"""Conflict shock study, part 4: stock indices, gold, silver and Indian companies."""

import numpy as np
import pandas as pd
import streamlit as st

from utils import charts_shock, event_study as es, market_data as md, stats_tests as stt, style

style.page_header(
    "Where money runs when the shooting starts",
    "Event study across energy, metals, stock indices and the rupee.",
)

events = md.events()

# ---- 1. Event study bars --------------------------------------------------------------
st.subheader("1. Event study: return from day 0 to day +20")
assets = ["Brent", "Henry Hub gas", "TTF gas (Europe)", "Gold", "Silver", "Nifty 50", "S&P 500", "DAX",
          "Nikkei 225", "Tadawul", "VIX", "India VIX", "USD/INR"]
horizon = st.select_slider("Window: day 0 to day +N", options=[5, 10, 20, 40, 60], value=20)
matrix = pd.DataFrame(
    {a: [es.window_return(md.series(a), e.date, 0, horizon) for e in events.itertuples()] for a in assets},
    index=events["short_name"],
)
view = st.segmented_control("Show", ["Average of all events", "One event"], default="Average of all events")
if view == "One event":
    pick = st.selectbox("Event", events["short_name"].tolist(), index=7)
    values = matrix.loc[pick].dropna()
    st.plotly_chart(charts_shock.signed_bars(values.index.tolist(), values.values), width="stretch",
                    config={"displayModeBar": False})
else:
    avg, n = matrix.mean(), matrix.count()
    keep = avg.dropna()
    labels = [f"{a} (n={n[a]})" for a in keep.index]
    st.plotly_chart(charts_shock.signed_bars(labels, keep.values), width="stretch", config={"displayModeBar": False})
    st.caption("n = number of events with data for that asset. " +
               ", ".join(f"{a}: no data" for a in avg.index if np.isnan(avg[a])))
st.caption("USD/INR rising = the rupee weakened. VIX rising = more fear in US stocks.")

# ---- What the event study says across assets (calculated) --------------------------------------
avg_all, n_all = matrix.mean(), matrix.count()
enough = avg_all[n_all >= 5].dropna()           # only assets with data for at least 5 events
same_dir = (np.sign(matrix) == np.sign(avg_all)).sum() / n_all
if len(enough):
    steady = same_dir[enough.index].sort_values(ascending=False)
    with st.container(border=True):
        st.markdown(f"**What the event study says** (day 0 to +{horizon}, assets with at least 5 events, calculated)")
        st.markdown(
            f"- **Biggest average gain:** {enough.idxmax()} ({enough.max():+.1f}%); "
            f"**biggest average loss:** {enough.idxmin()} ({enough.min():+.1f}%).\n"
            f"- **Most reliable:** {steady.index[0]} moved the same way as its average in "
            f"{steady.iloc[0] * 100:.0f}% of events; {steady.index[-1]} only in {steady.iloc[-1] * 100:.0f}%, so its "
            "average hides moves in both directions.\n"
            + (f"- **Brent vs gold:** Brent {enough['Brent']:+.1f}%, gold {enough['Gold']:+.1f}% on average."
               if {"Brent", "Gold"} <= set(enough.index) else "")
        )

with st.expander("All events x all assets"):
    st.plotly_chart(charts_shock.value_heatmap(matrix), width="stretch", config={"displayModeBar": False})
    same_sign = (np.sign(matrix) == np.sign(matrix.mean())).sum() / matrix.count()
    st.markdown("**Consistency:** share of events where the asset moved in the same direction as its average.")
    st.dataframe(pd.DataFrame({"Asset": same_sign.index, "Events with data": matrix.count().values,
                               "Same direction as average": style.as_text(same_sign * 100, "{:.0f}%").values}),
                 hide_index=True, width="stretch")

# ---- 2. Gold isn't automatically safe ---------------------------------------------------
st.subheader("2. Gold isn't automatically safe")
gold = md.series("Gold")
g = pd.DataFrame({
    "Event": events["short_name"],
    "Day 0 to +5": [es.window_return(gold, d, 0, 5) for d in events["date"]],
    "Day 0 to +60": [es.window_return(gold, d, 0, 60) for d in events["date"]],
})
rose5 = (g["Day 0 to +5"] > 0).sum()
rose60 = (g["Day 0 to +60"] > 0).sum()
n5, n60 = g["Day 0 to +5"].count(), g["Day 0 to +60"].count()
m1, m2 = st.columns(2)
m1.metric("Gold rose over days 0 to +5", f"{rose5} of {n5} events", border=True)
m2.metric("Gold rose over days 0 to +60", f"{rose60} of {n60} events", border=True)
gd = g.copy()
for col in ["Day 0 to +5", "Day 0 to +60"]:
    gd[col] = style.as_text(g[col], "{:+.1f}%")
st.dataframe(gd, hide_index=True, width="stretch", height=style.table_height(gd))
fell5 = g.dropna(subset=["Day 0 to +5"])
fell5 = fell5[fell5["Day 0 to +5"] <= 0]["Event"].tolist()
st.markdown(
    f"**What this says:** gold rose in the first week after {rose5} of {n5} events and over 60 days after "
    f"{rose60} of {n60}. "
    + (f"It did not rise in the first week after {', '.join(fell5)}, so a war does not guarantee a gold rally."
       if fell5 else "It rose in the first week every time in this sample.")
)
st.caption("Gold futures (GC=F) on Yahoo Finance start in August 2000, so 1990 has no data.")

# ---- 3. Silver: gold with a louder speaker ----------------------------------------------------
st.subheader("3. Silver: gold with a louder speaker")
both = pd.concat([es.log_returns(gold).rename("gold"), es.log_returns(md.series("Silver")).rename("silver")],
                 axis=1, sort=True).dropna()
fit_all = stt.regression(both["gold"], both["silver"])
in_window = []
for d in events["date"]:
    zero = es.day_zero_position(both["gold"], d)
    if zero is not None and es.has_data_at(gold, d):
        in_window.append(both.iloc[zero:zero + 21])
event_days = pd.concat(in_window) if in_window else both.iloc[:0]
fit_event = stt.regression(event_days["gold"], event_days["silver"])
b1, b2 = st.columns(2)
b1.metric("Beta, all trading days since 2000", f"{fit_all['slope']:.2f}",
          f"R² {fit_all['r2']:.2f} · n = {fit_all['n']:,} days", delta_color="off", border=True)
b2.metric("Beta, days 0 to +20 of the events", f"{fit_event['slope']:.2f}",
          f"R² {fit_event['r2']:.2f} · n = {fit_event['n']} days", delta_color="off", border=True)
st.markdown(
    f"Regression of daily silver log returns on daily gold log returns: silver = beta x gold + c. "
    f"A beta of {fit_all['slope']:.2f} means that on a day gold moves 1%, silver moves about "
    f"{fit_all['slope']:.2f}% on average. Beta above 1 supports the deck's 'louder speaker' idea "
    f"(its guess was 1.5 to 2x). Standard error of the all-days beta: {fit_all['slope_se']:.3f}."
)

# ---- 4. Winners and losers inside India ----------------------------------------------------------
st.subheader("4. Winners and losers inside India")
ind = pd.DataFrame(
    {stock: [es.window_return(md.series(stock), e.date, 0, 20) for e in events.itertuples()]
     for stock in md.INDIA_STOCKS},
    index=events["short_name"],
)
ind.columns = [f"{s} ({md.INDIA_STOCKS[s]})" for s in ind.columns]
st.plotly_chart(charts_shock.value_heatmap(ind), width="stretch", config={"displayModeBar": False})
producers = ind[[c for c in ind.columns if "Producer" in c]].stack()
users = ind[[c for c in ind.columns if "Producer" not in c]].stack()
t = stt.welch_t_test(producers, users)
st.markdown(
    f"Average day 0 to +20 return: **producers {t['mean_a']:+.1f}%** ({t['n_a']} event-stock pairs) vs "
    f"**oil users {t['mean_b']:+.1f}%** ({t['n_b']}). Welch t-test p = {t['p']:.2f}: {stt.significance_label(t['p'])}."
)
stock_avg = ind.mean().dropna().sort_values()
if len(stock_avg):
    st.markdown(f"Highest average return: **{stock_avg.index[-1]}** ({stock_avg.iloc[-1]:+.1f}%); lowest: "
                f"**{stock_avg.index[0]}** ({stock_avg.iloc[0]:+.1f}%)"
                + (". Every company's average was positive, so the gap between groups matters more than the sign"
                   if (stock_avg > 0).all() else "")
                + ". Averages over the events with data for that company (calculated).")
st.caption("NSE prices from Yahoo Finance (not adjusted for dividends). IndiGo listed in November 2015 and "
           "Oil India in September 2009, so earlier events have no data for them.")
style.source_note("Yahoo Finance via yfinance; Brent and Henry Hub from EIA via FRED. All returns calculated.")
