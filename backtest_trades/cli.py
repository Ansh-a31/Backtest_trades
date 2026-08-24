from __future__ import annotations

import argparse
from pathlib import Path

from backtest_trades.data import load_bars_csv
from backtest_trades.engine import Backtester
from backtest_trades.strategy import BuyAndHoldStrategy, SmaCrossoverStrategy, Strategy


STRATEGIES: dict[str, type[Strategy]] = {
    "sma": SmaCrossoverStrategy,
    "buy_and_hold": BuyAndHoldStrategy,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a long-only OHLCV backtest.")
    parser.add_argument("--data", required=True, type=Path, help="CSV with timestamp,open,high,low,close[,volume]")
    parser.add_argument("--strategy", choices=sorted(STRATEGIES), default="sma")
    parser.add_argument("--cash", type=float, default=100_000.0)
    parser.add_argument("--commission", type=float, default=0.001, help="Commission as a fraction of notional")
    parser.add_argument("--fast", type=int, default=10, help="Fast SMA window (sma strategy)")
    parser.add_argument("--slow", type=int, default=30, help="Slow SMA window (sma strategy)")
    return parser


def make_strategy(name: str, fast: int, slow: int) -> Strategy:
    if name == "sma":
        return SmaCrossoverStrategy(fast=fast, slow=slow)
    return BuyAndHoldStrategy()


def format_report(result) -> str:
    m = result.metrics
    lines = [
        "Backtest summary",
        "----------------",
        f"Starting cash : {m.starting_cash:,.2f}",
        f"Ending equity : {m.ending_equity:,.2f}",
        f"Total return  : {m.total_return:.2%}",
        f"CAGR          : {m.cagr:.2%}",
        f"Sharpe        : {m.sharpe:.2f}",
        f"Max drawdown  : {m.max_drawdown:.2%}",
        f"Trades        : {m.trade_count}",
        f"Win rate      : {m.win_rate:.2%}",
        f"Profit factor : {m.profit_factor:.2f}",
        f"Fills         : {len(result.fills)}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    bars = load_bars_csv(args.data)
    strategy = make_strategy(args.strategy, args.fast, args.slow)
    result = Backtester(
        starting_cash=args.cash,
        commission_rate=args.commission,
    ).run(bars, strategy)
    print(format_report(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
