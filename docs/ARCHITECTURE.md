# Overall architecture

**Project:** Impact of Geopolitical Conflicts on Crude Oil Prices, a LAUC Lab project (B.Tech CSE, AI & ML)

**Live website:** <https://wars-and-oil.streamlit.app>

**Code:** <https://github.com/aarchardpillai26/SEM1_DATA_ANALYSIS>

![Overall architecture diagram](architecture.png)

*The same diagram as a scalable vector file: [`architecture.svg`](architecture.svg).*

## In one sentence

The website is a **Python program built with Streamlit**. It reads **CSV files** with **pandas**, works out
statistics and one small **machine-learning model**, draws **Plotly** charts, and shows them on **14 pages**.
**Streamlit Community Cloud** hosts it and redeploys it every time new code is pushed to GitHub.

## The seven layers

Data moves down through seven layers. Each layer only uses the layers above it, so each part can be read,
tested and changed on its own.

| # | Layer | What it does | Where it lives |
|---|---|---|---|
| 1 | **Data sources** | Where the numbers come from: two private research PDFs (Part 1) and five public data providers (Part 2) | Outside the project |
| 2 | **Collect & store** | Turns the sources into plain CSV files that are saved in the repository | `data/` (Part 1, extracted from the PDFs) and `data/raw/` (Part 2, made by `scripts/download_data.py`) |
| 3 | **Load data** | Reads the CSV files into pandas DataFrames and caches them so each file is read only once | `utils/data_loader.py`, `utils/market_data.py`; written text in `content/` |
| 4 | **Analyse** | All the maths: percentage changes, trends, event windows, half-life, t-tests, regressions, the CPI nowcast | `utils/calculations.py`, `event_study.py`, `stats_tests.py`, `price_chain.py`, `country_impact.py`, `india_markets.py`, `year_story.py`, `nowcast.py` |
| 5 | **Visualise** | Turns DataFrames into Plotly charts with one shared look | `utils/charts.py`, `utils/charts_shock.py`, `utils/style.py` |
| 6 | **Pages** | One Python file per page; `app.py` builds the menu | `app.py`, `sections/*.py` |
| 7 | **Deliver** | Puts the website on the internet | GitHub → Streamlit Community Cloud → the user's browser |

### Layer 1: Data sources

| Source | What we take from it | Part |
|---|---|---|
| Two research PDFs (a data-collection slide deck, and the report *Geopolitics, Oil and Markets 2021–2026*) | Annual and monthly Brent prices, WTI, events, military spending, shipping disruption | 1 |
| FRED (US Federal Reserve, publishing EIA data) | Daily Brent, WTI and Henry Hub gas prices; the US CPI index | 2 |
| OECD Data API | Monthly CPI inflation for 8 countries, 10-year bond yields for 6; India's CPI index | 2 |
| Yahoo Finance (through the `yfinance` library) | Futures, gold, silver, stock indices, VIX, currencies, NSE sector indices and Indian company shares | 2 |
| Geopolitical Risk (GPR) index, Caldara & Iacoviello | A monthly count of news articles about wars and tensions | 2 |
| Office of the Economic Adviser, India | India's Wholesale Price Index (WPI): all items, fuel and power, mineral oils | 2 |

The PDFs are private. They are **never committed** (`*.pdf` is in `.gitignore`); only the numbers taken from them
are stored, and every row records the PDF page it came from.

### Layer 2: Collect & store

* **Part 1** data was taken from the PDFs into **10 CSV files** in `data/`. This was done once.
  `data/shock_events.csv`, the list of the 8 conflicts studied in Part 2, also lives here.
* **Part 2** data is downloaded by **`scripts/download_data.py`** into **9 CSV files** in `data/raw/`. The script
  also writes `data/raw/manifest.csv`, which records each series' source, code, first and last date, number of
  observations and download date.
* The website **never downloads anything itself**. It only reads the saved CSV files, so it starts fast and gives
  the same answer every time. To refresh the data, someone runs the script by hand and pushes the new CSV files.

### Layer 3: Load data

* `utils/data_loader.py` has one small function per Part 1 file, for example `annual_prices()` reads
  `brent_annual.csv`.
* `utils/market_data.py` does the same for Part 2, and adds a few joined or converted series, for example
  `daily()` (every daily price in one table) and `brent_in_rupees()` (Brent × rupees per dollar).
* Both use Streamlit's **`@st.cache_data`**, so a file is read from disk once and then kept in memory for every
  visitor.
* `content/` holds hand-written text (year notes, impact notes and the 101-term glossary) as Python lists and
  dictionaries. Pages import it directly.

### Layer 4: Analyse

| Module | Main idea | Example functions |
|---|---|---|
| `calculations.py` | Basic formulas | `percent_change`, `linear_trend`, `compound_annual_growth_rate`, `index_to_base` |
| `event_study.py` | Line every conflict up on "day 0" and measure what happened next | `event_window`, `window_return`, `half_life`, `rolling_volatility` |
| `stats_tests.py` | Is a difference real or luck? | `welch_t_test`, `regression`, `lag_table` |
| `price_chain.py` | How an oil shock travels: Brent → Brent in rupees → wholesale fuel → all wholesale → consumer prices | `shock_chain`, `annual_comparison` |
| `country_impact.py` | One event's effect on every country | `country_table` |
| `india_markets.py` | Brent–dollar–rupee link; Indian sectors and companies vs the Nifty 50 | `rupee_oil_monthly`, `group_returns`, `oil_betas` |
| `year_story.py` | The "in context" story on the Year Explorer page | `rank_text`, `biggest_move` |
| `nowcast.py` | **Machine learning:** a scikit-learn linear regression that predicts next month's Indian CPI inflation, trained on 2004–2018 and tested on 2019 onwards, compared with a "no change" baseline | `build_table`, `fit_and_evaluate` |

These modules only do maths: none of them draws anything or shows anything on screen. That keeps the maths easy
to test in the notebook.

### Layer 5: Visualise

* `charts.py` builds the Part 1 charts and `charts_shock.py` the Part 2 charts. Each function takes a DataFrame
  and returns a Plotly figure.
* `style.py` holds the colours, the page header, the source note at the bottom of each page and number formats
  such as `usd()` and `pct()`, so all 14 pages look the same.

### Layer 6: Pages

`app.py` is the entry point. It only builds the navigation menu with `st.navigation` and runs the chosen page.
Each page is one file in `sections/`:

| Menu group | Pages |
|---|---|
| Overview | Dashboard |
| Part 1 · Research PDFs, 2016–2026 | Price Trends, Year Explorer, Geopolitical Timeline, Economic Impact, Impact on India |
| Part 2 · Conflict shock study, 8 events | Question & Event Set, War & Oil Event Study, Do All Nations Feel It?, Markets Gold & Silver, Inflation Pass-Through, ShockLens & Roadmap |
| Reference | Data & Sources, Glossary |

### Layer 7: Deliver

* The code lives on **GitHub**.
* **Streamlit Community Cloud** installs `requirements.txt` on **Python 3.12**, runs `app.py` and serves it at
  <https://wars-and-oil.streamlit.app>. Every push to the `main` branch redeploys it within a minute or two.
* It can also run on a laptop with `streamlit run app.py`.
* `notebooks/conflict_shock_study.ipynb` runs the whole Part 2 analysis from top to bottom, for example in
  Google Colab, using the same `utils` modules as the website.

## What happens when someone opens a page

```mermaid
sequenceDiagram
    actor U as User
    participant B as Browser
    participant S as Streamlit server (app.py)
    participant P as Page file (sections/)
    participant L as Loaders (utils/)
    participant A as Analysis + charts (utils/)
    U->>B: opens wars-and-oil.streamlit.app/india_impact
    B->>S: request
    S->>P: run sections/india_impact.py
    P->>L: market_data.daily(), data_loader.annual_prices()
    L-->>P: DataFrames (read from CSV once, then from the cache)
    P->>A: india_markets.group_returns(), charts_shock.line_chart()
    A-->>P: numbers and Plotly figures
    P-->>S: st.metric, st.plotly_chart, st.markdown
    S-->>B: the finished page
```

Streamlit reruns the page file from top to bottom whenever the user changes something, such as a slider, a year
button or a search box. The cache stops that from re-reading the CSV files each time.

## Technology used

| Tool | Version | Used for |
|---|---|---|
| Python | 3.12 | The language |
| Streamlit | 1.68 | The website: pages, menu, widgets, caching |
| pandas | 3.1 | Tables of data (DataFrames) |
| NumPy | 2.5 | Number crunching |
| Plotly | 7.2 | Interactive charts |
| SciPy | 1.18 | Statistical tests (t-test, regression) |
| scikit-learn | 1.9 | The machine-learning nowcast |
| yfinance, openpyxl, xlrd | — | Only for `scripts/download_data.py` |

## Design rules

* **Nothing missing is estimated or filled in.** Gaps stay empty and are shown as "No data".
* **Calculated values are labelled as calculated**, and every page ends with its sources.
* **No chart has two y-axes.** Series with different units are indexed to a common base or shown in separate
  panels.
* **Statistics report the sample size and p-value**, and correlation is never presented as proof of cause.
* **Code is kept first-year friendly:** small functions, plain names, and a comment where the maths is not
  obvious.
