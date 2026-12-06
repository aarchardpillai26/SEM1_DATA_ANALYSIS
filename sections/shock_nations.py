"""Conflict shock study, part 3: do all nations feel it the same way?"""

import numpy as np
import pandas as pd
import streamlit as st

from utils import charts_shock, country_impact as ci, event_study as es, market_data as md
from utils import stats_tests as stt, style

style.page_header(
    "Same shock, very different bills",
    "Importers vs exporters, continent by continent, and whether subsidies hide the shock.",
)

events = md.events()
names = dict(zip(events["event_id"], events["short_name"]))
event_date = dict(zip(events["event_id"], events["date"]))

# ---- 1. Heatmap ------------------------------------------------------------------
st.subheader("1. Heatmap: what changed after the event")
choice = st.segmented_control("Event", list(names), format_func=names.get, default="hormuz_2026")
if choice is None:
    st.stop()
table = ci.country_table(event_date[choice])
values = table[["Currency", "Stock index", "CPI", "Bond yield"]]
st.plotly_chart(charts_shock.diverging_heatmap(values, ci.HURT_SIGN, ci.cell_text(table)),
                width="stretch", config={"displayModeBar": False})

# ---- What the heatmap says: count the red cells in each group (calculated) ---------------------
hurt = pd.DataFrame({col: values[col] * sign > 0 for col, sign in ci.HURT_SIGN.items()}).where(values.notna())
with st.container(border=True):
    st.markdown(f"**What the heatmap says: {names[choice]}** (calculated)")
    lines = []
    for group in ["Importer", "Exporter"]:
        cells = hurt[table["Group"] == group].stack().dropna()   # only cells with data
        lines.append(f"**{group}s:** {int(cells.sum())} of {len(cells)} measured changes went the harmful way "
                     f"({cells.mean() * 100:.0f}%).")
    stocks = values["Stock index"].dropna()
    if len(stocks):
        lines.append(f"**Stocks:** the biggest fall was {stocks.idxmin()} ({stocks.min():+.1f}%), the biggest rise "
                     f"{stocks.idxmax()} ({stocks.max():+.1f}%).")
    st.markdown("\n".join(f"- {line}" for line in lines))
    st.caption("A change counts as harmful when the currency or stock index fell, or inflation or the bond yield "
               "rose. Cells with no data are not counted.")
st.caption(
    "Importers: India, Japan, Germany, Turkey. Exporters: Saudi Arabia, Norway, Canada, USA (the deck's grouping). "
    "Red = hurts (currency or stocks fell; inflation or bond yields rose), blue = helps. Colours are scaled within "
    "each column. Currency and stock index: day 0 to +20 trading days. CPI and bond yield: monthly data, so the "
    "change is from the month before the event to the month after. 'No data' = the series is not available for that "
    "date (e.g. Tadawul is not on Yahoo Finance; OECD has no Turkey or Saudi yields; Japan CPI ends June 2021)."
)

# ---- 2. Importers pay, exporters gain? ----------------------------------------------------
st.subheader("2. Importers pay, exporters gain?")
st.markdown("Deck test: event-window currency returns for **INR, JPY, EUR, TRY** (importers) vs **NOK, CAD** "
            "(exporters), two-sample t-test. India imports about 88% of its crude oil (PPAC, FY25, as cited in the deck).")
importers = ["USD/INR", "USD/JPY", "EUR/USD", "USD/TRY"]
exporters = ["USD/NOK", "USD/CAD"]
cur_rows = []
for e in events.itertuples():
    row = {"Event": e.short_name}
    for c in importers + exporters:
        row[c.replace("USD/", "").replace("/USD", "")] = es.window_return(md.currency_value_vs_usd(c), e.date, 0, 20)
    cur_rows.append(row)
cur = pd.DataFrame(cur_rows).set_index("Event")
st.plotly_chart(charts_shock.value_heatmap(cur), width="stretch", config={"displayModeBar": False})
imp_values = cur[["INR", "JPY", "EUR", "TRY"]].stack()
exp_values = cur[["NOK", "CAD"]].stack()
t = stt.welch_t_test(imp_values, exp_values)
k1, k2, k3 = st.columns(3)
k1.metric("Importer currencies, mean day 0 to +20", style.pct(t["mean_a"], 2), f"{t['n_a']} event-currency pairs",
          delta_color="off", border=True)
k2.metric("Exporter currencies, mean day 0 to +20", style.pct(t["mean_b"], 2), f"{t['n_b']} event-currency pairs",
          delta_color="off", border=True)
k3.metric("Welch t-test", f"t = {t['t']:.2f}, p = {t['p']:.2f}", stt.significance_label(t["p"]),
          delta_color="off", border=True)
if not np.isnan(t["p"]):
    worse = "importer" if t["mean_a"] < t["mean_b"] else "exporter"
    st.markdown(
        f"**What this says:** on average the **{worse} currencies did worse** "
        f"({t['mean_a']:+.2f}% vs {t['mean_b']:+.2f}%). "
        + ("The t-test says a gap this size is unlikely to be chance (p < 0.05)." if t["p"] < 0.05 else
           f"But p = {t['p']:.2f}, so with this few events the gap could be chance: the deck's idea is "
           "not proven by this data.")
    )
st.caption("Positive = the currency strengthened against the US dollar. — = no data (Yahoo FX history mostly starts "
           "in 2003-2005, so 1990 and 2003 are missing).")

# ---- 3. Each war picks a different continent? -------------------------------------------
st.subheader("3. Each war picks a different continent?")
st.markdown("Deck hypothesis: Europe hit hardest in 2022 (gas); Asia in 2026 (most Hormuz oil sails to Asia).")
cont_rows = []
for e in events.itertuples():
    t_e = ci.country_table(e.date)
    by = t_e.groupby("Continent")[["Stock index", "CPI"]].mean()
    for cont in ["Asia", "Europe", "North America"]:
        if cont in by.index:
            cont_rows.append({"Event": e.short_name, "Continent": cont,
                              "Avg stock index change": by.loc[cont, "Stock index"],
                              "Avg CPI change (pts)": by.loc[cont, "CPI"]})
cont = pd.DataFrame(cont_rows)
pivot = cont.pivot(index="Event", columns="Continent", values="Avg stock index change").reindex(events["short_name"])
st.plotly_chart(charts_shock.value_heatmap(pivot), width="stretch", config={"displayModeBar": False})
st.caption("Average day 0 to +20 change of the stock indices in each group: Asia = Nifty, Nikkei; Europe = DAX, OBX "
           "(Norway); North America = S&P 500, TSX. Turkey (BIST 100) and Saudi Arabia are left out of this grouping.")

# Check the deck's two guesses against the table (calculated).
checks = []
for event_name, guess in [("Russia-Ukraine 2022", "Europe"), ("Hormuz 2026", "Asia")]:
    if event_name in pivot.index and pivot.loc[event_name].notna().any():
        row = pivot.loc[event_name].dropna()
        worst = row.idxmin()
        checks.append(f"**{event_name}:** the deck guessed {guess}. The weakest stocks were in **{worst}** "
                      f"({row[worst]:+.1f}%), so the guess is "
                      f"{'supported' if worst == guess else 'not supported'} by stock prices"
                      + (", although stocks rose on every continent" if (row > 0).all() else "")
                      + ". " + ", ".join(f"{c} {v:+.1f}%" for c, v in row.items()) + ".")
if checks:
    st.markdown("\n".join(f"- {line}" for line in checks))

st.markdown("**European gas (TTF) vs Brent, day 0 to +20**")
gas = pd.DataFrame({
    "Event": events["short_name"],
    "Brent": [es.window_return(md.series("Brent"), d, 0, 20) for d in events["date"]],
    "TTF gas (Europe)": [es.window_return(md.series("TTF gas (Europe)"), d, 0, 20) for d in events["date"]],
    "Henry Hub gas (US)": [es.window_return(md.series("Henry Hub gas"), d, 0, 20) for d in events["date"]],
})
gas_display = gas.copy()
for col in gas.columns[1:]:
    gas_display[col] = style.as_text(gas[col], "{:+.1f}%")
st.dataframe(gas_display, hide_index=True, width="stretch", height=style.table_height(gas_display))
gas_known = gas.dropna(subset=["Brent", "TTF gas (Europe)"]).set_index("Event")
if len(gas_known):
    bigger = gas_known[gas_known["TTF gas (Europe)"].abs() > gas_known["Brent"].abs()]
    examples = []
    for event_name, row in bigger.iterrows():
        examples.append(f"{event_name}: gas {row['TTF gas (Europe)']:+.1f}% vs oil {row['Brent']:+.1f}%")
    st.markdown(f"**What this says:** European gas moved more than oil in **{len(bigger)} of {len(gas_known)}** "
                "events with data" + (f" ({'; '.join(examples)})." if examples else "."))
st.caption("TTF futures on Yahoo Finance start in October 2017, so only 2019, 2022, 2023 and 2026 can be compared.")

# ---- 4. Subsidies can hide the shock ---------------------------------------------------------
st.subheader("4. Subsidies can hide the shock?")
cpi = md.cpi_inflation()
brent = md.brent_monthly_average()
frame = pd.DataFrame({"India CPI inflation": cpi["India"], "USA CPI inflation": cpi["USA"]}).loc["2021-01":]
fig = charts_shock.line_chart(frame, frame.columns, [style.ORANGE, "#4a5568"], "CPI inflation, % on a year earlier")
fig = charts_shock.add_event_markers(fig, events, start=pd.Timestamp("2021-01-01"))
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

s1, s2 = st.columns(2)
for col, (label, start, end) in zip((s1, s2), [("2022", "2022-01", "2022-06"), ("2026", "2026-01", "2026-06")]):
    window = frame.loc[start:end].dropna()
    india = window["India CPI inflation"].iloc[-1] - window["India CPI inflation"].iloc[0]
    usa = window["USA CPI inflation"].iloc[-1] - window["USA CPI inflation"].iloc[0]
    oil = (brent.loc[pd.Timestamp(end)] / brent.loc[pd.Timestamp(start)] - 1) * 100
    col.metric(f"{label}, January to June: change in inflation (percentage points)",
               f"India {india:+.2f} · USA {usa:+.2f}",
               f"Brent monthly average {oil:+.1f}% over the same months", delta_color="off", border=True)
st.markdown(
    "If India's consumer inflation moves far less than the USA's in the same oil shock, that fits the idea that "
    "government fuel pricing absorbs part of the shock. The deck's second test compares India's **wholesale fuel "
    "prices (WPI fuel & power)** with its **consumer prices (CPI)** over the same months:"
)
wpi = md.india_wpi()["wpi_fuel_power_2011_12"]
cpi_index = md.india_cpi_index()
wpi_rows = []
for label, start, end in [("2022 (Russia-Ukraine)", "2022-01", "2022-06"), ("2026 (Hormuz)", "2026-01", "2026-04")]:
    a, b = pd.Timestamp(start), pd.Timestamp(end)
    wpi_rows.append({
        "Shock": label, "Months": f"{a:%b} to {b:%b %Y}",
        "Brent (monthly average)": (brent.loc[b] / brent.loc[a] - 1) * 100,
        "WPI fuel & power (wholesale)": (wpi.loc[b] / wpi.loc[a] - 1) * 100,
        "CPI all items (consumers)": (cpi_index.loc[b] / cpi_index.loc[a] - 1) * 100,
    })
wpi_table = pd.DataFrame(wpi_rows)
wpi_show = wpi_table.copy()
for col in wpi_table.columns[2:]:
    wpi_show[col] = style.as_text(wpi_table[col], "{:+.1f}%")
st.dataframe(wpi_show, hide_index=True, width="stretch", height=style.table_height(wpi_show))
wpi_lines = []
for _, r in wpi_table.iterrows():
    fuel, consumer = r["WPI fuel & power (wholesale)"], r["CPI all items (consumers)"]
    line = f"- **{r['Shock']}:** wholesale fuel {fuel:+.1f}%, consumer prices {consumer:+.1f}%"
    if consumer > 0 and fuel > consumer:
        line += f": the consumer rise was about {fuel / consumer:.0f} times smaller (calculated)"
    wpi_lines.append(line + ".")
st.markdown("\n".join(wpi_lines))
st.caption(
    "Calculated % changes in the index levels. WPI: Office of the Economic Adviser, base 2011-12 (ends April 2026, "
    "so the 2026 window is January to April). CPI: OECD, India, 2015 = 100. A big wholesale fuel rise with a small "
    "consumer price rise fits the idea that fuel pricing and taxes cushion households, but it does not prove it: "
    "fuel is only part of the CPI basket."
)
style.source_note("Currencies and indices: Yahoo Finance via yfinance. CPI inflation and bond yields: OECD data API. "
                  "WPI: Office of the Economic Adviser. All changes calculated.")
