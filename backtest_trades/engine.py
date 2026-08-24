from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from backtest_trades.metrics import PerformanceMetrics, compute_metrics
from backtest_trades.models import Bar, Fill, Order, Side, Signal
from backtest_trades.portfolio import Portfolio
from backtest_trades.strategy import Strategy


@dataclass
class BacktestResult:
    portfolio: Portfolio
    metrics: PerformanceMetrics
    equity_curve: pd.Series
    fills: list[Fill]


class Backtester:
    """
    Long-only, next-open fill engine.

    Signals generated on bar t are filled at bar t+1 open. This avoids filling
    on the same close that produced the signal.
    """

    def __init__(
        self,
        starting_cash: float = 100_000.0,
        commission_rate: float = 0.001,
        lot_size: float = 1.0,
    ) -> None:
        if starting_cash <= 0:
            raise ValueError("starting_cash must be positive")
        if commission_rate < 0:
            raise ValueError("commission_rate cannot be negative")
        if lot_size <= 0:
            raise ValueError("lot_size must be positive")
        self.starting_cash = starting_cash
        self.commission_rate = commission_rate
        self.lot_size = lot_size

    def run(self, bars: list[Bar], strategy: Strategy) -> BacktestResult:
        if not bars:
            raise ValueError("bars must be non-empty")
        strategy.reset()
        portfolio = Portfolio(starting_cash=self.starting_cash)
        pending: Order | None = None

        for bar in bars:
            if pending is not None:
                self._fill(portfolio, bar, pending)
                pending = None

            portfolio.mark(bar)
            signal = strategy.on_bar(bar, portfolio)
            pending = self._order_for_signal(portfolio, signal, bar)

        equity = pd.Series(
            {ts: value for ts, value in portfolio.equity_curve},
            name="equity",
        ).sort_index()
        metrics = compute_metrics(equity, self.starting_cash, portfolio.fills)
        return BacktestResult(
            portfolio=portfolio,
            metrics=metrics,
            equity_curve=equity,
            fills=list(portfolio.fills),
        )

    def _order_for_signal(
        self, portfolio: Portfolio, signal: Signal, bar: Bar
    ) -> Order | None:
        del bar
        if signal is Signal.LONG and portfolio.quantity == 0:
            qty = self._round_lot(
                portfolio.max_buy_quantity(
                    price=max(portfolio.last_price, 1e-9),
                    commission_rate=self.commission_rate,
                )
            )
            if qty <= 0:
                return None
            return Order(side=Side.BUY, quantity=qty, reason=signal.value)
        if signal is Signal.FLAT and portfolio.quantity > 0:
            return Order(
                side=Side.SELL,
                quantity=portfolio.quantity,
                reason=signal.value,
            )
        return None

    def _fill(self, portfolio: Portfolio, bar: Bar, order: Order) -> None:
        price = bar.open
        qty = order.quantity
        if order.side is Side.BUY:
            affordable = self._round_lot(
                portfolio.max_buy_quantity(price, self.commission_rate)
            )
            qty = min(qty, affordable)
            if qty <= 0:
                return
        else:
            qty = min(qty, portfolio.quantity)
            if qty <= 0:
                return
        commission = qty * price * self.commission_rate
        portfolio.apply_fill(
            Fill(
                timestamp=bar.timestamp,
                side=order.side,
                quantity=qty,
                price=price,
                commission=commission,
                reason=order.reason,
            )
        )

    def _round_lot(self, quantity: float) -> float:
        lots = int(quantity // self.lot_size)
        return lots * self.lot_size
