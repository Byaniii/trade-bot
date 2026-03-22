"""
main.py — CLI entry point for the PSE Trading Assistant.

Usage:
    python main.py --watchlist watchlist.txt
    python main.py --symbols JFC,BDO,SM --capital 8000
    python main.py --symbols JFC --source csv --data-dir data
"""

import argparse
import sys

import config
from watchlist import load_watchlist
from data_loader import load
from strategy import sma_crossover, get_latest_signal
from risk_manager import calculate_stop_loss, calculate_take_profit, calculate_position_size
from signal import create_signal
from logger import log_signal


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="PSE Semi-Algorithmic Trading Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --watchlist watchlist.txt
  python main.py --symbols JFC,BDO --capital 10000
  python main.py --symbols JFC --source csv --data-dir data
        """,
    )
    parser.add_argument(
        "--watchlist", "-w",
        help="Path to a text file with one symbol per line",
    )
    parser.add_argument(
        "--symbols", "-s",
        help="Comma-separated list of PSE symbols (e.g. JFC,BDO,SM)",
    )
    parser.add_argument(
        "--capital", "-c",
        type=float,
        default=config.STARTING_CAPITAL,
        help=f"Starting capital in PHP (default: {config.STARTING_CAPITAL:,.0f})",
    )
    parser.add_argument(
        "--source",
        choices=["api", "csv"],
        default=config.DATA_SOURCE,
        help=f"Data source (default: {config.DATA_SOURCE})",
    )
    parser.add_argument(
        "--data-dir",
        default=config.DATA_DIR,
        help=f"Directory for CSV data files (default: {config.DATA_DIR})",
    )
    parser.add_argument(
        "--lookback",
        type=int,
        default=config.LOOKBACK_DAYS,
        help=f"Days of history to fetch (default: {config.LOOKBACK_DAYS})",
    )
    parser.add_argument(
        "--fast-sma",
        type=int,
        default=config.SMA_FAST_PERIOD,
        help=f"Fast SMA period (default: {config.SMA_FAST_PERIOD})",
    )
    parser.add_argument(
        "--slow-sma",
        type=int,
        default=config.SMA_SLOW_PERIOD,
        help=f"Slow SMA period (default: {config.SMA_SLOW_PERIOD})",
    )
    parser.add_argument(
        "--risk-pct",
        type=float,
        default=config.RISK_PER_TRADE_PCT,
        help=f"Max risk per trade as decimal (default: {config.RISK_PER_TRADE_PCT})",
    )
    parser.add_argument(
        "--stop-loss-pct",
        type=float,
        default=config.STOP_LOSS_PCT,
        help=f"Stop-loss percentage (default: {config.STOP_LOSS_PCT})",
    )

    args = parser.parse_args(argv)

    if not args.watchlist and not args.symbols:
        parser.error("Provide either --watchlist or --symbols")

    return args


def run(args: argparse.Namespace) -> list:
    """
    Main pipeline: load data → strategy → risk → signal → log.

    Returns a list of generated Signal objects.
    """
    # 1. Load watchlist
    source_str = args.watchlist or args.symbols
    symbols = load_watchlist(source_str)

    print(f"\n{'=' * 55}")
    print(f"  PSE TRADING ASSISTANT")
    print(f"  Capital: ₱{args.capital:,.2f} | Source: {args.source}")
    print(f"  SMA: {args.fast_sma}/{args.slow_sma} | Risk: {args.risk_pct:.0%}")
    print(f"  Symbols: {', '.join(symbols)}")
    print(f"{'=' * 55}")

    signals = []

    for symbol in symbols:
        print(f"\n  ▶ Processing {symbol}...", end=" ")

        # 2. Load data
        try:
            df = load(
                symbol,
                source=args.source,
                data_dir=args.data_dir,
                lookback_days=args.lookback,
            )
        except Exception as e:
            print(f"SKIP ({e})")
            continue

        # 3. Run strategy
        try:
            df = sma_crossover(df, fast_period=args.fast_sma, slow_period=args.slow_sma)
        except ValueError as e:
            print(f"SKIP ({e})")
            continue

        # 4. Get latest signal
        latest = get_latest_signal(df)
        if latest is None:
            print("NO SIGNAL")
            continue

        # 5. Risk management (only for BUY signals)
        if latest["signal"] == "BUY":
            entry_price = latest["close"]
            stop_loss = calculate_stop_loss(entry_price, args.stop_loss_pct)
            take_profit = calculate_take_profit(entry_price, stop_loss)
            position = calculate_position_size(
                capital=args.capital,
                entry_price=entry_price,
                stop_loss_price=stop_loss,
                risk_pct=args.risk_pct,
            )

            if position["shares"] == 0:
                print(f"SKIP (cannot afford 1 board lot at ₱{entry_price:,.2f})")
                continue

            sig = create_signal(
                symbol=symbol,
                action="BUY",
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                position=position,
                timestamp=latest["date"],
            )
        else:
            # SELL signals — informational only (no position sizing)
            print(f"SELL signal at ₱{latest['close']:,.2f}")
            continue

        # 6. Output
        print("SIGNAL FOUND!")
        print(sig.format())
        signals.append(sig)

        # 7. Log
        try:
            log_path = log_signal(sig)
            print(f"  📝 Logged to: {log_path}")
        except Exception as e:
            print(f"  ⚠️  Log failed: {e}")

    # Summary
    print(f"\n{'=' * 55}")
    print(f"  SUMMARY: {len(signals)} signal(s) generated for {len(symbols)} symbol(s)")
    print(f"{'=' * 55}\n")

    return signals


def main():
    """Entry point."""
    args = parse_args()
    run(args)


if __name__ == "__main__":
    main()
