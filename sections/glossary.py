"""Glossary: every indicator and key word used on the site, searchable and grouped by topic."""

import streamlit as st

from content.glossary import CATEGORIES, GLOSSARY
from utils import market_data as md, style

style.page_header(
    "Glossary",
    "Every indicator and key word used on this site, in plain language, and how this project uses it.",
)

events = md.events()

# ---- Search and filter --------------------------------------------------------------------
c1, c2 = st.columns([1, 2])
query = c1.text_input("Search", placeholder="e.g. CPI, beta, rupee, Hormuz").strip().lower()
chosen = c2.pills("Topics", CATEGORIES + ["The 8 conflict events"], selection_mode="multi",
                  help="Pick one or more topics, or none to see everything.")
topics = chosen or CATEGORIES + ["The 8 conflict events"]


def matches(entry):
    """True if the search words appear anywhere in the entry (term, other names, meaning or project note)."""
    if not query:
        return True
    text = " ".join([entry["term"], entry.get("also", ""), entry["meaning"], entry.get("here", "")]).lower()
    return all(word in text for word in query.split())


def safe(text):
    """Escape "$" so Streamlit does not read two dollar signs as a maths formula."""
    return text.replace("$", "\\$")


shown = [e for e in GLOSSARY if e["category"] in topics and matches(e)]
event_rows = events
if query:
    event_text = (events["short_name"] + " " + events["name"] + " " + events["type"] + " " + events["type_reason"])
    event_rows = events[event_text.str.lower().apply(lambda t: all(w in t for w in query.split()))]
show_events = "The 8 conflict events" in topics and len(event_rows) > 0

total = len(shown) + (len(event_rows) if show_events else 0)
st.caption(f"Showing {total} of {len(GLOSSARY) + len(events)} entries.")
if total == 0:
    st.info("No entries match. Try a shorter word, or clear the topic filter.")

# ---- Terms, grouped by topic ---------------------------------------------------------------
for category in CATEGORIES:
    entries = sorted([e for e in shown if e["category"] == category], key=lambda e: e["term"].lower())
    if not entries:
        continue
    st.subheader(f"{category} ({len(entries)})")
    cols = st.columns(2)
    for i, entry in enumerate(entries):
        with cols[i % 2].container(border=True):
            st.markdown(f"**{safe(entry['term'])}**")
            if entry.get("also"):
                st.caption(f"Also: {safe(entry['also'])}")
            st.markdown(safe(entry["meaning"]))
            if entry.get("here"):
                st.markdown(f":gray[**In this project:** {safe(entry['here'])}]")
            if entry.get("pages"):
                st.caption("Used on: " + ", ".join(entry["pages"]))

# ---- The 8 events (straight from data/shock_events.csv) -------------------------------------
if show_events:
    st.subheader(f"The 8 conflict events ({len(event_rows)})")
    st.markdown("The events studied in Part 2. **Supply cut** = oil actually left the market; **risk only** = fear "
                "without a lasting supply loss.")
    table = event_rows[["short_name", "name", "date", "type", "type_reason"]].rename(columns={
        "short_name": "Event", "name": "What happened", "date": "Date", "type": "Type",
        "type_reason": "Why this type"})
    table["Date"] = table["Date"].dt.strftime("%d %b %Y")
    st.dataframe(table, hide_index=True, width="stretch", height=style.table_height(table))
    st.caption("From data/shock_events.csv, the project's event list. Day 0 is the first trading day on or after "
               "the date.")

style.source_note("Definitions written for this project. Where a term has a project-specific meaning, the "
                  "'In this project' note says how it is calculated.")
