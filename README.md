# PSE Trading Assistant 📊

A **local-first, semi-algorithmic trading assistant** for the Philippine Stock Exchange (PSE). It generates actionable trading signals for **manual execution** — no broker API, no automatic trading.

## Features

- 📈 **SMA Crossover Strategy** — Detects buy/sell signals using configurable moving average periods
- 🛡️ **Risk Management** — Per-trade position sizing with stop-loss and take-profit targets
- 📐 **PSE Board Lot Compliance** — All share quantities and prices respect PSE trading rules
- 📡 **Real-Time Data** — Fetches latest OHLCV data from PSE Edge via [fastquant](https://github.com/enzoampil/fastquant)
- 📁 **CSV Fallback** — Works offline with local CSV data files
- 📝 **Signal Logging** — All signals are logged to CSV for record-keeping

## Quick Start

```bash
# 1. Clone and set up
git clone <repo-url> && cd trade-bot
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Run with real-time PSE data
python main.py --symbols JFC,BDO,SM --capital 8000

# 3. Or use a watchlist file
python main.py --watchlist watchlist.txt --capital 10000

# 4. Or use local CSV data (offline)
python main.py --symbols sample --source csv --data-dir data
```

## CLI Options

| Flag | Default | Description |
|------|---------|-------------|
| `--watchlist`, `-w` | — | Path to symbol file (one per line) |
| `--symbols`, `-s` | — | Comma-separated symbols |
| `--capital`, `-c` | 8000 | Starting capital (₱) |
| `--source` | fastquant | Data source: `fastquant` or `csv` |
| `--data-dir` | data | CSV data directory |
| `--lookback` | 60 | Days of history to fetch |
| `--fast-sma` | 10 | Fast SMA period |
| `--slow-sma` | 20 | Slow SMA period |
| `--risk-pct` | 0.02 | Max risk per trade (decimal) |
| `--stop-loss-pct` | 0.05 | Stop-loss percentage (decimal) |

## Project Structure

```
trade-bot/
├── main.py           # CLI entry point
├── config.py         # Default parameters
├── watchlist.py      # Symbol loading
├── data_loader.py    # OHLCV data (fastquant + CSV)
├── strategy.py       # SMA crossover engine
├── board_lot.py      # PSE board lot / tick rules
├── risk_manager.py   # Position sizing + risk checks
├── signal.py         # Signal data model + formatting
├── logger.py         # CSV signal logger
├── tests/            # Unit tests (74 tests)
├── data/             # CSV data files
├── logs/             # Signal log output
└── watchlist.txt     # Sample watchlist
```

## Running Tests

```bash
source venv/bin/activate
python -m pytest tests/ -v
```

## How It Works

1. Load watchlist of PSE stock symbols
2. Fetch OHLCV price data (online via fastquant or offline CSV)
3. Compute SMA crossover signals (buy when fast SMA > slow SMA)
4. Calculate position size respecting 2% risk limit
5. Snap prices to PSE tick sizes and quantities to board lots
6. Print actionable signal to terminal + log to CSV

> ⚠️ **Disclaimer**: This tool generates signals for educational purposes only. Always do your own due diligence before placing any trades.
