"""
tests/test_risk_manager.py — Unit tests for risk management module.
"""

import pytest
from risk_manager import (
    calculate_stop_loss,
    calculate_take_profit,
    calculate_position_size,
)


# ── calculate_stop_loss ──────────────────────────────────────────────

class TestCalculateStopLoss:

    def test_default_5_percent(self):
        sl = calculate_stop_loss(100.0)
        # 100 * 0.95 = 95.0, tick at 95 is 0.20 → 95.0 is valid
        assert sl == 95.0

    def test_custom_stop_loss(self):
        sl = calculate_stop_loss(100.0, stop_loss_pct=0.10)
        # 100 * 0.90 = 90.0, tick at 90 is 0.20 → 90.0
        assert sl == 90.0

    def test_snaps_to_tick(self):
        sl = calculate_stop_loss(10.50, stop_loss_pct=0.05)
        # 10.50 * 0.95 = 9.975, tick at ~9.975 is 0.02 → 9.96
        assert sl == 9.96


# ── calculate_take_profit ────────────────────────────────────────────

class TestCalculateTakeProfit:

    def test_default_2_to_1(self):
        tp = calculate_take_profit(100.0, 95.0)
        # risk = 5, reward = 10, target = 110
        assert tp == 110.0

    def test_custom_ratio(self):
        tp = calculate_take_profit(100.0, 95.0, reward_risk_ratio=3.0)
        # risk = 5, reward = 15, target = 115
        assert tp == 115.0

    def test_snaps_to_tick(self):
        tp = calculate_take_profit(10.00, 9.50)
        # risk = 0.50, reward = 1.00, target = 11.0
        # tick at 11 is 0.05 → 11.0 is valid
        assert tp == 11.0


# ── calculate_position_size ──────────────────────────────────────────

class TestCalculatePositionSize:

    def test_basic_position(self):
        result = calculate_position_size(
            capital=100_000, entry_price=50.0, stop_loss_price=47.50
        )
        assert result["shares"] > 0
        assert result["shares"] % result["board_lot"] == 0
        assert result["total_cost"] <= 100_000
        assert result["risk_pct_actual"] <= 0.02

    def test_small_capital(self):
        result = calculate_position_size(
            capital=8_000, entry_price=3.50, stop_loss_price=3.32
        )
        # At 3.50, board lot = 1000
        assert result["shares"] % 1000 == 0
        assert result["total_cost"] <= 8_000

    def test_zero_shares_when_too_expensive(self):
        result = calculate_position_size(
            capital=1_000, entry_price=500.0, stop_loss_price=475.0
        )
        # 1000 / 500 = 2 shares max, but board lot at 500 is 10
        assert result["shares"] == 0

    def test_invalid_entry_price(self):
        with pytest.raises(ValueError, match="Entry price"):
            calculate_position_size(capital=10_000, entry_price=0, stop_loss_price=-1)

    def test_stop_above_entry(self):
        with pytest.raises(ValueError, match="Stop-loss"):
            calculate_position_size(
                capital=10_000, entry_price=50.0, stop_loss_price=55.0
            )

    def test_invalid_capital(self):
        with pytest.raises(ValueError, match="Capital"):
            calculate_position_size(capital=0, entry_price=50.0, stop_loss_price=47.5)

    def test_risk_limited(self):
        """Position size should be capped by risk, not just capital."""
        result = calculate_position_size(
            capital=100_000, entry_price=10.00, stop_loss_price=9.80
        )
        # Risk per share = 0.20, max risk = 2000, so max ~10000 shares by risk
        # But max by capital = 10000 shares. Board lot at 10 = 100.
        assert result["risk_amount"] <= 100_000 * 0.02 + 1  # small tolerance
