"""
Event-study maths for the deck's "War & Oil" analysis.

Key idea: line every conflict up on its own "day 0" (the first trading day on
or after the event date) and count trading days, not calendar days, from there.
Markets close on different days in different countries, so each price series
is aligned on its own trading days.

Words used below
  trading-day offset : day 0 = event, day +1 = next trading day, day -1 = previous one
  indexed price      : price / price on day 0 x 100   (so every event starts at 100)
  log return         : ln(P_t / P_t-1)   (adds up neatly over time)
  annualised vol     : std(daily log returns over 30 days) x sqrt(252) x 100
"""

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


def day_zero_position(prices, event_date):
    """Position (row number) of the first trading day on or after the event date, or None."""
    prices = prices.dropna()
    if prices.empty:
        return None
    later = np.flatnonzero(prices.index >= pd.Timestamp(event_date))
    return int(later[0]) if len(later) else None


def event_window(prices, event_date, before=30, after=90):
    """
    Cut out days -before ... +after around the event and index them to 100 on day 0.
    Returns a DataFrame with columns: day, date, price, indexed.
    If the series starts too late or ends too soon, the window is simply shorter.
    """
    prices = prices.dropna()
    if not has_data_at(prices, event_date):
        return pd.DataFrame(columns=["day", "date", "price", "indexed"])
    zero = day_zero_position(prices, event_date)
    start, end = max(zero - before, 0), min(zero + after, len(prices) - 1)
    window = prices.iloc[start:end + 1]
    return pd.DataFrame({
        "day": np.arange(start, end + 1) - zero,
        "date": window.index,
        "price": window.values,
        "indexed": window.values / prices.iloc[zero] * 100,
    })


def has_data_at(prices, event_date):
    """True if the series has a price within a week after the event date (so day 0 is real)."""
    prices = prices.dropna()
    zero = day_zero_position(prices, event_date)
    if zero is None:
        return False
    gap = prices.index[zero] - pd.Timestamp(event_date)
    return gap <= pd.Timedelta(days=7) and zero > 0


def window_return(prices, event_date, start_day=0, end_day=20):
    """% return from trading day start_day to end_day (relative to day 0). NaN if not available."""
    prices = prices.dropna()
    if not has_data_at(prices, event_date):
        return np.nan
    zero = day_zero_position(prices, event_date)
    a, b = zero + start_day, zero + end_day
    if a < 0 or b >= len(prices):
        return np.nan
    return (prices.iloc[b] / prices.iloc[a] - 1) * 100


def log_returns(prices):
    prices = prices.dropna()
    return np.log(prices / prices.shift(1)).dropna()


def rolling_volatility(prices, window=30):
    """30-day annualised volatility of daily log returns, in %."""
    return log_returns(prices).rolling(window).std() * np.sqrt(TRADING_DAYS_PER_YEAR) * 100


def half_life(prices, event_date, peak_search_days=20, horizon_days=250):
    """
    "Half-life" of a price spike (deck, slide 6).

      base       = last price BEFORE the event (day -1), so a jump on day 0 itself counts
      peak       = highest price in days 0 .. +peak_search_days
      jump (%)   = peak / base x 100 - 100
      half-life  = trading days from the peak until the price has given back half the jump
                   (checked up to +horizon_days)

    A short half-life means a fear-driven spike that faded; no halving within the horizon
    means the higher price persisted (what the deck expects for physical supply cuts).
    """
    prices = prices.dropna()
    empty = {"peak_day": np.nan, "jump_pct": np.nan, "half_life_days": np.nan}
    if not has_data_at(prices, event_date):
        return {**empty, "status": "no data"}
    zero = day_zero_position(prices, event_date)
    base = prices.iloc[zero - 1]
    indexed = prices.iloc[zero:zero + horizon_days + 1] / base * 100
    days = np.arange(len(indexed))
    early = indexed.iloc[:peak_search_days + 1]
    peak_day = int(np.argmax(early.values))
    jump = early.iloc[peak_day] - 100
    if jump <= 0:
        return {"peak_day": np.nan, "jump_pct": jump, "half_life_days": np.nan,
                "status": "no rise above the pre-event price"}
    target = 100 + jump / 2
    after_peak = np.flatnonzero((days > peak_day) & (indexed.values <= target))
    if len(after_peak) == 0:
        return {"peak_day": peak_day, "jump_pct": jump, "half_life_days": np.nan,
                "status": f"not halved within +{int(days[-1])} trading days"}
    return {"peak_day": peak_day, "jump_pct": jump,
            "half_life_days": int(after_peak[0] - peak_day), "status": "halved"}


def before_after_abs_returns(prices, event_date, days=60):
    """
    Absolute daily log returns in the `days` trading days before the event and after it.
    Bigger absolute returns = a more volatile market. Used for the before/after t-test.
    """
    r = log_returns(prices).abs()
    if not has_data_at(prices, event_date):
        return pd.Series(dtype=float), pd.Series(dtype=float)
    zero = day_zero_position(r, event_date)
    if zero is None:
        return pd.Series(dtype=float), pd.Series(dtype=float)
    return r.iloc[max(zero - days, 0):zero], r.iloc[zero:zero + days]
