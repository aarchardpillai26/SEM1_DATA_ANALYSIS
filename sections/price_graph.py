"""Price Trends: the year-wise price graph, year-on-year changes and monthly volatility."""

import pandas as pd
import streamlit as st

from utils import calculations as calc
from utils import charts, data_loader, style

style.page_header(
    "Price Trends",
    "Year-wise Brent crude prices, how much they changed, and how volatile each year was.",
)

annual = data_loader.annual_prices()
final = data_loader.final_years_only(annual)
monthly = data_loader.monthly_prices()

# ---- 1. Year-wise graph -----------------------------------------------------
st.subheader("1. Annual average Brent price")
show_trend = st.toggle("Show linear trend line (final years only)", value=False)

slope, intercept = calc.linear_trend(final["year"], final["brent_usd_per_barrel"])
st.plotly_chart(
    charts.annual_price_line(annual, trend=(slope, intercept) if show_trend else None),
    width="stretch", config={"displayModeBar": False},
)
st.caption(style.PROVISIONAL_NOTE + " It is drawn dotted and left out of every statistic below.")

# ---- 2. Descriptive statistics -----------------------------------------------
st.subheader(f"2. Descriptive statistics, {final.year.min()}-{final.year.max()} (calculated)")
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
st.subheader("3. Year-on-year change (calculated)")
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
st.subheader("4. Compare any two years")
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
st.subheader("5. Monthly prices and volatility, 2016-2020")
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
