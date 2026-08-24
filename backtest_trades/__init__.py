"""Backtest trading strategies against OHLCV bar data."""

from backtest_trades.engine import Backtester, BacktestResult
from backtest_trades.metrics import PerformanceMetrics
from backtest_trades.models import Bar, Fill, Order, Side, Signal
from backtest_trades.portfolio import Portfolio
from backtest_trades.strategy import BuyAndHoldStrategy, SmaCrossoverStrategy, Strategy

__all__ = [
    "Backtester",
    "BacktestResult",
    "Bar",
    "BuyAndHoldStrategy",
    "Fill",
    "Order",
    "PerformanceMetrics",
    "Portfolio",
    "Side",
    "Signal",
    "SmaCrossoverStrategy",
    "Strategy",
]

__version__ = "0.1.0"
