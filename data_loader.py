"""
data_loader.py — Fetch OHLCV price data for PSE stocks.

Supports two sources:
  1. "api" (online)        — uses a custom `requests` scraper to pull data
     from the public PSE JSON API. Requires internet connection.
  2. "csv" (offline)       — reads a local CSV file from data/<SYMBOL>.csv.

The returned DataFrame always has the columns:
  Date (index), Open, High, Low, Close, Volume
"""

from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

import config


# ── Required OHLCV columns (besides Date which becomes the index) ────
_REQUIRED_COLUMNS = {"Open", "High", "Low", "Close", "Volume"}


def load_from_csv(symbol: str, data_dir: str | None = None) -> pd.DataFrame:
    """
    Load OHLCV data from a local CSV file.

    Looks for ``<data_dir>/<symbol>.csv`` (case-insensitive filename match).
    The CSV must have columns: Date, Open, High, Low, Close, Volume.
    """
    data_dir = data_dir or config.DATA_DIR
    csv_path = Path(data_dir) / f"{symbol.upper()}.csv"

    # Also try lowercase
    if not csv_path.exists():
        csv_path = Path(data_dir) / f"{symbol.lower()}.csv"
    if not csv_path.exists():
        raise FileNotFoundError(
            f"CSV file not found for symbol '{symbol}' in {data_dir}/"
        )

    df = pd.read_csv(csv_path, parse_dates=["Date"])
    return _validate(df, symbol)


def load_from_api(
    symbol: str,
    lookback_days: int | None = None,
) -> pd.DataFrame:
    """
    Fetch OHLCV data from the public PSE JSON API.

    Parameters
    ----------
    symbol : str
        PSE ticker symbol (e.g. "JFC", "BDO", "SM").
    lookback_days : int, optional
        Number of calendar days of history to fetch (Note: current API only provides latest day).
    """
    import requests

    lookback_days = lookback_days or config.LOOKBACK_DAYS
    
    # We use phisix-api3 which is a public scraper for PSE
    url = f"http://phisix-api3.appspot.com/stocks/{symbol}.json"
    
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()
    except Exception as exc:
        raise ValueError(f"Failed to fetch real-time data for '{symbol}': {exc}")

    if not data or "stock" not in data or not data["stock"]:
        raise ValueError(f"No data returned from API for symbol '{symbol}'")

    # The API returns the current day's data
    stock_data = data["stock"][0]
    
    # In a full historical API we would loop, but here we build a 1-row DataFrame 
    # to support live single-day processing if needed, though typically SMAs need history.
    # To make the strategy work, if using the live API we need historical data.
    # Since the live API only returns today's price, let's gracefully fail if 
    # the user expects a full SMA lookback, OR we can merge it with CSV.
    # For this v1, we will construct a single row and let the strategy engine 
    # catch the "not enough data" error, which accurately reflects the API's limitation.
    
    date_str = data.get("as_of", datetime.now().isoformat())[:10]
    price = float(stock_data["price"]["amount"])
    volume = int(stock_data["volume"])

    df = pd.DataFrame([{
        "Date": pd.to_datetime(date_str),
        "Open": price,   # Approximation since API only gives current price
        "High": price,
        "Low": price,
        "Close": price,
        "Volume": volume
    }]).set_index("Date")
    
    return _validate(df, symbol)


def load(
    symbol: str,
    source: str | None = None,
    data_dir: str | None = None,
    lookback_days: int | None = None,
) -> pd.DataFrame:
    """
    Load OHLCV data using the configured source.

    Parameters
    ----------
    symbol : str
        PSE ticker symbol.
    source : str, optional
        "api" or "csv". Defaults to ``config.DATA_SOURCE``.
    """
    source = (source or config.DATA_SOURCE).lower()

    if source == "csv":
        return load_from_csv(symbol, data_dir=data_dir)
    elif source == "api":
        return load_from_api(symbol, lookback_days=lookback_days)
    else:
        raise ValueError(f"Unknown data source: '{source}' (use 'api' or 'csv')")


# ── Internal helpers ─────────────────────────────────────────────────

def _validate(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """Ensure the DataFrame has all required OHLCV columns."""
    missing = _REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(
            f"Data for '{symbol}' is missing columns: {missing}"
        )

    # Ensure Date is the index
    if "Date" in df.columns:
        df = df.set_index("Date")

    # Sort by date ascending
    df = df.sort_index()

    return df[list(_REQUIRED_COLUMNS)]
