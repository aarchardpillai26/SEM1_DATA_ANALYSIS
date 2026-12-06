"""Data & Sources: where every number comes from, what is missing, and consistency checks."""

import pandas as pd
import streamlit as st

from utils import data_loader, market_data as md, style

style.page_header(
    "Data & Sources",
    "Part 1 uses the two research PDFs; Part 2 uses downloaded market and economic data. Nothing missing has been "
    "estimated or filled in.",
)

# ---- Sources ---------------------------------------------------------------
st.subheader("Source documents")
a, b = st.columns(2)
with a.container(border=True, height="stretch"):
    st.markdown(f"**A: {style.DOC_A}**")
    st.caption("14-slide data-collection deck. Annual Brent 2016-2025, monthly Brent 2016-2020, monthly WTI 2016, "
               "2019 benchmark averages, 2020 daily statistics, events by year. **No source is named in this deck.**")
with b.container(border=True, height="stretch"):
    st.markdown(f"**B: {style.DOC_B}**")
    st.caption("10-page project report. Annual Brent 2021-2026, global military expenditure 2021-2025, shipping and "
               "supply figures, year-wise analysis, India section. Cites EIA, SIPRI, IEA and the World Bank.")
st.caption("Both PDFs are secondary sources. For a formal submission, check the figures against the original "
           "EIA and SIPRI publications.")

# ---- Coverage -----------------------------------------------------------------
st.subheader("What is available, and what is not")
coverage = pd.DataFrame([
    ["Annual Brent average", "2016-2025 (final), 2026 (provisional)", "A p.2; B p.2", "2026 covers 1 Jan - 13 Nov only"],
    ["Monthly Brent", "2016-2020", "A pp.6-14", "No monthly data for 2021-2026"],
    ["Monthly WTI", "2016", "A p.6", "No other years"],
    ["Annual WTI, Dubai, 'Global average'", "2019", "A p.12", "Single year only"],
    ["2020 daily high/low/open/close", "2020", "A p.13", "Dates not given; no daily series"],
    ["Global military expenditure", "2021-2025", "B pp.2-3", "None for 2016-2020; 2026 not yet available"],
    ["Real growth in military spending", "2023, 2024, 2025", "B pp.5-6", "Missing for 2021 and 2022"],
    ["Military spending as share of GDP", "2021, 2024, 2025", "B pp.4-6", "Missing for 2022 and 2023"],
    ["Russia / Ukraine military spending", "2022, 2023", "B pp.4-5", "Two years only"],
    ["Shipping flows (Red Sea / Cape)", "2023, Jan-Aug 2024", "B p.5", "No 2023 figure for the Cape route"],
    ["India-specific numbers", "None in the PDFs", "B p.9", "Only qualitative effects; the India page uses the Part 2 downloads (rupee, CPI, Nifty, bond yield)"],
], columns=["Dataset", "Years available", "Where in PDFs", "Gaps"])
st.dataframe(coverage, hide_index=True, width="stretch")

# ---- Issues --------------------------------------------------------------------
st.subheader("Issues found in the PDFs")
st.markdown(
    """
1. **2018 lowest month.** Slides p.9 says February ($65.32) was the lowest month, but the table on p.10 shows
   November ($64.75) and December ($57.36) were lower. This website uses the table values.
2. **2025 to 2026 change.** Report p.7 gives +38.97%; (96.07 - 69.14) / 69.14 x 100 = **+38.95%**.
   The rounded +39.0% on p.2 is fine. This website calculates the value itself.
3. **Undefined 'Global Crude Oil Average' (2019, $61.40).** The simple mean of Brent, WTI and Dubai is $61.50,
   so a different method was used, and the PDF does not say which.
4. **Different labels for the same unit** in the slides (\\$/barrel, USD/barrel, \\$, or no heading). All are treated
   as US dollars per barrel. The slides do not say whether these are spot or futures prices.
5. **Nominal vs real military growth.** The dollar totals give nominal growth; the text quotes SIPRI's real
   (inflation-adjusted) growth. The two are shown in separate columns and never mixed.
6. **2026 is a partial year** and is excluded from every average, trend line and correlation.
    """
)

# ---- Consistency check ---------------------------------------------------------
st.subheader("Check: average of the 12 months vs published annual average")
monthly = data_loader.monthly_prices()
annual = data_loader.annual_prices()
check = monthly.groupby("year")["brent_usd_per_barrel"].mean().reset_index(name="Mean of 12 monthly values")
check = check.merge(annual[["year", "brent_usd_per_barrel"]], on="year").rename(
    columns={"year": "Year", "brent_usd_per_barrel": "Published annual average"})
check["Difference"] = check["Mean of 12 monthly values"] - check["Published annual average"]
money = st.column_config.NumberColumn(format="$%.2f")
st.dataframe(check, hide_index=True, width="stretch",
             column_config={"Year": st.column_config.NumberColumn(format="%d"),
                            "Mean of 12 monthly values": money, "Published annual average": money,
                            "Difference": st.column_config.NumberColumn(format="%+.2f")})
st.caption("The differences are small. Published annual averages are usually calculated from daily prices, which "
           "is why they do not exactly match the mean of monthly averages. This website uses the published annual "
           "figure for annual charts and the monthly values for monthly statistics.")

# ---- Part 2 downloaded datasets ---------------------------------------------------------
st.subheader("Part 2: downloaded datasets")
st.markdown("Downloaded by `scripts/download_data.py` and cached as CSV in `data/raw/`. Run the script again to refresh.")
manifest = md.manifest()
st.dataframe(
    manifest.rename(columns={"dataset": "Series", "source": "Source", "code": "Code / ticker",
                             "first_date": "First date", "last_date": "Last date",
                             "observations": "Observations", "downloaded_on": "Downloaded on"}),
    hide_index=True, width="stretch",
)
st.markdown(
    """
**Gaps in Part 2 data**
- **Tadawul (Saudi stock index)** is not available from Yahoo Finance (only one day returned), so it shows as no data.
- **Bond yields** for Turkey and Saudi Arabia are not in the OECD dataset; India's yield series starts in December 2011.
- **CPI inflation**: Japan ends June 2021, Saudi Arabia July 2025, Norway and Turkey December 2025 (as published by OECD).
- **Yahoo Finance history** starts late for many series (gold, silver and gas futures 2000; Nifty 2007; TTF 2017), so
  older events have fewer assets. Brent, WTI and Henry Hub use EIA spot prices from FRED, which go back further.
- **India WPI** (Office of the Economic Adviser): the 2011-12 base series ends in April 2026; the new 2022-23 base series
  starts in April 2023. They are on different bases and are kept as separate columns, never joined.
- **Not used yet** from the deck's data plan: World Bank Pink Sheet, FAO Food Price Index, World Bank GDP, RBI reference rate, PPAC Indian basket, IMF PortWatch, ACLED/UCDP.
- **Event dates** come from standard references; the 2026 date (28 Feb 2026) is from the US Congressional Research
  Service. As a check, the downloaded Brent price matches the CRS figures exactly: $71.32 on 27 Feb 2026 and $77.24
  on 2 Mar 2026.
- **Nifty India Defence and Nifty Oil & Gas** indices are not available from Yahoo Finance, so the Impact on India page uses equal-weight company baskets made by this project instead. SpiceJet prices before May 2005 are left out (it was not yet an airline).
- Yahoo Finance is an unofficial source; prices are cached so results can be reproduced.
    """
)

# ---- Downloads ---------------------------------------------------------------------
st.subheader("Download the datasets")
files = {
    "Annual Brent prices": "brent_annual.csv",
    "Monthly Brent prices": "brent_monthly.csv",
    "Monthly WTI prices (2016)": "wti_monthly.csv",
    "2019 benchmark averages": "benchmarks_2019.csv",
    "2020 daily statistics": "daily_stats_2020.csv",
    "Global military expenditure": "military_expenditure.csv",
    "Russia / Ukraine military spending": "country_military.csv",
    "Supply and shipping figures": "supply_shipping.csv",
    "Geopolitical events": "events.csv",
    "Conflict shock events (Part 2)": "shock_events.csv",
}
cols = st.columns(3)
for i, (label, file_name) in enumerate(files.items()):
    csv_text = data_loader.load_csv(file_name).to_csv(index=False)
    cols[i % 3].download_button(label, csv_text, file_name=file_name, mime="text/csv",
                                icon=":material/download:", width="stretch")
st.caption("Empty cells in the CSV files are values the PDFs do not provide.")
