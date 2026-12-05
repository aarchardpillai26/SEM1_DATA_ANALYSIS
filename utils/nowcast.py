"""
Next-month CPI inflation nowcast for India (deck slide 6, "ML inside").

Question: using what we know at the end of month t, how well can we predict India's
CPI inflation in month t+1?

Features at month t
  inflation      India CPI inflation (% on a year earlier), OECD
  oil_chg_0..2   % change in the Brent monthly average, this month and the two before
  inr_chg        % change in the USD/INR monthly average (positive = rupee weaker)
  gpr            Geopolitical Risk index (Caldara & Iacoviello)

Model: ordinary linear regression (scikit-learn). Trained on months before 2019,
tested on 2019 onwards (which includes COVID, 2022 and 2026).
Baseline: "no change" - predict next month's inflation = this month's inflation.
A model is only useful if it beats the baseline on the test months.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

from utils import market_data as md

FEATURES = ["inflation", "oil_chg_0", "oil_chg_1", "oil_chg_2", "inr_chg", "gpr"]
TEST_START = "2019-01-01"


def build_table():
    brent = md.brent_monthly_average()
    inr = md.series("USD/INR").resample("MS").mean()
    table = pd.DataFrame({
        "inflation": md.cpi_inflation()["India"],
        "oil_chg_0": brent.pct_change(fill_method=None) * 100,
        "inr_chg": inr.pct_change(fill_method=None) * 100,
        "gpr": md.gpr(),
    })
    table["oil_chg_1"] = table["oil_chg_0"].shift(1)
    table["oil_chg_2"] = table["oil_chg_0"].shift(2)
    table["target_next_month"] = table["inflation"].shift(-1)
    return table


def fit_and_evaluate():
    table = build_table()
    usable = table.dropna(subset=FEATURES + ["target_next_month"])
    train = usable[usable.index < TEST_START]
    test = usable[usable.index >= TEST_START]

    model = LinearRegression().fit(train[FEATURES], train["target_next_month"])
    test = test.assign(model=model.predict(test[FEATURES]), baseline=test["inflation"])

    def scores(pred):
        return {"MAE": mean_absolute_error(test["target_next_month"], pred),
                "RMSE": np.sqrt(mean_squared_error(test["target_next_month"], pred))}

    latest = table.dropna(subset=FEATURES).iloc[[-1]]
    return {
        "model": model,
        "train_months": len(train), "test_months": len(test),
        "train_range": (train.index.min(), train.index.max()),
        "test_range": (test.index.min(), test.index.max()),
        "model_scores": scores(test["model"]), "baseline_scores": scores(test["baseline"]),
        "test": test,
        "coefficients": pd.Series(model.coef_, index=FEATURES),
        "latest_month": latest.index[0],
        "nowcast": float(model.predict(latest[FEATURES])[0]),
        "latest_inflation": float(latest["inflation"].iloc[0]),
    }
