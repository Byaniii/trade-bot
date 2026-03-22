"""
tests/test_strategy.py — Unit tests for the SMA crossover strategy.
"""

import pytest
import pandas as pd

from strategy import sma_crossover, get_latest_signal


# ── Helpers ──────────────────────────────────────────────────────────

def _make_df(prices: list[float]) -> pd.DataFrame:
    """Create a minimal OHLCV DataFrame from a list of close prices."""
    dates = pd.date_range("2024-01-01", periods=len(prices), freq="B")
    return pd.DataFrame(
        {
            "Open": prices,
            "High": prices,
            "Low": prices,
            "Close": prices,
            "Volume": [1000] * len(prices),
        },
        index=dates,
    )


# ── sma_crossover ───────────────────────────────────────────────────

class TestSmaCrossover:

    def test_adds_columns(self):
        df = _make_df([float(i) for i in range(1, 25)])
        result = sma_crossover(df, fast_period=5, slow_period=10)
        assert "SMA_fast" in result.columns
        assert "SMA_slow" in result.columns
        assert "Signal" in result.columns

    def test_fast_gte_slow_raises(self):
        df = _make_df([1.0] * 20)
        with pytest.raises(ValueError, match="fast_period"):
            sma_crossover(df, fast_period=10, slow_period=5)

    def test_insufficient_data_raises(self):
        df = _make_df([1.0] * 5)
        with pytest.raises(ValueError, match="Not enough data"):
            sma_crossover(df, fast_period=3, slow_period=10)

    def test_detects_buy_crossover(self):
        # Prices that rise steadily → fast SMA will cross above slow SMA
        prices = [10.0] * 15 + [i for i in range(11, 21)]
        df = _make_df(prices)
        result = sma_crossover(df, fast_period=5, slow_period=10)
        buy_signals = result[result["Signal"] == 1]
        assert len(buy_signals) >= 1

    def test_detects_sell_crossover(self):
        # Prices that rise then fall → fast SMA will cross below slow SMA
        prices = [float(i) for i in range(10, 30)] + [float(i) for i in range(29, 9, -1)]
        df = _make_df(prices)
        result = sma_crossover(df, fast_period=5, slow_period=10)
        sell_signals = result[result["Signal"] == -1]
        assert len(sell_signals) >= 1

    def test_flat_prices_no_signal(self):
        # Flat prices → SMAs are equal → no crossover
        df = _make_df([50.0] * 30)
        result = sma_crossover(df, fast_period=5, slow_period=10)
        assert result["Signal"].sum() == 0

    def test_preserves_original_columns(self):
        df = _make_df([float(i) for i in range(1, 25)])
        result = sma_crossover(df, fast_period=5, slow_period=10)
        for col in ("Open", "High", "Low", "Close", "Volume"):
            assert col in result.columns


# ── get_latest_signal ────────────────────────────────────────────────

class TestGetLatestSignal:

    def test_returns_none_when_no_signal(self):
        df = _make_df([50.0] * 30)
        result = sma_crossover(df, fast_period=5, slow_period=10)
        assert get_latest_signal(result) is None

    def test_returns_dict_when_signal(self):
        # Force a BUY on the last row by making fast SMA cross above slow
        prices = [10.0] * 20 + [i for i in range(11, 21)]
        df = _make_df(prices)
        result = sma_crossover(df, fast_period=5, slow_period=10)
        # Find any row with signal and check it returns a dict
        signals = result[result["Signal"] != 0]
        if len(signals) > 0:
            # Trim to that row being last
            idx = signals.index[-1]
            trimmed = result.loc[:idx]
            sig = get_latest_signal(trimmed)
            assert sig is not None
            assert sig["signal"] in ("BUY", "SELL")
            assert "close" in sig
            assert "date" in sig

    def test_raises_without_signal_column(self):
        df = _make_df([1.0] * 10)
        with pytest.raises(ValueError, match="no 'Signal' column"):
            get_latest_signal(df)
