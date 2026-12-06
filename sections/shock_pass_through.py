"""Conflict shock study, part 5: oil-to-inflation pass-through and the nowcast model."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import charts_shock, market_data as md, nowcast, stats_tests as stt, style
from utils.charts import _tidy

style.page_header(
    "Pass-through takes time",
    "Does an oil shock reach consumer prices, how many months later, and is India's slope steeper?",
)

cpi = md.cpi_inflation()
brent = md.brent_monthly_average()
oil_change = brent.pct_change(fill_method=None) * 100   # % change in monthly average Brent
inflation_change = cpi.diff()                            # change in inflation, percentage points

# ---- 1. Lagged scatter --------------------------------------------------------------
st.subheader("1. Lagged scatter and regression: India vs USA")
c1, c2 = st.columns([1, 2])
lag = c1.slider("Oil change in month t - k, k =", 0, 6, 2)
start = c2.slider("Sample from", 1990, 2024, 1990)
points, fits = {}, {}
for country in ["India", "USA"]:
    pair = pd.DataFrame({"x": oil_change.shift(lag), "y": inflation_change[country]}).dropna()
    pair = pair[pair.index.year >= start]
    points[country] = pair.reset_index(names="date")
    fits[country] = stt.regression(pair["x"], pair["y"])
st.plotly_chart(
    charts_shock.lag_scatter(points, fits, f"Brent % change, month t-{lag}",
                             "Change in CPI inflation, month t (percentage points)"),
    width="stretch", config={"displayModeBar": False},
)
f1, f2 = st.columns(2)
for col, country in zip((f1, f2), ["India", "USA"]):
    f = fits[country]
    col.metric(f"{country}: slope (pass-through)", f"{f['slope']:.4f}",
               f"R² {f['r2']:.3f} · p = {f['p']:.3f} · n = {f['n']}", delta_color="off", border=True)
fi, fu = fits["India"], fits["USA"]
if pd.notna(fi["slope"]) and pd.notna(fu["slope"]):
    steeper = "India" if fi["slope"] > fu["slope"] else "USA"
    st.markdown(
        f"**What this says:** with a {lag}-month lag, a 10% rise in oil goes with inflation "
        f"**{fi['slope'] * 10:+.2f} points in India** and **{fu['slope'] * 10:+.2f} points in the USA**, so "
        f"{steeper}'s slope is steeper here. Evidence: India {stt.significance_label(fi['p'])}; "
        f"USA {stt.significance_label(fu['p'])}. Oil alone explains {fi['r2'] * 100:.1f}% (India) and "
        f"{fu['r2'] * 100:.1f}% (USA) of the monthly changes. Move the slider to see other lags."
    )
st.caption("Slope = percentage-point change in inflation for each 1% change in oil. A 10% oil rise with slope 0.01 "
           "means inflation about 0.1 points higher. R² = share of the month-to-month variation explained by oil alone.")

# ---- 2. Which lag explains the most? -----------------------------------------------------------
st.subheader("2. Which lag explains the most, country by country?")
rows = []
for country in cpi.columns:
    table = stt.lag_table(oil_change, inflation_change[country])
    best = table.loc[table["r2"].idxmax()]
    rows.append({"Country": country, **{f"R² lag {k}": table.loc[k, "r2"] for k in range(7)},
                 "Best lag (months)": int(best["lag_months"]), "Slope at best lag": best["slope"],
                 "Evidence at best lag": stt.significance_label(best["p"]), "Months used": int(best["n"])})
lags = pd.DataFrame(rows)
heat = lags.set_index("Country")[[f"R² lag {k}" for k in range(7)]]
st.plotly_chart(charts_shock.value_heatmap(heat, fmt="{:.3f}", colorbar_title="R²"), width="stretch",
                config={"displayModeBar": False})
show = lags[["Country", "Best lag (months)", "Slope at best lag", "Evidence at best lag", "Months used"]].copy()
show["Slope at best lag"] = style.as_text(show["Slope at best lag"], "{:.4f}")
st.dataframe(show, hide_index=True, width="stretch", height=style.table_height(show))

# ---- What the table says (calculated) ----------------------------------------------------
best_r2 = lags.set_index("Country")[[f"R² lag {k}" for k in range(7)]].max(axis=1)
with_evidence = lags[lags["Evidence at best lag"].str.startswith(("strong", "evidence"))]
same_month = lags[lags["Best lag (months)"] == 0]["Country"].tolist()
later = lags[lags["Best lag (months)"] > 0]
with st.container(border=True):
    st.markdown("**What the table says** (calculated)")
    timing = f"- **Timing:** oil explains the most in the same month in {len(same_month)} of {len(lags)} countries"
    if same_month:
        timing += f" ({', '.join(same_month)})"
    if len(later):
        later_text = [f"{c} {k}" for c, k in zip(later["Country"], later["Best lag (months)"])]
        timing += "; in the others the best lag (months) is " + ", ".join(later_text)
    st.markdown(
        timing + "."
        + f"\n- **Strength:** oil explains the most in {best_r2.idxmax()} (R² {best_r2.max():.3f}) and the least in "
        f"{best_r2.idxmin()} (R² {best_r2.min():.3f}). "
        f"{len(with_evidence)} of {len(lags)} countries show evidence (p < 0.05) at their best lag."
        + f"\n- **India:** best lag {int(lags.set_index('Country').loc['India', 'Best lag (months)'])} months, "
        f"R² {best_r2['India']:.3f}, ranked {int((best_r2 > best_r2['India']).sum()) + 1} of {len(lags)} for how "
        "much oil explains."
    )
st.caption("Regression of the change in CPI inflation in month t on the Brent % change in month t-k, k = 0..6. "
           "Monthly data from 1989 (OECD CPI; Brent from EIA). Low R² values are normal: oil is one of many "
           "things that move inflation.")

# ---- 3. The model -------------------------------------------------------------------------------
st.subheader("3. One real model: next-month CPI nowcast for India")
result = nowcast.fit_and_evaluate()
st.markdown(
    "A linear regression (scikit-learn) predicts **next month's** India CPI inflation from this month's inflation, "
    "the Brent % change this month and the two before, the rupee's % change and the Geopolitical Risk (GPR) index. "
    f"Trained on {result['train_months']} months "
    f"({result['train_range'][0]:%b %Y} to {result['train_range'][1]:%b %Y}), "
    f"tested on {result['test_months']} later months it never saw "
    f"({result['test_range'][0]:%b %Y} to {result['test_range'][1]:%b %Y})."
)
m, b = result["model_scores"], result["baseline_scores"]
k1, k2, k3 = st.columns(3)
k1.metric("Model error on test months (MAE)", f"{m['MAE']:.3f} pts", f"RMSE {m['RMSE']:.3f}",
          delta_color="off", border=True)
k2.metric("Baseline error: 'no change' (MAE)", f"{b['MAE']:.3f} pts", f"RMSE {b['RMSE']:.3f}",
          delta_color="off", border=True)
better = m["MAE"] < b["MAE"]
k3.metric("Does the model beat the baseline?", "Yes" if better else "No",
          f"{(1 - m['MAE'] / b['MAE']) * 100:+.1f}% lower MAE" if better else
          f"{(m['MAE'] / b['MAE'] - 1) * 100:+.1f}% higher MAE", delta_color="off", border=True)

test = result["test"]
fig = go.Figure()
fig.add_trace(go.Scatter(x=test.index, y=test["target_next_month"], name="Actual (next month)",
                         line=dict(color=style.INK, width=2)))
fig.add_trace(go.Scatter(x=test.index, y=test["model"], name="Model prediction",
                         line=dict(color=style.ORANGE, width=2)))
fig.add_trace(go.Scatter(x=test.index, y=test["baseline"], name="Baseline (no change)",
                         line=dict(color=style.GREY, width=1.5)))
st.plotly_chart(_tidy(fig, "India CPI inflation, %", height=380), width="stretch", config={"displayModeBar": False})

coef = result["coefficients"].rename({
    "inflation": "This month's inflation", "oil_chg_0": "Brent % change, this month",
    "oil_chg_1": "Brent % change, 1 month ago", "oil_chg_2": "Brent % change, 2 months ago",
    "inr_chg": "USD/INR % change", "gpr": "GPR index"})
st.dataframe(pd.DataFrame({"Feature": coef.index, "Coefficient": [f"{v:+.4f}" for v in coef.values]}),
             hide_index=True, width="stretch")
oil_coefs = coef[[c for c in coef.index if c.startswith("Brent")]]
own = coef["This month's inflation"]
top_oil = oil_coefs.abs().idxmax()          # the oil term with the largest effect
st.markdown(
    f"**What the model learned:** the biggest input is this month's inflation (coefficient {own:+.3f}): "
    f"inflation moves slowly. Of the oil terms, **{top_oil.replace('Brent % change, ', '')}** has the largest "
    f"coefficient ({oil_coefs[top_oil]:+.4f}): a 10% oil rise then adds about {oil_coefs[top_oil] * 10:+.2f} "
    "points to next month's inflation. GPR and the rupee are measured in different units, so compare only the oil "
    "terms with each other."
)
st.info(
    f"**Nowcast:** with data up to {result['latest_month']:%B %Y} (inflation {result['latest_inflation']:.2f}%), "
    f"the model predicts **{result['nowcast']:.2f}%** for the following month. "
    "Educational illustration only, not an official forecast."
)
st.caption("MAE = mean absolute error (average size of the miss, in percentage points). RMSE punishes big misses more. "
           "The 'no change' baseline is hard to beat for inflation because it moves slowly; say so honestly if the "
           "model does not beat it.")
style.source_note("CPI inflation: OECD data API. Brent: EIA via FRED. USD/INR: Yahoo Finance. "
                  "GPR index: Caldara & Iacoviello. All calculations by this project.")
