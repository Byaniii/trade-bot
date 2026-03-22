"""
config.py — Central configuration for the PSE Trading Assistant.

All default parameters are defined here. Override via CLI arguments
or by editing this file directly.
"""

# ── Capital ──────────────────────────────────────────────────────────
STARTING_CAPITAL = 8_000  # Philippine Pesos (₱)

# ── Risk Management ─────────────────────────────────────────────────
RISK_PER_TRADE_PCT = 0.02   # Max 2% of capital risked per trade
STOP_LOSS_PCT = 0.05        # 5% below entry price
REWARD_RISK_RATIO = 2.0     # Take-profit at 2:1 reward-to-risk

# ── Strategy (SMA Crossover) ────────────────────────────────────────
SMA_FAST_PERIOD = 10   # Fast moving average period (days)
SMA_SLOW_PERIOD = 20   # Slow moving average period (days)

# ── Data ─────────────────────────────────────────────────────────────
LOOKBACK_DAYS = 60          # Number of calendar days of history to fetch
DATA_DIR = "data"           # Directory for CSV fallback files
DATA_SOURCE = "api"         # "api" (online json scraper) or "csv" (offline)

# ── Logging ──────────────────────────────────────────────────────────
LOG_DIR = "logs"
LOG_FILE = "signals.csv"
