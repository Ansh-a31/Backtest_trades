from datetime import datetime

import pandas as pd
import pytest

from backtest_trades.data import load_bars_csv
from backtest_trades.engine import Backtester
from backtest_trades.models import Bar
from backtest_trades.portfolio import Portfolio
from backtest_trades.sample_data import make_trending_bars
from backtest_trades.strategy import BuyAndHoldStrategy, SmaCrossoverStrategy, Strategy
from backtest_trades.models import Signal


def test_buy_and_hold_invests_and_tracks_equity():
    bars = make_trending_bars(40)
    result = Backtester(starting_cash=10_000, commission_rate=0.0).run(
        bars, BuyAndHoldStrategy()
    )
    assert len(result.fills) == 1
    assert result.fills[0].side.value == "BUY"
    assert result.portfolio.quantity > 0
    assert result.metrics.ending_equity > 0
    assert len(result.equity_curve) == len(bars)


def test_sma_strategy_emits_trades_on_trend_change():
    bars = make_trending_bars(80, seed=3)
    result = Backtester(starting_cash=50_000, commission_rate=0.001).run(
        bars, SmaCrossoverStrategy(fast=5, slow=15)
    )
    assert result.metrics.trade_count >= 1
    assert result.portfolio.cash >= 0
    assert result.portfolio.quantity >= 0


def test_next_open_fill_avoids_same_bar_close():
    bars = [
        Bar(datetime(2024, 1, 1), 10, 11, 9, 10, 1),
        Bar(datetime(2024, 1, 2), 20, 21, 19, 20, 1),
        Bar(datetime(2024, 1, 3), 21, 22, 20, 21, 1),
    ]

    class ImmediateLong(Strategy):
        name = "immediate"

        def on_bar(self, bar, portfolio):
            del bar, portfolio
            return Signal.LONG

    result = Backtester(starting_cash=1_000, commission_rate=0.0, lot_size=1).run(
        bars, ImmediateLong()
    )
    assert result.fills[0].price == 20.0
    assert result.fills[0].timestamp == datetime(2024, 1, 2)


def test_insufficient_cash_does_not_raise_on_fill_resize():
    bars = make_trending_bars(10)
    result = Backtester(starting_cash=100, commission_rate=0.01).run(
        bars, BuyAndHoldStrategy()
    )
    assert result.portfolio.cash >= 0


def test_load_csv_roundtrip(tmp_path):
    path = tmp_path / "bars.csv"
    pd.DataFrame(
        {
            "timestamp": ["2024-01-02", "2024-01-03"],
            "open": [10.0, 11.0],
            "high": [10.5, 11.5],
            "low": [9.5, 10.5],
            "close": [10.2, 11.1],
            "volume": [100, 110],
        }
    ).to_csv(path, index=False)
    bars = load_bars_csv(path)
    assert len(bars) == 2
    assert bars[0].close == pytest.approx(10.2)


def test_portfolio_rejects_overbuy():
    p = Portfolio(starting_cash=100)
    p.last_price = 50
    with pytest.raises(ValueError):
        from backtest_trades.models import Fill, Side

        p.apply_fill(
            Fill(datetime(2024, 1, 1), Side.BUY, 3, 50, 0)
        )
