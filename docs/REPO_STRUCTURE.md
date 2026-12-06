# Python repository structure

**Repository:** <https://github.com/aarchardpillai26/SEM1_DATA_ANALYSIS>

**Live website:** <https://wars-and-oil.streamlit.app>

This document lists every folder and file in the repository, what each one does, and how they connect. For the
big picture, see [ARCHITECTURE.md](ARCHITECTURE.md).

## Folder tree

```
SEM1_DATA_ANALYSIS/
├── app.py                          Entry point: builds the 14-page menu and runs the chosen page
├── requirements.txt                Python packages, with exact versions
├── README.md                       Overview, how to run, findings, sources, limitations
├── .gitignore                      Keeps .venv, caches and every *.pdf out of Git
├── .streamlit/
│   └── config.toml                 Website theme (colours, font) and settings
│
├── sections/                       ONE FILE PER PAGE (14 pages)
│   ├── home.py                     Dashboard
│   ├── price_graph.py              Part 1 · Price Trends
│   ├── year_explorer.py            Part 1 · Year Explorer
│   ├── timeline.py                 Part 1 · Geopolitical Timeline
│   ├── economic_impact.py          Part 1 · Economic Impact
│   ├── india_impact.py             Part 1 · Impact on India
│   ├── shock_question.py           Part 2 · Question & Event Set
│   ├── shock_event_study.py        Part 2 · War & Oil Event Study
│   ├── shock_nations.py            Part 2 · Do All Nations Feel It?
│   ├── shock_markets.py            Part 2 · Markets, Gold & Silver
│   ├── shock_pass_through.py       Part 2 · Inflation Pass-Through
│   ├── shocklens.py                Part 2 · ShockLens & Roadmap
│   ├── about_data.py               Reference · Data & Sources
│   └── glossary.py                 Reference · Glossary
│
├── utils/                          REUSABLE CODE: loading, maths, charts, styling
│   ├── __init__.py                 Makes utils a Python package (empty)
│   ├── data_loader.py              Load: Part 1 CSV files → DataFrames
│   ├── market_data.py              Load: Part 2 CSV files → DataFrames
│   ├── calculations.py             Maths: % change, trend, CAGR, index to base
│   ├── year_story.py               Maths: the Year Explorer's "in context" story
│   ├── price_chain.py              Maths: Brent → WPI → CPI shock chain
│   ├── event_study.py              Maths: day-0 windows, half-life, volatility
│   ├── stats_tests.py              Statistics: Welch t-test, regression, lags
│   ├── country_impact.py           Maths: country-by-country heatmap table
│   ├── india_markets.py            Maths: rupee link, sector returns, oil betas
│   ├── nowcast.py                  Machine learning: next-month CPI model (scikit-learn)
│   ├── charts.py                   Charts: Part 1 Plotly figures
│   ├── charts_shock.py             Charts: Part 2 Plotly figures
│   └── style.py                    Colours, page header, number formats
│
├── content/                        HAND-WRITTEN TEXT, stored as Python data
│   ├── __init__.py                 Makes content a Python package (empty)
│   ├── year_notes.py               What the PDFs say about each year, 2016-2026
│   ├── impact_notes.py             Who pays, who benefits, India facts
│   └── glossary.py                 101 terms in 7 topics
│
├── data/                           PART 1 DATA (extracted from the research PDFs)
│   ├── brent_annual.csv            ... 10 CSV files, listed below
│   └── raw/                        PART 2 DATA (made by scripts/download_data.py)
│       ├── energy_daily_fred.csv   ... 9 CSV files, listed below
│       └── manifest.csv            Source, date range and download date of every series
│
├── scripts/
│   └── download_data.py            Downloads every Part 2 dataset into data/raw/
│
├── notebooks/
│   └── conflict_shock_study.ipynb  The whole Part 2 analysis, top to bottom (works in Colab)
│
└── docs/                           Project documentation
    ├── ARCHITECTURE.md             Overall architecture
    ├── architecture.svg / .png     The architecture diagram
    └── REPO_STRUCTURE.md           This file
```

**Size:** 14 page files, 14 `utils` modules, 3 `content` modules, 1 script and 1 notebook: about 5,500 lines of
Python in total.

## How the folders depend on each other

```
app.py  ──runs──►  sections/*.py  ──import──►  utils/*.py  ──read──►  data/*.csv, data/raw/*.csv
                         │
                         └──import──►  content/*.py

scripts/download_data.py  ──writes──►  data/raw/*.csv      (run by hand, never by the website)
notebooks/*.ipynb         ──import──►  utils/*.py          (same code as the website)
```

The arrows only go one way: `utils/` never imports a page, and `content/` imports nothing. That is why any
`utils` module can be used in the notebook without starting the website.

## Top-level files

| File | Purpose |
|---|---|
| `app.py` | The file Streamlit runs (`streamlit run app.py`). It sets the page title and icon, lists the 14 pages in 4 menu groups with `st.Page`, and calls `st.navigation(pages).run()`. It contains no analysis. |
| `requirements.txt` | Exact package versions: streamlit 1.68.0, pandas 3.1.2, numpy 2.5.5, plotly 7.2.0, scipy 1.18.1, scikit-learn 1.9.1, plus yfinance, openpyxl and xlrd for the download script. Streamlit Community Cloud installs from this file. |
| `.streamlit/config.toml` | Light theme with primary colour `#257de0`, a minimal toolbar and usage statistics turned off. |
| `.gitignore` | Standard Python ignores, plus `*.pdf` so the private research PDFs can never be committed. |
| `README.md` | What the project is, how to run it, key findings, the page list, data sources, data rules and known limitations. |

## `sections/`: the pages

Every page file runs from top to bottom: it calls `style.page_header(...)`, loads data through `utils`, works out
the numbers, draws charts and ends with `style.source_note(...)`.

| File | Menu name | What it shows | Imports from utils / content |
|---|---|---|---|
| `home.py` | Dashboard | Headline numbers, the annual price chart, key findings from both parts, links to every page | calculations, charts, data_loader, event_study, market_data, price_chain, stats_tests, style, content/year_notes |
| `price_graph.py` | Price Trends | Brent vs India's WPI and CPI, the shock chain, statistics, monthly volatility | calculations, charts, charts_shock, data_loader, market_data, price_chain, stats_tests, style |
| `year_explorer.py` | Year Explorer | Click a year: its story, events, monthly chart and Indian prices | calculations, charts, charts_shock, data_loader, price_chain, style, year_story, content/year_notes |
| `timeline.py` | Geopolitical Timeline | Event timeline, GPR vs Brent since 1987, prices around dated events | calculations, charts, charts_shock, data_loader, market_data, stats_tests, style, year_story |
| `economic_impact.py` | Economic Impact | Military spending, shipping, 2022 vs 2026, who pays and who benefits | calculations, charts, charts_shock, data_loader, event_study, market_data, price_chain, style, content/impact_notes |
| `india_impact.py` | Impact on India | 11 sections: the rupee effect, the Brent–dollar–rupee link, NSE sectors, refiners, defence, oil betas, an import-cost calculator | calculations, charts_shock, country_impact, data_loader, event_study, india_markets, market_data, price_chain, stats_tests, style, year_story, content/impact_notes |
| `shock_question.py` | Question & Event Set | The question, the three layers, the 8 events, nominal vs real oil | charts_shock, event_study, market_data, style |
| `shock_event_study.py` | War & Oil Event Study | Event overlay, half-life, supply-cut vs risk-only t-test, rolling volatility | charts_shock, event_study, market_data, stats_tests, style |
| `shock_nations.py` | Do All Nations Feel It? | Country heatmap, importers vs exporters, continents, subsidies | charts_shock, country_impact, event_study, market_data, stats_tests, style |
| `shock_markets.py` | Markets, Gold & Silver | Asset moves, gold as a haven, silver's beta to gold, Indian stocks | charts_shock, event_study, market_data, stats_tests, style |
| `shock_pass_through.py` | Inflation Pass-Through | Lagged regressions by country, the CPI nowcast model | charts, charts_shock, market_data, nowcast, stats_tests, style |
| `shocklens.py` | ShockLens & Roadmap | Startup idea, roadmap, existing apps, team split | style |
| `about_data.py` | Data & Sources | Sources, gaps, consistency checks, download manifest, CSV downloads | data_loader, market_data, style |
| `glossary.py` | Glossary | Searchable glossary, filter by topic, the 8 events | market_data, style, content/glossary |

## `utils/`: reusable code

| Module | Group | Main functions | Uses |
|---|---|---|---|
| `data_loader.py` | Load | `load_csv`, `annual_prices`, `monthly_prices`, `wti_monthly`, `benchmarks_2019`, `daily_stats_2020`, `military_spending`, `country_military`, `supply_shipping`, `events`, `final_years_only` | — |
| `market_data.py` | Load | `events`, `daily`, `series`, `monthly_table`, `cpi_inflation`, `bond_yields`, `us_cpi_index`, `gpr`, `manifest`, `currency_value_vs_usd`, `brent_monthly_average`, `india_cpi_index`, `india_wpi`, `brent_in_rupees` | — |
| `calculations.py` | Maths | `percent_change`, `add_year_on_year_change`, `monthly_summary`, `add_month_on_month_change`, `linear_trend`, `compound_annual_growth_rate`, `index_to_base`, `extra_import_cost` | — |
| `year_story.py` | Maths | `rank_text`, `monthly_brent`, `full_month_average`, `biggest_move`, `events_for_chart`, `same_months_change`, `india_year`, `eia_monthly_table`, `pdf_vs_eia_difference` | data_loader, market_data, price_chain |
| `price_chain.py` | Maths | `monthly_levels`, `annual_comparison`, `monthly_comparison`, `relationships`, `shock_chain`, `wpi_last_month` | market_data, stats_tests |
| `event_study.py` | Maths | `day_zero_position`, `event_window`, `has_data_at`, `window_return`, `log_returns`, `rolling_volatility`, `half_life`, `before_after_abs_returns` | — |
| `stats_tests.py` | Statistics | `welch_t_test`, `regression`, `lag_table`, `significance_label` | — |
| `country_impact.py` | Maths | `monthly_change`, `country_table`, `cell_text` | event_study, market_data |
| `india_markets.py` | Maths | `event_returns`, `group_returns`, `excess`, `weekly_change`, `oil_betas`, `rupee_oil_monthly`, `split_rupee_effect` | event_study, market_data, stats_tests |
| `nowcast.py` | Machine learning | `build_table` (6 features: this month's inflation, the Brent change this month and the 2 before, the rupee change, the GPR index), `fit_and_evaluate` (linear regression trained on 2004–2018, tested on 2019 onwards, compared with a "no change" baseline using MAE and RMSE) | market_data |
| `charts.py` | Charts | `annual_price_bars`, `annual_price_line`, `change_bars`, `monthly_price_chart`, `timeline_chart`, `military_bars`, `indexed_comparison`, `horizontal_bars`, `annual_index_lines`, `chain_bars` | style |
| `charts_shock.py` | Charts | `event_overlay`, `rolling_vol_chart`, `diverging_heatmap`, `signed_bars`, `beta_bars`, `lag_scatter`, `line_chart`, `add_event_markers`, `value_heatmap`, `stacked_panels` | charts, style |
| `style.py` | Styling | `apply_page_style`, `page_header`, `source_note`, `usd`, `pct`, `as_text`, `table_height` | — |

## `content/`: written text

| File | Holds | Used by |
|---|---|---|
| `year_notes.py` | `YEAR_NOTES`: a title, events and notes for each year 2016–2026, written from the PDFs | Dashboard, Year Explorer |
| `impact_notes.py` | `WHO_PAYS`, `WHO_BENEFITS`, `BRENT_INFLUENCES`, `INDIA_FACTS`, `INDIA_EFFECTS` | Economic Impact, Impact on India |
| `glossary.py` | `GLOSSARY` (101 terms) and `CATEGORIES` (7 topics) | Glossary |

## `data/`: the datasets

All files are CSV with a header row. Empty cells mean "no data"; nothing is estimated.

**Part 1, extracted from the research PDFs (`data/`).** Each file has a `source_page` (or `source`) column.

| File | Rows | Columns (main) | Loaded by |
|---|---|---|---|
| `brent_annual.csv` | 11 | year, brent_usd_per_barrel, status (final / provisional) | `data_loader.annual_prices()` |
| `brent_monthly.csv` | 60 | year, month, brent_usd_per_barrel (2016–2020) | `data_loader.monthly_prices()` |
| `wti_monthly.csv` | 12 | year, month, wti_usd_per_barrel | `data_loader.wti_monthly()` |
| `benchmarks_2019.csv` | 4 | benchmark, year, average_usd_per_barrel | `data_loader.benchmarks_2019()` |
| `daily_stats_2020.csv` | 6 | statistic, value, unit | `data_loader.daily_stats_2020()` |
| `military_expenditure.csv` | 6 | year, global_usd_billion, real_growth_pct, share_of_world_gdp_pct | `data_loader.military_spending()` |
| `country_military.csv` | 4 | country, year, usd_billion | `data_loader.country_military()` |
| `supply_shipping.csv` | 8 | measure, period, value, unit | `data_loader.supply_shipping()` |
| `events.csv` | 28 | year, month, event, category, stated_impact | `data_loader.events()` |
| `shock_events.csv` | 8 | event_id, name, date, region, type (supply cut / risk only), type_reason | `market_data.events()` |

**Part 2, downloaded (`data/raw/`).** Every file has a `date` column; the other columns are series.

| File | Rows | What it holds | Source |
|---|---|---|---|
| `energy_daily_fred.csv` | 10,674 | Daily Brent, WTI and Henry Hub prices | FRED (EIA) |
| `market_daily.csv` | 10,935 | Futures, gold, silver, stock indices, VIX, currencies, Indian shares | Yahoo Finance |
| `india_sectors_daily.csv` | 7,938 | NSE sector indices and company groups (refiners, defence ...) | Yahoo Finance |
| `cpi_inflation_monthly.csv` | 454 | CPI inflation, 8 countries | OECD |
| `bond_yield_monthly.csv` | 455 | 10-year bond yields, 6 countries | OECD |
| `india_cpi_index_monthly.csv` | 454 | India CPI index (2015 = 100) | OECD |
| `us_cpi_monthly.csv` | 958 | US CPI index | FRED |
| `india_wpi_monthly.csv` | 175 | India WPI: all items, fuel & power, mineral oils (two base years) | Office of the Economic Adviser |
| `gpr_monthly.csv` | 503 | Geopolitical Risk index | Caldara & Iacoviello |
| `manifest.csv` | 86 | One row per downloaded series: source, code, first and last date, count, download date | Written by the script |

## `scripts/download_data.py`

Run it by hand to refresh Part 2: `python scripts/download_data.py`, or `python scripts/download_data.py sectors`
for the NSE sector file only. It has one function per source (`download_fred`, `download_oecd`,
`download_yahoo`, `download_india_sectors`, `download_gpr`, `download_india_prices`), retries failed requests
(`fetch_with_retry`) and finishes with `save_manifest`. The website never calls it.

## `notebooks/conflict_shock_study.ipynb`

27 cells that run the whole Part 2 study in order, importing the same `utils` modules as the website
(`market_data`, `event_study`, `stats_tests`, `country_impact`, `nowcast`, `charts_shock`). In Google Colab the
first cell downloads the repository and installs the packages.

## Naming and coding conventions

* **One page = one file** in `sections/`, named after the page in `snake_case`. Part 2 pages start with `shock_`.
* **Short import aliases** are used the same way everywhere: `md` = market_data, `es` = event_study,
  `stt` = stats_tests, `pc` = price_chain, `ci` = country_impact, `im` = india_markets, `ys` = year_story,
  `calc` = calculations.
* **Loaders return DataFrames; maths functions return numbers or DataFrames; chart functions return Plotly
  figures.** Only page files call `st.*` to show things (apart from caching and the shared page styling in
  `style.py`).
* **Every module starts with a docstring** saying what it is for, and functions have plain-English docstrings.
* **No secrets, no PDFs, no virtual environment** in Git.

## How to run it

```powershell
git clone https://github.com/aarchardpillai26/SEM1_DATA_ANALYSIS.git
cd SEM1_DATA_ANALYSIS
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The site opens at <http://localhost:8501>. All the data is already in `data/`, so no internet connection is needed.

## How to add a new page

1. Create `sections/my_page.py`. Start with `style.page_header(...)` and end with `style.source_note(...)`.
2. Put any new maths in a `utils/` module and any new chart in `charts.py` or `charts_shock.py`, not in the page.
3. Add one line to the right group in `app.py`:
   `st.Page("sections/my_page.py", title="My Page", icon=":material/insights:")`.
4. Run it locally, then push to `main`. The live website updates by itself.
