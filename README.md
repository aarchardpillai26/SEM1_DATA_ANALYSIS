# Impact of Geopolitical Conflicts on Crude Oil Prices
### A Statistical and Mathematical Analysis: LAUC Lab project (B.Tech CSE, AI & ML)

An interactive website, built with **Streamlit, Pandas, NumPy and Plotly**, in two parts:

* **Part 1 · Research PDFs, 2016–2026:** Brent prices, events, military spending and shipping figures extracted
  from two research PDFs.
* **Part 2 · Conflict shock study (Project 4.1, *"Geopolitics, oil & markets: what a war costs, and who pays"*):**
  an event study of 8 conflicts from 1990 to 2026 using downloaded daily and monthly market data, statistical
  tests, a pass-through regression and a small machine-learning nowcast. It ends with the **ShockLens** startup
  roadmap.

## Run it on your computer

```powershell
git clone https://github.com/aarchardpillai26/SEM1_DATA_ANALYSIS.git
cd SEM1_DATA_ANALYSIS
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The site opens at <http://localhost:8501>. All the data is already in `data/`, so no internet connection is
needed to run it.

**Notebook:** [`notebooks/conflict_shock_study.ipynb`](notebooks/conflict_shock_study.ipynb) runs the whole
Part 2 analysis from top to bottom. To use Google Colab, choose *File → Open notebook → GitHub*, paste this
repo's URL, then *Runtime → Run all*. The first cell downloads the project and installs the packages.

**Refresh the data (optional):** `python scripts/download_data.py` downloads every Part 2 series again into
`data/raw/` and records the date range of each one in `data/raw/manifest.csv`.

## The core question (Part 2)

> When a war or conflict breaks out, how much do oil prices jump, how long does it last, and does it hit every
> country's economy and markets the same way?

| Layer | What is measured |
|---|---|
| 1. Price shock | Brent, WTI, Henry Hub and TTF gas around each event: jump size, half-life, volatility |
| 2. Spill-over | Gold, silver, stock indices, VIX, currencies, Indian oil-sensitive stocks |
| 3. Real economy | CPI inflation and bond yields by country; pass-through lags; next-month India CPI nowcast |

**The 8 events** (in [`data/shock_events.csv`](data/shock_events.csv)): Gulf War 1990, Iraq War 2003, Libya 2011,
Crimea 2014, Abqaiq attack 2019, Russia–Ukraine 2022, Red Sea attacks 2023–24 and the Strait of Hormuz crisis
2026. Each is labelled **supply cut** (oil physically lost) or **risk only** (fear without lasting supply loss).

## Key findings (Part 2)

| Finding | Result | How sure? |
|---|---|---|
| Supply cuts last, risk-only spikes fade | Median half-life of the Brent jump: **39 trading days** (supply cut) vs **1.5** (risk only). Mean day 0 → +60 change **+17.7%** vs **+1.7%** | Welch t-test p = 0.13: only 4 events per group, so this is descriptive |
| Markets get more volatile after most supply cuts | Mean absolute daily Brent return over the next 60 days rose by 75% to 190% after 1990, 2011, 2022 and 2026; it fell after Abqaiq 2019 | p < 0.01 for each of those four events |
| Importers pay, exporters gain? | Importer currencies **−0.44%** vs exporters **+0.57%** against the dollar, day 0 → +20 | p = 0.20: not statistically clear |
| Gold is a short-term haven | Gold rose in **5 of 7** events over day 0 → +5, but only **3 of 7** over day 0 → +60 | Small sample |
| Pass-through takes time | India's inflation responds most to oil **2 months** later (slope 0.012); the USA's response is fastest (lag 0) | Significant but low R²: oil alone explains little of monthly inflation |
| One real model | The India CPI nowcast (MAE 0.587 points) does **not** beat the "no change" baseline (MAE 0.555) | Reported honestly: inflation moves slowly, so the baseline is hard to beat |

As a check, the downloaded Brent prices match the US Congressional Research Service figures for the 2026 event
exactly ($71.32 on 27 Feb 2026, $77.24 on 2 Mar 2026).

## Pages

| Page | What it shows |
|---|---|
| **Overview** | |
| Dashboard | Headline numbers, the year-wise price chart labelled with each extreme year's main issue, calculated findings from both parts, links to both parts |
| **Part 1 · Research PDFs** | |
| Price Trends | Brent vs India's WPI and CPI (indexed, any base year) with a computed "what the chart says"; how an oil shock travels from Brent to wholesale and consumer prices; descriptive statistics, year-on-year changes, monthly volatility (2016–2020) |
| Year Explorer | Click a year: a calculated "in context" story (rank, high/low, biggest monthly move and its event, what happened to Indian prices), events, a monthly chart for every year (PDFs for 2016–2020, EIA after), and how India's prices followed |
| Geopolitical Timeline | Filterable event timeline, year-by-year issue vs price with a calculated summary, geopolitical risk (GPR) vs Brent since 1987 as small multiples with the biggest risk jumps, prices around dated events |
| Economic Impact | Military spending with a calculated story, oil vs military (indexed), Red Sea shipping and what oil actually did, 2022 vs 2026 from lost barrels to Indian prices, who pays with a winners-and-losers chart |
| Impact on India | India's oil story in four calculated numbers, Brent in dollars vs rupees indexed to 2016 (the rupee effect), the rupee, India CPI and bond yield, how Brent, the dollar and the rupee are linked (normal months vs war shocks), India after each conflict, NSE sector indices vs the Nifty 50, refiners (Reliance vs government oil marketers vs standalone refiners), a defence basket, weekly oil betas, IT and the rupee, the report's effects, an import-cost calculator |
| **Part 2 · Conflict shock study** | |
| Question & Event Set | Core question, the three layers, event table, data coverage, nominal vs inflation-adjusted Brent |
| War & Oil Event Study | Event overlay (day 0 = 100) with average paths by event type, return table, half-life, supply-cut vs risk-only t-test, rolling volatility; calculated summaries of each section |
| Do All Nations Feel It? | Country heatmap, importer vs exporter currencies, continents, TTF gas vs Brent, India vs USA CPI and wholesale vs consumer prices (subsidies); calculated checks of the deck's hypotheses |
| Markets, Gold & Silver | Asset moves after each event, gold as a haven, silver's beta to gold, Indian stock winners and losers; calculated summaries |
| Inflation Pass-Through | Lagged scatter India vs USA, R² by lag for every country, the CPI nowcast model; calculated summaries of slopes, lags and model coefficients |
| ShockLens & Roadmap | Startup angle, three-stage roadmap, existing apps and the gap, data plan status, team split |
| **Reference** | |
| Data & Sources | Source PDFs, coverage gaps, issues found, consistency checks, Part 2 download manifest, CSV downloads |
| Glossary | Every indicator and key word (101 terms in 7 topics, plus the 8 events), searchable, with how this project calculates each one and the pages that use it |

## Folder structure

```
├── app.py                    # entry point: sets up navigation only
├── sections/                 # one file per page
├── utils/
│   ├── data_loader.py        # Part 1 CSV files
│   ├── calculations.py       # Part 1 formulas (percent change, CV, trend, CAGR, ...)
│   ├── charts.py             # Part 1 Plotly charts
│   ├── market_data.py        # Part 2 downloaded data
│   ├── event_study.py        # day-0 alignment, window returns, half-life, volatility
│   ├── stats_tests.py        # Welch t-test, regression, lagged regression
│   ├── country_impact.py     # the country heatmap table
│   ├── nowcast.py            # the scikit-learn CPI nowcast
│   ├── charts_shock.py       # Part 2 Plotly charts
│   └── style.py              # colours and number formatting
├── content/                  # written notes taken from the PDFs
├── data/                     # Part 1 extracted datasets + shock_events.csv
│   └── raw/                  # Part 2 downloaded datasets + manifest.csv
├── notebooks/                # the Colab notebook
├── scripts/download_data.py  # re-downloads data/raw/
└── requirements.txt
```

## Data sources

**Part 1** comes from two research PDFs (not included in this repository): a data-collection slide deck and the
report *Geopolitics, Oil and Markets 2021–2026* (which cites EIA, SIPRI, IEA and the World Bank). Each CSV row
records its PDF page.

**Part 2** is downloaded by `scripts/download_data.py`:

| Source | Series |
|---|---|
| [FRED](https://fred.stlouisfed.org/) (EIA data) | Daily Brent (DCOILBRENTEU), WTI (DCOILWTICO), Henry Hub gas (DHHNGSP); US CPI index (CPIAUCSL) |
| [OECD Data API](https://data-explorer.oecd.org/) | Monthly CPI inflation and 10-year government bond yields by country |
| Yahoo Finance via `yfinance` | Futures, gold, silver, stock indices, VIX, India VIX, currencies, NSE stocks, 13 NSE sector indices (from 2011), refiner, gas, defence, shipping and oil-user companies (`python scripts/download_data.py sectors`) |
| [Geopolitical Risk index](https://www.matteoiacoviello.com/gpr.htm) (Caldara & Iacoviello) | Monthly GPR index |
| [Office of the Economic Adviser](https://eaindustry.nic.in/) | India Wholesale Price Index (WPI): all commodities, fuel & power, mineral oils; base 2011-12 and base 2022-23 |
| [OECD Data API](https://data-explorer.oecd.org/) | India CPI index level (2015 = 100) |

Event dates come from standard references; the 2026 date is from the US Congressional Research Service.

## Data rules

* **Nothing missing is estimated or filled in.** Missing values are left empty in the CSVs and shown as "—" or
  "No data" on the website.
* **Calculated values are labelled as calculated.** Downloaded values are kept exactly as downloaded.
* **Part 1: 2026 is provisional** (1 January to 13 November only) and is excluded from averages, trend lines and
  correlations.
* Statistical results report p-values and sample sizes; correlation is not presented as causation.
* This is an educational project, **not investment advice**.

## Known limitations

* **Part 1:** monthly prices exist only for 2016–2020; military spending only for 2021–2025; the PDFs contain no
  India-specific figures, so the Impact on India page uses the Part 2 downloads (rupee, Brent in rupees, CPI,
  Nifty, India VIX, bond yield, NSE stocks). India's import volume is in no dataset, so its calculator volume stays
  hypothetical. Two errors in the PDFs are flagged on the
  Data & Sources page.
* **Part 2:** only 8 events, so group comparisons have little statistical power. Saudi Arabia's Tadawul index is
  not available from Yahoo Finance. Yahoo history starts late for many series (Nifty 2007, TTF 2017), so older events
  have fewer assets. OECD has no bond yields for Turkey or Saudi Arabia, and Japan's CPI ends in June 2021.
* **Not yet used** from the project plan: World Bank Pink Sheet, FAO Food Price Index, World Bank GDP, RBI
  reference rate, PPAC Indian basket, IMF PortWatch and ACLED/UCDP.

## Data credits

Downloaded series remain the property of their publishers (FRED/EIA, OECD, Yahoo Finance, Caldara & Iacoviello)
and are included for educational, non-commercial use, with their sources credited above.
