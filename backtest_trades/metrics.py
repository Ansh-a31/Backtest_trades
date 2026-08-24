from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from backtest_trades.models import Fill, Side


@dataclass(frozen=True)
class PerformanceMetrics:
    starting_cash: float
    ending_equity: float
    total_return: float
    cagr: float
    sharpe: float
    max_drawdown: float
    trade_count: int
    win_rate: float
    profit_factor: float

    def as_dict(self) -> dict[str, float | int]:
        return {
            "starting_cash": self.starting_cash,
            "ending_equity": self.ending_equity,
            "total_return": self.total_return,
            "cagr": self.cagr,
            "sharpe": self.sharpe,
            "max_drawdown": self.max_drawdown,
            "trade_count": self.trade_count,
            "win_rate": self.win_rate,
            "profit_factor": self.profit_factor,
        }


def compute_metrics(
    equity: pd.Series,
    starting_cash: float,
    fills: list[Fill],
    periods_per_year: int = 252,
) -> PerformanceMetrics:
    if equity.empty:
        raise ValueError("equity curve is empty")
    ending = float(equity.iloc[-1])
    total_return = ending / starting_cash - 1.0

    returns = equity.pct_change().dropna()
    sharpe = 0.0
    if len(returns) > 1 and returns.std(ddof=1) > 0:
        sharpe = float(np.sqrt(periods_per_year) * returns.mean() / returns.std(ddof=1))

    years = max(len(equity) / periods_per_year, 1e-9)
    cagr = float((ending / starting_cash) ** (1.0 / years) - 1.0) if ending > 0 else -1.0
    max_dd = _max_drawdown(equity)
    trade_pnls = _round_trip_pnls(fills)
    wins = [p for p in trade_pnls if p > 0]
    losses = [p for p in trade_pnls if p < 0]
    win_rate = (len(wins) / len(trade_pnls)) if trade_pnls else 0.0
    gross_profit = sum(wins)
    gross_loss = abs(sum(losses))
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else float("inf") if gross_profit > 0 else 0.0

    return PerformanceMetrics(
        starting_cash=starting_cash,
        ending_equity=ending,
        total_return=total_return,
        cagr=cagr,
        sharpe=sharpe,
        max_drawdown=max_dd,
        trade_count=len(trade_pnls),
        win_rate=win_rate,
        profit_factor=profit_factor if profit_factor != float("inf") else 999.0,
    )


def _max_drawdown(equity: pd.Series) -> float:
    running_max = equity.cummax()
    drawdown = equity / running_max - 1.0
    return float(drawdown.min()) if len(drawdown) else 0.0


def _round_trip_pnls(fills: list[Fill]) -> list[float]:
    """Pair each buy with the next sell and net commissions."""
    pnls: list[float] = []
    open_buy: Fill | None = None
    for fill in fills:
        if fill.side is Side.BUY:
            open_buy = fill
        elif fill.side is Side.SELL and open_buy is not None:
            qty = min(open_buy.quantity, fill.quantity)
            pnl = (fill.price - open_buy.price) * qty - open_buy.commission - fill.commission
            pnls.append(pnl)
            open_buy = None
    return pnls
