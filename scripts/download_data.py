"""
Download every dataset the project needs and save it as CSV in data/raw/.

Run from the project folder:
    python scripts/download_data.py

Why cache to CSV?  The website then works offline, everyone on the team sees
the same numbers, and the download date is recorded in data/raw/manifest.csv.
Sources:
  * FRED (St. Louis Fed)  - daily Brent, WTI, Henry Hub spot prices (EIA data); US CPI index
  * OECD data API          - monthly CPI inflation and 10-year bond yields by country
  * Yahoo Finance via yfinance (unofficial) - stock indices, gold, silver, currencies, futures
  * GPR index (Caldara & Iacoviello) - geopolitical risk, monthly
  * Office of the Economic Adviser (OEA) - India Wholesale Price Index (WPI), monthly
If a source fails, the script prints a warning and carries on. Nothing is filled in or guessed.
"""

import datetime as dt
import io
import re
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd
import yfinance as yf

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (student data project)"}
manifest = []


def fetch(url):
    request = urllib.request.Request(url, headers=HEADERS)
    return urllib.request.urlopen(request, timeout=120).read()


def record(dataset, source, code, series):
    series = series.dropna()
    manifest.append({
        "dataset": dataset, "source": source, "code": code,
        "first_date": series.index.min().date() if len(series) else "",
        "last_date": series.index.max().date() if len(series) else "",
        "observations": len(series),
        "downloaded_on": dt.date.today().isoformat(),
    })


# ---------------------------------------------------------------------------
# 1. FRED series (no API key needed for the CSV download)
# ---------------------------------------------------------------------------
FRED_DAILY = {
    "brent": "DCOILBRENTEU",      # Brent spot, USD/barrel (EIA)
    "wti": "DCOILWTICO",          # WTI spot, USD/barrel (EIA)
    "henry_hub": "DHHNGSP",       # Henry Hub natural gas spot, USD/MMBtu (EIA)
}
FRED_MONTHLY = {
    # US consumer price index (index level) - used to turn nominal oil prices into real prices
    "us_cpi_index": "CPIAUCSL",
}

# OECD data API: monthly CPI inflation and 10-year bond yields for the 8 heatmap countries
OECD_COUNTRIES = {"IND": "India", "JPN": "Japan", "DEU": "Germany", "TUR": "Turkey",
                  "SAU": "Saudi Arabia", "NOR": "Norway", "CAN": "Canada", "USA": "USA"}
OECD_QUERIES = {
    # CPI, all items, % change on the same month a year earlier
    "cpi_inflation_monthly.csv": "OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,1.0/{areas}.M.N.CPI.PA._T.N.GY",
    # Long-term (10-year) government bond yield, % per year
    "bond_yield_monthly.csv": "OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/{areas}.M.IRLT.PA.....",
}


def fetch_with_retry(url, tries=4):
    for attempt in range(tries):
        try:
            return fetch(url)
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))


def download_oecd():
    areas = "+".join(OECD_COUNTRIES)
    for file_name, query in OECD_QUERIES.items():
        url = ("https://sdmx.oecd.org/public/rest/data/" + query.format(areas=areas)
               + "?startPeriod=1989-01&dimensionAtObservation=AllDimensions&format=csvfilewithlabels")
        try:
            table = pd.read_csv(io.BytesIO(fetch_with_retry(url)))
            table["date"] = pd.to_datetime(table["TIME_PERIOD"])
            wide = table.pivot_table(index="date", columns="REF_AREA", values="OBS_VALUE")
            wide = wide.rename(columns=OECD_COUNTRIES)
            wide.to_csv(RAW / file_name)
            for country in wide.columns:
                record(f"{file_name[:-4]} {country}", "OECD data API", query.split("/")[0], wide[country])
            print(f"  OECD {file_name:<28} ok  ({', '.join(wide.columns)})")
        except Exception as error:
            print(f"  OECD {file_name:<28} FAILED: {error}")


def fred_series(code):
    table = pd.read_csv(io.BytesIO(fetch_with_retry(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}")))
    table.columns = ["date", "value"]
    table["date"] = pd.to_datetime(table["date"])
    table["value"] = pd.to_numeric(table["value"], errors="coerce")  # "." means missing in FRED
    return table.set_index("date")["value"]


def download_fred(series_map, file_name):
    columns = {}
    for name, code in series_map.items():
        try:
            columns[name] = fred_series(code)
            record(name, "FRED", code, columns[name])
            print(f"  FRED {code:<20} ok  ({columns[name].dropna().size} rows)")
        except Exception as error:
            print(f"  FRED {code:<20} FAILED: {error}")
        time.sleep(1)  # be polite to the server
    if columns:
        pd.DataFrame(columns).to_csv(RAW / file_name, index_label="date")


# ---------------------------------------------------------------------------
# 2. Yahoo Finance (yfinance). Closing prices, not adjusted.
# ---------------------------------------------------------------------------
YAHOO = {
    # energy futures
    "Brent futures": "BZ=F", "WTI futures": "CL=F", "Henry Hub gas futures": "NG=F", "TTF gas futures": "TTF=F",
    # metals
    "Gold": "GC=F", "Silver": "SI=F",
    # stock indices
    "Nifty 50": "^NSEI", "S&P 500": "^GSPC", "DAX": "^GDAXI", "Nikkei 225": "^N225", "Tadawul": "^TASI.SR",
    "TSX (Canada)": "^GSPTSE", "BIST 100 (Turkey)": "XU100.IS", "OBX (Norway)": "OBX.OL",
    # fear gauges
    "VIX": "^VIX", "India VIX": "^INDIAVIX",
    # currencies: units of local currency per US dollar (EUR is inverted below)
    "USD/INR": "INR=X", "USD/JPY": "JPY=X", "EUR/USD": "EURUSD=X", "USD/TRY": "TRY=X",
    "USD/NOK": "NOK=X", "USD/CAD": "CAD=X", "USD/SAR": "SAR=X",
    # Indian companies
    "ONGC": "ONGC.NS", "Oil India": "OIL.NS", "IOC": "IOC.NS", "BPCL": "BPCL.NS",
    "HPCL": "HINDPETRO.NS", "IndiGo": "INDIGO.NS", "Asian Paints": "ASIANPAINT.NS",
}


# NSE sector indices and extra Indian companies for the Impact on India page.
# The Nifty India Defence and Nifty Oil & Gas indices are not on Yahoo Finance, so the page builds its own
# equal-weight baskets from the companies below.
INDIA_SECTORS = {
    # NSE sector indices
    "Nifty Energy": "^CNXENERGY", "Nifty Auto": "^CNXAUTO", "Nifty FMCG": "^CNXFMCG", "Nifty IT": "^CNXIT",
    "Nifty Bank": "^NSEBANK", "Nifty Pharma": "^CNXPHARMA", "Nifty Metal": "^CNXMETAL", "Nifty Infra": "^CNXINFRA",
    "Nifty Realty": "^CNXREALTY", "Nifty PSE": "^CNXPSE", "Nifty PSU Bank": "^CNXPSUBANK",
    "Nifty Consumption": "^CNXCONSUM", "Nifty Financial Services": "NIFTY_FIN_SERVICE.NS",
    # refiners and gas
    "Reliance": "RELIANCE.NS", "MRPL": "MRPL.NS", "Chennai Petroleum": "CHENNPETRO.NS",
    "GAIL": "GAIL.NS", "Petronet LNG": "PETRONET.NS",
    # defence
    "HAL": "HAL.NS", "BEL": "BEL.NS", "Bharat Dynamics": "BDL.NS", "Mazagon Dock": "MAZDOCK.NS",
    "BEML": "BEML.NS", "Cochin Shipyard": "COCHINSHIP.NS",
    # shipping
    "Shipping Corporation": "SCI.NS", "GE Shipping": "GESHIP.NS",
    # oil users
    "SpiceJet": "SPICEJET.BO", "Pidilite": "PIDILITIND.NS", "Apollo Tyres": "APOLLOTYRE.NS", "Maruti Suzuki": "MARUTI.NS",
}


def yahoo_closes(tickers):
    """Daily closing prices from Yahoo Finance for {name: ticker}. Failed tickers are reported and left out."""
    closes = {}
    for name, ticker in tickers.items():
        for attempt in range(3):
            try:
                history = yf.Ticker(ticker).history(start="1985-01-01", auto_adjust=False, timeout=60)
                series = history["Close"]
                series.index = series.index.tz_localize(None).normalize()
                closes[name] = series[~series.index.duplicated()]
                record(name, "Yahoo Finance (yfinance)", ticker, closes[name])
                print(f"  Yahoo {ticker:<14} ok  ({len(series)} rows)")
                break
            except Exception as error:
                if attempt == 2:
                    print(f"  Yahoo {ticker:<14} FAILED: {error}")
                time.sleep(3)
    return pd.DataFrame(closes).sort_index()


def download_yahoo():
    yahoo_closes(YAHOO).to_csv(RAW / "market_daily.csv", index_label="date")


def download_india_sectors():
    yahoo_closes(INDIA_SECTORS).to_csv(RAW / "india_sectors_daily.csv", index_label="date")


# ---------------------------------------------------------------------------
# 3. Geopolitical Risk (GPR) index, Caldara & Iacoviello
# ---------------------------------------------------------------------------
def download_gpr():
    url = "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls"
    try:
        table = pd.read_excel(io.BytesIO(fetch(url)))
        table = table.rename(columns={"month": "date"})
        table["date"] = pd.to_datetime(table["date"])
        keep = table[["date", "GPR"]].dropna().set_index("date")
        keep.to_csv(RAW / "gpr_monthly.csv")
        record("GPR index", "Caldara & Iacoviello", url, keep["GPR"])
        print(f"  GPR index ok ({len(keep)} rows)")
    except Exception as error:
        print(f"  GPR index FAILED: {error}")


# ---------------------------------------------------------------------------
# 4. India price indices: CPI (OECD) and WPI (Office of the Economic Adviser)
# ---------------------------------------------------------------------------
# WPI = Wholesale Price Index, published monthly by the Office of the Economic Adviser (OEA).
# OEA changed the base year from 2011-12 to 2022-23. The two series are on different bases,
# so they are saved as separate columns and never joined together here.
OEA = "https://eaindustry.nic.in/"
WPI_CODES = {1000000000: "all", 1200000000: "fuel_power", 1202000000: "mineral_oils"}


def oea_file(page, pattern):
    """The OEA file names include the latest month, so read the current link from the download page."""
    html = fetch(OEA + page).decode("utf-8", errors="ignore")
    links = re.findall(pattern, html)
    if not links:
        raise ValueError(f"no link matching {pattern} on {page}")
    return OEA + links[0]


def download_india_prices():
    # CPI, all items, index level (2015 = 100), OECD
    query = "OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,1.0/IND.M.N.CPI.IX._T.N._Z"
    url = ("https://sdmx.oecd.org/public/rest/data/" + query
           + "?startPeriod=1989-01&dimensionAtObservation=AllDimensions&format=csvfilewithlabels")
    try:
        table = pd.read_csv(io.BytesIO(fetch_with_retry(url)))
        cpi = table.assign(date=pd.to_datetime(table["TIME_PERIOD"])).set_index("date")["OBS_VALUE"].sort_index()
        cpi.rename("india_cpi_index_2015").to_frame().to_csv(RAW / "india_cpi_index_monthly.csv")
        record("India CPI index (2015 = 100)", "OECD data API", query, cpi)
        print(f"  India CPI index ok ({len(cpi)} months)")
    except Exception as error:
        print(f"  India CPI index FAILED: {error}")

    try:
        columns = {}
        # Old base 2011-12: columns named INDXmmyyyy
        url_old = oea_file("download_data_1112.asp", r'href="(indx_download_1112/monthly_index_\d+\.xls)"')
        old = pd.read_excel(io.BytesIO(fetch(url_old)), engine="xlrd")
        old = old[old["COMM_CODE"].isin(WPI_CODES)].set_index("COMM_CODE")
        month_cols = [c for c in old.columns if str(c).startswith("INDX")]
        for code, name in WPI_CODES.items():
            values = pd.to_numeric(old.loc[code, month_cols], errors="coerce")
            values.index = pd.to_datetime([c[4:] for c in month_cols], format="%m%Y")
            columns[f"wpi_{name}_2011_12"] = values
        # New base 2022-23: columns named like "Apr-23"
        url_new = oea_file("download_data_2223.asp", r'href="(indx_download_2223/wpi_monthly_index_\d+\.xlsx)"')
        new = pd.read_excel(io.BytesIO(fetch(url_new)))
        new = new[new["Commodity Code"].isin(WPI_CODES)].set_index("Commodity Code")
        month_cols = [c for c in new.columns if re.fullmatch(r"[A-Z][a-z]{2}-\d{2}", str(c))]
        for code, name in WPI_CODES.items():
            values = pd.to_numeric(new.loc[code, month_cols], errors="coerce")
            values.index = pd.to_datetime(month_cols, format="%b-%y")
            columns[f"wpi_{name}_2022_23"] = values
        wpi = pd.DataFrame(columns).sort_index()
        wpi.to_csv(RAW / "india_wpi_monthly.csv", index_label="date")
        for col in wpi.columns:
            source_url = url_old if col.endswith("2011_12") else url_new
            record(f"India {col}", "Office of the Economic Adviser (OEA)", source_url, wpi[col])
        print(f"  India WPI ok ({', '.join(wpi.columns)})")
    except Exception as error:
        print(f"  India WPI FAILED: {error}")


def save_manifest():
    """Add this run's series to manifest.csv, replacing older rows for the same series."""
    path = RAW / "manifest.csv"
    new = pd.DataFrame(manifest)
    if path.exists():
        old = pd.read_csv(path)
        new = pd.concat([old[~old["dataset"].isin(new["dataset"])], new], ignore_index=True)
    new.to_csv(path, index=False)


if __name__ == "__main__":
    # "python scripts/download_data.py india" refreshes only the India CPI and WPI files.
    if sys.argv[1:] == ["india"]:
        print("India CPI and WPI")
        download_india_prices()
        save_manifest()
        sys.exit()
    # "python scripts/download_data.py sectors" refreshes only the NSE sector indices and extra Indian companies.
    if sys.argv[1:] == ["sectors"]:
        print("NSE sector indices and Indian companies")
        download_india_sectors()
        save_manifest()
        sys.exit()
    print("FRED daily energy prices")
    download_fred(FRED_DAILY, "energy_daily_fred.csv")
    print("FRED monthly US CPI")
    download_fred(FRED_MONTHLY, "us_cpi_monthly.csv")
    print("OECD CPI inflation and bond yields")
    download_oecd()
    print("Yahoo Finance markets")
    download_yahoo()
    print("NSE sector indices and Indian companies")
    download_india_sectors()
    print("Geopolitical risk index")
    download_gpr()
    print("India CPI and WPI")
    download_india_prices()
    save_manifest()
    print(f"\nDone. {len(manifest)} series saved. See data/raw/manifest.csv")
