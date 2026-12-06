"""
Charts for the conflict-shock study (the project deck's charts).
Same design rules as utils/charts.py: one y-axis, thin lines, hover on every mark.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from utils import style
from utils.charts import _tidy

HIGHLIGHT = {"ukraine_2022": style.BLUE, "hormuz_2026": style.ORANGE}  # as in the deck
OTHER_EVENT = "#c2c2c2"


def event_overlay(windows, events_table, y_title="Indexed price (day 0 = 100)"):
    """
    One line per event. `windows` maps event_id -> DataFrame(day, date, price, indexed).
    2022 and 2026 are coloured; the other events are grey so the two big ones stand out.
    """
    fig = go.Figure()
    order = sorted(windows, key=lambda e: e in HIGHLIGHT)  # draw grey lines first
    for event_id in order:
        w = windows[event_id]
        if w.empty:
            continue
        name = events_table.set_index("event_id").loc[event_id, "short_name"]
        colour = HIGHLIGHT.get(event_id, OTHER_EVENT)
        fig.add_trace(go.Scatter(
            x=w["day"], y=w["indexed"], mode="lines", name=name,
            line=dict(color=colour, width=2.5 if event_id in HIGHLIGHT else 1.5),
            customdata=np.stack([w["date"].dt.strftime("%d %b %Y"), w["price"]], axis=-1),
            hovertemplate=f"<b>{name}</b><br>Day %{{x}} (%{{customdata[0]}})<br>"
                          "Index %{y:.1f} &middot; price %{customdata[1]:.2f}<extra></extra>",
        ))
    fig.add_vline(x=0, line_color=style.AXIS, line_width=1)
    fig.add_hline(y=100, line_color=style.AXIS, line_width=1)
    fig.update_xaxes(title="Trading days from event (day 0 = first trading day on or after the event)",
                     title_font=dict(color=style.INK_SOFT), zeroline=False)
    fig.update_layout(legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.01))
    return _tidy(fig, y_title, height=460)


def rolling_vol_chart(vol, events_table, window_days=90):
    """Rolling volatility line with a shaded band from each event date to `window_days` calendar days later."""
    fig = go.Figure(go.Scatter(
        x=vol.index, y=vol.values, mode="lines", name="30-day volatility",
        line=dict(color=style.BLUE, width=1.5),
        hovertemplate="%{x|%d %b %Y}: %{y:.1f}%<extra></extra>",
    ))
    for row in events_table.itertuples():
        if row.date < vol.index.min():
            continue
        fig.add_vrect(x0=row.date, x1=row.date + pd.Timedelta(days=window_days),
                      fillcolor=style.ORANGE, opacity=0.15, line_width=0)
        fig.add_annotation(x=row.date, y=1, yref="paper", yanchor="bottom", text=row.short_name,
                           showarrow=False, font=dict(size=10, color=style.INK_SOFT), textangle=-30)
    fig.update_layout(showlegend=False)
    fig = _tidy(fig, "Annualised volatility (%)", height=440)
    fig.update_layout(margin=dict(t=70))
    return fig


def diverging_heatmap(values, hurt_sign, text, title_note=""):
    """
    values    : DataFrame rows = countries, columns = measures (raw changes)
    hurt_sign : dict column -> +1 if a rise hurts the country, -1 if a fall hurts
    Colour = how much the change hurts (red) or helps (blue), scaled within each column
    so that different units can share one picture. Grey = no data.
    """
    score = pd.DataFrame(index=values.index, columns=values.columns, dtype=float)
    for col in values.columns:
        signed = values[col] * hurt_sign[col]
        biggest = signed.abs().max()
        score[col] = signed / biggest if biggest and not np.isnan(biggest) else np.nan
    fig = go.Figure(go.Heatmap(
        z=score.values, x=list(values.columns), y=list(values.index),
        text=text.values, texttemplate="%{text}", textfont=dict(size=12),
        zmin=-1, zmax=1, xgap=2, ygap=2,
        colorscale=[[0, "#1757ac"], [0.5, "#efefef"], [1, "#dc3c3d"]],
        colorbar=dict(title="", tickvals=[-1, 0, 1], ticktext=["helps", "neutral", "hurts"], len=0.8),
        hovertemplate="%{y} &middot; %{x}<br>%{text}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig = _tidy(fig, "", height=420)
    fig.update_xaxes(side="top", showline=False)
    fig.update_yaxes(gridcolor="white")
    return fig


def signed_bars(labels, values, hover_note="", height=None, counts=None):
    """Horizontal bars: rises in orange, falls in blue (the deck's colours for this chart)."""
    colours = [style.ORANGE if v >= 0 else style.BLUE for v in values]
    custom = counts if counts is not None else [""] * len(values)
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker=dict(color=colours, cornerradius=4),
        text=[f"{v:+.1f}%" for v in values], textposition="outside",
        textfont=dict(size=11, color=style.INK_SOFT),
        customdata=custom,
        hovertemplate="%{y}: %{x:+.2f}%" + hover_note + "<extra></extra>",
    ))
    fig.add_vline(x=0, line_color=style.AXIS, line_width=1)
    span = max(abs(np.nanmin(values)), abs(np.nanmax(values)), 1) * 1.3
    fig.update_xaxes(range=[-span, span], title="% change", title_font=dict(color=style.INK_SOFT),
                     showgrid=True, gridcolor=style.GRID)
    fig = _tidy(fig, "", height=height or max(260, 34 * len(labels) + 80))
    fig.update_yaxes(autorange="reversed", gridcolor="white")
    return fig


def beta_bars(labels, betas, p_values):
    """
    Horizontal bars of regression slopes (betas). Positive in orange, negative in blue, as in signed_bars;
    a bar is pale when p >= 0.05 (the slope could be zero).
    """
    labels, betas, p_values = list(labels), list(betas), list(p_values)
    colours = [(style.ORANGE if b >= 0 else style.BLUE) for b in betas]
    opacity = [1.0 if p < 0.05 else 0.35 for p in p_values]
    fig = go.Figure(go.Bar(
        x=betas, y=labels, orientation="h",
        marker=dict(color=colours, opacity=opacity, cornerradius=4),
        text=[f"{b:+.3f}" for b in betas], textposition="outside", textfont=dict(size=11, color=style.INK_SOFT),
        customdata=p_values,
        hovertemplate="%{y}: oil beta %{x:+.3f} (p = %{customdata:.3f})<extra></extra>",
    ))
    fig.add_vline(x=0, line_color=style.AXIS, line_width=1)
    span = max(abs(min(betas)), abs(max(betas))) * 1.4
    fig.update_xaxes(range=[-span, span], title="Oil beta (weekly)", title_font=dict(color=style.INK_SOFT),
                     showgrid=True, gridcolor=style.GRID)
    fig = _tidy(fig, "", height=max(260, 30 * len(labels) + 80))
    fig.update_yaxes(autorange="reversed", gridcolor="white")
    return fig


def lag_scatter(points, fits, x_title, y_title):
    """
    points : dict country -> DataFrame(x, y, date)
    fits   : dict country -> regression result (slope, intercept)
    India orange, USA dark grey-blue, as in the deck.
    """
    colours = {"India": style.ORANGE, "USA": "#4a5568"}
    fig = go.Figure()
    for country, df in points.items():
        c = colours.get(country, style.BLUE)
        fig.add_trace(go.Scatter(
            x=df["x"], y=df["y"], mode="markers", name=country,
            marker=dict(size=7, color=c, opacity=0.55, line=dict(color="white", width=1)),
            customdata=df["date"].dt.strftime("%b %Y"),
            hovertemplate=f"<b>{country}</b> %{{customdata}}<br>Oil change: %{{x:.1f}}%<br>"
                          "Inflation change: %{y:+.2f} pts<extra></extra>",
        ))
        fit = fits[country]
        if not np.isnan(fit["slope"]):
            xs = np.linspace(df["x"].min(), df["x"].max(), 50)
            fig.add_trace(go.Scatter(
                x=xs, y=fit["slope"] * xs + fit["intercept"], mode="lines",
                name=f"{country} fit (slope {fit['slope']:.3f})", line=dict(color=c, width=2.5),
                hoverinfo="skip",
            ))
    fig.update_xaxes(title=x_title, title_font=dict(color=style.INK_SOFT), showgrid=True,
                     gridcolor=style.GRID, zeroline=True, zerolinecolor=style.AXIS)
    fig.update_yaxes(zeroline=True, zerolinecolor=style.AXIS)
    return _tidy(fig, y_title, height=460)


def line_chart(df, columns, colours, y_title, height=420, dash=None):
    """Generic multi-line time series; `df` indexed by date."""
    fig = go.Figure()
    for col, colour in zip(columns, colours):
        s = df[col].dropna()
        fig.add_trace(go.Scatter(
            x=s.index, y=s.values, mode="lines", name=col,
            line=dict(color=colour, width=2, dash=(dash or {}).get(col)),
            hovertemplate=f"{col}<br>%{{x|%b %Y}}: %{{y:.2f}}<extra></extra>",
        ))
    return _tidy(fig, y_title, height=height)


def add_event_markers(fig, events_table, start=None):
    for row in events_table.itertuples():
        if start is not None and row.date < start:
            continue
        fig.add_vline(x=row.date, line_color=style.AXIS, line_width=1)
        fig.add_annotation(x=row.date, y=1, yref="paper", yanchor="bottom", text=row.short_name,
                           showarrow=False, font=dict(size=10, color=style.INK_SOFT), textangle=-30)
    fig.update_layout(margin=dict(t=80))
    return fig


def value_heatmap(table, fmt="{:+.1f}%", colorbar_title="% change"):
    """Events x assets table of returns; diverging around zero, grey = no data."""
    z = table.values.astype(float)
    limit = np.nanmax(np.abs(z)) if np.isfinite(z).any() else 1
    text = [[("—" if np.isnan(v) else fmt.format(v)) for v in row] for row in z]
    fig = go.Figure(go.Heatmap(
        z=z, x=list(table.columns), y=list(table.index), text=text, texttemplate="%{text}",
        textfont=dict(size=11), zmin=-limit, zmax=limit, xgap=2, ygap=2,
        colorscale=[[0, "#1757ac"], [0.5, "#efefef"], [1, "#e76624"]],
        colorbar=dict(title=colorbar_title, len=0.8),
        hovertemplate="%{y} &middot; %{x}: %{text}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig = _tidy(fig, "", height=max(320, 40 * len(table.index) + 120))
    fig.update_xaxes(side="top", showline=False)
    fig.update_yaxes(gridcolor="white")
    return fig


def stacked_panels(series, colours, y_titles, events_table=None, height=520):
    """
    Small multiples: one panel per series, stacked, sharing the time axis. Used instead of a
    dual-axis chart when two measures have different units (e.g. a risk index and a price).
    """
    from plotly.subplots import make_subplots
    # Each panel gets its name and unit as a small title at its top-left corner.
    titles = [f"{name} ({y_titles[name]})" if y_titles[name] not in name else name for name in series]
    fig = make_subplots(rows=len(series), cols=1, shared_xaxes=True, vertical_spacing=0.08, subplot_titles=titles)
    for title in fig.layout.annotations:
        title.update(x=0, xanchor="left", font=dict(size=12, color=style.INK))
    for i, (name, s) in enumerate(series.items(), start=1):
        s = s.dropna()
        fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines", name=name,
                                 line=dict(color=colours[name], width=1.8),
                                 hovertemplate=f"{name}<br>%{{x|%b %Y}}: %{{y:.1f}}<extra></extra>"),
                      row=i, col=1)
        fig.update_yaxes(title_text=y_titles[name], row=i, col=1)
    if events_table is not None:
        start = min(s.dropna().index.min() for s in series.values())
        for row in events_table.itertuples():
            if row.date < start:
                continue
            fig.add_vline(x=row.date, line_color=style.AXIS, line_width=1)
            fig.add_annotation(x=row.date, y=1, yref="paper", yanchor="bottom", yshift=18, text=row.short_name,
                               showarrow=False, font=dict(size=10, color=style.INK_SOFT), textangle=-30)
    fig = _tidy(fig, "", height=height)
    fig.update_layout(showlegend=False, margin=dict(t=110))
    fig.update_yaxes(gridcolor=style.GRID, tickfont=dict(color=style.INK_SOFT),
                     title_font=dict(color=style.INK_SOFT, size=12))
    return fig
