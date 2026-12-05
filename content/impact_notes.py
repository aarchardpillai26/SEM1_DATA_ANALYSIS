"""
Written content for the Economic Impact and India pages.
Source: "Geopolitics_Oil_and_Markets_2021_2026.pdf", sections 4 and 6 (pages 7 and 9),
and the "Brent Crude" slide of "LAUC Data collection.pdf" (page 4).
"""

# What changes in Brent prices can influence (LAUC Data collection.pdf, page 4)
BRENT_INFLUENCES = [
    "Fuel prices paid by consumers",
    "Inflation and transportation costs",
    "Energy company revenues and investment decisions",
    "Government budgets in oil-producing countries",
]

# "Who actually pays for a war?" (report, page 7)
WHO_PAYS = [
    ("Governments and taxpayers",
     "Public money finances defence, military operations, emergency assistance and reconstruction. "
     "Governments may raise taxes, borrow money or reduce other public spending."),
    ("Ordinary consumers",
     "Higher oil prices can increase petrol, diesel, electricity, transport and food costs."),
    ("Businesses and industries",
     "Factories, airlines, shipping companies and transport businesses may face higher fuel, "
     "insurance and operating costs."),
    ("Oil-importing countries",
     "They spend more to buy crude oil when prices rise; trade balances and currencies may come under pressure."),
    ("Civilians and future generations",
     "Destroyed homes, damaged infrastructure, displacement and lost opportunities; future generations "
     "may inherit reconstruction costs and public debt."),
]

WHO_BENEFITS = (
    "Some oil-exporting countries may earn more when prices rise, provided their production and exports "
    "are not disrupted. Higher prices do not automatically mean higher profits, because production, "
    "transport and insurance costs may also rise."
)

# Section 6, "Special focus: Impact on India" (report, page 9)
INDIA_EFFECTS = [
    ("Foreign currency", "India may need to spend more foreign currency to purchase crude oil."),
    ("Trade balance and rupee", "Higher import costs can pressure the trade balance and, in some circumstances, the Indian rupee."),
    ("Fuel and transport", "Petrol, diesel and transport costs may increase, depending on domestic pricing and tax decisions."),
    ("Industry", "Manufacturing and distribution expenses may rise."),
    ("Households", "Inflation can affect household budgets."),
]

# Specific India-related facts stated in the PDFs
INDIA_FACTS = [
    ("2023", "Russia redirected a significant share of its oil exports towards alternative markets, "
             "including India and China.", "Report, page 5"),
    ("2026", "Many Asian economies depend heavily on energy transported through the Strait of Hormuz.",
             "Report, page 6"),
]
