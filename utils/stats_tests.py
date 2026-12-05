"""
Statistical tests and regressions used in the deck's analysis.

  * Welch two-sample t-test  : are two groups' averages really different?
  * Simple linear regression : y = slope * x + intercept, with R-squared and p-value
  * Lagged regression        : does oil at month t-k explain inflation at month t?

p-value reminder: a small p-value (below 0.05) means a difference this large would be
unlikely if there were really no difference. It does NOT prove one thing caused the other.
"""

import numpy as np
import pandas as pd
from scipy import stats


def welch_t_test(group_a, group_b):
    """Two-sample t-test that does not assume equal variances (Welch's test)."""
    a, b = pd.Series(group_a).dropna(), pd.Series(group_b).dropna()
    if len(a) < 2 or len(b) < 2:
        return {"n_a": len(a), "n_b": len(b), "mean_a": a.mean(), "mean_b": b.mean(),
                "t": np.nan, "p": np.nan}
    t, p = stats.ttest_ind(a, b, equal_var=False)
    return {"n_a": len(a), "n_b": len(b), "mean_a": a.mean(), "mean_b": b.mean(), "t": t, "p": p}


def regression(x, y):
    """Ordinary least squares line through the points (x, y). Missing pairs are dropped."""
    pairs = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(pairs) < 3:
        return {"n": len(pairs), "slope": np.nan, "intercept": np.nan, "r": np.nan, "r2": np.nan, "p": np.nan}
    fit = stats.linregress(pairs["x"], pairs["y"])
    return {"n": len(pairs), "slope": fit.slope, "intercept": fit.intercept,
            "r": fit.rvalue, "r2": fit.rvalue ** 2, "p": fit.pvalue, "slope_se": fit.stderr}


def lag_table(oil_change, inflation_change, max_lag=6):
    """
    Regress inflation change at month t on oil % change at month t-k, for k = 0..max_lag.
    The lag with the highest R-squared is where oil explains the most of inflation.
    """
    rows = []
    for k in range(max_lag + 1):
        result = regression(oil_change.shift(k), inflation_change)
        rows.append({"lag_months": k, **result})
    return pd.DataFrame(rows)


def significance_label(p):
    if pd.isna(p):
        return "not enough data"
    if p < 0.01:
        return "strong evidence (p < 0.01)"
    if p < 0.05:
        return "evidence (p < 0.05)"
    if p < 0.10:
        return "weak evidence (p < 0.10)"
    return "no clear evidence (p >= 0.10)"
