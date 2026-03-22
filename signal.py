"""
signal.py — Trading signal data model and formatting.

A Signal encapsulates all info needed to manually execute a trade:
entry price, stop-loss, take-profit, position size, and risk metrics.
"""

from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class Signal:
    """A single trading signal for manual execution."""

    timestamp: str
    symbol: str
    action: str           # "BUY" or "SELL"
    entry_price: float
    stop_loss: float
    take_profit: float
    shares: int
    total_cost: float
    risk_amount: float
    risk_pct: float       # Actual risk as fraction of capital
    board_lot: int

    def to_dict(self) -> dict:
        """Convert to a plain dictionary."""
        return asdict(self)

    def format(self) -> str:
        """Human-readable signal for terminal output."""
        lines = [
            "",
            "=" * 55,
            f"  📊 TRADING SIGNAL — {self.symbol}",
            "=" * 55,
            f"  Action       : {self.action}",
            f"  Date         : {self.timestamp}",
            f"  Entry Price  : ₱{self.entry_price:,.2f}",
            f"  Stop Loss    : ₱{self.stop_loss:,.2f}",
            f"  Take Profit  : ₱{self.take_profit:,.2f}",
            "-" * 55,
            f"  Shares       : {self.shares:,} (lot size: {self.board_lot:,})",
            f"  Total Cost   : ₱{self.total_cost:,.2f}",
            f"  Risk Amount  : ₱{self.risk_amount:,.2f} ({self.risk_pct:.2%} of capital)",
            "=" * 55,
            "",
        ]
        return "\n".join(lines)


def create_signal(
    symbol: str,
    action: str,
    entry_price: float,
    stop_loss: float,
    take_profit: float,
    position: dict,
    timestamp: str | None = None,
) -> Signal:
    """
    Factory function to create a Signal from strategy + risk manager outputs.

    Parameters
    ----------
    symbol : str
        PSE ticker symbol.
    action : str
        "BUY" or "SELL".
    entry_price : float
        Trade entry price.
    stop_loss : float
        Stop-loss price.
    take_profit : float
        Take-profit price.
    position : dict
        Output from ``risk_manager.calculate_position_size()``.
    timestamp : str, optional
        Signal timestamp. Defaults to now.
    """
    return Signal(
        timestamp=timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        symbol=symbol.upper(),
        action=action.upper(),
        entry_price=entry_price,
        stop_loss=stop_loss,
        take_profit=take_profit,
        shares=position["shares"],
        total_cost=position["total_cost"],
        risk_amount=position["risk_amount"],
        risk_pct=position["risk_pct_actual"],
        board_lot=position["board_lot"],
    )
