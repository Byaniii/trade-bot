"""
tests/test_board_lot.py — Unit tests for the PSE board lot module.
"""

import pytest
from board_lot import get_board_lot, get_tick_size, snap_price_to_tick, round_to_lot


# ── get_board_lot ────────────────────────────────────────────────────

class TestGetBoardLot:
    """Board lot size must match PSE price-range tiers."""

    def test_sub_centavo(self):
        assert get_board_lot(0.005) == 1_000_000

    def test_sub_five_centavos(self):
        assert get_board_lot(0.04) == 100_000

    def test_below_fifty_centavos(self):
        assert get_board_lot(0.49) == 10_000

    def test_below_five_pesos(self):
        assert get_board_lot(4.99) == 1_000

    def test_below_fifty_pesos(self):
        assert get_board_lot(49.00) == 100

    def test_below_one_thousand(self):
        assert get_board_lot(999.00) == 10

    def test_above_one_thousand(self):
        assert get_board_lot(1_500.00) == 5

    def test_very_high_price(self):
        assert get_board_lot(50_000.00) == 5

    def test_invalid_zero(self):
        with pytest.raises(ValueError):
            get_board_lot(0)

    def test_invalid_negative(self):
        with pytest.raises(ValueError):
            get_board_lot(-1.0)


# ── get_tick_size ────────────────────────────────────────────────────

class TestGetTickSize:
    """Tick size must match PSE fluctuation table."""

    def test_sub_centavo(self):
        assert get_tick_size(0.005) == 0.0001

    def test_below_five_centavos(self):
        assert get_tick_size(0.04) == 0.001

    def test_below_fifty_centavos(self):
        assert get_tick_size(0.25) == 0.01

    def test_below_five_pesos(self):
        assert get_tick_size(3.50) == 0.01

    def test_below_ten_pesos(self):
        assert get_tick_size(9.90) == 0.02

    def test_below_twenty_pesos(self):
        assert get_tick_size(15.00) == 0.05

    def test_below_fifty_pesos(self):
        assert get_tick_size(45.00) == 0.10

    def test_below_hundred_pesos(self):
        assert get_tick_size(99.00) == 0.20

    def test_below_two_hundred(self):
        assert get_tick_size(150.00) == 0.50

    def test_below_five_hundred(self):
        assert get_tick_size(350.00) == 1.00

    def test_below_one_thousand(self):
        assert get_tick_size(800.00) == 2.00

    def test_below_two_thousand(self):
        assert get_tick_size(1_500.00) == 5.00

    def test_below_five_thousand(self):
        assert get_tick_size(3_000.00) == 10.00

    def test_above_five_thousand(self):
        assert get_tick_size(10_000.00) == 20.00

    def test_invalid_zero(self):
        with pytest.raises(ValueError):
            get_tick_size(0)


# ── snap_price_to_tick ───────────────────────────────────────────────

class TestSnapPriceToTick:
    """Prices must be snapped down to nearest valid tick."""

    def test_already_on_tick(self):
        assert snap_price_to_tick(10.00) == 10.00

    def test_rounds_down(self):
        # Tick at 10.03 is 0.05 (10–20 range), so 10.03 → 10.00
        assert snap_price_to_tick(10.03) == 10.00

    def test_rounds_down_sub_ten(self):
        # Tick at 9.99 is 0.02 (5–10 range), so 9.99 → 9.98
        assert snap_price_to_tick(9.99) == 9.98

    def test_cheap_stock(self):
        # Tick at 0.30 is 0.01
        assert snap_price_to_tick(0.333) == 0.33

    def test_expensive_stock(self):
        # Tick at 2500 is 10.00, so 2507 → 2500
        assert snap_price_to_tick(2507.00) == 2500.00

    def test_invalid_zero(self):
        with pytest.raises(ValueError):
            snap_price_to_tick(0)


# ── round_to_lot ─────────────────────────────────────────────────────

class TestRoundToLot:
    """Share quantities must be rounded down to board lot multiples."""

    def test_exact_lot(self):
        # Price 3.50 → lot = 1000
        assert round_to_lot(1000, 3.50) == 1000

    def test_rounds_down(self):
        assert round_to_lot(1500, 3.50) == 1000

    def test_below_one_lot_returns_zero(self):
        assert round_to_lot(500, 3.50) == 0

    def test_high_price_lot(self):
        # Price 1200 → lot = 5
        assert round_to_lot(17, 1200.00) == 15

    def test_float_shares(self):
        assert round_to_lot(2999.9, 3.50) == 2000
