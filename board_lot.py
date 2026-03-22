"""
board_lot.py — PSE board lot sizes and tick (fluctuation) rules.

The Philippine Stock Exchange defines:
  1. Board lot sizes — minimum tradable share quantities based on price range.
  2. Tick sizes   — minimum price increments (fluctuations) based on price range.

Reference: PSE Revised Trading Rules (as of 2024).
"""

from math import floor

# ── PSE Board Lot Table ──────────────────────────────────────────────
# Each entry: (price_upper_bound_exclusive, board_lot_size)
# Prices are in PHP. The last entry uses float("inf") as the ceiling.
_BOARD_LOT_TABLE = [
    (0.01,       1_000_000),
    (0.05,       100_000),
    (0.50,       10_000),
    (5.00,       1_000),
    (50.00,      100),
    (1_000.00,   10),
    (float("inf"), 5),
]

# ── PSE Tick Size (Fluctuation) Table ────────────────────────────────
# Each entry: (price_upper_bound_exclusive, tick_size)
_TICK_SIZE_TABLE = [
    (0.01,       0.0001),
    (0.05,       0.001),
    (0.50,       0.01),
    (5.00,       0.01),
    (10.00,      0.02),
    (20.00,      0.05),
    (50.00,      0.10),
    (100.00,     0.20),
    (200.00,     0.50),
    (500.00,     1.00),
    (1_000.00,   2.00),
    (2_000.00,   5.00),
    (5_000.00,   10.00),
    (float("inf"), 20.00),
]


def _lookup(table: list[tuple[float, float]], price: float) -> float:
    """Look up a value from a price-range table."""
    if price <= 0:
        raise ValueError(f"Price must be positive, got {price}")
    for upper_bound, value in table:
        if price < upper_bound:
            return value
    # Should never reach here because the last entry uses float("inf")
    return table[-1][1]


def get_board_lot(price: float) -> int:
    """Return the PSE board lot size for the given price."""
    return int(_lookup(_BOARD_LOT_TABLE, price))


def get_tick_size(price: float) -> float:
    """Return the PSE tick (minimum fluctuation) size for the given price."""
    return _lookup(_TICK_SIZE_TABLE, price)


def snap_price_to_tick(price: float) -> float:
    """
    Round *down* a price to the nearest valid tick increment.

    Example: price=1.57, tick=0.02 → 1.56
    """
    if price <= 0:
        raise ValueError(f"Price must be positive, got {price}")
    tick = get_tick_size(price)
    return round(floor(price / tick) * tick, 10)  # round to avoid float drift


def round_to_lot(shares: int | float, price: float) -> int:
    """
    Round *down* a share quantity to the nearest valid board lot multiple.

    Returns 0 if the quantity is smaller than one board lot.
    """
    lot = get_board_lot(price)
    return int(floor(shares / lot)) * lot
