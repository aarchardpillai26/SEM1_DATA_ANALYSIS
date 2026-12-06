"""
Plotly chart builders. Each function takes a DataFrame and returns a figure.

Design rules used throughout:
  * one y-axis per chart (no dual-axis charts - they can suggest false correlations)
  * thin lines, light gridlines, hover tooltips on every mark
  * 2026 is always drawn differently because it is provisional
"""

import pandas as pd
import plotly.graph_objects as go

from utils import style


def _tidy(fig, y_title, height=420):
    """Common layout applied to every chart."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", color=style.INK, size=13),
        hoverlabel=dict(bgcolor="white", font_size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        bargap=0.25,
    )
    fig.update_xaxes(showgrid=False, linecolor=style.AXIS, tickfont=dict(color=style.INK_SOFT))
    fig.update_yaxes(title=y_title, gridcolor=style.GRID, zeroline=False,
                     tickfont=dict(color=style.INK_SOFT), title_font=dict(color=style.INK_SOFT))
    return fig


# ---------------------------------------------------------------------------
# Annual prices
# ---------------------------------------------------------------------------

def annual_price_bars(annual_df, selected_year=None):
    """Bar per year. The selected year is dark blue; 2026 is an outlined (provisional) bar."""
    colours, outlines = [], []
    for _, row in annual_df.iterrows():
        if row["status"] == "provisional":
            colours.append("white")
            outlines.append(style.BLUE if row["year"] == selected_year else style.GREY)
        elif selected_year is None or row["year"] == selected_year:
            colours.append(style.BLUE)
            outlines.append(style.BLUE)
        else:
            colours.append(style.LIGHT_BLUE)
            outlines.append(style.LIGHT_BLUE)

    labels = [f"{v:.2f}" + ("*" if s == "provisional" else "")
              for v, s in zip(annual_df["brent_usd_per_barrel"], annual_df["status"])]

    fig = go.Figure(go.Bar(
        x=annual_df["year"],
        y=annual_df["brent_usd_per_barrel"],
        marker=dict(color=colours, line=dict(color=outlines, width=2), cornerradius=4),
        text=labels,
        textposition="outside",
        textfont=dict(color=style.INK_SOFT, size=11),
        customdata=annual_df["status"],
        hovertemplate="<b>%{x}</b><br>Brent: $%{y:.2f}/barrel<br>Status: %{customdata}<extra></extra>",
    ))
    fig.update_xaxes(tickmode="linear", dtick=1)
    fig.update_yaxes(range=[0, annual_df["brent_usd_per_barrel"].max() * 1.15])
    return _tidy(fig, "USD per barrel", height=400)


def annual_price_line(annual_df, trend=None):
    """
    Line chart of annual averages. Final years are a solid line; the 2026
    provisional point is joined with a dotted line and a hollow marker.
    `trend` is an optional (slope, intercept) pair to draw a trend line.
    """
    final = annual_df[annual_df["status"] == "final"]
    provisional = annual_df[annual_df["status"] == "provisional"]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=final["year"], y=final["brent_usd_per_barrel"],
        mode="lines+markers", name="Annual average (final)",
        line=dict(color=style.BLUE, width=2), marker=dict(size=9),
        hovertemplate="<b>%{x}</b><br>$%{y:.2f}/barrel<extra></extra>",
    ))
    if not provisional.empty:
        bridge = pd.concat([final.tail(1), provisional])
        fig.add_trace(go.Scatter(
            x=bridge["year"], y=bridge["brent_usd_per_barrel"],
            mode="lines+markers", name="2026 provisional (Jan - 13 Nov)",
            line=dict(color=style.GREY, width=2, dash="dot"),
            marker=dict(size=10, symbol="circle-open", color=style.GREY),
            hovertemplate="<b>%{x}</b><br>$%{y:.2f}/barrel<extra></extra>",
        ))
    if trend is not None:
        slope, intercept = trend
        x = final["year"]
        fig.add_trace(go.Scatter(
            x=x, y=slope * x + intercept, mode="lines", name="Linear trend (final years)",
            line=dict(color=style.ORANGE, width=2),
            hovertemplate="Trend %{x}: $%{y:.2f}<extra></extra>",
        ))
    fig.update_xaxes(tickmode="linear", dtick=1)
    return _tidy(fig, "USD per barrel")


def change_bars(df, value_label="Year-on-year change"):
    """Diverging bars: rises in blue, falls in red, with the value as a label."""
    df = df.dropna(subset=["change_pct"])
    colours = [style.BLUE if v >= 0 else style.RED for v in df["change_pct"]]
    x = df["year"] if "year" in df.columns and "month" not in df.columns else df["month"]
    fig = go.Figure(go.Bar(
        x=x, y=df["change_pct"],
        marker=dict(color=colours, cornerradius=4),
        text=[f"{v:+.1f}%" for v in df["change_pct"]],
        textposition="outside", textfont=dict(size=11, color=style.INK_SOFT),
        hovertemplate="<b>%{x}</b><br>" + value_label + ": %{y:+.2f}%<extra></extra>",
    ))
    fig.add_hline(y=0, line_color=style.AXIS, line_width=1)
    if "month" not in df.columns:
        fig.update_xaxes(tickmode="linear", dtick=1)
    low, high = df["change_pct"].min(), df["change_pct"].max()
    fig.update_yaxes(range=[min(low, 0) * 1.25, max(high, 0) * 1.25])
    return _tidy(fig, "% change", height=360)


# ---------------------------------------------------------------------------
# Monthly prices
# ---------------------------------------------------------------------------

def monthly_price_chart(month_df, wti_df=None, year_events=None):
    """Monthly Brent for one year, optional WTI line, and dated events as markers."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=month_df["month"], y=month_df["brent_usd_per_barrel"],
        mode="lines+markers", name="Brent",
        line=dict(color=style.BLUE, width=2), marker=dict(size=9),
        hovertemplate="<b>%{x}</b><br>Brent: $%{y:.2f}<extra></extra>",
    ))
    if wti_df is not None and not wti_df.empty:
        fig.add_trace(go.Scatter(
            x=wti_df["month"], y=wti_df["wti_usd_per_barrel"],
            mode="lines+markers", name="WTI",
            line=dict(color=style.ORANGE, width=2), marker=dict(size=9),
            hovertemplate="<b>%{x}</b><br>WTI: $%{y:.2f}<extra></extra>",
        ))

    # Mark events whose month is stated in the PDFs.
    if year_events is not None:
        dated = year_events.dropna(subset=["month"])
        month_names = dict(zip(month_df["month_number"], month_df["month"]))
        for _, ev in dated.iterrows():
            if int(ev["month"]) not in month_names:   # no price for that month (e.g. not yet published)
                continue
            fig.add_vline(x=month_names[int(ev["month"])], line_color=style.AXIS, line_width=1)
            fig.add_annotation(
                x=month_names[int(ev["month"])], y=1, yref="paper", yanchor="bottom",
                text=ev["event"][:38] + ("..." if len(ev["event"]) > 38 else ""),
                showarrow=False, font=dict(size=11, color=style.INK_SOFT),
                bgcolor="rgba(255,255,255,0.85)",
            )
    fig.update_layout(showlegend=wti_df is not None)
    fig = _tidy(fig, "USD per barrel", height=420)
    fig.update_layout(margin=dict(t=50))
    return fig


def all_monthly_chart(monthly_df, events_df):
    """Monthly Brent as one continuous line, with the dated events of those years on top."""
    df = monthly_df.copy()
    df["date"] = pd.to_datetime(dict(year=df["year"], month=df["month_number"], day=1))

    fig = go.Figure(go.Scatter(
        x=df["date"], y=df["brent_usd_per_barrel"], mode="lines", name="Brent (monthly)",
        line=dict(color=style.BLUE, width=2),
        hovertemplate="%{x|%b %Y}: $%{y:.2f}<extra></extra>",
    ))

    dated = events_df.dropna(subset=["month"])
    dated = dated[dated["year"].between(df["year"].min(), df["year"].max())].copy()
    dated["date"] = pd.to_datetime(dict(year=dated["year"], month=dated["month"].astype(int), day=1))
    dated = dated.merge(df[["date", "brent_usd_per_barrel"]], on="date", how="left")
    for category, colour in style.CATEGORY_COLOURS.items():
        part = dated[dated["category"] == category]
        if part.empty:
            continue
        fig.add_trace(go.Scatter(
            x=part["date"], y=part["brent_usd_per_barrel"], mode="markers", name=category,
            marker=dict(size=13, color=colour, line=dict(color="white", width=2)),
            customdata=part[["event", "stated_impact"]],
            hovertemplate="<b>%{x|%b %Y}</b><br>%{customdata[0]}<br><i>%{customdata[1]}</i>"
                          "<br>Brent: $%{y:.2f}<extra></extra>",
        ))
    return _tidy(fig, "USD per barrel", height=420)


# ---------------------------------------------------------------------------
# Timeline
# ---------------------------------------------------------------------------

def timeline_chart(events_df):
    """
    Each event is a dot: x = year (plus month if known), y = category.
    Events without a stated month are placed mid-year and marked as such.
    """
    df = events_df.copy()
    df["month_known"] = df["month"].notna()
    df["x"] = df["year"] + (df["month"].fillna(6.5) - 1) / 12
    df["when"] = [
        f"{int(r.year)}-{int(r.month):02d}" if r.month_known else f"{int(r.year)} (month not stated)"
        for r in df.itertuples()
    ]
    fig = go.Figure()
    for category, colour in style.CATEGORY_COLOURS.items():
        part = df[df["category"] == category]
        fig.add_trace(go.Scatter(
            x=part["x"], y=part["category"], mode="markers", name=category,
            marker=dict(
                size=14, color=colour,
                symbol=["circle" if k else "circle-open" for k in part["month_known"]],
                line=dict(width=2, color=colour),
            ),
            customdata=part[["when", "event", "stated_impact"]].fillna(""),
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}"
                          "<br><i>%{customdata[2]}</i><extra></extra>",
        ))
    fig.update_xaxes(tickmode="linear", dtick=1, range=[2015.8, 2027])
    fig.update_layout(showlegend=False)
    fig = _tidy(fig, "", height=360)
    fig.update_yaxes(gridcolor=style.GRID, showgrid=True)
    fig.update_xaxes(showgrid=True, gridcolor=style.GRID)
    return fig


# ---------------------------------------------------------------------------
# Economic impact
# ---------------------------------------------------------------------------

def military_bars(mil_df):
    df = mil_df.dropna(subset=["global_usd_billion"])
    fig = go.Figure(go.Bar(
        x=df["year"], y=df["global_usd_billion"],
        marker=dict(color=style.BLUE, cornerradius=4),
        text=[f"${v:,.0f}B" for v in df["global_usd_billion"]],
        textposition="outside", textfont=dict(size=11, color=style.INK_SOFT),
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f} billion<extra></extra>",
    ))
    fig.update_xaxes(tickmode="linear", dtick=1)
    fig.update_yaxes(range=[0, df["global_usd_billion"].max() * 1.15])
    return _tidy(fig, "USD billion", height=360)


def indexed_comparison(indexed_df):
    """Oil price and military spending both rescaled to 2021 = 100, on one axis."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=indexed_df["year"], y=indexed_df["oil_index"], mode="lines+markers",
        name="Brent price (2021 = 100)", line=dict(color=style.BLUE, width=2), marker=dict(size=9),
        hovertemplate="%{x}: %{y:.1f}<extra>Brent index</extra>",
    ))
    fig.add_trace(go.Scatter(
        x=indexed_df["year"], y=indexed_df["military_index"], mode="lines+markers",
        name="Military spending (2021 = 100)", line=dict(color=style.ORANGE, width=2), marker=dict(size=9),
        hovertemplate="%{x}: %{y:.1f}<extra>Military index</extra>",
    ))
    fig.add_hline(y=100, line_color=style.AXIS, line_width=1)
    fig.update_xaxes(tickmode="linear", dtick=1)
    return _tidy(fig, "Index (2021 = 100)", height=380)


def horizontal_bars(labels, values, hover_suffix, colour=style.BLUE, height=260):
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker=dict(color=colour, cornerradius=4),
        text=[f"{v:g}" for v in values], textposition="outside",
        textfont=dict(size=12, color=style.INK_SOFT),
        hovertemplate="%{y}: %{x}" + hover_suffix + "<extra></extra>",
    ))
    fig.update_xaxes(range=[0, max(values) * 1.2], gridcolor=style.GRID, showgrid=True)
    fig = _tidy(fig, "", height=height)
    fig.update_yaxes(autorange="reversed", gridcolor="white")
    return fig


# ---------------------------------------------------------------------------
# Oil and Indian prices (Price Trends page)
# ---------------------------------------------------------------------------

def annual_index_lines(indexed, colours, hover_notes, annotations, base_year, last_final_year):
    """
    One line per series, all indexed to base_year = 100 on one y-axis.
    Years after last_final_year are joined with a dotted line and hollow markers (incomplete years).
    hover_notes[series][year] adds a note to the tooltip (e.g. "Jan-Apr only").
    annotations = {year: text} is written above the first series' point for that year.
    """
    fig = go.Figure()
    for name in indexed.columns:
        s = indexed[name].dropna()
        final, partial = s[s.index <= last_final_year], s[s.index >= last_final_year]
        notes = [hover_notes.get(name, {}).get(y, "") for y in s.index]
        note_of = dict(zip(s.index, notes))
        fig.add_trace(go.Scatter(
            x=final.index, y=final.values, mode="lines+markers", name=name, legendgroup=name,
            line=dict(color=colours[name], width=2), marker=dict(size=8),
            customdata=[note_of[y] for y in final.index],
            hovertemplate=f"<b>{name}</b><br>%{{x}}: %{{y:.1f}}%{{customdata}}<extra></extra>",
        ))
        if len(partial) > 1:
            fig.add_trace(go.Scatter(
                x=partial.index, y=partial.values, mode="lines+markers", name=name, legendgroup=name,
                showlegend=False, line=dict(color=colours[name], width=2, dash="dot"),
                marker=dict(size=9, symbol="circle-open", color=colours[name]),
                customdata=[note_of[y] for y in partial.index],
                hovertemplate=f"<b>{name}</b><br>%{{x}}: %{{y:.1f}}%{{customdata}}<extra></extra>",
            ))
    first = indexed.columns[0]
    line = indexed[first]
    for year, text in annotations.items():
        if year in line.index and pd.notna(line.loc[year]):
            # A dip gets its label below the point, a peak above it, so the label doesn't cover other lines.
            nearby = line.drop(year).loc[year - 1:year + 1].dropna()
            is_dip = len(nearby) > 0 and line.loc[year] < nearby.min()
            fig.add_annotation(x=year, y=line.loc[year], text=text, showarrow=True, arrowhead=0,
                               arrowcolor=style.AXIS, ax=0, ay=30 if is_dip else -38,
                               font=dict(size=11, color=style.INK_SOFT))
    fig.add_hline(y=100, line_color=style.AXIS, line_width=1, line_dash="dot")
    fig.update_xaxes(tickmode="linear", dtick=1)
    fig.update_layout(hovermode="closest")
    return _tidy(fig, f"Index, {base_year} = 100", height=460)


def chain_bars(changes, colours, height=340):
    """
    Horizontal bars, one per link of the price chain (top = world oil price, bottom = consumer prices).
    Missing links are shown as 'no data' instead of a bar.
    """
    names = list(changes.index)
    values = changes.values.astype(float)
    fig = go.Figure(go.Bar(
        x=[0 if pd.isna(v) else v for v in values], y=names, orientation="h",
        marker=dict(color=[colours[n] for n in names], cornerradius=4),
        text=["no data" if pd.isna(v) else f"{v:+.1f}%" for v in values], textposition="outside",
        cliponaxis=False, textfont=dict(color=style.INK),
        hovertemplate="%{y}: %{text}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(zeroline=True, zerolinecolor=style.AXIS, ticksuffix="%", showgrid=True, gridcolor=style.GRID)
    fig = _tidy(fig, "", height=height)
    fig.update_layout(margin=dict(l=10, r=60, t=10, b=10), showlegend=False)
    return fig
