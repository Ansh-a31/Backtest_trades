from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from backtest_trades.models import Bar, Fill, Order, Side


@dataclass
class Portfolio:
    """Cash + single-symbol long-only inventory, marked at the last close."""

    starting_cash: float
    cash: float = field(init=False)
    quantity: float = 0.0
    avg_price: float = 0.0
    last_price: float = 0.0
    fills: list[Fill] = field(default_factory=list)
    equity_curve: list[tuple[pd.Timestamp, float]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.starting_cash <= 0:
            raise ValueError("starting_cash must be positive")
        self.cash = float(self.starting_cash)

    @property
    def market_value(self) -> float:
        return self.quantity * self.last_price

    @property
    def equity(self) -> float:
        return self.cash + self.market_value

    def mark(self, bar: Bar) -> None:
        self.last_price = bar.close
        self.equity_curve.append((pd.Timestamp(bar.timestamp), self.equity))

    def apply_fill(self, fill: Fill) -> None:
        notional = fill.quantity * fill.price
        if fill.side is Side.BUY:
            cost = notional + fill.commission
            if cost > self.cash + 1e-9:
                raise ValueError("insufficient cash for buy fill")
            new_qty = self.quantity + fill.quantity
            if new_qty > 0:
                self.avg_price = (
                    (self.avg_price * self.quantity) + notional
                ) / new_qty
            self.quantity = new_qty
            self.cash -= cost
        else:
            if fill.quantity > self.quantity + 1e-9:
                raise ValueError("insufficient shares for sell fill")
            self.quantity -= fill.quantity
            self.cash += notional - fill.commission
            if self.quantity <= 1e-12:
                self.quantity = 0.0
                self.avg_price = 0.0
        self.last_price = fill.price
        self.fills.append(fill)

    def max_buy_quantity(self, price: float, commission_rate: float) -> float:
        if price <= 0:
            return 0.0
        return self.cash / (price * (1.0 + commission_rate))
