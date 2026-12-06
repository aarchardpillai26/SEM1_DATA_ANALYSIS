"""Conflict shock study, part 2: event overlay, half-life (spike vs sustained) and rolling volatility."""

import numpy as np
import pandas as pd
import streamlit as st

from utils import charts_shock, event_study as es, market_data as md, stats_tests as stt, style

style.page_header(
    "War & oil: the event study",
    "Line up every conflict on its own day 0 and compare what oil did next.",
)

events = md.events()
names = dict(zip(events["event_id"], events["short_name"]))

# ---- Controls -----------------------------------------------------------------
c1, c2 = st.columns([1, 2])
asset = c1.selectbox("Price series", ["Brent", "WTI", "Henry Hub gas", "TTF gas (Europe)"], index=0)
chosen = c2.multiselect("Events", list(names), default=list(names), format_func=names.get)
prices = md.series(asset)

# ---- 1. Event overlay -----------------------------------------------------------
st.subheader(f"1. Event overlay: {asset}, days -30 to +90")
windows = {e: es.event_window(prices, events.set_index("event_id").loc[e, "date"]) for e in chosen}
missing = [names[e] for e, w in windows.items() if w.empty]
event_type = dict(zip(events["event_id"], events["type"]))
show_avg = st.toggle("Show the average path of each event type", value=True)
fig = charts_shock.event_overlay(windows, events)
if show_avg:
    # Average of the indexed lines, day by day, for each event type (calculated).
    for kind, colour in [("supply cut", style.INK), ("risk only", "#7a7a7a")]:
        lines = [w.set_index("day")["indexed"] for e, w in windows.items() if not w.empty and event_type[e] == kind]
        if not lines:
            continue
        avg = pd.concat(lines, axis=1).mean(axis=1)
        fig.add_scatter(x=avg.index, y=avg.values, mode="lines", name=f"Average: {kind} ({len(lines)} events)",
                        line=dict(color=colour, width=3, dash="dash"),
                        hovertemplate=f"<b>Average, {kind}</b><br>Day %{{x}}: %{{y:.1f}}<extra></extra>")
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.caption(
    "Each line is indexed to 100 on day 0, as the deck specifies, so the lines show what happened after the first "
    "trading day. 2022 (blue) and 2026 (orange) are highlighted; other events are grey (hover for names). "
    "Dashed lines = the average of the events of each type (calculated; on each day, the events with data). "
    + (f"No {asset} data for: {', '.join(missing)}." if missing else "")
)

rows = []
for e in chosen:
    d = events.set_index("event_id").loc[e, "date"]
    rows.append({
        "Event": names[e],
        "Type": events.set_index("event_id").loc[e, "type"],
        "Day -1 to 0": es.window_return(prices, d, -1, 0),
        "Day 0 to +5": es.window_return(prices, d, 0, 5),
        "Day 0 to +20": es.window_return(prices, d, 0, 20),
        "Day 0 to +60": es.window_return(prices, d, 0, 60),
        "Day 0 to +90": es.window_return(prices, d, 0, 90),
    })
table = pd.DataFrame(rows)
display = table.copy()
for col in display.columns[2:]:
    display[col] = style.as_text(display[col], "{:+.1f}%")
st.dataframe(display, hide_index=True, width="stretch", height=style.table_height(display))
st.caption("Calculated % changes in trading days. 'Day -1 to 0' is the reaction on the first trading day itself, "
           "which the indexed chart above starts after. — = no data.")

# ---- What the overlay says (every number calculated from the table above) --------------------
by_type = table.groupby("Type")[["Day 0 to +5", "Day 0 to +20", "Day 0 to +60"]].mean()
d20 = table.set_index("Event")["Day 0 to +20"].dropna()
if len(d20):
    with st.container(border=True):
        st.markdown(f"**What the event study says** ({asset}, calculated)")
        lines = [f"**Direction:** {asset} was higher 20 trading days later in **{(d20 > 0).sum()} of {len(d20)}** "
                 f"events. Biggest rise: {d20.idxmax()} ({d20.max():+.1f}%); biggest fall: {d20.idxmin()} "
                 f"({d20.min():+.1f}%)."]
        if {"supply cut", "risk only"} <= set(by_type.index):
            s, r = by_type.loc["supply cut"], by_type.loc["risk only"]
            lines.append(
                f"**Type matters:** after a supply cut the average change was {s['Day 0 to +5']:+.1f}% after 5 days, "
                f"{s['Day 0 to +20']:+.1f}% after 20 and {s['Day 0 to +60']:+.1f}% after 60. After a risk-only "
                f"event: {r['Day 0 to +5']:+.1f}%, {r['Day 0 to +20']:+.1f}% and {r['Day 0 to +60']:+.1f}%."
            )
            risk_up = table[(table["Type"] == "risk only") & (table["Day 0 to +20"] > 0)]
            lines.append(
                "**Fear alone did not lift prices:** "
                + (f"no risk-only event had {asset} higher after 20 days." if risk_up.empty else
                   f"only {', '.join(risk_up['Event'])} among the risk-only events had {asset} higher after 20 days.")
            )
        st.markdown("\n".join(f"- {line}" for line in lines))

# ---- 2. Spike vs sustained shock: half-life ----------------------------------------------
st.subheader("2. Spike vs sustained shock: how fast did the jump fade?")
hl_rows = []
for e in chosen:
    row = events.set_index("event_id").loc[e]
    h = es.half_life(prices, row["date"])
    hl_rows.append({"Event": names[e], "Type": row["type"], "Peak day": h["peak_day"],
                    "Jump vs day -1": h["jump_pct"], "Half-life (trading days)": h["half_life_days"],
                    "Result": h["status"]})
hl = pd.DataFrame(hl_rows)
hl_display = hl.copy()
hl_display["Peak day"] = style.as_text(hl["Peak day"], "+{:.0f}")
hl_display["Jump vs day -1"] = style.as_text(hl["Jump vs day -1"], "{:+.1f}%")
hl_display["Half-life (trading days)"] = style.as_text(hl["Half-life (trading days)"], "{:.0f}")
st.dataframe(hl_display, hide_index=True, width="stretch", height=style.table_height(hl_display))
st.markdown(
    "**Method.** Base = last price before the event (day -1). Peak = highest price in days 0 to +20. "
    "Half-life = trading days from the peak until the price has given back half of the jump (checked up to +250 days)."
)

spikes = hl.dropna(subset=["Half-life (trading days)"])
supply = spikes[spikes["Type"] == "supply cut"]["Half-life (trading days)"]
risk = spikes[spikes["Type"] == "risk only"]["Half-life (trading days)"]
k1, k2, k3 = st.columns(3)
k1.metric("Median half-life, supply-cut events", f"{supply.median():g} days" if len(supply) else "—",
          f"{len(supply)} events", delta_color="off", border=True)
k2.metric("Median half-life, risk-only events", f"{risk.median():g} days" if len(risk) else "—",
          f"{len(risk)} events", delta_color="off", border=True)
test = stt.welch_t_test(table[table["Type"] == "supply cut"]["Day 0 to +60"],
                        table[table["Type"] == "risk only"]["Day 0 to +60"])
k3.metric("Mean day 0 to +60 change: supply cut vs risk only",
          f"{test['mean_a']:+.1f}% vs {test['mean_b']:+.1f}%" if not np.isnan(test["mean_a"]) else "—",
          f"Welch t-test p = {test['p']:.2f}" if not np.isnan(test["p"]) else "not enough data",
          delta_color="off", border=True)
quick = spikes[spikes["Half-life (trading days)"] <= 5]
lasting = spikes[spikes["Half-life (trading days)"] > 20]
no_rise = hl[hl["Half-life (trading days)"].isna()]
story = []
if len(lasting):
    named = [f"{name} ({days:.0f} days)" for name, days in zip(lasting["Event"], lasting["Half-life (trading days)"])]
    story.append(f"**Sustained:** {', '.join(named)} took "
                 f"more than 20 trading days to give back half the jump; all were "
                 f"{'supply cuts' if (lasting['Type'] == 'supply cut').all() else 'a mix of types'}.")
if len(quick):
    story.append(f"**Spikes:** {', '.join(quick['Event'])} gave back half the jump within 5 trading days"
                 + (f", including the supply cuts {', '.join(quick[quick['Type'] == 'supply cut']['Event'])}: "
                    "being a supply cut did not by itself make the rise last."
                    if (quick["Type"] == "supply cut").any() else "."))
if len(no_rise):
    story.append(f"**No spike at all:** {', '.join(no_rise['Event'])} ({'; '.join(no_rise['Result'])}).")
if story:
    st.markdown("\n".join(f"- {line}" for line in story))
st.caption(
    "With at most 8 events, a t-test has very little power: a large p-value means 'not proven', not 'no difference'. "
    "Read the individual events in the table as case studies."
)

# ---- 3. Rolling volatility ------------------------------------------------------------
st.subheader(f"3. Rolling volatility of {asset}")
vol = es.rolling_volatility(prices).dropna()
start_year = st.slider("Show from year", int(vol.index.year.min()), int(vol.index.year.max()), 2000)
vol_shown = vol[vol.index.year >= start_year]
st.plotly_chart(charts_shock.rolling_vol_chart(vol_shown, events[events["event_id"].isin(chosen)]),
                width="stretch", config={"displayModeBar": False})
st.caption("y = standard deviation of daily log returns over the last 30 trading days x √252 (annualised), in %. "
           "Shaded = the 90 calendar days after each event.")

st.markdown("**Does volatility rise before the event (risk building) or only after?**")
vrows = []
for e in chosen:
    d = events.set_index("event_id").loc[e, "date"]
    v0 = vol[vol.index >= d]
    v_before = vol[vol.index < d]
    if v0.empty or v_before.empty or not es.has_data_at(prices, d):
        continue
    pos = vol.index.get_loc(v0.index[0])
    before_abs, after_abs = es.before_after_abs_returns(prices, d)
    t = stt.welch_t_test(after_abs, before_abs)
    vrows.append({
        "Event": names[e],
        "Vol 30 days before": vol.iloc[pos - 30] if pos >= 30 else np.nan,
        "Vol on day -1": vol.iloc[pos - 1],
        "Vol 30 days after": vol.iloc[pos + 30] if pos + 30 < len(vol) else np.nan,
        "Avg |return| 60d before": before_abs.mean() * 100,
        "Avg |return| 60d after": after_abs.mean() * 100,
        "t-test (after vs before)": stt.significance_label(t["p"]),
    })
vt = pd.DataFrame(vrows)
if not vt.empty:
    # Story first, from the numbers (before they are turned into text for the table).
    known = vt.dropna(subset=["Vol 30 days before", "Vol 30 days after"])
    building = known[known["Vol on day -1"] > known["Vol 30 days before"] * 1.2]
    rose_after = known[known["Vol 30 days after"] > known["Vol on day -1"] * 1.2]
    if len(known):
        st.markdown(
            f"- **Before:** volatility was already at least 20% higher on day -1 than 30 days earlier in "
            f"**{len(building)} of {len(known)}** events"
            + (f" ({', '.join(building['Event'])}): risk was building before the news." if len(building) else ".")
            + f"\n- **After:** it was at least 20% higher 30 days after the event than on day -1 in "
            f"**{len(rose_after)} of {len(known)}**"
            + (f" ({', '.join(rose_after['Event'])})." if len(rose_after) else ".")
        )
    for col in ["Vol 30 days before", "Vol on day -1", "Vol 30 days after"]:
        vt[col] = style.as_text(vt[col], "{:.0f}%")
    for col in ["Avg |return| 60d before", "Avg |return| 60d after"]:
        vt[col] = style.as_text(vt[col], "{:.2f}%")
    st.dataframe(vt, hide_index=True, width="stretch", height=style.table_height(vt))
st.caption(
    "Volatility values are annualised %. If 'Vol on day -1' is already well above 'Vol 30 days before', risk was "
    "building before the event. The t-test compares the size of daily moves (absolute log returns) in the 60 "
    "trading days after day 0 with the 60 before."
)

style.source_note("Brent, WTI and Henry Hub: EIA spot prices via FRED. TTF: Yahoo Finance (TTF=F). All results calculated.")
