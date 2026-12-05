"""
Year-by-year notes, written from the two research PDFs.

  A = "LAUC Data collection.pdf"                      (slide deck, 2016-2025)
  B = "Geopolitics_Oil_and_Markets_2021_2026.pdf"     (report, 2021-2026)

Every sentence here comes from one of those PDFs. Numbers live in the CSV
files inside the data/ folder; this file only holds the written explanations.
"""

YEAR_NOTES = {
    2016: {
        "title": "Supply glut and low prices",
        "points": [
            "Oversupply: global oil production remained relatively high.",
            "Iran increased production and exports after sanctions were lifted.",
            "Large oil inventories put downward pressure on prices.",
            "Production-cut agreements involving OPEC and other producers helped prices rise toward the end of the year.",
        ],
        "source": "A, pages 3, 5, 6",
    },
    2017: {
        "title": "OPEC cuts and a second-half recovery",
        "points": [
            "OPEC production cuts supported higher prices by reducing supply.",
            "Strong global demand contributed to falling oil inventories.",
            "A North Sea pipeline disruption temporarily supported prices in December.",
            "Brent rose considerably during the second half of the year.",
            "The annual average was about 24% higher than in 2016 (stated in the PDF).",
        ],
        "source": "A, pages 3, 7, 8",
    },
    2018: {
        "title": "Iran sanctions push prices up, then a sharp fall",
        "points": [
            "May: the US withdrew from the Iran nuclear deal, raising concerns about Iranian supply.",
            "November: US sanctions on Iran created uncertainty around global supply.",
            "Venezuela's economic and political crisis reduced oil production.",
            "US shale production growth increased global supply.",
            "Prices rose for the first ten months, then dropped sharply in November and December.",
        ],
        "source": "A, pages 3, 9, 10",
        "warning": (
            "The PDF (page 9) says the lowest month was February ($65.32), but its own table "
            "(page 10) shows November ($64.75) and December ($57.36) were lower. February was "
            "only the lowest of the first ten months. This website uses the table values."
        ),
    },
    2019: {
        "title": "Sanctions, trade war and the Aramco attacks",
        "points": [
            "US sanctions on Iran and Venezuela raised supply concerns.",
            "The US-China trade war caused demand concerns and downward pressure.",
            "September: attacks on Saudi Aramco facilities caused a temporary supply shock.",
            "OPEC+ production cuts supported prices.",
            "April and May recorded relatively high monthly prices.",
        ],
        "source": "A, pages 3, 11, 12",
    },
    2020: {
        "title": "COVID-19 demand collapse",
        "points": [
            "January-February: the COVID-19 outbreak reduced activity and travel in China, lowering demand.",
            "March: a Saudi Arabia-Russia dispute over production cuts contributed to a sharp fall.",
            "April: global lockdowns caused an unprecedented collapse in demand; Brent's monthly average fell to $18.38.",
            "May-December: production cuts, easing restrictions and improving activity helped prices recover.",
            "The annual average fell about 34.7% compared with 2019.",
        ],
        "source": "A, pages 3, 13, 14",
    },
    2021: {
        "title": "Post-COVID recovery",
        "points": [
            "Lockdowns and travel restrictions were gradually removed, increasing demand for fuel.",
            "OPEC+ production policies and slower supply growth influenced the market.",
            "Prices began the year around $50 and reached approximately $86 per barrel in October (approximate figures from the PDF).",
            "Oil-importing countries faced higher energy bills.",
        ],
        "source": "A, page 3; B, page 4",
    },
    2022: {
        "title": "Russia-Ukraine war and the energy crisis",
        "points": [
            "24 February 2022: Russia launched its full-scale invasion of Ukraine.",
            "Sanctions and restrictions changed the flow of Russian energy exports.",
            "European countries worked to reduce dependence on Russian energy; buyers searched for alternative suppliers.",
            "Prices rose above $120 per barrel during parts of the year.",
            "Petrol, diesel, electricity, heating, transport and food costs rose in many places.",
        ],
        "source": "A, page 3; B, page 4",
    },
    2023: {
        "title": "Ongoing wars, but lower prices",
        "points": [
            "The Russia-Ukraine war continued; the Israel-Hamas war began in October 2023.",
            "Russia redirected a significant share of its oil exports towards India and China.",
            "Global supply adjusted to changing trade patterns; some non-OPEC producers raised output.",
            "Concerns about global economic growth affected demand expectations.",
            "Lesson from the PDF: oil prices can fall even while wars continue.",
        ],
        "source": "A, page 3; B, page 5",
    },
    2024: {
        "title": "Red Sea shipping crisis",
        "points": [
            "Attacks on commercial vessels in the Red Sea disrupted shipping.",
            "Iran-Israel tensions increased.",
            "Oil was rerouted around the Cape of Good Hope instead of the Bab el-Mandeb Strait.",
            "Shipping insurance costs rose, delivery times lengthened and freight costs increased.",
            "Lesson from the PDF: disrupting shipping routes can be costly even without destroying production.",
        ],
        "source": "A, page 3; B, page 5",
    },
    2025: {
        "title": "Lower prices, higher defence spending",
        "points": [
            "The Russia-Ukraine war continued and Middle Eastern instability remained a concern.",
            "Relatively strong supply, non-OPEC production and demand-growth concerns kept prices lower.",
            "Lower prices gave some relief to importing countries; exporters earned less per barrel.",
            "Global military spending kept rising (eleventh consecutive annual increase).",
        ],
        "source": "A, page 3; B, page 6",
    },
    2026: {
        "title": "Strait of Hormuz energy supply shock (provisional)",
        "points": [
            "The Russia-Ukraine war entered its fifth year.",
            "A major Middle Eastern conflict seriously disrupted shipping through the Strait of Hormuz.",
            "Oil transportation and energy infrastructure were affected.",
            "Fuel, shipping and insurance costs rose; inflationary pressure increased.",
        ],
        "source": "B, page 6",
        "warning": (
            "2026 figures are provisional. The oil price is the average for 1 January to "
            "13 November only and is not a full-year average. 2026 military spending is not available."
        ),
    },
}
