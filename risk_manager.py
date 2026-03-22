"""
risk_manager.py — Position sizing and risk checks.

Given a trade entry price, stop-loss level, and available capital,
this module calculates:
  - Maximum shares to buy (respecting risk limits and board lots)
  - Dollar risk per trade
  - Take-profit target price
"""

import config
from board_lot import get_board_lot, round_to_lot, snap_price_to_tick


def calculate_stop_loss(entry_price: float, stop_loss_pct: float | None = None) -> float:
    """
    Calculate the stop-loss price.

    Parameters
    ----------
    entry_price : float
        The entry price of the trade.
    stop_loss_pct : float, optional
        Stop-loss as a decimal (e.g., 0.05 for 5%). Defaults to config.

    Returns
    -------
    float
        Stop-loss price, snapped to valid PSE tick.
    """
    stop_loss_pct = stop_loss_pct if stop_loss_pct is not None else config.STOP_LOSS_PCT
    raw_stop = entry_price * (1 - stop_loss_pct)
    return snap_price_to_tick(raw_stop)


def calculate_take_profit(
    entry_price: float,
    stop_loss_price: float,
    reward_risk_ratio: float | None = None,
) -> float:
    """
    Calculate take-profit price using reward-to-risk ratio.

    Parameters
    ----------
    entry_price : float
        Trade entry price.
    stop_loss_price : float
        Stop-loss price (must be below entry for a BUY).
    reward_risk_ratio : float, optional
        Reward-to-risk ratio. Defaults to config.

    Returns
    -------
    float
        Take-profit price, snapped to valid PSE tick.
    """
    reward_risk_ratio = reward_risk_ratio or config.REWARD_RISK_RATIO
    risk_per_share = entry_price - stop_loss_price
    raw_tp = entry_price + (risk_per_share * reward_risk_ratio)
    return snap_price_to_tick(raw_tp)


def calculate_position_size(
    capital: float,
    entry_price: float,
    stop_loss_price: float,
    risk_pct: float | None = None,
) -> dict:
    """
    Calculate position size respecting risk limits and board lots.

    Parameters
    ----------
    capital : float
        Total available capital in PHP.
    entry_price : float
        Entry price per share.
    stop_loss_price : float
        Stop-loss price per share.
    risk_pct : float, optional
        Maximum risk as a decimal (e.g., 0.02 for 2%). Defaults to config.

    Returns
    -------
    dict
        {
            "shares": int,         # Board-lot-adjusted share count
            "total_cost": float,   # shares × entry_price
            "risk_amount": float,  # Max loss if stop-loss is hit
            "risk_pct_actual": float,  # Actual risk as % of capital
            "board_lot": int,      # Board lot size used
        }
    """
    risk_pct = risk_pct if risk_pct is not None else config.RISK_PER_TRADE_PCT

    if entry_price <= 0:
        raise ValueError(f"Entry price must be positive, got {entry_price}")
    if stop_loss_price >= entry_price:
        raise ValueError(
            f"Stop-loss ({stop_loss_price}) must be below entry ({entry_price})"
        )
    if capital <= 0:
        raise ValueError(f"Capital must be positive, got {capital}")

    risk_per_share = entry_price - stop_loss_price
    max_risk_amount = capital * risk_pct

    # Max shares based on risk
    max_shares_by_risk = max_risk_amount / risk_per_share

    # Max shares based on capital
    max_shares_by_capital = capital / entry_price

    # Take the smaller limit
    max_shares = min(max_shares_by_risk, max_shares_by_capital)

    # Round down to valid board lot
    shares = round_to_lot(max_shares, entry_price)

    total_cost = shares * entry_price
    risk_amount = shares * risk_per_share
    risk_pct_actual = risk_amount / capital if capital > 0 else 0

    return {
        "shares": shares,
        "total_cost": total_cost,
        "risk_amount": risk_amount,
        "risk_pct_actual": round(risk_pct_actual, 6),
        "board_lot": get_board_lot(entry_price),
    }
