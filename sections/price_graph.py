"""
Price Trends: the year-wise Brent price next to India's wholesale (WPI) and consumer (CPI) prices,
how an oil shock travels through Indian prices, year-on-year changes and monthly volatility.
"""

import numpy as np
import pandas as pd
import streamlit as st

from utils import calculations as calc
from utils import charts, charts_shock, data_loader, market_data as md, price_chain as pc, stats_tests as stt
from utils import style

style.page_header(
    "Price Trends",
    "Oil prices swing hard. Do India's wholesale and consumer prices swing with them?",
)

annual = data_loader.annual_prices()
final = data_loader.final_years_only(annual)
monthly = data_loader.monthly_prices()
last_final_year = int(final["year"].max())
slope, intercept = calc.linear_trend(final["year"], final["brent_usd_per_barrel"])

# One colour per series, used in every chart on this page.
COLOURS = {pc.BRENT_USD: style.BLUE, pc.BRENT_INR: "#1757ac", pc.WPI_OIL: style.YELLOW,
           pc.WPI_ALL: style.ORANGE, pc.CPI: style.AQUA}

# ---- 1. Year-wise graph -----------------------------------------------------
st.subheader("1. Annual average Brent price, with India's WPI and CPI")
c1, c2 = st.columns([3, 1])
view = c1.segmented_control("View", ["Brent vs India's WPI and CPI", "Brent price only (US$)"],
                            default="Brent vs India's WPI and CPI")
base_year = c2.selectbox("Index base year", list(range(2016, last_final_year + 1)), index=0,
                         help="Every line is divided by its own average in this year and multiplied by 100. "
                              "Try 2019: 2016 was a very low oil year, which makes oil's rise look bigger.")

if view == "Brent price only (US$)":
    show_trend = st.toggle("Show linear trend line (final years only)", value=False)
    st.plotly_chart(
        charts.annual_price_line(annual, trend=(slope, intercept) if show_trend else None),
        width="stretch", config={"displayModeBar": False},
    )
    st.caption(style.PROVISIONAL_NOTE + " It is drawn dotted and left out of every statistic below.")
else:
    indexed, months = pc.annual_comparison(annual, base_year=base_year)
    month_names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    notes = {name: {y: f"<br><i>average of Jan-{month_names[n - 1]} only</i>"
                    for y, n in months[name].items() if 0 < n < 12} for name in [pc.WPI_ALL, pc.CPI]}
    notes[pc.BRENT_USD] = {2026: "<br><i>provisional: 1 Jan - 13 Nov</i>"}
    story_labels = {2020: "COVID-19 lockdowns", 2022: "Russia invades Ukraine", 2026: "Hormuz disruption"}
    st.plotly_chart(
        charts.annual_index_lines(indexed, COLOURS, notes, story_labels, base_year, last_final_year),
        width="stretch", config={"displayModeBar": False},
    )

    # "What the chart says": every number below is calculated from the chart's data.
    full = pc.annual_comparison(annual)[0].loc[:last_final_year]   # percentage changes don't depend on the base
    yearly = full.pct_change() * 100
    yearly = yearly.iloc[1:]
    spread = yearly.std()
    cpi_rises = int((yearly[pc.CPI] > 0).sum())
    worst = yearly[pc.BRENT_USD].idxmin()
    r_wpi = yearly[pc.BRENT_USD].corr(yearly[pc.WPI_ALL])
    r_cpi = yearly[pc.BRENT_USD].corr(yearly[pc.CPI])
    with st.container(border=True):
        st.markdown("**What the chart says** (calculated, final years only)")
        st.markdown(
            f"- **Oil is the wild one.** Brent's yearly change has a standard deviation of "
            f"{spread[pc.BRENT_USD]:.1f} points, about **{spread[pc.BRENT_USD] / spread[pc.WPI_ALL]:.0f}x** "
            f"wholesale prices ({spread[pc.WPI_ALL]:.1f}) and **{spread[pc.BRENT_USD] / spread[pc.CPI]:.0f}x** "
            f"consumer prices ({spread[pc.CPI]:.1f}).\n"
            f"- **{'Consumer prices rose every year' if cpi_rises == len(yearly) else 'Consumer prices rarely fall'}.** "
            f"CPI rose in {cpi_rises} of {len(yearly)} years, even in {worst} "
            f"when Brent fell {abs(yearly.loc[worst, pc.BRENT_USD]):.1f}% (CPI {yearly.loc[worst, pc.CPI]:+.1f}%).\n"
            f"- **Wholesale prices follow oil more closely than consumer prices.** Correlation of yearly changes "
            f"with Brent: WPI r = {r_wpi:.2f}, CPI r = {r_cpi:.2f} (only {len(yearly)} years, so treat these as a "
            "hint, not proof)."
        )
    st.caption(
        "WPI = Wholesale Price Index (Office of the Economic Adviser, base 2011-12; the series ends in April 2026, so "
        "2026 is January to April). CPI = Consumer Price Index, India, all items (OECD). Brent = the PDFs' annual "
        "averages. Dotted segments are incomplete years: hover to see which months they cover."
    )

# ---- 2. How a shock travels ------------------------------------------------------
st.subheader("2. How an oil shock travels to Indian prices")
st.markdown(
    "Follow one price rise down the chain: **world oil price → what India pays in rupees → wholesale fuel "
    "(WPI mineral oils) → all wholesale goods (WPI) → what households pay (CPI)**."
)
shock_events = md.events()
shock_events = shock_events[shock_events["date"] >= "2012-06-01"]   # WPI 2011-12 series starts April 2012
names = dict(zip(shock_events["event_id"], shock_events["short_name"]))
pick = st.segmented_control("Conflict", list(names), format_func=names.get, default="hormuz_2026")
if pick is not None:
    event = shock_events.set_index("event_id").loc[pick]
    changes, start, end = pc.shock_chain(event["date"])
    left, right = st.columns([3, 2])
    left.plotly_chart(charts.chain_bars(changes, COLOURS), width="stretch", config={"displayModeBar": False})
    with right.container(border=True):
        st.markdown(f"**{event['name']}**, {start:%b %Y} to {end:%b %Y}")
        ok = changes.dropna()
        if {pc.BRENT_INR, pc.CPI}.issubset(ok.index):
            kept = changes[pc.CPI] / changes[pc.BRENT_INR] * 100 if changes[pc.BRENT_INR] else np.nan
            st.markdown(
                f"Brent rose **{changes[pc.BRENT_USD]:+.1f}%** in dollars and **{changes[pc.BRENT_INR]:+.1f}%** in "
                f"rupees. Wholesale fuel moved **{changes[pc.WPI_OIL]:+.1f}%**, all wholesale prices "
                f"**{changes[pc.WPI_ALL]:+.1f}%** and consumer prices **{changes[pc.CPI]:+.1f}%**."
            )
            if changes[pc.BRENT_INR] > 5:
                st.markdown(
                    f"The shock **shrinks at each step**: consumer prices moved about {kept:.1f}% as much as oil in "
                    "rupees. Fuel is only part of the wholesale basket (mineral oils weigh about 8%), and retail "
                    "fuel prices in India are partly set by the government."
                )
            else:
                st.markdown("Oil did not rise much in rupees in this window, so there was little shock to pass on.")
        else:
            st.markdown("Some links have no data for these months.")
        st.caption("% change from the month before the event to two months after, calculated from monthly averages.")

st.markdown("**The same chain, month by month**")
monthly_ix = pc.monthly_comparison(base_year)
fig = charts_shock.line_chart(monthly_ix, monthly_ix.columns, [COLOURS[c] for c in monthly_ix.columns],
                              f"Index, average of {base_year} = 100", height=440)
fig = charts_shock.add_event_markers(fig, md.events(), start=pd.Timestamp("2016-01-01"))
fig.add_hline(y=100, line_color=style.AXIS, line_width=1, line_dash="dot")
fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.08, xanchor="left", x=0))  # event labels sit on top
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.caption(
    f"Monthly averages, each indexed to its own {base_year} average. Brent in rupees = EIA daily Brent × USD/INR "
    f"(calculated). WPI (base 2011-12) ends in {pc.wpi_last_month():%B %Y}; OEA's new 2022-23 series is on a different "
    "base and is not joined to it. CPI: OECD, to October 2026. Change the base year in section 1."
)

st.markdown("**How closely, how much and how fast does each index follow oil?**")
rel = pc.relationships()
show_rel = pd.DataFrame({
    "Index": rel["Index"],
    "Follows oil most closely after": rel["Strongest at lag (months)"].map(
        lambda k: "the same month" if k == 0 else f"{k} month" + ("s" if k > 1 else "")),
    "Correlation r": rel["Correlation r"].map("{:.2f}".format),
    "Rise for a 10% Brent rise": rel["Response to a 10% Brent rise"].map("{:+.2f}%".format),
    "Evidence": rel["p-value"].map(stt.significance_label),
    "Months used": rel["Months used"],
})
st.dataframe(show_rel, hide_index=True, width="stretch", height=style.table_height(show_rel))
st.caption(
    "Regression of each index's month-on-month % change on the % change in Brent in rupees k months earlier "
    "(k = 0 to 6); the lag with the highest R² is shown. Monthly changes are used so that two series that both "
    "simply trend upward don't look related. Correlation does not prove that oil caused the change."
)

# ---- 3. Descriptive statistics -----------------------------------------------
st.subheader(f"3. Descriptive statistics of Brent, {final.year.min()}-{final.year.max()} (calculated)")
prices = final["brent_usd_per_barrel"]
first, last = prices.iloc[0], prices.iloc[-1]
years_between = int(final.year.max() - final.year.min())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Mean", style.usd(prices.mean()), border=True)
c2.metric("Median", style.usd(prices.median()), border=True)
c3.metric("Standard deviation", style.usd(prices.std()), border=True)
c4.metric("Range (max - min)", style.usd(prices.max() - prices.min()), border=True)

c5, c6, c7, c8 = st.columns(4)
c5.metric("Trend slope", f"{slope:+.2f} USD/year", border=True)
c6.metric(f"CAGR {final.year.min()}-{final.year.max()}",
          style.pct(calc.compound_annual_growth_rate(first, last, years_between), 2), border=True)
c7.metric("Coefficient of variation", style.pct(prices.std() / prices.mean() * 100, 1, signed=False), border=True)
c8.metric("Years in sample", len(prices), border=True)

with st.expander("How these are calculated"):
    st.markdown(
        r"""
- **Mean** $\bar{x} = \frac{1}{n}\sum x_i$ &nbsp; **Median** = middle value when sorted
- **Standard deviation** (sample) $s = \sqrt{\frac{\sum (x_i-\bar{x})^2}{n-1}}$
- **Coefficient of variation** $= s / \bar{x} \times 100$ (volatility relative to the average price)
- **Trend slope**: least-squares straight line $price = m \cdot year + c$ (fitted with `numpy.polyfit`)
- **CAGR** $= \left(\frac{last}{first}\right)^{1/years} - 1$
- **Percentage change** $= \frac{new - old}{old} \times 100$
        """
    )
    st.caption("A trend line over 10 points with large shocks (2020, 2022) is a description, not a forecast.")

# ---- 3. Year-on-year change -------------------------------------------------
st.subheader("4. Year-on-year change (calculated)")
changes = calc.add_year_on_year_change(annual, "brent_usd_per_barrel")
st.plotly_chart(charts.change_bars(changes), width="stretch", config={"displayModeBar": False})
st.caption("Blue = price rose, red = price fell. The 2026 bar compares a partial year with a full year, "
           "so it is not a like-for-like comparison.")

table = pd.DataFrame({
    "Year": changes["year"].astype(str),
    "Brent (USD/barrel)": style.as_text(changes["brent_usd_per_barrel"], "${:.2f}"),
    "Change vs previous year": style.as_text(changes["change_pct"], "{:+.2f}%"),
    "Status": changes["status"],
})
st.dataframe(table, hide_index=True, width="stretch", height=style.table_height(table))
st.caption("— = no previous year in the dataset to compare with.")

# ---- 4. Compare any two years -------------------------------------------------
st.subheader("5. Compare any two years")
year_list = annual["year"].tolist()
a, b = st.columns(2)
year_from = a.selectbox("From year", year_list, index=year_list.index(2021))
year_to = b.selectbox("To year", year_list, index=year_list.index(2022))
p_from = annual.loc[annual.year == year_from, "brent_usd_per_barrel"].iloc[0]
p_to = annual.loc[annual.year == year_to, "brent_usd_per_barrel"].iloc[0]
st.info(
    f"({p_to:.2f} - {p_from:.2f}) / {p_from:.2f} x 100 = **{calc.percent_change(p_from, p_to):+.2f}%** "
    f"(a change of {style.usd(p_to - p_from)} per barrel)"
)
if 2026 in (year_from, year_to):
    st.warning(style.PROVISIONAL_NOTE)

# ---- 5. Monthly volatility ----------------------------------------------------
st.subheader("6. Monthly prices and volatility, 2016-2020")
st.caption("The PDFs contain monthly prices only for 2016-2020. There is no monthly data for 2021-2026.")

year_choice = st.segmented_control("Year", sorted(monthly["year"].unique()), default=2020)
if year_choice is None:
    st.info("Pick a year above to see its monthly prices.")
else:
    one_year = monthly[monthly["year"] == year_choice]
    st.plotly_chart(charts.monthly_price_chart(one_year), width="stretch", config={"displayModeBar": False})

rows = []
for year, group in monthly.groupby("year"):
    s = calc.monthly_summary(group)
    rows.append({
        "Year": year,
        "Mean of 12 months": s["mean"],
        "Std deviation": s["std"],
        "CV (%)": s["cv_pct"],
        "Highest month": f"{s['highest_month']} (${s['highest_value']:.2f})",
        "Lowest month": f"{s['lowest_month']} (${s['lowest_value']:.2f})",
        "Range": s["range"],
    })
vol = pd.DataFrame(rows)
st.dataframe(
    vol, hide_index=True, width="stretch",
    column_config={
        "Year": st.column_config.NumberColumn(format="%d"),
        "Mean of 12 months": st.column_config.NumberColumn(format="$%.2f"),
        "Std deviation": st.column_config.NumberColumn(format="$%.2f"),
        "CV (%)": st.column_config.NumberColumn(format="%.1f%%"),
        "Range": st.column_config.NumberColumn(format="$%.2f"),
    },
)
most_volatile = vol.loc[vol["CV (%)"].idxmax()]
st.markdown(
    f"**{int(most_volatile.Year)}** was the most volatile year in the monthly data "
    f"(coefficient of variation {most_volatile['CV (%)']:.1f}%)."
)
st.caption("The 'mean of 12 months' differs slightly from the published annual average, which is "
           "calculated from daily prices. See Data & Sources.")

style.source_note(f"{style.DOC_A} (annual: p.2; monthly: pp.6, 8, 10, 11, 14); "
                  f"{style.DOC_B} (2021-2026: p.2). All statistics on this page are calculated.")
