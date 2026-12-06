"""
Glossary: every indicator and key word used on the site, in plain language.

Each entry has:
  term      the word as it appears on the pages
  category  one of CATEGORIES (used to group and filter the glossary)
  meaning   what the word means in general
  here      how this project uses or calculates it (optional)
  pages     the page titles where it appears (optional)
  also      other names or abbreviations people search for (optional)

The 8 conflict events are not listed here: the Glossary page builds that list straight from
data/shock_events.csv, so the dates and types are never typed twice.
"""

CATEGORIES = [
    "Oil and energy",
    "Prices and inflation",
    "Currencies",
    "Stock markets and sectors",
    "Geopolitics and events",
    "Statistics and methods",
    "Data sources and documents",
]

# Page titles, as they appear in the sidebar.
DASH, TRENDS, YEARS, TIMELINE, ECON, INDIA = ("Dashboard", "Price Trends", "Year Explorer", "Geopolitical Timeline",
                                              "Economic Impact", "Impact on India")
QUESTION, EVENTS, NATIONS, MARKETS, PASS, LENS, DATA = ("Question & Event Set", "War & Oil Event Study",
                                                        "Do All Nations Feel It?", "Markets, Gold & Silver",
                                                        "Inflation Pass-Through", "ShockLens & Roadmap", "Data & Sources")

GLOSSARY = [
    # ---- Oil and energy -----------------------------------------------------------------------
    dict(term="Crude oil", category="Oil and energy",
         meaning="Oil as it comes out of the ground, before it is refined into petrol, diesel, jet fuel and other "
                 "products.",
         pages=[DASH, TRENDS]),
    dict(term="Barrel (bbl)", category="Oil and energy", also="bbl, mb/d, million barrels per day",
         meaning="The standard unit for oil: 1 barrel = 159 litres. Oil prices are quoted in US dollars per barrel. "
                 "'mb/d' means million barrels per day, a measure of supply or demand.",
         pages=[DASH, TRENDS, INDIA]),
    dict(term="Brent", category="Oil and energy", also="Brent crude",
         meaning="The main world benchmark price for crude oil, originally from North Sea oil fields. Most oil traded "
                 "internationally, including much of what India buys, is priced relative to Brent.",
         here="Annual and 2016-2020 monthly averages come from the research PDFs. Daily prices since 1987 are the EIA "
              "spot price (via FRED).",
         pages=[DASH, TRENDS, YEARS, TIMELINE, EVENTS, INDIA]),
    dict(term="WTI (West Texas Intermediate)", category="Oil and energy", also="WTI",
         meaning="The US benchmark crude oil price, traded in Cushing, Oklahoma. It usually trades a few dollars "
                 "below Brent.",
         here="Monthly WTI for 2016 comes from the PDFs; daily WTI from EIA via FRED.",
         pages=[YEARS, EVENTS]),
    dict(term="Dubai crude", category="Oil and energy", also="Dubai",
         meaning="A benchmark for Middle East crude sold to Asia.",
         here="Appears only in the 2019 benchmark comparison from the PDFs.",
         pages=[YEARS, DATA]),
    dict(term="Benchmark", category="Oil and energy",
         meaning="A reference price (or index) that other prices are compared with or set from. Brent and WTI are "
                 "oil benchmarks; the Nifty 50 is the benchmark for Indian shares.",
         pages=[YEARS, INDIA]),
    dict(term="Brent - WTI spread", category="Oil and energy", also="spread",
         meaning="The difference between the Brent and WTI prices on the same date, in dollars per barrel.",
         here="Calculated for 2016, the only year with monthly WTI in the PDFs.",
         pages=[YEARS]),
    dict(term="Spot price", category="Oil and energy", also="spot",
         meaning="The price for oil delivered now (or within days), as opposed to a futures price for delivery "
                 "later.",
         here="The EIA Brent, WTI and Henry Hub series are spot prices.",
         pages=[EVENTS, DATA]),
    dict(term="Futures", category="Oil and energy", also="futures contract",
         meaning="A contract to buy or sell something (oil, gas, gold) at an agreed price on a future date. Futures "
                 "prices are traded every day and are a common source of daily prices.",
         here="Gold, silver and TTF gas prices are futures prices from Yahoo Finance.",
         pages=[MARKETS, DATA]),
    dict(term="Henry Hub", category="Oil and energy", also="US natural gas",
         meaning="The US benchmark price for natural gas, in dollars per million British thermal units.",
         pages=[EVENTS, NATIONS, MARKETS]),
    dict(term="TTF gas", category="Oil and energy", also="Title Transfer Facility, European gas",
         meaning="The main European natural gas price (traded in the Netherlands), in euros per megawatt-hour.",
         here="Yahoo Finance futures, which start in October 2017.",
         pages=[EVENTS, NATIONS, MARKETS]),
    dict(term="OPEC+", category="Oil and energy", also="OPEC",
         meaning="The Organization of the Petroleum Exporting Countries plus allies such as Russia. Its decisions on "
                 "how much oil to produce move prices, separately from wars.",
         pages=[QUESTION, TIMELINE]),
    dict(term="Refiner", category="Oil and energy", also="refinery, refining",
         meaning="A company that turns crude oil into fuels such as petrol, diesel and jet fuel.",
         here="Reliance (private) and MRPL and Chennai Petroleum (government standalone refiners) are grouped as "
              "refiners on the India page.",
         pages=[INDIA]),
    dict(term="Upstream producer", category="Oil and energy", also="producer, exploration and production",
         meaning="A company that finds and pumps crude oil and gas. It earns more when the oil price is high.",
         here="ONGC and Oil India.",
         pages=[INDIA]),

    # ---- Prices and inflation -----------------------------------------------------------------
    dict(term="Inflation", category="Prices and inflation",
         meaning="The rate at which prices in general rise. Usually given as the % change in a price index compared "
                 "with the same month a year earlier.",
         pages=[INDIA, PASS, NATIONS]),
    dict(term="CPI (Consumer Price Index)", category="Prices and inflation", also="CPI, consumer prices",
         meaning="An index of the prices households pay for a fixed basket of goods and services (food, fuel, rent, "
                 "transport and more).",
         here="OECD data: CPI inflation for 8 countries and India's CPI level (2015 = 100).",
         pages=[TRENDS, YEARS, INDIA, NATIONS, PASS]),
    dict(term="CPI inflation", category="Prices and inflation",
         meaning="The % change in the CPI compared with the same month one year earlier.",
         here="Changes in CPI inflation are given in percentage points (pts).",
         pages=[INDIA, NATIONS, PASS]),
    dict(term="WPI (Wholesale Price Index)", category="Prices and inflation", also="WPI, wholesale prices",
         meaning="India's index of prices at the wholesale level (what businesses pay), published monthly by the "
                 "Office of the Economic Adviser.",
         here="Base 2011-12 (April 2012 to April 2026) and base 2022-23 (from April 2023). The two bases are never "
              "joined, because no official linking factor could be downloaded.",
         pages=[TRENDS, YEARS, ECON, NATIONS, INDIA]),
    dict(term="WPI fuel & power", category="Prices and inflation",
         meaning="The part of the WPI that covers fuels and electricity: coal, mineral oils and electricity.",
         pages=[NATIONS, ECON]),
    dict(term="WPI mineral oils", category="Prices and inflation",
         meaning="The part of the WPI for petroleum products such as petrol, diesel, LPG and kerosene. It is the "
                 "closest wholesale measure of fuel prices.",
         pages=[TRENDS, YEARS, INDIA]),
    dict(term="Price chain", category="Prices and inflation", also="shock chain",
         meaning="The steps by which an oil price change reaches households: Brent in dollars → Brent in rupees → "
                 "wholesale fuel (WPI mineral oils) → all wholesale prices (WPI) → consumer prices (CPI).",
         here="Shown on Price Trends (section 2), Economic Impact, Year Explorer and the Dashboard.",
         pages=[DASH, TRENDS, ECON, YEARS]),
    dict(term="Pass-through", category="Prices and inflation",
         meaning="How much of a change in one price (here, oil) shows up in another (here, inflation), and how "
                 "quickly.",
         here="Measured with lagged regressions: the slope says how many points inflation changes for each 1% "
              "change in oil, k months earlier.",
         pages=[PASS, INDIA, DASH]),
    dict(term="Subsidy", category="Prices and inflation", also="fuel subsidy, administered prices",
         meaning="Money or policy that keeps a price below its market level, e.g. a government keeping fuel prices "
                 "steady while crude rises.",
         here="Tested indirectly: if wholesale fuel rises much more than consumer prices, something is cushioning "
              "households. Fuel margins and taxes are not measured.",
         pages=[NATIONS, INDIA]),
    dict(term="Nominal vs real", category="Prices and inflation", also="nominal, real, inflation-adjusted",
         meaning="A nominal price is the price in the money of the day. A real price is adjusted for inflation, so "
                 "prices from different years can be compared fairly.",
         here="Real Brent = nominal Brent × (latest US CPI ÷ US CPI in that month). Military spending growth from "
              "the PDFs is nominal; SIPRI's quoted growth is real.",
         pages=[QUESTION, ECON, DATA]),
    dict(term="Base year / base period", category="Prices and inflation", also="base year, base = 100",
         meaning="The period an index is set to 100. Every other value is read relative to it: 120 means 20% "
                 "higher than the base.",
         here="Price Trends lets you choose the base year; most other charts use the 2016 average.",
         pages=[TRENDS, INDIA]),
    dict(term="Indexing (index = 100)", category="Prices and inflation", also="indexed, rebased",
         meaning="Dividing a series by its value in a base period and multiplying by 100, so series with different "
                 "units (dollars, rupees, index points) can share one chart.",
         here="Used instead of charts with two y-axes, which can mislead.",
         pages=[TRENDS, YEARS, EVENTS, INDIA]),
    dict(term="Annual average", category="Prices and inflation", also="yearly average",
         meaning="The average of all the prices in a calendar year.",
         here="The PDFs' annual Brent averages are used on Part 1 pages. Averages calculated from EIA daily prices "
              "can differ from them slightly.",
         pages=[DASH, TRENDS, YEARS, INDIA]),
    dict(term="Full-month average", category="Prices and inflation",
         meaning="A monthly average that only counts months with enough trading days.",
         here="A month with fewer than 10 trading days (for example the current, unfinished month) is left out.",
         pages=[YEARS, INDIA]),
    dict(term="Provisional", category="Prices and inflation", also="2026 provisional",
         meaning="A figure that is not final yet and may be revised.",
         here="The 2026 annual Brent figure covers only part of the year (to 13 November), so it is shown with an "
              "outlined bar and not ranked against full years.",
         pages=[DASH, TRENDS, YEARS]),
    dict(term="Year-on-year (YoY)", category="Prices and inflation", also="YoY, on a year earlier",
         meaning="Change compared with the same period one year earlier.",
         here="For an unfinished year, only the same months of both years are compared.",
         pages=[TRENDS, YEARS, INDIA]),
    dict(term="Month-on-month (MoM)", category="Prices and inflation", also="MoM",
         meaning="Change compared with the previous month.",
         pages=[YEARS, PASS]),
    dict(term="Percent vs percentage point", category="Prices and inflation", also="pts, percentage points, pp",
         meaning="Inflation going from 4% to 5% is a rise of 1 percentage point (pt), but a 25% increase in the "
                 "rate. Rates such as inflation and bond yields change in points; prices change in percent.",
         pages=[INDIA, NATIONS, PASS]),
    dict(term="Import bill", category="Prices and inflation", also="import cost",
         meaning="What a country pays for its imports, e.g. barrels imported × price per barrel.",
         here="The India calculator uses the report's example volume, not India's actual imports, which are not in "
              "this project's data.",
         pages=[INDIA]),

    # ---- Currencies ---------------------------------------------------------------------------
    dict(term="Exchange rate", category="Currencies",
         meaning="The price of one currency in another, e.g. how many rupees buy one US dollar.",
         pages=[INDIA, NATIONS]),
    dict(term="USD/INR (rupees per US dollar)", category="Currencies", also="USD/INR, INR, rupee",
         meaning="How many Indian rupees one US dollar buys. When it goes up, the rupee is weaker.",
         here="Yahoo Finance daily rates, from December 2003.",
         pages=[INDIA, NATIONS, MARKETS]),
    dict(term="Weaker / stronger currency", category="Currencies", also="depreciation, appreciation",
         meaning="A weaker (depreciating) currency buys fewer dollars, so imports priced in dollars, such as oil, "
                 "cost more in local money.",
         here="On the country pages, a positive currency change means the currency got stronger against the "
              "dollar.",
         pages=[INDIA, NATIONS]),
    dict(term="Brent in rupees", category="Currencies", also="₹ per barrel",
         meaning="The oil price an Indian buyer faces: Brent in dollars × rupees per dollar.",
         here="Calculated for each day both prices exist; nothing is filled in.",
         pages=[TRENDS, YEARS, INDIA, DASH]),
    dict(term="Rupee effect", category="Currencies", also="share of the change from the rupee",
         meaning="The part of a change in the rupee oil price that comes from the exchange rate rather than from oil "
                 "itself.",
         here="(1 + rupee change) × (1 + oil change) = 1 + change in rupees. The share uses logarithms, which add "
              "up.",
         pages=[INDIA]),
    dict(term="Oil importer / exporter", category="Currencies", also="importer, exporter",
         meaning="An importer buys more oil than it sells (India, Japan, Germany, Turkey); an exporter sells more "
                 "(Saudi Arabia, Norway, Canada, USA in the deck's grouping).",
         pages=[NATIONS]),

    # ---- Stock markets and sectors ------------------------------------------------------------
    dict(term="Stock index", category="Stock markets and sectors", also="index",
         meaning="A number that tracks the share prices of a group of companies, such as a country's largest firms "
                 "or one sector.",
         pages=[NATIONS, MARKETS, INDIA]),
    dict(term="Nifty 50", category="Stock markets and sectors", also="Nifty",
         meaning="The index of 50 large companies on India's National Stock Exchange (NSE). Used as 'the Indian "
                 "market'.",
         pages=[INDIA, MARKETS, NATIONS]),
    dict(term="NSE sector indices", category="Stock markets and sectors",
         also="Nifty Energy, Nifty IT, Nifty Bank, Nifty Auto, Nifty FMCG, Nifty Pharma, Nifty Metal, Nifty Realty, "
              "Nifty Infra, Nifty Consumption, Nifty Financial Services, Nifty PSU Bank",
         meaning="NSE indices for one industry each, such as Nifty Energy (oil, gas and power companies), Nifty IT "
                 "(software services), Nifty Bank, Nifty Auto (carmakers), Nifty FMCG (everyday consumer goods), "
                 "Nifty Pharma, Nifty Metal and Nifty Realty (property).",
         here="13 sector indices from Yahoo Finance, most starting in 2011.",
         pages=[INDIA]),
    dict(term="PSE / PSU", category="Stock markets and sectors", also="public sector, government-owned, Nifty PSE",
         meaning="Public Sector Enterprise / Public Sector Undertaking: a company mainly owned by the Indian "
                 "government. Nifty PSE and Nifty PSU Bank track them.",
         pages=[INDIA]),
    dict(term="Oil marketing companies (OMCs)", category="Stock markets and sectors",
         also="OMC, government oil marketers, IOC, BPCL, HPCL",
         meaning="Companies that refine crude and sell petrol and diesel through their own petrol pumps. India's "
                 "three big ones, IOC, BPCL and HPCL, are government-owned.",
         here="Grouped as 'Government oil marketers' on the India page.",
         pages=[INDIA, MARKETS]),
    dict(term="Standalone refiner", category="Stock markets and sectors", also="MRPL, Chennai Petroleum",
         meaning="A refiner with few or no petrol pumps of its own, so it earns mainly from refining.",
         here="MRPL and Chennai Petroleum, grouped as 'Government standalone refiners'.",
         pages=[INDIA]),
    dict(term="Basket (equal-weight)", category="Stock markets and sectors", also="defence basket, company group",
         meaning="A group of shares averaged together, each counting the same regardless of company size.",
         here="Made by this project for company groups (defence, refiners, airlines …) because NSE's defence and oil "
              "& gas indices are not available from the data source. Only companies with data on a date are "
              "averaged.",
         pages=[INDIA]),
    dict(term="Return", category="Stock markets and sectors", also="% change",
         meaning="The % change in a price between two dates.",
         here="Usually from day 0 to day +20 trading days after an event. Share prices are not adjusted for "
              "dividends.",
         pages=[EVENTS, MARKETS, NATIONS, INDIA]),
    dict(term="Excess return (vs Nifty 50)", category="Stock markets and sectors", also="relative return, vs Nifty",
         meaning="A sector's return minus the market's return over the same days, in percentage points. Positive = "
                 "did better than the market.",
         here="Used to ask whether a sector gained because of the event or just moved with the whole market.",
         pages=[INDIA]),
    dict(term="VIX", category="Stock markets and sectors", also="fear gauge",
         meaning="An index of how much US share prices are expected to swing over the next month, worked out from "
                 "option prices. It rises when investors are nervous.",
         pages=[MARKETS]),
    dict(term="India VIX", category="Stock markets and sectors",
         meaning="India's version of the VIX, based on Nifty 50 options.",
         pages=[INDIA, MARKETS]),
    dict(term="Safe haven", category="Stock markets and sectors", also="haven, gold",
         meaning="An asset people buy in a crisis because they expect it to hold its value, traditionally gold.",
         here="Tested on Markets, Gold & Silver: did gold actually rise after each event?",
         pages=[MARKETS]),
    dict(term="Gold and silver", category="Stock markets and sectors", also="gold, silver, precious metals",
         meaning="Precious metals traded worldwide in US dollars per troy ounce.",
         here="Yahoo Finance futures from August 2000.",
         pages=[MARKETS]),
    dict(term="Bond yield (10-year)", category="Stock markets and sectors", also="yield, government bond",
         meaning="The yearly return on a 10-year government bond. It tends to rise when inflation or risk is "
                 "expected to rise.",
         here="OECD monthly data. Changes are in percentage points.",
         pages=[INDIA, NATIONS]),
    dict(term="Foreign stock indices", category="Stock markets and sectors",
         also="S&P 500, DAX, Nikkei 225, Tadawul, TSX, BIST 100, OBX",
         meaning="S&P 500 (USA), DAX (Germany), Nikkei 225 (Japan), Tadawul (Saudi Arabia), TSX (Canada), BIST 100 "
                 "(Turkey), OBX (Norway).",
         here="Yahoo Finance. Tadawul history is not available there, so it shows as no data.",
         pages=[NATIONS, MARKETS]),

    # ---- Geopolitics and events ---------------------------------------------------------------
    dict(term="Geopolitical event", category="Geopolitics and events", also="conflict, shock",
         meaning="A war, attack, invasion or political crisis between countries that can affect markets.",
         pages=[TIMELINE, QUESTION, EVENTS]),
    dict(term="GPR index (Geopolitical Risk index)", category="Geopolitics and events", also="GPR",
         meaning="A monthly measure of geopolitical risk made by economists Caldara and Iacoviello, by counting "
                 "newspaper articles about wars, terrorism and tensions. Higher = more risk in the news.",
         here="Compared with Brent on the Timeline; also an input to the nowcast model.",
         pages=[TIMELINE, DASH, PASS]),
    dict(term="Supply cut", category="Geopolitics and events", also="supply shock",
         meaning="An event that actually removes oil from the market, e.g. oil fields shut or shipping routes "
                 "closed.",
         here="One of the two event types in Part 2. The reason for each event's type is on Question & Event Set.",
         pages=[QUESTION, EVENTS, DASH]),
    dict(term="Risk only", category="Geopolitics and events", also="risk-only event, fear",
         meaning="A conflict that raises fear of a supply problem without actually cutting oil supply.",
         pages=[QUESTION, EVENTS, DASH]),
    dict(term="Strait of Hormuz", category="Geopolitics and events", also="Hormuz",
         meaning="The narrow sea passage between Iran and Oman through which a large share of the world's seaborne "
                 "oil passes, much of it to Asia.",
         pages=[DASH, INDIA, ECON, NATIONS]),
    dict(term="Sanctions", category="Geopolitics and events", also="embargo, boycott",
         meaning="Restrictions countries place on trade with another country, e.g. not buying its oil.",
         pages=[TIMELINE, YEARS]),
    dict(term="Military spending", category="Geopolitics and events", also="defence spending, SIPRI",
         meaning="What governments spend on their armed forces.",
         here="Global totals for 2021-2025 come from the PDFs, citing SIPRI.",
         pages=[DASH, ECON, YEARS]),
    dict(term="Day 0", category="Geopolitics and events", also="event date",
         meaning="The first trading day on or after an event. Days before it are -1, -2 …; days after are +1, "
                 "+2 …, counted in trading days.",
         pages=[EVENTS, NATIONS, MARKETS, INDIA]),
    dict(term="Trading day", category="Geopolitics and events", also="business day",
         meaning="A day the market is open. Weekends and holidays are skipped, so 20 trading days is about four "
                 "calendar weeks.",
         pages=[EVENTS, MARKETS, INDIA]),
    dict(term="Event window", category="Geopolitics and events", also="window",
         meaning="The days around an event that are studied, e.g. day -30 to day +90.",
         pages=[EVENTS, MARKETS, INDIA]),
    dict(term="Event study", category="Geopolitics and events",
         meaning="A method that lines up many events on their own day 0 and compares what happened next, so the "
                 "typical reaction can be seen.",
         pages=[EVENTS, MARKETS, LENS]),

    # ---- Statistics and methods -------------------------------------------------------------
    dict(term="Mean (average)", category="Statistics and methods", also="average",
         meaning="Add up the values and divide by how many there are.",
         pages=[DASH, TRENDS, EVENTS]),
    dict(term="Median", category="Statistics and methods",
         meaning="The middle value when the values are sorted. Less affected by one extreme value than the mean.",
         here="Used for half-lives.",
         pages=[DASH, EVENTS]),
    dict(term="Standard deviation", category="Statistics and methods", also="std, SD",
         meaning="How spread out values are around their mean. Larger = values vary more.",
         pages=[YEARS, EVENTS]),
    dict(term="Range", category="Statistics and methods",
         meaning="Highest value minus lowest value.",
         pages=[YEARS]),
    dict(term="CAGR (compound annual growth rate)", category="Statistics and methods", also="CAGR",
         meaning="The steady yearly growth rate that would take a value from its start to its end over a number of "
                 "years: (end ÷ start)^(1 ÷ years) − 1.",
         pages=[ECON]),
    dict(term="Log return", category="Statistics and methods", also="logarithmic return",
         meaning="ln(today's price ÷ yesterday's price). Close to the % change for small moves, and log returns add "
                 "up over time, which makes them convenient for statistics.",
         pages=[EVENTS, MARKETS]),
    dict(term="Volatility", category="Statistics and methods", also="rolling volatility, annualised volatility",
         meaning="How much a price swings. Measured as the standard deviation of daily log returns.",
         here="Rolling 30-trading-day volatility × √252 to express it per year (annualised), in %.",
         pages=[EVENTS]),
    dict(term="Half-life (of a price spike)", category="Statistics and methods", also="half-life",
         meaning="How many trading days it took a price to give back half of its jump after an event.",
         here="Base = day -1 price; peak = highest price in days 0 to +20; checked up to +250 days.",
         pages=[EVENTS, DASH]),
    dict(term="Correlation (r)", category="Statistics and methods", also="r, correlation coefficient",
         meaning="A number from −1 to +1 for how closely two things move together. +1 = always together, −1 = "
                 "always opposite, 0 = no straight-line link. Correlation does not prove one causes the other.",
         pages=[TIMELINE, DASH, INDIA, TRENDS]),
    dict(term="Rolling correlation", category="Statistics and methods",
         meaning="A correlation calculated over a moving window (e.g. the last 36 months), to see whether a link "
                 "changes over time.",
         pages=[INDIA]),
    dict(term="Linear regression", category="Statistics and methods", also="regression, OLS, least squares",
         meaning="Fitting the best straight line y = slope × x + intercept through a set of points.",
         pages=[PASS, MARKETS, INDIA, TRENDS]),
    dict(term="Slope", category="Statistics and methods",
         meaning="How much y changes, on average, when x goes up by 1. E.g. a slope of 0.01 for inflation on oil "
                 "means +10% oil ≈ +0.1 points of inflation.",
         pages=[PASS, INDIA, TRENDS]),
    dict(term="Beta", category="Statistics and methods", also="oil beta",
         meaning="The slope of a regression of one asset's returns on another's. A beta of 2 means it moves about "
                 "twice as much.",
         here="Silver's beta to gold (Markets page). Oil beta on the India page: weekly % change of a share or "
              "index regressed on Brent's weekly % change since 2011; weekly, because Indian markets close before "
              "Brent settles in London.",
         pages=[MARKETS, INDIA]),
    dict(term="R² (R-squared)", category="Statistics and methods", also="R2, coefficient of determination",
         meaning="The share of the ups and downs in y that the regression explains, from 0 to 1. 0.02 means oil "
                 "explains 2%; everything else explains the rest.",
         pages=[PASS, INDIA, TRENDS, MARKETS]),
    dict(term="Lag", category="Statistics and methods", also="lagged, lead time",
         meaning="A delay. 'Oil at lag 2' means comparing this month's inflation with oil two months earlier.",
         here="The best lag is the one with the highest R².",
         pages=[TRENDS, PASS, INDIA]),
    dict(term="p-value", category="Statistics and methods", also="p, significance, statistically significant",
         meaning="How likely a result at least this strong would be if there were really no effect. Small (below "
                 "0.05) = unlikely to be chance alone. It does not measure how big or important an effect is.",
         here="Labels used: strong evidence (p < 0.01), evidence (p < 0.05), weak evidence (p < 0.10), no clear "
              "evidence (p ≥ 0.10).",
         pages=[EVENTS, NATIONS, MARKETS, PASS, INDIA]),
    dict(term="Welch t-test", category="Statistics and methods", also="t-test, two-sample t-test",
         meaning="A test of whether two groups have different averages, without assuming the groups vary equally.",
         here="With only a few events, a large p-value means 'not proven', not 'no difference'.",
         pages=[EVENTS, NATIONS, MARKETS]),
    dict(term="Sample size (n)", category="Statistics and methods", also="n",
         meaning="How many observations a result is based on. Small samples give less reliable results.",
         pages=[EVENTS, MARKETS, PASS, INDIA]),
    dict(term="Nowcast", category="Statistics and methods", also="forecast",
         meaning="A prediction of a value for now or the very near future, before the official figure is "
                 "published.",
         here="A linear regression predicts next month's India CPI inflation. An educational illustration, not an "
              "official forecast.",
         pages=[PASS, LENS]),
    dict(term="Training and test data", category="Statistics and methods", also="train, test, out-of-sample",
         meaning="A model learns from the training months and is checked on later test months it never saw, to "
                 "show how it would do on new data.",
         pages=[PASS]),
    dict(term="Baseline ('no change')", category="Statistics and methods", also="baseline",
         meaning="A simple forecast to beat. Here: next month's inflation = this month's.",
         pages=[PASS]),
    dict(term="MAE and RMSE", category="Statistics and methods", also="MAE, RMSE, mean absolute error",
         meaning="Average size of a model's misses. MAE = mean of the absolute errors; RMSE = square root of the "
                 "mean squared error, which punishes big misses more.",
         pages=[PASS]),
    dict(term="Coefficient", category="Statistics and methods", also="model coefficient",
         meaning="The number a model multiplies an input by. Inputs in different units cannot be compared by their "
                 "coefficients directly.",
         pages=[PASS]),
    dict(term="Heatmap", category="Statistics and methods",
         meaning="A table where each cell is coloured by its value, so patterns stand out.",
         here="Orange = rise, blue = fall (or red = hurts, blue = helps on the country heatmap); grey = no data.",
         pages=[NATIONS, MARKETS, INDIA, PASS]),
    dict(term="Small multiples", category="Statistics and methods", also="stacked panels",
         meaning="Several small charts sharing one axis, used instead of one chart with two y-axes when measures "
                 "have different units.",
         pages=[TIMELINE, INDIA]),
    dict(term="Calculated", category="Statistics and methods",
         meaning="On this site, a value worked out by this project from downloaded or PDF data, not copied from a "
                 "source. Calculated values are always labelled.",
         pages=[DASH, DATA]),

    # ---- Data sources and documents -------------------------------------------------------------
    dict(term="The research PDFs", category="Data sources and documents", also="LAUC slides, report, Part 1",
         meaning="The two documents this project started from: the LAUC lab slides and the research report. All "
                 "Part 1 figures come from them.",
         pages=[DASH, DATA]),
    dict(term="EIA", category="Data sources and documents", also="US Energy Information Administration",
         meaning="The US government's energy statistics agency. Source of daily Brent, WTI and Henry Hub spot "
                 "prices.",
         pages=[DATA]),
    dict(term="FRED", category="Data sources and documents", also="Federal Reserve Economic Data",
         meaning="A free database run by the Federal Reserve Bank of St. Louis. Used to download the EIA prices "
                 "and US CPI.",
         pages=[DATA]),
    dict(term="OECD", category="Data sources and documents", also="Organisation for Economic Co-operation and Development",
         meaning="An international organisation that publishes comparable statistics. Source of CPI inflation, "
                 "India's CPI index and 10-year bond yields.",
         pages=[DATA]),
    dict(term="Office of the Economic Adviser (OEA)", category="Data sources and documents", also="OEA, eaindustry",
         meaning="Part of India's Ministry of Commerce and Industry; publishes the WPI.",
         pages=[DATA]),
    dict(term="Yahoo Finance", category="Data sources and documents", also="yfinance",
         meaning="A free website for market prices, downloaded with the Python package yfinance. Unofficial, so "
                 "prices are saved in the project for reproducibility.",
         pages=[DATA]),
    dict(term="SIPRI", category="Data sources and documents", also="Stockholm International Peace Research Institute",
         meaning="The main source of world military spending figures; cited in the PDFs.",
         pages=[ECON, DATA]),
    dict(term="PPAC", category="Data sources and documents", also="Petroleum Planning & Analysis Cell",
         meaning="Indian government body that publishes oil statistics; the deck cites it for India importing about "
                 "88% of its crude oil (FY25).",
         pages=[INDIA, NATIONS]),
    dict(term="CRS", category="Data sources and documents", also="Congressional Research Service",
         meaning="The US Congress's research service. Its reports were used to check event dates and the 2026 Brent "
                 "prices.",
         pages=[DATA, LENS]),
    dict(term="Manifest", category="Data sources and documents", also="manifest.csv",
         meaning="The file that records every downloaded series: source, code or ticker, first and last date, number "
                 "of rows and download date.",
         pages=[DATA]),
]
