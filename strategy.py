"""
strategy.py — Trading strategy engine.

v1 implements a Simple Moving Average (SMA) Crossover strategy:
  - BUY  signal when fast SMA crosses ABOVE slow SMA
  - SELL signal when fast SMA crosses BELOW slow SMA

The module is designed so additional strategies can be added later
without modifying existing code (open/closed principle).
"""

import pandas as pd

import config


def sma_crossover(
    df: pd.DataFrame,
    fast_period: int | None = None,
    slow_period: int | None = None,
) -> pd.DataFrame:
    """
    Apply SMA crossover strategy to an OHLCV DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain a "Close" column (typically from data_loader).
    fast_period : int, optional
        Short SMA window. Defaults to ``config.SMA_FAST_PERIOD``.
    slow_period : int, optional
        Long SMA window. Defaults to ``config.SMA_SLOW_PERIOD``.

    Returns
    -------
    pd.DataFrame
        Copy of input with added columns:
        - SMA_fast  : fast simple moving average
        - SMA_slow  : slow simple moving average
        - Signal    : 1 (BUY), -1 (SELL), or 0 (HOLD)
    """
    fast_period = fast_period or config.SMA_FAST_PERIOD
    slow_period = slow_period or config.SMA_SLOW_PERIOD

    if fast_period >= slow_period:
        raise ValueError(
            f"fast_period ({fast_period}) must be < slow_period ({slow_period})"
        )

    if len(df) < slow_period:
        raise ValueError(
            f"Not enough data ({len(df)} rows) for slow SMA period ({slow_period})"
        )

    result = df.copy()
    result["SMA_fast"] = result["Close"].rolling(window=fast_period).mean()
    result["SMA_slow"] = result["Close"].rolling(window=slow_period).mean()

    # Signal logic: detect crossover events
    # Position = 1 when fast > slow, 0 otherwise
    result["_position"] = 0
    mask = result["SMA_fast"].notna() & result["SMA_slow"].notna()
    result.loc[mask, "_position"] = (
        (result.loc[mask, "SMA_fast"] > result.loc[mask, "SMA_slow"])
        .astype(int)
    )

    # Signal = change in position: +1 = BUY crossover, -1 = SELL crossover
    result["Signal"] = result["_position"].diff()

    # Clean up: first row after slow_period will have NaN diff → 0
    result["Signal"] = result["Signal"].fillna(0).astype(int)

    # Drop helper column
    result.drop(columns=["_position"], inplace=True)

    return result


def get_latest_signal(df: pd.DataFrame) -> dict | None:
    """
    Extract the most recent non-zero signal from a strategy-processed DataFrame.

    Returns
    -------
    dict or None
        {"date": ..., "signal": "BUY"|"SELL", "close": ...}
        or None if no signal on the latest row.
    """
    if "Signal" not in df.columns:
        raise ValueError("DataFrame has no 'Signal' column. Run a strategy first.")

    last_row = df.iloc[-1]
    signal_val = int(last_row["Signal"])

    if signal_val == 0:
        return None

    return {
        "date": str(last_row.name),
        "signal": "BUY" if signal_val == 1 else "SELL",
        "close": float(last_row["Close"]),
    }
